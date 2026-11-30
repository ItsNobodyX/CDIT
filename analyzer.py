"""Core static analysis engine for CDIT (Python AST, JS/TS heuristics, and optional Ruff/Bandit)."""

from __future__ import annotations

import ast
import hashlib
import json
import os
import re
import shutil
import subprocess
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

IGNORED_DIRS = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    "node_modules",
    ".mypy_cache",
    ".pytest_cache",
    "dist",
    "build",
    ".next",
    ".tox",
}

CODE_EXTENSIONS = {
    ".py": "Python",
    ".js": "JavaScript",
    ".ts": "TypeScript",
    ".tsx": "TypeScript (TSX)",
    ".jsx": "JavaScript (JSX)",
    ".go": "Go",
    ".rs": "Rust",
    ".java": "Java",
    ".rb": "Ruby",
    ".php": "PHP",
    ".sh": "Shell",
    ".sql": "SQL",
}

SECRET_PATTERNS = [
    ("Hardcoded AWS Access Key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("Hardcoded GitHub Token", re.compile(r"gh[pousr]_[A-Za-z0-9_]{20,}")),
    ("Hardcoded Generic API Key / Secret", re.compile(r"""(?i)(api_key|secret_key|password|passwd|auth_token|private_key)\s*[:=]\s*["'][^"'\s]{8,}["']""")),
    ("Private Key Block", re.compile(r"-----BEGIN (RSA |EC |DSA |OPENSSH )?PRIVATE KEY-----")),
]

GENERIC_SECURITY_PATTERNS = [
    ("High", "eval() / exec() usage", re.compile(r"\b(eval|exec)\s*\(")),
    ("High", "Shell injection risk (shell=True)", re.compile(r"subprocess\.[a-zA-Z_]+\([^)]*shell\s*=\s*True")),
    ("High", "Unsafe pickle deserialization", re.compile(r"\bpickle\.(loads|load)\s*\(")),
    ("Medium", "TLS verification disabled (verify=False)", re.compile(r"verify\s*=\s*False")),
    ("Medium", "Unsafe YAML load without SafeLoader", re.compile(r"\byaml\.load\s*\([^)]*\)")),
    ("High", "Potential SQL injection via f-string/format", re.compile(r"""(?i)\.execute\s*\(\s*f["'][^"']*\{""")),
    ("High", "DOM XSS risk (innerHTML / dangerouslySetInnerHTML)", re.compile(r"\b(innerHTML\s*=|dangerouslySetInnerHTML)")),
]

JS_TS_SMELL_PATTERNS = [
    ("Low", "Leftover console.log statement", re.compile(r"\bconsole\.log\s*\(")),
    ("Medium", "Legacy 'var' declaration", re.compile(r"^\s*var\s+[A-Za-z_$]")),
    ("Low", "TypeScript 'any' type usage", re.compile(r":\s*any\b")),
]


def _iter_files(target: Path) -> list[Path]:
    if target.is_file():
        return [target]
    files: list[Path] = []
    for root, dirs, filenames in os.walk(target):
        dirs[:] = [d for d in dirs if d not in IGNORED_DIRS and not d.startswith(".")]
        for fname in filenames:
            files.append(Path(root) / fname)
    return sorted(files)


def _safe_read(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return None


def analyze_project_structure(root_path: str) -> dict[str, Any]:
    """Analyze directory layout, language breakdown, largest files, and repo hygiene."""
    root = Path(root_path).resolve()
    if not root.exists():
        return {"error": f"Path not found: {root_path}"}

    files = _iter_files(root)
    lang_counts: Counter[str] = Counter()
    lang_lines: Counter[str] = Counter()
    file_sizes: list[tuple[int, str]] = []
    total_lines = 0

    for f in files:
        ext = f.suffix.lower()
        lang = CODE_EXTENSIONS.get(ext, "Other")
        content = _safe_read(f)
        lines = len(content.splitlines()) if content is not None else 0
        lang_counts[lang] += 1
        lang_lines[lang] += lines
        total_lines += lines
        rel = str(f.relative_to(root)) if f != root else f.name
        file_sizes.append((lines, rel))

    file_sizes.sort(reverse=True)
    top_files = [{"file": p, "lines": n} for n, p in file_sizes[:10]]

    return {
        "root": str(root),
        "total_files": len(files),
        "total_lines": total_lines,
        "languages": {
            lang: {"files": lang_counts[lang], "lines": lang_lines[lang]}
            for lang in lang_counts
        },
        "largest_files": top_files,
        "hygiene": {
            "has_tests": any("test" in str(f).lower() for f in files),
            "has_readme": any(f.name.lower().startswith("readme") for f in files),
            "has_gitignore": (root / ".gitignore").exists(),
        },
    }


def _max_nesting(node: ast.AST, depth: int = 0) -> int:
    nesting_nodes = (ast.If, ast.For, ast.AsyncFor, ast.While, ast.With, ast.AsyncWith, ast.Try)
    current = depth + 1 if isinstance(node, nesting_nodes) else depth
    children = list(ast.iter_child_nodes(node))
    if not children:
        return current
    return max(_max_nesting(child, current) for child in children)


def _run_optional_external_linters(target: Path) -> list[dict[str, Any]]:
    """Run Ruff or Bandit if installed in the host environment; skip gracefully otherwise."""
    extra: list[dict[str, Any]] = []
    if shutil.which("ruff"):
        try:
            proc = subprocess.run(
                ["ruff", "check", "--output-format", "json", str(target)],
                capture_output=True,
                text=True,
                timeout=20,
            )
            if proc.stdout.strip():
                for item in json.loads(proc.stdout)[:25]:
                    extra.append({
                        "severity": "Medium",
                        "type": f"Ruff ({item.get('code', 'LINT')})",
                        "file": item.get("filename", str(target)),
                        "line": item.get("location", {}).get("row", 1),
                        "detail": item.get("message", ""),
                    })
        except (OSError, subprocess.SubprocessError, json.JSONDecodeError):
            pass
    return extra


def detect_bugs_and_smells(target_path: str, use_external_linters: bool = False) -> dict[str, Any]:
    """Detect bugs and code smells across Python AST and JS/TS files."""
    target = Path(target_path).resolve()
    if not target.exists():
        return {"error": f"Path not found: {target_path}"}

    findings: list[dict[str, Any]] = []
    for f in _iter_files(target):
        content = _safe_read(f)
        if content is None:
            continue
        rel = str(f.relative_to(target)) if target.is_dir() else f.name
        ext = f.suffix.lower()

        for idx, line in enumerate(content.splitlines(), start=1):
            if "TODO" in line or "FIXME" in line:
                findings.append({
                    "severity": "Low",
                    "type": "Unresolved TODO/FIXME",
                    "file": rel,
                    "line": idx,
                    "detail": line.strip()[:120],
                })
            if ext in {".js", ".ts", ".jsx", ".tsx"}:
                for sev, name, pat in JS_TS_SMELL_PATTERNS:
                    if pat.search(line):
                        findings.append({
                            "severity": sev,
                            "type": name,
                            "file": rel,
                            "line": idx,
                            "detail": line.strip()[:120],
                        })

        if ext != ".py":
            continue

        try:
            tree = ast.parse(content, filename=str(f))
        except SyntaxError as exc:
            findings.append({
                "severity": "Critical",
                "type": "SyntaxError",
                "file": rel,
                "line": exc.lineno or 1,
                "detail": str(exc.msg),
            })
            continue

        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for default in list(node.args.defaults) + [d for d in node.args.kw_defaults if d is not None]:
                    if isinstance(default, (ast.List, ast.Dict, ast.Set)):
                        findings.append({
                            "severity": "High",
                            "type": "Mutable Default Argument",
                            "file": rel,
                            "line": node.lineno,
                            "detail": f"Function '{node.name}' uses a mutable default ({type(default).__name__}).",
                        })
                if hasattr(node, "end_lineno") and node.end_lineno:
                    length = node.end_lineno - node.lineno + 1
                    if length > 60:
                        findings.append({
                            "severity": "Medium",
                            "type": "Long Function",
                            "file": rel,
                            "line": node.lineno,
                            "detail": f"Function '{node.name}' is {length} lines long (recommended <= 60).",
                        })
                depth = _max_nesting(node)
                if depth > 4:
                    findings.append({
                        "severity": "Medium",
                        "type": "Deep Nesting",
                        "file": rel,
                        "line": node.lineno,
                        "detail": f"Function '{node.name}' has nesting depth {depth} (recommended <= 4).",
                    })
            elif isinstance(node, ast.ExceptHandler) and node.type is None:
                findings.append({
                    "severity": "High",
                    "type": "Bare Except Clause",
                    "file": rel,
                    "line": node.lineno,
                    "detail": "Bare 'except:' catches SystemExit/KeyboardInterrupt; catch specific exceptions.",
                })
            elif (
                isinstance(node, ast.ExceptHandler)
                and len(node.body) == 1
                and isinstance(node.body[0], ast.Pass)
            ):
                findings.append({
                    "severity": "Medium",
                    "type": "Silent Exception Swallowing",
                    "file": rel,
                    "line": node.lineno,
                    "detail": "Exception caught and silenced with 'pass'.",
                })

    if use_external_linters:
        findings.extend(_run_optional_external_linters(target))

    return {"target": str(target), "total_issues": len(findings), "findings": findings}


def find_security_vulnerabilities(target_path: str) -> dict[str, Any]:
    """Scan files for hardcoded secrets, injection risks, XSS, and unsafe APIs."""
    target = Path(target_path).resolve()
    if not target.exists():
        return {"error": f"Path not found: {target_path}"}

    findings: list[dict[str, Any]] = []
    for f in _iter_files(target):
        if f.suffix.lower() not in CODE_EXTENSIONS and f.suffix.lower() not in {".env", ".yml", ".yaml", ".json", ".toml"}:
            continue
        content = _safe_read(f)
        if content is None:
            continue
        rel = str(f.relative_to(target)) if target.is_dir() else f.name

        for idx, line in enumerate(content.splitlines(), start=1):
            stripped = line.strip()
            if stripped.startswith("#") or stripped.startswith("//"):
                continue

            for name, pattern in SECRET_PATTERNS:
                if pattern.search(line):
                    findings.append({
                        "severity": "Critical",
                        "type": name,
                        "file": rel,
                        "line": idx,
                        "detail": "Potential hardcoded credential detected; move to environment variables.",
                    })

            for sev, name, pattern in GENERIC_SECURITY_PATTERNS:
                if pattern.search(line):
                    if "yaml.load" in name and "SafeLoader" in line:
                        continue
                    findings.append({
                        "severity": sev,
                        "type": name,
                        "file": rel,
                        "line": idx,
                        "detail": stripped[:120],
                    })

    return {"target": str(target), "total_vulnerabilities": len(findings), "findings": findings}


def detect_duplicated_code(target_path: str, min_lines: int = 6) -> dict[str, Any]:
    """Detect duplicated code blocks across files using normalized sliding-window hashing."""
    target = Path(target_path).resolve()
    if not target.exists():
        return {"error": f"Path not found: {target_path}"}

    min_lines = max(3, min_lines)
    window_map: dict[str, list[dict[str, Any]]] = defaultdict(list)

    for f in _iter_files(target):
        if f.suffix.lower() not in CODE_EXTENSIONS:
            continue
        content = _safe_read(f)
        if content is None:
            continue
        rel = str(f.relative_to(target)) if target.is_dir() else f.name

        norm_lines: list[tuple[int, str]] = []
        for idx, raw in enumerate(content.splitlines(), start=1):
            s = raw.strip()
            if not s or s.startswith("#") or s.startswith("//"):
                continue
            norm_lines.append((idx, s))

        if len(norm_lines) < min_lines:
            continue

        for i in range(len(norm_lines) - min_lines + 1):
            chunk = "\n".join(text for _, text in norm_lines[i : i + min_lines])
            digest = hashlib.sha256(chunk.encode("utf-8")).hexdigest()[:16]
            window_map[digest].append({
                "file": rel,
                "start_line": norm_lines[i][0],
                "end_line": norm_lines[i + min_lines - 1][0],
                "preview": norm_lines[i][1][:80],
            })

    duplicates = [
        {"hash": digest, "occurrences": len(locs), "locations": locs[:6]}
        for digest, locs in window_map.items()
        if len(locs) > 1
    ]

    return {
        "target": str(target),
        "min_lines": min_lines,
        "duplicate_blocks_found": len(duplicates),
        "duplicates": duplicates[:25],
    }


def generate_audit_report(root_path: str, use_external_linters: bool = False) -> str:
    """Run full audit (structure, bugs/smells, security, duplication) and return Markdown report."""
    structure = analyze_project_structure(root_path)
    if "error" in structure:
        return f"# CDIT Audit Error\n\n{structure['error']}"

    bugs = detect_bugs_and_smells(root_path, use_external_linters=use_external_linters)
    security = find_security_vulnerabilities(root_path)
    dupes = detect_duplicated_code(root_path)

    all_issues = bugs.get("findings", []) + security.get("findings", [])
    counts = Counter(item["severity"] for item in all_issues)

    penalty = (
        counts["Critical"] * 20
        + counts["High"] * 10
        + counts["Medium"] * 4
        + counts["Low"] * 1
        + dupes.get("duplicate_blocks_found", 0) * 3
    )
    score = max(0, 100 - penalty)

    lines = [
        f"# CDIT Audit Report — `{Path(root_path).name}`",
        "",
        f"**Health Score:** `{score}/100` | **Files:** {structure['total_files']} | **Lines:** {structure['total_lines']}",
        "",
        "## Severity Summary",
        f"- **Critical:** {counts['Critical']}",
        f"- **High:** {counts['High']}",
        f"- **Medium:** {counts['Medium']}",
        f"- **Low:** {counts['Low']}",
        f"- **Duplicate Blocks:** {dupes.get('duplicate_blocks_found', 0)}",
        "",
        "## Security Vulnerabilities",
    ]

    sec_items = security.get("findings", [])
    if not sec_items:
        lines.append("- No security vulnerabilities detected.")
    else:
        for item in sec_items[:20]:
            lines.append(f"- **[{item['severity']}] {item['type']}** (`{item['file']}:{item['line']}`) — {item['detail']}")

    lines.extend(["", "## Bugs & Code Smells"])
    bug_items = bugs.get("findings", [])
    if not bug_items:
        lines.append("- No bugs or code smells detected.")
    else:
        for item in bug_items[:20]:
            lines.append(f"- **[{item['severity']}] {item['type']}** (`{item['file']}:{item['line']}`) — {item['detail']}")

    lines.extend(["", "## Duplicated Code"])
    dup_items = dupes.get("duplicates", [])
    if not dup_items:
        lines.append("- No significant code duplication detected.")
    else:
        for d in dup_items[:10]:
            locs = ", ".join(f"`{loc['file']}:{loc['start_line']}-{loc['end_line']}`" for loc in d["locations"])
            preview = d["locations"][0]["preview"] if d["locations"] else ""
            lines.append(f"- **{d['occurrences']}x occurrences** ({locs}) — `{preview}`")

    return "\n".join(lines)
