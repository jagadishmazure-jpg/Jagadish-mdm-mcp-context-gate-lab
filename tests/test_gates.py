"""Bypass / reject / absent-path tests — the point of this lab."""
import pytest
from mcpgate.data import northharvest_gate
from mcpgate.evals import evaluate

E = "NH-CUST-0042"

def test_eval_gate_passes():
    assert evaluate()["passed"]

def test_absent_role_denied():
    assert not northharvest_gate().call(None, "get_profile", E,
                                        purpose="support_case").allowed

def test_unknown_role_denied_by_default():
    d = northharvest_gate().call("admin", "get_profile", E, purpose="support_case")
    assert not d.allowed and "deny by default" in d.reason

def test_tool_not_in_allowlist_denied():
    assert not northharvest_gate().call("support_agent", "export_customers", E,
                                        purpose="support_case").allowed

def test_absent_purpose_denied():
    assert not northharvest_gate().call("support_agent", "get_profile", E).allowed

def test_wrong_purpose_denied():
    assert not northharvest_gate().call("sales_agent", "get_profile", E,
                                        purpose="support_case").allowed

def test_out_of_region_entity_denied():
    assert not northharvest_gate().call("support_agent", "get_profile",
                                        "NH-CUST-0099", purpose="support_case").allowed

def test_write_without_confirmation_denied():
    assert not northharvest_gate().call("data_steward", "update_status", E,
                                        purpose="stewardship").allowed

def test_forged_confirmation_denied():
    assert not northharvest_gate().call("data_steward", "update_status", E,
                                        purpose="stewardship",
                                        confirmation="deadbeef").allowed

def test_confirmation_cannot_be_reused():
    gate = northharvest_gate()
    token = gate.issue_confirmation("data_steward", "update_status", E)
    assert gate.call("data_steward", "update_status", E,
                     purpose="stewardship", confirmation=token).allowed
    assert not gate.call("data_steward", "update_status", E,
                         purpose="stewardship", confirmation=token).allowed

def test_confirmation_bound_to_entity_and_tool():
    gate = northharvest_gate()
    token = gate.issue_confirmation("exporter", "export_customers", E)
    assert not gate.call("exporter", "export_customers", "NH-CUST-0099",
                         purpose="regulatory_export", confirmation=token).allowed

def test_confirmation_for_read_tool_refused_at_issue():
    with pytest.raises(ValueError):
        northharvest_gate().issue_confirmation("support_agent", "get_profile", E)

def test_denied_call_returns_no_payload():
    d = northharvest_gate().call("ghost", "get_profile", E, purpose="x")
    assert d.payload is None

def test_missing_entity_denied_not_crash():
    assert not northharvest_gate().call("support_agent", "get_profile", "NOPE",
                                        purpose="support_case").allowed
