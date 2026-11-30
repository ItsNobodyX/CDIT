# AGENTS.md

Instructions and architectural guidelines for AI coding agents working in this repository.

## Supported Agents & Runtimes

**CDIT** implements the standard Model Context Protocol (**MCP** over `stdio`) and a standalone Python CLI, so it works with any MCP-compatible host or terminal workflow, including:

- **IDE & Coding Agents:** Claude Code, Cursor, Windsurf, VS Code (GitHub Copilot MCP), Cline, Roo Code, Zed, and Codex CLI.
- **Desktop & CLI Hosts:** Claude Desktop, Gemini CLI, and terminal workflows (`uv run cdit ...`).
- **Agent Frameworks:** Custom LangGraph, CrewAI, AutoGen, or FastMCP client pipelines.

## Repository Architecture

```text
CDIT/
├── pyproject.toml              # Package metadata, scripts (cdit, cdit-mcp), and dependencies
├── src/
│   └── cdit/
│       ├── __init__.py         # Package version
│       ├── analyzer.py         # Core static analysis engine (zero external runtime deps)
│       ├── cli.py              # 1-command CLI entrypoint (audit, security, duplicates, structure)
│       └── server.py           # FastMCP stdio server exposing 5 MCP tools
├── tests/
│   └── test_analyzer.py        # Unit tests for analyzer functions and CLI
├── assets/
│   ├── logo.jpg                # Project wordmark banner
│   └── screenshot.png          # Live CLI audit preview
└── .github/
    ├── dependabot.yml          # Automated weekly dependency updates
    └── workflows/
        ├── ci.yml              # Python 3.11-3.13 unit test matrix
        └── publish.yml         # PyPI release publishing workflow
```

## MCP Tools Exposed by `src/cdit/server.py`

| Tool Name | Purpose | Key Parameters |
| :--- | :--- | :--- |
| `audit_project_structure` | Directory layout, language LOC breakdown, and repo hygiene | `root_path: str` |
| `audit_bugs_and_smells` | Python AST bugs, JS/TS smells, and optional Ruff integration | `target_path: str`, `use_external_linters: bool = False` |
| `audit_security` | Hardcoded secrets, `eval`/`exec`, `shell=True`, SQL f-strings, DOM XSS | `target_path: str` |
| `audit_duplicates` | Cross-file duplicate block detection via normalized sliding-window hashing | `target_path: str`, `min_lines: int = 6` |
| `audit_full_report` | Runs all checks and returns a 0-100 Health Score Markdown report | `root_path: str`, `use_external_linters: bool = False` |

## Development & Verification Commands

Run the full unit test suite before finalizing any change:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

Run the CLI locally against a repository or directory:

```bash
PYTHONPATH=src python3 -m cdit.cli audit .
PYTHONPATH=src python3 -m cdit.cli security .
PYTHONPATH=src python3 -m cdit.cli duplicates . --min-lines 6
PYTHONPATH=src python3 -m cdit.cli structure .
```

Start the FastMCP server over `stdio`:

```bash
uv run cdit-mcp
```

## Engineering & Contribution Rules for Agents

1. **Keep Core Offline & Dependency-Free:** `src/cdit/analyzer.py` must rely only on the Python standard library (`ast`, `re`, `hashlib`, `pathlib`, `subprocess`) so it runs offline with zero external API keys. External linters like `ruff` must remain optional and fail gracefully if absent.
2. **Test Every New Rule:** Any new bug, code smell, security pattern, or CLI subcommand must include a corresponding unit test in `tests/test_analyzer.py`.
3. **Preserve FastMCP Schemas:** Keep function signatures, type annotations, and docstrings in `src/cdit/server.py` clear and accurate, because FastMCP generates MCP tool schemas directly from them.
4. **Case-Sensitive Package Path:** Keep the package directory strictly lowercase (`src/cdit/`) to match `pyproject.toml` and Python imports on Linux/CI runners.
5. **Security Hygiene:** Never commit hardcoded API keys, tokens, or `.env` files. Run `cdit security .` or the unit tests to verify clean output before proposing changes.
