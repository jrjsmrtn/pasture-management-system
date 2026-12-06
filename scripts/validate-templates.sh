#!/bin/bash
# SPDX-FileCopyrightText: 2025 Georges Martin <jrjsmrtn@gmail.com>
# SPDX-License-Identifier: MIT

# Validate all Roundup templates by requesting them and checking for errors.
#
# Usage:
#   scripts/validate-templates.sh                 # against a running tracker (TRACKER_URL)
#   scripts/validate-templates.sh --start-server  # start a private server, validate, stop it
#
# --start-server runs its own roundup-server on VALIDATE_PORT (default 9081), so it never
# collides with a developer's server or the BDD suite's on 9080, and stops it by PID: it
# never kills a server it did not start.

set -uo pipefail

if [ "${1:-}" = "--start-server" ]; then
    PORT="${VALIDATE_PORT:-9081}"
    TRACKER_URL="http://localhost:${PORT}/pms"
    LOG="$(mktemp -t validate-templates.XXXXXX)"

    if curl -s -o /dev/null "${TRACKER_URL}/"; then
        echo "❌ Port ${PORT} is already in use; set VALIDATE_PORT to a free port"
        exit 1
    fi

    echo "Starting Roundup server on port ${PORT} for template validation..."
    uv run roundup-server -p "$PORT" pms=tracker >"$LOG" 2>&1 &
    SERVER_PID=$!
    # `uv run` keeps roundup-server as its child: stop the child, then uv itself.
    trap 'pkill -P "$SERVER_PID" 2>/dev/null; kill "$SERVER_PID" 2>/dev/null; rm -f "$LOG"' EXIT

    ready=0
    for _ in $(seq 1 30); do
        if curl -s -f -o /dev/null "${TRACKER_URL}/"; then
            ready=1
            break
        fi
        kill -0 "$SERVER_PID" 2>/dev/null || break
        sleep 1
    done
    if [ "$ready" -ne 1 ]; then
        echo "❌ Roundup server did not become ready on port ${PORT}"
        cat "$LOG"
        exit 1
    fi
else
    TRACKER_URL="${TRACKER_URL:-http://localhost:9080/pms}"
fi

FAILED=0

echo "Validating Roundup templates..."

# List of pages to check
PAGES=(
    "issue"
    "issue?@template=item"
    "change"
    "change?@template=item"
    "ci"
    "ci?@template=item"
)

for page in "${PAGES[@]}"; do
    echo -n "Checking $page... "
    # Valid only when the page answered 200 AND carries no templating error: an error
    # page or a dead server must not count as a pass.
    status=0
    response=$(curl -s -w '\n%{http_code}' "${TRACKER_URL}/${page}") || status=$?
    code="${response##*$'\n'}"
    body="${response%$'\n'*}"

    if [ "$status" -ne 0 ]; then
        echo "❌ FAILED (no response from ${TRACKER_URL}, curl exit ${status})"
        FAILED=$((FAILED + 1))
    elif [ "$code" != "200" ]; then
        echo "❌ FAILED (HTTP ${code})"
        FAILED=$((FAILED + 1))
    elif printf '%s' "$body" | grep -q "Templating Error"; then
        echo "❌ FAILED"
        printf '%s\n' "$body" | grep -A 3 "Templating Error"
        FAILED=$((FAILED + 1))
    else
        echo "✓"
    fi
done

if [ $FAILED -gt 0 ]; then
    echo ""
    echo "❌ $FAILED template(s) have errors"
    exit 1
else
    echo ""
    echo "✅ All templates valid"
    exit 0
fi
