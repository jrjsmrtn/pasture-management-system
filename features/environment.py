# SPDX-FileCopyrightText: 2025 Georges Martin <jrjsmrtn@gmail.com>
# SPDX-License-Identifier: MIT

"""
Behave environment configuration for PMS BDD testing.

This module sets up the testing environment for Behave scenarios,
including Playwright browser setup, screenshot capture, database cleanup,
and optional GreenMail email server.
"""

import os
import shutil
import subprocess
import time
from datetime import datetime
from pathlib import Path

from behave import fixture, use_fixture
from playwright.sync_api import Browser, BrowserContext, Page, sync_playwright

from tests.config.playwright_config import (
    DEFAULT_TRACKER_URL,
    TIMEOUTS,
    get_context_options,
    get_launch_options,
)
from tests.utils.greenmail_client import GreenMailClient, GreenMailContainer


# Screenshot directory
SCREENSHOT_DIR = Path("screenshots")

# --- Roundup server lifecycle -------------------------------------------------
#
# ONE owner, because five had it. The fixture below and four step modules each ran their own
# `pkill -f roundup-server` + `Popen` + `time.sleep(3)`, and view_steps killed the server
# UNCONDITIONALLY while restarting it only for scenarios that had a browser page. Every API or
# CLI scenario that followed one of those met a dead server: on 2026-09-26 a run of
# features/cmdb/ produced 15 `ERR_CONNECTION_REFUSED` and 6 `Max retries exceeded` errors from
# exactly that, with cleanup enabled and disabled alike.
#
# These helpers also WAIT for readiness instead of sleeping three seconds and hoping. A fixed
# sleep is the other half of the flakiness: it is too long when the server is up and too short
# when the machine is loaded.

SERVER_PORT = "9080"
SERVER_READY_TIMEOUT = 30


def _server_url(context=None):
    return getattr(context, "tracker_url", None) or os.getenv("TRACKER_URL", DEFAULT_TRACKER_URL)


def server_responding(context=None, timeout=2):
    """True when the tracker answers 200. Import requests lazily, as the steps do."""
    import requests

    try:
        return requests.get(_server_url(context), timeout=timeout).status_code == 200
    except requests.exceptions.RequestException:
        return False


def stop_server():
    """Stop the tracker server started for these tests.

    Matched on the PORT as well as the command, so a roundup-server the developer is running
    for something else survives a test run.
    """
    subprocess.run(
        ["pkill", "-f", f"roundup-server -p {SERVER_PORT}"],
        capture_output=True,
        timeout=5,
    )
    for _ in range(20):
        if not server_responding(timeout=1):
            return
        time.sleep(0.25)


