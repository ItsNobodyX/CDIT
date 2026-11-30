<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>CDIT - README</title>
</head>
<body>
  <main>
    <p align="center">
      <img src="assets/logo.jpg" alt="CDIT Wordmark Logo" width="680" />
    </p>

    <h1>CDIT</h1>

    <p>
      <img src="https://img.shields.io/github/stars/nikhil-kumar/cdit?style=social" alt="GitHub Stars" />
      <img src="https://img.shields.io/badge/python-3.11%2B-blue" alt="Python 3.11+" />
      <img src="https://img.shields.io/badge/MCP-FastMCP-emerald" alt="MCP Compatible" />
      <img src="https://img.shields.io/badge/license-MIT-lightgrey" alt="License: MIT" />
    </p>

    <p>
      <strong>CDIT</strong> is an independent <strong>CLI &amp; Model Context Protocol (MCP) server</strong> built with Python &amp; FastMCP. It lets AI coding agents (Claude Code, Cursor, Windsurf, Codex) get a <strong>deterministic, independent code review</strong> on the code they just wrote, without any external API keys or web UI.
    </p>

    <section>
      <h2>Why CDIT?</h2>
      <p>AI coding agents often overlook subtle bugs, security anti-patterns, or copy-pasted blocks in their own output. <strong>CDIT</strong> gives them (and you) a fast, offline-capable second pair of eyes:</p>
      <ul>
        <li><strong>Bugs &amp; Code Smells:</strong> Python AST checks (mutable defaults, bare <code>except:</code>, silent <code>pass</code>, deep nesting, long functions) + JS/TS smells (<code>var</code>, <code>console.log</code>, <code>any</code>) + optional <code>ruff</code> integration.</li>
        <li><strong>Security Scanning:</strong> Hardcoded secrets/tokens, <code>eval()</code>/<code>exec()</code>, <code>shell=True</code>, unsafe <code>pickle</code>/<code>yaml.load</code>, SQL f-string injection, and DOM XSS (<code>innerHTML</code>).</li>
        <li><strong>Duplicate Code Detection:</strong> Normalized sliding-window hashing across files.</li>
        <li><strong>Project Structure &amp; Hygiene:</strong> Language LOC breakdown, largest files, and missing <code>tests</code>/<code>README</code>/<code>.gitignore</code> checks.</li>
        <li><strong>0-100 Health Score Report:</strong> Severity-graded Markdown audit report.</li>
      </ul>
    </section>

    <section>
      <h2>Live CLI Preview</h2>
      <p>
        <img src="assets/screenshot.png" alt="CDIT Terminal Output" width="100%" />
      </p>
    </section>

    <section>
      <h2>Quick Start</h2>

      <h3>1. Run as a 1-Command CLI</h3>
      <pre><code>git clone https://github.com/nikhil-kumar/cdit.git
cd cdit
uv sync
uv run cdit audit .</code></pre>

      <h3>2. Connect as an MCP Server (Claude Desktop / Cursor)</h3>
      <p>Add this to <code>claude_desktop_config.json</code> or <code>.cursor/mcp.json</code>:</p>
      <pre><code>{
  "mcpServers": {
    "cdit": {
      "command": "uv",
      "args": ["--directory", "/ABSOLUTE/PATH/TO/cdit", "run", "cdit-mcp"]
    }
  }
}</code></pre>
    </section>

    <section>
      <h2>Available MCP Tools &amp; CLI Commands</h2>
      <table>
        <thead>
          <tr>
            <th>MCP Tool</th>
            <th>CLI Command</th>
            <th>Purpose</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><code>audit_full_report</code></td>
            <td><code>cdit audit &lt;path&gt;</code></td>
            <td>Full Markdown audit report + 0-100 Health Score</td>
          </tr>
          <tr>
            <td><code>audit_security</code></td>
            <td><code>cdit security &lt;path&gt;</code></td>
            <td>Secrets, injection, XSS, and unsafe API scan</td>
          </tr>
          <tr>
            <td><code>audit_bugs_and_smells</code></td>
            <td><code>cdit audit &lt;path&gt; --lint</code></td>
            <td>Python AST + JS/TS smells (optional Ruff)</td>
          </tr>
          <tr>
            <td><code>audit_duplicates</code></td>
            <td><code>cdit duplicates &lt;path&gt;</code></td>
            <td>Cross-file duplicate block detection</td>
          </tr>
          <tr>
            <td><code>audit_project_structure</code></td>
            <td><code>cdit structure &lt;path&gt;</code></td>
            <td>Directory layout, LOC breakdown, repo hygiene</td>
          </tr>
        </tbody>
      </table>
    </section>

    <section>
      <h2>Sample Output</h2>
      <pre><code># CDIT Audit Report - `my-app`

**Health Score:** `66/100` | **Files:** 12 | **Lines:** 840

## Severity Summary
- **Critical:** 1 (Hardcoded Generic API Key / Secret at `config.py:4`)
- **High:** 1 (Mutable Default Argument at `utils.py:18`)
- **Duplicate Blocks:** 2</code></pre>
    </section>

    <section>
      <h2>Run Tests</h2>
      <pre><code>PYTHONPATH=src python3 -m unittest discover -s tests -v</code></pre>
    </section>

    <section>
      <h2>Contributing</h2>
      <p>Contributions, issues, and feature requests are welcome!</p>
      <ol>
        <li>Fork the repository.</li>
        <li>Create a feature branch (<code>git checkout -b feat/new-check</code>).</li>
        <li>Add or update unit tests in <code>tests/</code> and verify all tests pass.</li>
        <li>Commit your changes and open a Pull Request.</li>
      </ol>
    </section>

    <section>
      <h2>Show Your Support</h2>
      <p>If <strong>CDIT</strong> helps you catch bugs or ship cleaner AI-generated code, consider giving it a <strong>Star</strong> on GitHub!</p>
    </section>

    <section>
      <h2>License</h2>
      <p>Licensed under the <a href="LICENSE">MIT License</a> by <strong>Nikhil Kumar</strong>.</p>
    </section>
  </main>
</body>
</html>
