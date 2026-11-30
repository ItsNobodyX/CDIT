# Security Policy

## Supported Versions

| Version | Supported |
| :--- | :--- |
| `0.1.x` | Yes |

## Reporting a Vulnerability

**CDIT** is a static analysis and security-scanning MCP server. If you discover a security vulnerability (such as unsafe path traversal, command injection, or a false-negative bypass in our scanners), please report it responsibly.

**Do not open a public GitHub issue for security vulnerabilities.**

Instead, please report it privately using GitHub's built-in Private Vulnerability Reporting:

1. Go to the [CDIT Security Advisories](https://github.com/ItsNobodyX/CDIT/security/advisories/new) page.
2. Provide a clear description of the vulnerability, steps to reproduce, and any affected files or versions.
3. We aim to acknowledge reports within **48 hours** and release a fix as quickly as possible.

## Scope Notes

- **CDIT** runs locally via `stdio` and does not send source code to external servers.
- Optional external linters (such as `ruff`) only execute when explicitly enabled by the user or agent. 

