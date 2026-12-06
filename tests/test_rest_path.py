# SPDX-FileCopyrightText: 2026 Georges Martin <jrjsmrtn@gmail.com>
# SPDX-License-Identifier: MIT
"""rest_path maps feature-file API paths to the Roundup REST paths that serve them."""

import pytest

from features.steps.common import rest_path


@pytest.mark.parametrize(
    ("endpoint", "expected"),
    [
        ("/api/change", "/rest/data/change"),
        ("/api/changes", "/rest/data/change"),
        ("/api/change1", "/rest/data/change/1"),
        ("/api/change12", "/rest/data/change/12"),
        ("/api/cmdb/ci", "/rest/data/ci"),
        ("/api/cmdb/ci/5", "/rest/data/ci/5"),
        ("/api/issue/3", "/rest/data/issue/3"),
        ("/api/change?priority=1", "/rest/data/change?priority=1"),
        ("/rest/data/ci", "/rest/data/ci"),
    ],
)
def test_rest_path(endpoint, expected):
    assert rest_path(endpoint) == expected
