# Governed agent access — notes

By Aventure Cloud.

- Deny by default is the whole design: unknown role, unlisted tool,
  missing purpose, out-of-scope row — all denied, all audited.
- Purpose binding stops function creep: support access cannot quietly
  become marketing access because the purpose is checked per call.
- Masking by intersection: the caller may ask for less, never more.
- Confirmation tokens make writes deliberate: one token, one call,
  bound to role/tool/entity, dead after use.
- Hash-chained audit makes the log itself tamper-evident.
