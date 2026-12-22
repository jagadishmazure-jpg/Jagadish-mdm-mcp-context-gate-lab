"""MCP context gate: governed access between an agent and master data.

Every tool call passes one gate. Policy is deny-by-default:
  role        - unknown roles get nothing
  tool        - each role has an explicit tool allow-list
  purpose     - every call must declare a purpose the role may use
  fields      - responses are masked to the role's field allow-list
  scope       - rows outside the role's region scope are refused
  confirmation- write/export tools need a one-time confirmation token
                bound to (role, tool, entity); tokens cannot be reused
                or transferred to another call
Every decision, allow or deny, is appended to a hash-chained audit
log so tampering with history breaks the chain.
"""
from __future__ import annotations
import hashlib, json, secrets
from dataclasses import dataclass, field

READ_TOOLS = ("get_profile", "search_customers", "get_relationships")
WRITE_TOOLS = ("update_status", "export_customers")

POLICY = {
    "support_agent": {"tools": {"get_profile", "search_customers", "get_relationships"},
                      "purposes": {"support_case"},
                      "fields": {"name", "city", "status", "phone"},
                      "regions": {"midwest"}},
    "sales_agent":   {"tools": {"get_profile", "search_customers"},
                      "purposes": {"sales_outreach"},
                      "fields": {"name", "city", "status"},
                      "regions": {"midwest", "east"}},
    "data_steward":  {"tools": set(READ_TOOLS) | {"update_status"},
                      "purposes": {"stewardship", "support_case"},
                      "fields": {"name", "city", "status", "phone", "email", "tax_id"},
                      "regions": {"midwest", "east", "west"}},
    "exporter":      {"tools": {"export_customers"},
                      "purposes": {"regulatory_export"},
                      "fields": {"name", "city", "status"},
                      "regions": {"midwest", "east", "west"}},
}

@dataclass
class Decision:
    allowed: bool
    reason: str
    payload: dict | None = None

@dataclass
class AuditLog:
    entries: list = field(default_factory=list)
    def append(self, role, tool, entity, allowed, reason):
        prev = self.entries[-1]["hash"] if self.entries else "GENESIS"
        body = {"seq": len(self.entries), "role": role, "tool": tool,
                "entity": entity, "allowed": allowed, "reason": reason,
                "prev": prev}
        body["hash"] = hashlib.sha256(
            json.dumps(body, sort_keys=True).encode()).hexdigest()
        self.entries.append(body)
        return body
    def verify(self) -> bool:
        prev = "GENESIS"
        for e in self.entries:
            if e["prev"] != prev:
                return False
            check = {k: v for k, v in e.items() if k != "hash"}
            if hashlib.sha256(json.dumps(check, sort_keys=True).encode()).hexdigest() != e["hash"]:
                return False
            prev = e["hash"]
        return True

class ContextGate:
    def __init__(self, store: dict):
        """store: {entity_key: {field: value, ..., "region": str}}"""
        self.store = store
        self.audit = AuditLog()
        self._tokens = {}      # token -> (role, tool, entity)

    def issue_confirmation(self, role, tool, entity) -> str:
        """A human/steward-side action: mint a one-time token bound to
        exactly one (role, tool, entity) call."""
        if tool not in WRITE_TOOLS:
            raise ValueError("confirmation tokens are for write/export tools")
        token = secrets.token_hex(16)
        self._tokens[token] = (role, tool, entity)
        return token

    def _deny(self, role, tool, entity, reason):
        self.audit.append(role, tool, entity, False, reason)
        return Decision(False, reason)

    def call(self, role, tool, entity, purpose=None, confirmation=None,
             fields=None) -> Decision:
        policy = POLICY.get(role)
        if policy is None:
            return self._deny(role, tool, entity, "unknown role (deny by default)")
        if tool not in policy["tools"]:
            return self._deny(role, tool, entity, f"tool {tool} not allowed for {role}")
        if not purpose:
            return self._deny(role, tool, entity, "purpose required")
        if purpose not in policy["purposes"]:
            return self._deny(role, tool, entity, f"purpose {purpose} not allowed for {role}")
        record = self.store.get(entity)
        if record is None:
            return self._deny(role, tool, entity, "entity not found")
        if record.get("region") not in policy["regions"]:
            return self._deny(role, tool, entity, "entity outside role region scope")
        if tool in WRITE_TOOLS:
            bound = self._tokens.pop(confirmation, None) if confirmation else None
            if bound != (role, tool, entity):
                return self._deny(role, tool, entity,
                                  "valid one-time confirmation required")
        wanted = set(fields) if fields else set(policy["fields"])
        visible = wanted & policy["fields"]     # masking: intersect, never widen
        payload = {f: record.get(f) for f in sorted(visible)}
        self.audit.append(role, tool, entity, True, "allowed")
        return Decision(True, "allowed", payload)
