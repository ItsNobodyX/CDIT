# CDIT — 48-Hour GitHub Trending Launch Checklist

1. **Record a 10-second Terminal Demo GIF**
   - Install `vhs` or `asciinema` and record `uv run cdit audit ./sample-repo`.
   - Embed the GIF at the very top of `README.md` right below the badges.
2. **Tag `v0.1.0` & Publish to PyPI**
   - Add PyPI Trusted Publisher in repo Settings -> Environments, then create GitHub Release `v0.1.0` to trigger `.github/workflows/publish.yml`.
   - Once live on PyPI, users can run `uvx --from cdit cdit-mcp` with zero cloning.
3. **Distribution Posts (Same Morning)**
   - **Hacker News (Show HN):** `Show HN: CDIT – Independent CLI & MCP server that audits AI-generated code`
   - **Reddit:** `r/LocalLLaMA`, `r/ClaudeAI`, `r/Python` with a concrete before/after audit screenshot.
   - **Awesome Lists:** Submit PRs to `punkpeye/awesome-mcp-servers` and `modelcontextprotocol/servers`.
