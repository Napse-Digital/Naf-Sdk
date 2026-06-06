"""Unit tests for deterministic control-plane read models.

Responsibility: verify F0 catalogs expose canonical contracts with predictable
filtering before database-backed services exist.
"""

import pytest
from naf_sdk.contracts import EventType
from naf_sdk.control_plane import list_control_plane_events

pytestmark = pytest.mark.unit


def test_control_plane_events_cover_audit_log_categories():
    events = list_control_plane_events()

    assert [event.id for event in events[:2]] == [
        "evt_audit_lock_created",
        "evt_checkpoint_progress",
    ]
    assert {event.event_type for event in events} >= {
        EventType.AUDIT,
        EventType.CHECKPOINT,
        EventType.EVAL,
        EventType.TOOL_CALL,
        EventType.WORKFLOW,
    }


def test_control_plane_events_filter_by_type_subject_and_limit():
    events = list_control_plane_events(
        event_type=EventType.TOOL_CALL,
        subject_id="tool_notion",
        limit=1,
    )

    assert len(events) == 1
    assert events[0].id == "evt_tool_call_notion_fetch"
    assert events[0].payload["surface"] == "interna"
