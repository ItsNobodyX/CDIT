import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from cdit.analyzer import (
    analyze_project_structure,
    detect_bugs_and_smells,
    detect_duplicated_code,
    find_security_vulnerabilities,
    generate_audit_report,
)
from cdit.cli import main as cli_main


class TestCditAnalyzer(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

        bad_py = """
API_KEY = "sk_test_supersecretvalue12345"

def risky(items=[]):
    try:
        eval("1 + 1")
    except:
        pass
    return items

def block_a():
    x = 1
    y = 2
    z = x + y
    a = z * 2
    b = a - 1
    return b

def block_b():
    x = 1
    y = 2
    z = x + y
    a = z * 2
    b = a - 1
    return b
"""
        bad_ts = """
var oldStyle = 1;
console.log(oldStyle);
const el = document.getElementById("app");
el.innerHTML = userInput;
"""
        (self.root / "app.py").write_text(bad_py, encoding="utf-8")
        (self.root / "index.ts").write_text(bad_ts, encoding="utf-8")

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_structure(self) -> None:
        res = analyze_project_structure(str(self.root))
        self.assertEqual(res["total_files"], 2)
        self.assertIn("Python", res["languages"])
        self.assertIn("TypeScript", res["languages"])

    def test_bugs_and_smells(self) -> None:
        res = detect_bugs_and_smells(str(self.root))
        types = {f["type"] for f in res["findings"]}
        self.assertIn("Mutable Default Argument", types)
        self.assertIn("Bare Except Clause", types)
        self.assertIn("Leftover console.log statement", types)
        self.assertIn("Legacy 'var' declaration", types)

    def test_security(self) -> None:
        res = find_security_vulnerabilities(str(self.root))
        types = {f["type"] for f in res["findings"]}
        self.assertIn("Hardcoded Generic API Key / Secret", types)
        self.assertIn("eval() / exec() usage", types)
        self.assertIn("DOM XSS risk (innerHTML / dangerouslySetInnerHTML)", types)

    def test_duplicates(self) -> None:
        res = detect_duplicated_code(str(self.root), min_lines=5)
        self.assertGreaterEqual(res["duplicate_blocks_found"], 1)

    def test_full_report(self) -> None:
        report = generate_audit_report(str(self.root))
        self.assertIn("# CDIT Audit Report", report)
        self.assertIn("Health Score:", report)

    def test_cli_audit(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = cli_main(["audit", str(self.root)])
        self.assertEqual(code, 0)
        self.assertIn("# CDIT Audit Report", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
