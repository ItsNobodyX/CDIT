&lt;p align=&quot;center&quot;&gt;
  &lt;img src=&quot;assets/logo.jpg&quot; alt=&quot;CDIT Wordmark Logo&quot; width=&quot;680&quot; /&gt;
&lt;/p&gt;

# CDIT






**CDIT** is an independent **CLI & Model Context Protocol (MCP) server** built with Python & FastMCP. It lets AI coding agents (Claude Code, Cursor, Windsurf, Codex) get a **deterministic, independent code review** on the code they just wrote, without any external API keys or web UI.

## Why CDIT?

AI coding agents often overlook subtle bugs, security anti-patterns, or copy-pasted blocks in their own output. **CDIT** gives them (and you) a fast, offline-capable second pair of eyes:

- **Bugs & Code Smells:** Python AST checks (mutable defaults, bare `except:`, silent `pass`, deep nesting, long functions) + JS/TS smells (`var`, `console.log`, `any`) + optional `ruff` integration.
- **Security Scanning:** Hardcoded secrets/tokens, `eval()`/`exec()`, `shell=True`, unsafe `pickle`/`yaml.load`, SQL f-string injection, and DOM XSS (`innerHTML`).
- **Duplicate Code Detection:** Normalized sliding-window hashing across files.
- **Project Structure & Hygiene:** Language LOC breakdown, largest files, and missing `tests`/`README`/`.gitignore` checks.
- **0-100 Health Score Report:** Severity-graded Markdown audit report.

## Live CLI Preview



## Quick Start

### 1. Run as a 1-Command CLI

```bash
git clone https://github.com/nikhil-kumar/cdit.git
cd cdit
uv sync
uv run cdit audit .
```

### 2. Connect as an MCP Server (Claude Desktop / Cursor)

Add this to `claude_desktop_config.json` or `.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "cdit": {
      "command": "uv",
      "args": ["--directory", "/ABSOLUTE/PATH/TO/cdit", "run", "cdit-mcp"]
    }
  }
}
```

## Available MCP Tools & CLI Commands

| MCP Tool | CLI Command | Purpose |
| :--- | :--- | :--- |
| `audit_full_report` | `cdit audit <path>` | Full Markdown audit report + 0-100 Health Score |
| `audit_security` | `cdit security <path>` | Secrets, injection, XSS, and unsafe API scan |
| `audit_bugs_and_smells` | `cdit audit <path> --lint` | Python AST + JS/TS smells (optional Ruff) |
| `audit_duplicates` | `cdit duplicates <path>` | Cross-file duplicate block detection |
| `audit_project_structure` | `cdit structure <path>` | Directory layout, LOC breakdown, repo hygiene |

## Sample Output

```markdown
# CDIT Audit Report - `my-app`

**Health Score:** `66/100` | **Files:** 12 | **Lines:** 840

## Severity Summary
- **Critical:** 1 (Hardcoded Generic API Key / Secret at `config.py:4`)
- **High:** 1 (Mutable Default Argument at `utils.py:18`)
- **Duplicate Blocks:** 2
```

## Run Tests

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## Contributing

Contributions, issues, and feature requests are welcome!

1. Fork the repository.
2. Create a feature branch (`git checkout -b feat/new-check`).
3. Add or update unit tests in `tests/` and verify all tests pass.
4. Commit your changes and open a Pull Request.

## Show Your Support

If **CDIT** helps you catch bugs or ship cleaner AI-generated code, consider giving it a **Star** on GitHub!

## License

Licensed under the **MIT License** by **Nikhil Kumar**.
