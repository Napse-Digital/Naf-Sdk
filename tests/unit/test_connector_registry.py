"""Unit tests for connector registry bootstrap behavior.

Responsibility: ensure connector catalog is contract-first and does not pretend
that concrete adapters such as WhatsApp/Evolution are implemented in F0.
"""

import pytest
from naf_connectors import default_connector_registry

pytestmark = pytest.mark.unit

PLANNED_ADAPTER_RESPONSE = {
    "ok": False,
    "connector_id": "whatsapp-business",
    "reason": "adapter_not_implemented",
    "status": "planned_adapter",
}


def test_default_registry_lists_planned_connectors_without_adapter_claims():
    registry = default_connector_registry()
    connectors = {definition.connector.id: definition for definition in registry.list()}

    assert "whatsapp-business" in connectors
    assert connectors["whatsapp-business"].implementation_status == "planned_adapter"
    assert connectors["notion"].category == "productivity"


def test_registry_test_reports_unimplemented_adapter():
    result = default_connector_registry().test("whatsapp-business")

    assert result == PLANNED_ADAPTER_RESPONSE
