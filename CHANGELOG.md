# Changelog

All notable changes to **CDIT** will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-11-30

### Added
- **FastMCP Server (`cdit-mcp`):** Five MCP tools (`audit_full_report`, `audit_security`, `audit_bugs_and_smells`, `audit_duplicates`, `audit_project_structure`) over `stdio`.
- **1-Command CLI (`cdit`):** Subcommands `audit`, `security`, `duplicates`, and `structure` for terminal workflows.
- **Python AST & JS/TS Analyzer:** Detects mutable default arguments, bare `except:`, silent `pass`, deep nesting, long functions, `var`, `console.log`, and `any` usage, plus optional `--lint` Ruff integration.
- **Security Scanner:** Checks for hardcoded API keys/tokens, `eval()`/`exec()`, `shell=True`, unsafe `pickle`/`yaml.load`, SQL f-strings, and DOM XSS (`innerHTML`).
- **Duplicate Code Detector:** Cross-file normalized sliding-window hashing.
- **CI/CD Workflows:** GitHub Actions unit test matrix (`ci.yml`) and PyPI release publishing (`publish.yml`).
