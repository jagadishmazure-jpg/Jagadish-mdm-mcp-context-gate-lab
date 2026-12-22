    # Jagadish-mdm-mcp-context-gate-lab

    **MCP Context Gate** — By Aventure Cloud.

    Agents should reach master data through one governed gate, not around it. This lab implements that gate for NorthHarvest: deny-by-default roles, per-role tool allow-lists, mandatory declared purpose, field masking by intersection, region scoping, one-time confirmation tokens bound to a single write/export call, and a hash-chained audit log recording every allow and every deny.

    Fictional company throughout: **NorthHarvest** (invented food-distribution
    business). All data is synthetic and offline. Standard library only,
    no network, no keys, no vendor product is used or named.

    ## Run it

    ```bash
    python3 scripts/demo.py        # worked example, exits 0
    python3 scripts/eval_gate.py   # weakest-link eval gate, exit 0 = PASS
    python3 -m pytest -q           # test suite (or: uv run --with pytest python -m pytest -q)
    ```

    ## How it works

    1. `mcpgate/core.py` — `POLICY`, `ContextGate.call()`, `issue_confirmation()`, `AuditLog`.
2. Requesting extra fields can only narrow the response, never widen it.
3. Confirmation tokens are single-use and bound to (role, tool, entity).
4. Audit chain: each entry hashes the previous; editing history breaks verification.

    ## Eval gate — weakest link

    `scripts/eval_gate.py` scores several dimensions and takes the
    **minimum** as the overall score. An average would let one broken
    dimension hide behind four good ones; master-data quality does not
    work that way in production either, so the gate does not allow it here.

    ## Honest limits

    - Policy is in-code teaching data; production policy belongs in versioned, reviewed configuration.
- No transport/authentication: caller identity is asserted by the harness, as in a local MCP server behind a trusted host.

    - Nothing here is deployed, connected to a real source system, or
      measured on real data. Numbers prove this lab's own behaviour only.
    - Rules and thresholds are hand-set teaching values, not tuned
      production parameters. A real programme would calibrate them on
      labelled data with data stewards in the loop.
