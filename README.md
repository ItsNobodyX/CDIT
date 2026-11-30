<p align="center">
  <img src="./assets/logo.jpg" alt="CDIT logo" width="520" />
</p>

<h1 align="center">CDIT</h1>

<p align="center">
  <strong>An offline-first CLI and FastMCP server for deterministic AI code reviews</strong>
</p>

<p align="center">
  <a href="https://github.com/nikhil-kumar/cdit/stargazers"><img src="https://img.shields.io/github/stars/nikhil-kumar/cdit?style=social" alt="GitHub Stars" /></a>
  <a href="https://github.com/nikhil-kumar/cdit/network/members"><img src="https://img.shields.io/github/forks/nikhil-kumar/cdit?style=social" alt="GitHub Forks" /></a>
  <img src="https://img.shields.io/badge/python-3.11%2B-blue" alt="Python 3.11+" />
  <img src="https://img.shields.io/badge/MCP-FastMCP-10b981" alt="MCP compatible" />
  <img src="https://img.shields.io/badge/license-MIT-lightgrey" alt="License: MIT" />
  <a href="#contributing"><img src="https://img.shields.io/badge/PRs-welcome-brightgreen" alt="PRs welcome" /></a>
</p>

<p align="center">
  <a href="#why-cdit">Why CDIT</a> |
  <a href="#screenshot">Screenshot</a> |
  <a href="#quick-start">Quick start</a> |
  <a href="#mcp-tools-and-cli-commands">Tools</a> |
  <a href="#contributing">Contributing</a> |
  <a href="#show-your-support">Support</a>
</p>

**CDIT** is an offline-first **CLI and Model Context Protocol (MCP) server** built with Python and FastMCP. It gives AI coding agents such as Claude Code, Cursor, Windsurf and Codex an independent, deterministic second pair of eyes to audit the code they generate. Everything runs locally: no external API keys, no network calls and no web UI.

## Why CDIT?

AI coding agents write code fast, but they often miss subtle bugs, hardcoded secrets or copy-pasted blocks in their own output. CDIT runs locally over `stdio` or as a one-command CLI, so you can catch these issues before you commit:

- **Bugs and code smells:** Python AST analysis for mutable default arguments, bare `except:` clauses, silent `pass` blocks, deep nesting and oversized functions, plus JS/TS checks for `var`, `console.log` and `any`, with optional `ruff` integration.
- **Security scanning:** Detects hardcoded API keys and tokens, `eval()` and `exec()`, `shell=True`, unsafe `pickle` and `yaml.load`, SQL f-string injection, and DOM XSS through `innerHTML` or `dangerouslySetInnerHTML`.
- **Duplicate code detection:** Cross-file, normalized sliding-window hashing that finds copy-pasted logic.
- **Project structure and hygiene:** Language-wise lines of code, the largest files, and checks for `tests/`, `README.md` and `.gitignore`.
- **0 to 100 health score:** Every finding is merged into a severity-graded Markdown audit report.

## Screenshot

<p align="center">
  <img src="./assets/screenshot.png" alt="CDIT audit report running in the terminal" width="900" />
</p>

<p align="center">
  <em><code>uv run cdit audit .</code> printing a health score, severity summary and prioritized findings in the terminal.</em>
</p>

## Quick start

### 1. Run as a one-command CLI

```bash
git clone https://github.com/nikhil-kumar/cdit.git
cd cdit
uv sync
uv run cdit audit .
```

### 2. Connect as an MCP server (Claude Desktop or Cursor)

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

## MCP tools and CLI commands

| MCP tool | CLI command | Description |
| :--- | :--- | :--- |
| `audit_full_report` | `cdit audit <path>` | Full Markdown audit report with a 0 to 100 health score |
| `audit_security` | `cdit security <path>` | Hardcoded secrets, injection, XSS and unsafe API scan |
| `audit_bugs_and_smells` | `cdit audit <path> --lint` | Python AST and JS/TS smells, with optional Ruff integration |
| `audit_duplicates` | `cdit duplicates <path>` | Cross-file duplicate code block detection |
| `audit_project_structure` | `cdit structure <path>` | Directory layout, lines of code breakdown and repo hygiene |

## Sample audit output

```markdown
# CDIT Audit Report: my-app

**Health Score:** `66/100` | **Files:** 12 | **Lines:** 840

## Severity Summary
- **Critical:** 1 (hardcoded generic API key or secret at `config.py:4`)
- **High:** 1 (mutable default argument at `utils.py:18`)
- **Duplicate Blocks:** 2
```

## Development and tests

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## Contributing

Contributions, bug reports and feature ideas are all welcome. Whether you are fixing a typo, adding a new detector or improving the docs, your help makes CDIT better for everyone.

1. Fork the repository and create your branch: `git checkout -b feat/your-feature`.
2. Make your change and keep the scope small and focused.
3. Add or update unit tests in `tests/` and confirm the full suite passes.
4. Commit with a clear message and open a Pull Request against `main`.

A few guidelines keep reviews quick:

- Open an issue first for large changes, so we can agree on the approach before you write code.
- Follow the existing code style and keep functions small and readable.
- Update the README or docstrings whenever behaviour or commands change.
- Describe what changed and why in the Pull Request template.

Not sure where to start? Look for issues labelled `good first issue`, or open an issue describing the bug or idea and we will take it from there.

## Show your support

If CDIT helps you catch bugs or ship cleaner AI-generated code, please give the repository a **star**. Stars help the project:

- They make CDIT easier for other developers and AI agent users to discover.
- They signal that the project is actively used, which motivates continued maintenance.
- They are the simplest way to say thanks without writing a single line of code.

One click on the **Star** button at the top right of this page goes a long way. Sharing the repo with your team or on social media helps just as much.

## License

Licensed under the **MIT License** by **Nikhil Kumar**.