def start_server(context=None, tracker_dir=None):
    """Start the server and WAIT until it answers, returning True when it does."""
    tracker_dir = tracker_dir or getattr(context, "tracker_dir", "tracker")
    subprocess.Popen(
        ["uv", "run", "roundup-server", "-p", SERVER_PORT, f"pms={tracker_dir}"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    deadline = time.monotonic() + SERVER_READY_TIMEOUT
    while time.monotonic() < deadline:
        if server_responding(context, timeout=2):
            return True
        time.sleep(0.5)
    return False


def restart_server(context=None, tracker_dir=None):
    """Stop then start, for the Roundup cache flush the CLI-created-data steps need."""
    stop_server()
    return start_server(context, tracker_dir)


def ensure_server(context=None, tracker_dir=None):
    """Start the server only if it is not already answering."""
    if server_responding(context):
        return True
    return start_server(context, tracker_dir)


SCREENSHOT_DIR.mkdir(exist_ok=True)


@fixture
def playwright_browser(context):
    """
    Set up Playwright browser for the test run.

    This fixture initializes Playwright and launches a Chromium browser
    that will be shared across scenarios.
    """
    # Start Playwright
    context.playwright = sync_playwright().start()

    # Determine headless mode from environment
    headless = os.getenv("HEADLESS", "true").lower() == "true"

    # Launch browser
    context.browser = context.playwright.chromium.launch(**get_launch_options(headless=headless))

    yield context.browser

    # Cleanup
    context.browser.close()
    context.playwright.stop()


@fixture
def browser_context(context):
    """
    Set up browser context for each scenario.

    This fixture creates a new browser context with configured viewport,
    locale, and other settings for each scenario.
    """
    # Get tracker URL from environment
    tracker_url = os.getenv("TRACKER_URL", DEFAULT_TRACKER_URL)
    context.tracker_url = tracker_url

    # Create new context
    context.context = context.browser.new_context(**get_context_options())

    # Create new page
    context.page = context.context.new_page()

    # Set timeouts for faster failure on small databases
    context.page.set_default_timeout(TIMEOUTS["default"])
    context.page.set_default_navigation_timeout(TIMEOUTS["navigation"])

    yield context.context

    # Cleanup
    context.page.close()
    context.context.close()


@fixture
def greenmail_server(context):
    """
    Set up GreenMail email server for email testing.

    This fixture starts a GreenMail container that will be shared
    across all scenarios that need email testing.
    """
    # Check if GreenMail mode is enabled
    use_greenmail = os.getenv("EMAIL_TEST_MODE", "pipe").lower() == "greenmail"

    if not use_greenmail:
        yield context
        return

    # Start GreenMail container
    context.greenmail_container = GreenMailContainer(container_name="greenmail-bdd")

    print("\n[GreenMail] Starting email server...")
    if not context.greenmail_container.start():
        raise RuntimeError("Failed to start GreenMail container")

    # Wait for GreenMail to be ready
    if not context.greenmail_container.wait_for_ready(timeout=30):
        context.greenmail_container.stop()
        raise RuntimeError("GreenMail container did not become ready")

    print("[GreenMail] Email server ready")

    # Create GreenMail client
    context.greenmail_client = GreenMailClient()

    yield context

    # Stop GreenMail container
    print("\n[GreenMail] Stopping email server...")
    context.greenmail_container.stop()


def before_all(context):
    """
    Run before all tests.

    Set up the Playwright browser instance and optional GreenMail server
    that will be reused across all scenarios for better performance.
    """
    use_fixture(playwright_browser, context)

    # Set up reporting directory
    context.report_dir = Path("reports")
    context.report_dir.mkdir(exist_ok=True)

    # Set up GreenMail server if enabled
    use_fixture(greenmail_server, context)


def before_scenario(context, scenario):
    """
    Run before each scenario.

    Sets up clean test environment:
    1. Checks for @skip and @manual tags to skip scenarios
    2. Cleans screenshots directory
    3. Provides clean database with fresh server (via fixture)
    4. Sets up browser context for web-ui scenarios
    5. Clears GreenMail mailbox if enabled
    """
    # Skip scenarios with @skip or @manual tags
    if "skip" in scenario.effective_tags or "manual" in scenario.effective_tags:
        scenario.skip("Scenario tagged with @skip or @manual")
        return

    # Clean screenshots directory before each scenario
    if SCREENSHOT_DIR.exists():
        for screenshot in SCREENSHOT_DIR.glob("*.png"):
            try:
                screenshot.unlink()
            except Exception as e:
                print(f"\nWarning: Failed to delete screenshot {screenshot}: {e}")

    # Set tracker directory for database fixture
    context.tracker_dir = "tracker"

    # Use clean database fixture - provides fresh database and server
    # This runs BEFORE any test steps to ensure clean start
    use_fixture(clean_database, context)

    # Initialize CI map for tracking created CIs
    context.ci_map = {}

    # Clear GreenMail mailbox if enabled
    if hasattr(context, "greenmail_client"):
        try:
            context.greenmail_client.clear_mailbox()
        except Exception as e:
            print(f"\nWarning: Failed to clear GreenMail mailbox: {e}")

    # Only set up browser for web UI scenarios (check tags)
    # API and CLI scenarios don't need browser
    has_web_ui_tag = "web-ui" in scenario.effective_tags
    has_api_tag = "api" in scenario.effective_tags
    has_cli_tag = "cli" in scenario.effective_tags

    is_web_ui = has_web_ui_tag and not (has_api_tag or has_cli_tag)

    if is_web_ui:
        use_fixture(browser_context, context)
    else:
        # CLI or API scenario - just set tracker URL
        context.tracker_url = os.getenv("TRACKER_URL", DEFAULT_TRACKER_URL)
        context.page = None  # Explicitly set to None

    # Store scenario name for screenshot naming
    context.scenario_name = scenario.name.replace(" ", "_").lower()


def after_step(context, step):
    """
    Run after each step.

    Capture screenshots on step failure for debugging.
    """
    if step.status == "failed":
        # Generate screenshot filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        scenario_name = context.scenario_name
        step_name = step.name.replace(" ", "_").lower()[:50]
        screenshot_name = f"{scenario_name}_{step_name}_{timestamp}_FAILED.png"
        screenshot_path = SCREENSHOT_DIR / screenshot_name

        # Capture screenshot
        try:
            context.page.screenshot(
                path=str(screenshot_path),
                full_page=False,  # Capture viewport only (1024x768)
            )
            print(f"\nScreenshot saved: {screenshot_path}")

            # Attach screenshot to report if using pytest-html or similar
            if hasattr(context, "embed"):
                with open(screenshot_path, "rb") as screenshot_file:
                    context.embed(
                        "image/png",
                        screenshot_file.read(),
                        caption=f"Failed: {step.name}",
                    )
        except Exception as e:
            print(f"\nFailed to capture screenshot: {e}")


@fixture
def clean_database(context):
    """
    Provide clean database for each scenario.

    This fixture implements proper test isolation by:
    1. Stopping the Roundup server
    2. Deleting the database
    3. Reinitializing with consistent tooling (uv run)
    4. Setting _db_was_reset flag to signal server restart needed

    NOTE: Does NOT start server - test steps are responsible for starting server
    after they populate test data. This avoids the Roundup caching issue where
    CIs created via CLI while server is running are not visible.
    """
    tracker_dir = getattr(context, "tracker_dir", "tracker")
    cleanup_enabled = os.getenv("CLEANUP_TEST_DATA", "true").lower() == "true"

    if not cleanup_enabled:
        # No reset, but still guarantee a live server: with cleanup disabled the steps that
        # restart it for a cache flush are the only thing that ever started it.
        ensure_server(context, tracker_dir)
        yield context
        return

    try:
        # Stop the server before touching the database it has open.
        stop_server()

        # Delete database files
        db_dir = Path(tracker_dir) / "db"
        if db_dir.exists():
            shutil.rmtree(db_dir)

        # Reinitialize database with uv run (consistent with CI creation)
        cmd = ["uv", "run", "roundup-admin", "-i", tracker_dir, "initialise"]
        process = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        stdout, stderr = process.communicate(input="admin\nadmin\n", timeout=30)

        if process.returncode != 0:
            raise RuntimeError(f"Database init failed: {stderr}")

        # The server is started HERE, against the fresh database, and the scenario begins with
        # it answering. It used to be left dead on the theory that "test steps are responsible
        # for starting server after they populate test data" -- but only some steps did, so
        # which scenarios passed depended on which step happened to come first.
        #
        # The Roundup cache problem that theory was about is real and is handled where it
        # occurs: the steps that create data through the CLI call restart_server() afterwards.
        context._db_was_reset = False
        if not start_server(context, tracker_dir):
            raise RuntimeError("tracker server did not become ready after database init")

        # Scenario runs here
        yield context

        # Leave nothing running between scenarios; the next scenario's fixture starts a fresh
        # server against a fresh database.
        stop_server()

    except Exception as e:
        # Log error but don't fail the test run
        print(f"\nWarning: Database fixture failed: {e}")
        yield context


def after_scenario(context, scenario):
    """
    Run after each scenario.

    Capture final screenshot for passed scenarios (optional).
    Database cleanup is handled automatically by the clean_database fixture.
    """
    # Optionally capture screenshot for passed scenarios
    if scenario.status == "passed" and os.getenv("SCREENSHOT_ON_PASS", "false").lower() == "true":
        if hasattr(context, "page") and context.page is not None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            screenshot_name = f"{context.scenario_name}_{timestamp}_PASSED.png"
            screenshot_path = SCREENSHOT_DIR / screenshot_name

            try:
                context.page.screenshot(
                    path=str(screenshot_path),
                    full_page=False,
                )
                print(f"\nScreenshot saved: {screenshot_path}")
            except Exception as e:
                print(f"\nFailed to capture screenshot: {e}")


def after_all(context):
    """
    Run after all tests.

    Final cleanup and reporting.
    """
    # Additional cleanup if needed
    pass
