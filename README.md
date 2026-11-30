&lt;p align=&quot;center&quot;&gt;
  &lt;img src=&quot;./assets/logo.jpg&quot; alt=&quot;CDIT Wordmark Logo&quot; width=&quot;640&quot; /&gt;
&lt;/p&gt;

&lt;h1 align=&quot;center&quot;&gt;CDIT&lt;/h1&gt;

&lt;p align=&quot;center&quot;&gt;
  &lt;strong&gt;Independent CLI &amp;amp; FastMCP Server for Deterministic AI Code Reviews&lt;/strong&gt;
&lt;/p&gt;

&lt;p align=&quot;center&quot;&gt;
  &lt;img src=&quot;https://www.google.com/search?q=https://img.shields.io/github/stars/nikhil-kumar/cdit%3Fstyle%3Dsocial&quot; alt=&quot;GitHub Stars&quot; /&gt;
  &lt;img src=&quot;https://img.shields.io/badge/python-3.11%2B-blue&quot; alt=&quot;Python 3.11+&quot; /&gt;
  &lt;img src=&quot;https://www.google.com/search?q=https://img.shields.io/badge/MCP-FastMCP-10b981&quot; alt=&quot;MCP Compatible&quot; /&gt;
  &lt;img src=&quot;https://img.shields.io/badge/license-MIT-lightgrey&quot; alt=&quot;License: MIT&quot; /&gt;
&lt;/p&gt;

**CDIT** is an offline-first **CLI & Model Context Protocol (MCP) server** built with Python and FastMCP. It gives AI coding agents (Claude Code, Cursor, Windsurf, Codex) an independent, deterministic second pair of eyes to audit the code they generate, with zero external API keys or web UI required.

## Why CDIT?

AI coding agents write code fast, but they frequently miss subtle bugs, hardcoded secrets, or copy-pasted blocks in their own output. **CDIT** runs locally via `stdio` or as a 1-command CLI to catch issues before you commit:

- **Bugs & Code Smells:** Python AST analysis for mutable default arguments, bare `except:` clauses, silent `pass` blocks, deep nesting, and oversized functions, plus JS/TS checks (`var`, `console.log`, `any`) and optional `ruff` integration.
- **Security Scanning:** Detects hardcoded API keys and tokens, `eval()`/`exec()`, `shell=True`, unsafe `pickle`/`yaml.load`, SQL f-string injection, and DOM XSS (`innerHTML` / `dangerouslySetInnerHTML`).
- **Duplicate Code Detection:** Cross-file normalized sliding-window hashing to spot copy-pasted logic.
- **Project Structure & Hygiene:** Language LOC breakdown, largest files, and checks for `tests/`, `README.md`, and `.gitignore`.
- **0-100 Health Score:** Synthesizes all findings into a severity-graded Markdown audit report.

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

Add this configuration to `claude_desktop_config.json` or `.cursor/mcp.json`:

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

| MCP Tool | CLI Command | Description |
| :--- | :--- | :--- |
| `audit_full_report` | `cdit audit <path>` | Full Markdown audit report + 0-100 Health Score |
| `audit_security` | `cdit security <path>` | Hardcoded secrets, injection, XSS, and unsafe API scan |
| `audit_bugs_and_smells` | `cdit audit <path> --lint` | Python AST + JS/TS smells (optional Ruff integration) |
| `audit_duplicates` | `cdit duplicates <path>` | Cross-file duplicate code block detection |
| `audit_project_structure` | `cdit structure <path>` | Directory layout, LOC breakdown, and repo hygiene |

## Sample Audit Output

```markdown
# CDIT Audit Report - `my-app`

**Health Score:** `66/100` | **Files:** 12 | **Lines:** 840

## Severity Summary
- **Critical:** 1 (Hardcoded Generic API Key / Secret at `config.py:4`)
- **High:** 1 (Mutable Default Argument at `utils.py:18`)
- **Duplicate Blocks:** 2
```

## Development & Tests

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## Contributing

Contributions, bug reports, and feature ideas are always welcome!

1. Fork the repository.
2. Create a new branch (`git checkout -b feat/your-feature`).
3. Add or update unit tests in `tests/` and verify all tests pass.
4. Commit your changes and open a Pull Request.

## Show Your Support

If **CDIT** helps you catch bugs or ship cleaner AI-generated code, consider giving the repo a **Star** on GitHub!

## License

Licensed under the **MIT License** by **Nikhil Kumar**.
