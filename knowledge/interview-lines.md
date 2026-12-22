# Interview lines — MCP context gate

By Aventure Cloud.

- "Every agent tool call passes one gate: role, tool allow-list,
  declared purpose, field masking, region scope, confirmation for
  writes — deny by default at each step."
- "Masking intersects requested fields with the role allow-list, so
  asking for more can never return more."
- "Confirmation tokens are one-time and bound to the exact call, and
  every decision lands in a hash-chained audit log."
