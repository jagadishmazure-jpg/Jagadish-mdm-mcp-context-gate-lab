from mcpgate.core import AuditLog
from mcpgate.data import northharvest_gate, demo

def test_legitimate_support_call_allowed_and_masked():
    d = northharvest_gate().call("support_agent", "get_profile", "NH-CUST-0042",
                                 purpose="support_case")
    assert d.allowed and d.payload["name"] == "Harvest Lane Foods"
    assert "tax_id" not in d.payload and "email" not in d.payload

def test_requested_fields_intersected_not_widened():
    d = northharvest_gate().call("sales_agent", "get_profile", "NH-CUST-0042",
                                 purpose="sales_outreach",
                                 fields=["name", "tax_id", "phone"])
    assert set(d.payload) == {"name"}

def test_steward_sees_wider_field_set():
    d = northharvest_gate().call("data_steward", "get_profile", "NH-CUST-0042",
                                 purpose="stewardship")
    assert d.payload["tax_id"] == "TAX-100"

def test_write_with_confirmation_allowed_once():
    gate = northharvest_gate()
    token = gate.issue_confirmation("data_steward", "update_status", "NH-CUST-0042")
    d = gate.call("data_steward", "update_status", "NH-CUST-0042",
                  purpose="stewardship", confirmation=token)
    assert d.allowed

def test_audit_records_allows_and_denies():
    gate = northharvest_gate()
    gate.call("support_agent", "get_profile", "NH-CUST-0042", purpose="support_case")
    gate.call("ghost", "get_profile", "NH-CUST-0042", purpose="support_case")
    assert [e["allowed"] for e in gate.audit.entries] == [True, False]
    assert gate.audit.verify()

def test_audit_tampering_breaks_chain():
    log = AuditLog(); log.append("a", "t", "e", True, "allowed")
    log.append("a", "t", "e", False, "denied")
    log.entries[0]["allowed"] = False
    assert log.verify() is False

def test_demo_shows_allow_and_deny():
    out = demo(); assert "ALLOW" in out and "DENY" in out
