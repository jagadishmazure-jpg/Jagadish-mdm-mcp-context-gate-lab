"""Fictional NorthHarvest store behind the gate."""
from .core import ContextGate

def northharvest_gate() -> ContextGate:
    return ContextGate({
        "NH-CUST-0042": {"name": "Harvest Lane Foods", "city": "Grand Rapids",
                         "status": "active", "phone": "6165550142",
                         "email": "ops@harvestlane.example", "tax_id": "TAX-100",
                         "region": "midwest"},
        "NH-CUST-0099": {"name": "Coastal Provisions", "city": "Portland",
                         "status": "active", "phone": "2075550100",
                         "email": "hi@coastal.example", "tax_id": "TAX-900",
                         "region": "east"},
    })

def demo() -> str:
    gate = northharvest_gate()
    lines = ["NorthHarvest MCP context gate", "=" * 44]
    calls = [
        ("support_agent", "get_profile", "NH-CUST-0042", "support_case"),
        ("sales_agent", "get_profile", "NH-CUST-0042", "sales_outreach"),
        ("sales_agent", "get_profile", "NH-CUST-0042", "support_case"),
        ("unknown_bot", "get_profile", "NH-CUST-0042", "support_case"),
        ("support_agent", "export_customers", "NH-CUST-0042", "support_case"),
        ("support_agent", "get_profile", "NH-CUST-0099", "support_case"),
    ]
    for role, tool, entity, purpose in calls:
        d = gate.call(role, tool, entity, purpose=purpose,
                      fields=["name", "tax_id", "email"])
        lines.append(f"{role:<14} {tool:<16} -> "
                     f"{'ALLOW ' + str(d.payload) if d.allowed else 'DENY: ' + d.reason}")
    token = gate.issue_confirmation("data_steward", "update_status", "NH-CUST-0042")
    d = gate.call("data_steward", "update_status", "NH-CUST-0042",
                  purpose="stewardship", confirmation=token)
    lines.append(f"steward update with confirmation -> {'ALLOW' if d.allowed else 'DENY'}")
    lines.append(f"Audit entries: {len(gate.audit.entries)}, chain valid: {gate.audit.verify()}")
    return "\n".join(lines)
