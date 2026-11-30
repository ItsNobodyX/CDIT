"""FastMCP server entrypoint for CDIT."""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from cdit.analyzer import (
    analyze_project_structure,
    detect_bugs_and_smells,
    detect_duplicated_code,
    find_security_vulnerabilities,
    generate_audit_report,
)

mcp = FastMCP("CDIT")


@mcp.tool()
def audit_project_structure(root_path: str) -> dict:
    """Analyze project directory layout, language breakdown, largest files, and repo hygiene."""
    return analyze_project_structure(root_path)


@mcp.tool()
def audit_bugs_and_smells(target_path: str, use_external_linters: bool = False) -> dict:
    """Detect Python AST bugs, JS/TS smells, and optional Ruff lint issues."""
    return detect_bugs_and_smells(target_path, use_external_linters=use_external_linters)


@mcp.tool()
def audit_security(target_path: str) -> dict:
    """Scan code and config files for hardcoded secrets, injection risks, XSS, and unsafe APIs."""
    return find_security_vulnerabilities(target_path)


@mcp.tool()
def audit_duplicates(target_path: str, min_lines: int = 6) -> dict:
    """Detect duplicated code blocks across files using normalized sliding-window hashing."""
    return detect_duplicated_code(target_path, min_lines=min_lines)


@mcp.tool()
def audit_full_report(root_path: str, use_external_linters: bool = False) -> str:
    """Run all checks and generate a complete Markdown audit report with a 0-100 health score."""
    return generate_audit_report(root_path, use_external_linters=use_external_linters)


def main() -> None:
    """Run the CDIT MCP server over stdio."""
    mcp.run()


if __name__ == "__main__":
    main()
