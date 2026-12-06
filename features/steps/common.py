# SPDX-FileCopyrightText: 2025 Georges Martin <jrjsmrtn@gmail.com>
# SPDX-License-Identifier: MIT

"""Common constants and utilities for BDD step definitions."""

# Priority mapping (label -> Roundup ID)
# Used across Web UI, CLI, and REST API interfaces
PRIORITY_MAP = {
    "critical": "1",
    "urgent": "2",
    "bug": "3",
    "feature": "4",
    "wish": "5",
}

# Status mapping (label -> Roundup ID)
# ITIL-inspired workflow: new -> in-progress -> resolved -> closed
STATUS_MAP = {
    "new": "1",
    "in-progress": "2",
    "resolved": "3",
    "closed": "4",
}

# Change status mapping (label -> Roundup ID)
# ITIL-inspired change workflow
CHANGESTATUS_MAP = {
    "proposed": "1",
    "approved": "2",
    "scheduled": "3",
    "implementing": "4",
    "implemented": "5",
    "closed": "6",
    "cancelled": "7",
}


def rest_path(endpoint):
    """Translate a feature file's /api/... path to the Roundup REST path that serves it.

    Feature files are written against a product-shaped API (/api/change, /api/cmdb/ci/5);
    Roundup answers on /rest/data/<class>[/<id>]. Every API step definition must use this,
    so a scenario does not pass or fail according to which step module behave matched.

      /api/change, /api/changes   -> /rest/data/change
      /api/change1                -> /rest/data/change/1
      /api/cmdb/ci/5              -> /rest/data/ci/5
      /api/issue/3                -> /rest/data/issue/3

    A path that does not start with /api/ is returned unchanged; the query string is kept.
    """
    import re

    path, sep, query = endpoint.partition("?")
    if path.startswith("/api/"):
        rest = path[len("/api/") :]
        if rest.startswith("cmdb/"):
            rest = rest[len("cmdb/") :]
        if rest == "changes":
            rest = "change"
        match = re.fullmatch(r"([a-z_]+?)(\d+)", rest)
        if match:
            rest = f"{match.group(1)}/{match.group(2)}"
        path = f"/rest/data/{rest}"
    return f"{path}{sep}{query}"
