"""1-command CLI entrypoint for CDIT."""

from __future__ import annotations

import argparse
import json
import sys

from cdit.analyzer import (
    analyze_project_structure,
    detect_bugs_and_smells,
    detect_duplicated_code,
    find_security_vulnerabilities,
    generate_audit_report,
)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="cdit",
        description="CDIT — Independent code audit CLI & MCP server for AI coding agents.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_audit = sub.add_parser("audit", help="Generate full Markdown audit report")
    p_audit.add_argument("path", nargs="?", default=".", help="Target directory or file")
    p_audit.add_argument("--lint", action="store_true", help="Include Ruff if installed")

    p_sec = sub.add_parser("security", help="Scan for hardcoded secrets and vulnerabilities")
    p_sec.add_argument("path", nargs="?", default=".")

    p_dup = sub.add_parser("duplicates", help="Detect duplicated code blocks")
    p_dup.add_argument("path", nargs="?", default=".")
    p_dup.add_argument("--min-lines", type=int, default=6)

    p_struct = sub.add_parser("structure", help="Analyze project structure and hygiene")
    p_struct.add_argument("path", nargs="?", default=".")

    args = parser.parse_args(argv)

    if args.command == "audit":
        print(generate_audit_report(args.path, use_external_linters=args.lint))
    elif args.command == "security":
        print(json.dumps(find_security_vulnerabilities(args.path), indent=2))
    elif args.command == "duplicates":
        print(json.dumps(detect_duplicated_code(args.path, min_lines=args.min_lines), indent=2))
    elif args.command == "structure":
        print(json.dumps(analyze_project_structure(args.path), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
