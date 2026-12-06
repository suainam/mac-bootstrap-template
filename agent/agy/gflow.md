## agy Google Flow (`gflow`) Integration

In Antigravity CLI (`agy`), `gflow` is available both as the `gflow` MCP server (`gflow mcp run` in `~/.gemini/config/mcp_config.json`) and via CLI (`gflow`).

- Prefer the `gflow` MCP tools for structured image/video generation, credit checks, and project/character management; use `gflow --help --json` or `gflow capabilities` to inspect CLI commands when needed.
- Verify session health before paid operations with `gflow auth status`, `gflow credits user`, or `gflow doctor`.
- Video generation consumes Flow credits (use `--max-credits` when capping spend); image generation uses the account's daily image quota.
- If running `gflow` CLI directly behind a local proxy, ensure `GFLOW_CLI_BROWSER_PROXY` matches `HTTPS_PROXY` (the `gflow` MCP entry inherits proxy env vars when rendered).
