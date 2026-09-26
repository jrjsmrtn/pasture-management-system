# SPDX-FileCopyrightText: 2025 Georges Martin <jrjsmrtn@gmail.com>
# SPDX-License-Identifier: MIT

"""Unit tests for change request mappings in step definitions."""

import re
from pathlib import Path

import pytest

from features.steps.change_list_steps import (
    CHANGECATEGORY_MAP,
    CHANGEPRIORITY_MAP,
    CHANGESTATUS_MAP,
)


# The tracker's seed data is the authority for these names and ids, so the expectations are READ
# FROM IT rather than copied here. They were copied here once: this file asserted a five-status
# schema ({planning, approved, implementing, completed, cancelled}) long after the tracker and the
# step definitions had moved to seven ({proposed, approved, scheduled, implementing, implemented,
# closed, cancelled}), and six of its cases had been failing for as long as it had existed --
# which also meant CI's pytest step was red. A hand-copied list cannot notice the schema changing.
INITIAL_DATA = Path(__file__).resolve().parent.parent / "tracker" / "initial_data.py"


def seeded(class_name: str) -> dict[str, str]:
    """{name: order} for one Roundup class, parsed from the tracker's initial_data.py."""
    text = INITIAL_DATA.read_text(encoding="utf-8")
    var = re.search(rf'^(\w+)\s*=\s*db\.getclass\("{class_name}"\)', text, re.M)
    assert var, f'no db.getclass("{class_name}") in {INITIAL_DATA}'
    found = {
        m.group(1): m.group(2)
        for m in re.finditer(
            rf'^{var.group(1)}\.create\(name="([^"]+)",\s*order="([^"]+)"\)', text, re.M
        )
    }
    # Non-empty, so a parse that silently matches nothing fails here instead of making every
    # comparison below trivially true.
    assert found, f"parsed no {class_name} entries from {INITIAL_DATA}"
    return found


class TestChangePriorityMapping:
    """Test CHANGEPRIORITY_MAP used in change request steps."""

    def test_priority_map_matches_the_tracker(self):
        """CHANGEPRIORITY_MAP must equal what the tracker seeds for changepriority."""
        assert CHANGEPRIORITY_MAP == seeded("changepriority")

    def test_priority_map_ids_are_sequential(self):
        """Verify priority IDs are sequential starting from 1."""
        expected_ids = {"1", "2", "3", "4"}
        assert set(CHANGEPRIORITY_MAP.values()) == expected_ids

    @pytest.mark.parametrize(
        "priority_name,expected_id",
        [
            ("low", "1"),
            ("medium", "2"),
            ("high", "3"),
            ("critical", "4"),
        ],
    )
    def test_priority_mapping(self, priority_name, expected_id):
        """Test individual priority name to ID mappings."""
        assert CHANGEPRIORITY_MAP[priority_name] == expected_id


class TestChangeCategoryMapping:
    """Test CHANGECATEGORY_MAP used in change request steps."""

    def test_category_map_matches_the_tracker(self):
        """CHANGECATEGORY_MAP must equal what the tracker seeds for changecategory."""
        assert CHANGECATEGORY_MAP == seeded("changecategory")

    def test_category_map_ids_are_sequential(self):
        """Verify category IDs are sequential starting from 1."""
        expected_ids = {"1", "2", "3", "4"}
        assert set(CHANGECATEGORY_MAP.values()) == expected_ids

    @pytest.mark.parametrize(
        "category_name,expected_id",
        [
            ("software", "1"),
            ("hardware", "2"),
            ("configuration", "3"),
            ("network", "4"),
        ],
    )
    def test_category_mapping(self, category_name, expected_id):
        """Test individual category name to ID mappings."""
        assert CHANGECATEGORY_MAP[category_name] == expected_id


class TestChangeStatusMapping:
    """Test CHANGESTATUS_MAP used in change request steps."""

    def test_status_map_matches_the_tracker(self):
        """CHANGESTATUS_MAP must equal what the tracker seeds for changestatus."""
        assert CHANGESTATUS_MAP == seeded("changestatus")

    def test_status_map_ids_are_sequential(self):
        """IDs run 1..N for as many statuses as the tracker seeds."""
        expected_ids = {str(n) for n in range(1, len(seeded("changestatus")) + 1)}
        assert set(CHANGESTATUS_MAP.values()) == expected_ids

    @pytest.mark.parametrize("status_name,expected_id", sorted(seeded("changestatus").items()))
    def test_status_mapping(self, status_name, expected_id):
        """Each seeded status name maps to the id the tracker gives it."""
        assert CHANGESTATUS_MAP[status_name] == expected_id


class TestMappingConsistency:
    """Test consistency across all change-related mappings."""

    def test_all_mappings_use_string_ids(self):
        """Verify all mappings use string IDs (not integers)."""
        for mapping in [CHANGEPRIORITY_MAP, CHANGECATEGORY_MAP, CHANGESTATUS_MAP]:
            for value in mapping.values():
                assert isinstance(value, str), f"Expected string ID, got {type(value)}"

    def test_no_overlapping_ids(self):
        """Verify mappings don't share IDs (they're in different tables)."""
        # This is expected since they're different database tables
        # Just verify each mapping has unique IDs within itself
        for mapping_name, mapping in [
            ("CHANGEPRIORITY_MAP", CHANGEPRIORITY_MAP),
            ("CHANGECATEGORY_MAP", CHANGECATEGORY_MAP),
            ("CHANGESTATUS_MAP", CHANGESTATUS_MAP),
        ]:
            ids = list(mapping.values())
            assert len(ids) == len(set(ids)), f"{mapping_name} has duplicate IDs"
