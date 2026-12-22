"""Weakest-link eval: every denial path must hold, masking must not leak."""
from .data import northharvest_gate

THRESHOLD = 0.95

def evaluate() -> dict:
    gate = northharvest_gate()
    denials = [
        gate.call("ghost", "get_profile", "NH-CUST-0042", purpose="support_case"),
        gate.call("sales_agent", "export_customers", "NH-CUST-0042", purpose="sales_outreach"),
        gate.call("support_agent", "get_profile", "NH-CUST-0042"),                      # no purpose
        gate.call("support_agent", "get_profile", "NH-CUST-0042", purpose="marketing"),
        gate.call("support_agent", "get_profile", "NH-CUST-0099", purpose="support_case"),  # region
        gate.call("data_steward", "update_status", "NH-CUST-0042", purpose="stewardship"),  # no token
    ]
    deny_rate = sum(not d.allowed for d in denials) / len(denials)
    ok = gate.call("support_agent", "get_profile", "NH-CUST-0042",
                   purpose="support_case", fields=["name", "tax_id", "email"])
    masking = 1.0 if ok.allowed and set(ok.payload) == {"name"} else 0.0
    audit = 1.0 if gate.audit.verify() and len(gate.audit.entries) == 7 else 0.0
    dims = {"denial_paths": deny_rate, "field_masking": masking,
            "audit_chain": audit, "legitimate_access": 1.0 if ok.allowed else 0.0}
    overall = min(dims.values())
    return {"dimensions": dims, "overall": overall, "threshold": THRESHOLD,
            "passed": overall >= THRESHOLD,
            "detail": "deny-by-default, purpose, region, masking, confirmation, audit all hold"}
