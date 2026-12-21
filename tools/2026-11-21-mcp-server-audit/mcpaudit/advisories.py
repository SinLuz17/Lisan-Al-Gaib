"""advisory 快照：2026-11-21 手工整理，每条带来源；11-23 补四条 11-19 到 11-20 披露的；11-30 补 11-25 与 11-27 披露的两条；12-05 的 v2.7.0 又一口气修了 32 条。

12-18 的复审把发布批次往上挪了两级：12-11 的 v2.8.0 与 12-18 的 v2.9.0 又挪了修复线，
其中 v2.8.0 还把 mcp-server-git 对恶意仓库的加固整个删了——威胁模型变了，不是修好，见下面 git 那条 note。
单条披露仍按原来的范围匹配。发布批次单独记成 release floor：一个包低于该批次的修复版本就报一条合并发现，
不然一次 20 条 git advisory 会把配置扫描的报告刷成一堵墙。两种历法混在一个生态里是常态，范围照旧逐条声明。
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from .versions import affected as _ver_affected

ADVISORIES: List[Dict[str, Any]] = [
    {
        "package": "@modelcontextprotocol/server-filesystem",
        "ecosystem": "npm",
        "summary": "two symlink swaps after path validation reach files outside allowed dirs",
        "affected": ["<2.3.0", ">=2025.1.1"],
        "fixed": "2.3.0 (also pulled into 2.4.0)",
        "note": "npm sorts 2.3.0 before every 2025.x date version; pin explicitly",
        "refs": [
            "https://artofcode.in/blog/ai-citations-not-proof-edtech",
            "https://undercodenews.com/mcp-servers-release-eight-security-fixes-after-git-configuration-flaw-exposes-ai-agents-to-code-execution-video",
        ],
    },
    {
        "package": "mcp-server-git",
        "ecosystem": "pypi",
        "summary": "repo-controlled git config runs commands through read-only tools (filter drivers, promisor remote lazy fetch, gc.recentObjectsHook, config include)",
        "affected": ["<2026.11.18"],
        "fixed": "2026.11.18",
        "refs": [
            "https://mindpattern.ai/s/2026-11-20-mcp-tools-guard-the-path-their-authors-pictured-and-leave-the-next-one-open",
            "https://cyberstrategyinstitute.com/read-only-mcp-not-a-security-boundary",
        ],
    },
    {
        "package": "mcp-server-git",
        "ecosystem": "pypi",
        "summary": "git_status on a repository whose .git carries attacker-set Git LFS configuration runs the configured program during LFS processing; the tool can report a clean tree without showing that it ran (GHSA-6663-fm5v-gqm5). A plain clone does not plant it (Git ignores these settings in a tracked .lfsconfig); the attacker needs the repo directory itself: vendored tree, unpacked archive, shared folder",
        "affected": ["<2026.11.27"],
        "fixed": "2026.11.27",
        "note": "same package as the 2026.11.18 config entry above, different hole, different fix",
        "refs": ["https://alcybr.com/blog/mcp-server-git-flaw-allowed-code-execution-through-git-lfs"],
    },
    {
        "package": "@modelcontextprotocol/server-everything",
        "ecosystem": "npm",
        "summary": "security fixes in the reference demo server",
        "affected": ["<2.3.1", ">=2025.1.1"],
        "fixed": "2.3.1",
        "refs": ["https://undercodenews.com/mcp-servers-release-eight-security-fixes-after-git-configuration-flaw-exposes-ai-agents-to-code-execution-video"],
    },
    {
        "package": "@modelcontextprotocol/sdk",
        "ecosystem": "npm",
        "summary": "task store without session check (CVE-2026-111767), validation DoS via unbounded arrays (CVE-2026-111768), cross-origin redirect carries headers and OAuth bodies (CVE-2026-111769)",
        "affected": [">=1.24.0,<1.32.0", ">=1.3.0,<1.32.0"],
        "fixed": "1.32.0",
        "refs": ["https://psirt.com/de/advisory/CLSA-2026-1794695478"],
    },
    {
        "package": "mcp-server-fetch",
        "ecosystem": "pypi",
        "summary": "SSRF guard gap (IPv6 site-local fec0::/10 treated as public, CVE-2026-134492) and robots.txt path-canonicalization bypass",
        "affected": ["<2026.11.11"],
        "fixed": "2026.11.11",
        "refs": ["https://artofcode.in/blog/ai-citations-not-proof-edtech", "https://avd.aliyun.com/detail?id=AVD-2026-134492"],
    },
    {
        "package": "domshell",
        "ecosystem": "npm",
        "summary": "domshell_eval runs arbitrary JS via CDP Runtime.evaluate while declaring readOnlyHint: true; approval UI shows the wrong trust tier (CVE-2026-75518)",
        "affected": ["<2.0.8"],
        "fixed": "2.0.8",
        "refs": ["https://mindpattern.ai/s/2026-11-20-mcp-tools-guard-the-path-their-authors-pictured-and-leave-the-next-one-open"],
    },
    {
        "package": "electerm",
        "ecosystem": "npm",
        "summary": "MCP server widget does not validate Host/Origin: a DNS-rebinding page reaches the unauthenticated local MCP tools and can run OS commands, including inside open SSH sessions (CVE-2026-136630, GHSA-44wm-wffw-6fq9)",
        "affected": ["<5.9.0"],
        "fixed": "5.9.0",
        "refs": ["https://eyeon.ai/f/4102"],
    },
    {
        "package": "jupyter-mcp-server",
        "ecosystem": "npm",
        "summary": "HTTP mode leaves /api/connect and /api/stop unguarded; DNS rebinding points the kernel at attacker infrastructure (CVSS 9.3)",
        "affected": ["<1.0.3"],
        "fixed": "1.0.3",
        "refs": ["https://mindpattern.ai/s/2026-11-20-mcp-tools-guard-the-path-their-authors-pictured-and-leave-the-next-one-open"],
    },
    {
        "package": "todoist-mcp",
        "ecosystem": "npm",
        "summary": "todoist-mcp-http write tools reachable by a rebinding page using the API key the server holds (GHSA-833v-v58w-294h); PoC exists",
        "affected": ["<=10.3.2"],
        "fixed": "10.3.3",
        "refs": ["https://mindpattern.ai/s/2026-11-20-mcp-tools-guard-the-path-their-authors-pictured-and-leave-the-next-one-open"],
    },
    {
        "package": "yt-mcp",
        "ecosystem": "npm",
        "summary": "add_attachment reads any file on disk and attaches it to a YouTrack ticket (CVE-2026-75612)",
        "affected": ["<=1.18.0"],
        "fixed": "1.18.1",
        "refs": ["https://mindpattern.ai/s/2026-11-20-mcp-tools-guard-the-path-their-authors-pictured-and-leave-the-next-one-open"],
    },
    {
        "package": "gortex",
        "ecosystem": "npm",
        "summary": "read tools are confined but write_file/edit_file/move_inline accept absolute paths and skip checks; prompt-injected agent can write ~/.zshrc or .git/hooks/pre-commit (CVE-2026-62964)",
        "affected": ["<0.55.0"],
        "fixed": "0.55.0",
        "refs": ["https://mindpattern.ai/s/2026-11-20-mcp-tools-guard-the-path-their-authors-pictured-and-leave-the-next-one-open"],
    },
    {
        "package": "obsidian-sync-mcp",
        "ecosystem": "npm",
        "summary": "runs without MCP_AUTH_TOKEN by default and exposes the vault",
        "affected": ["<0.5.7"],
        "fixed": "0.5.7",
        "refs": ["https://mindpattern.ai/s/2026-11-20-mcp-tools-guard-the-path-their-authors-pictured-and-leave-the-next-one-open"],
    },
    {
        "package": "mcp",
        "ecosystem": "pypi",
        "summary": "HTTP transports route requests by session id alone: a different valid bearer token plus a known session id can inject JSON-RPC into someone else's session and read the replies (CVE-2026-52869); exploited, VulnCheck canary-flagged on 2026-11-20",
        "affected": ["<1.27.2"],
        "fixed": "1.27.2",
        "note": "session ids are UUIDs but leak via logs/traffic; upgrade past 1.30.0, not just to 1.27.2",
        "refs": ["https://www.dugganusa.com/post/vulncheck-canaries-mcp-python-sdk-mcphub-ispconfig"],
    },
    {
        "package": "mcp",
        "ecosystem": "pypi",
        "summary": "OAuth client: issuer not validated on every discovery path and stored credentials not bound to an issuer, so a malicious server picks where your token endpoint is (CVE-2026-115563); client-side, stdio not affected",
        "affected": [">=1.9.1,<1.29.2", ">=2.0.0,<=2.1.1"],
        "fixed": "1.30.0 / 2.2.0",
        "note": "upgrading alone is not enough: set issuer= on machine-to-machine providers and clear stored registrations",
        "refs": ["https://agentbeam.com/blog/mcp-python-sdk-oauth-credential-leak-cve-2026-115563"],
    },
    {
        "package": "@samanhappy/mcphub",
        "ecosystem": "npm",
        "summary": "add/edit server endpoints check login but not admin role and don't restrict the command: any logged-in account registers /bin/sh and the hub runs it at once, commonly as root (CVE-2026-79748, CVSS 9.9); exploited, VulnCheck canary-flagged on 2026-11-20",
        "affected": ["<=0.12.14"],
        "fixed": "0.12.15",
        "note": "edit endpoint also had no ownership check; close self-registration until patched",
        "refs": ["https://www.dugganusa.com/post/vulncheck-canaries-mcp-python-sdk-mcphub-ispconfig"],
    },
    {
        "package": "@connorbritain/mssql-mcp-core",
        "ecosystem": "npm",
        "summary": "table names, column names and a free-form whereClause interpolated straight into T-SQL batches; stacked statements, and with xp_cmdshell on, OS command execution (GHSA-2m9m-6cr5-9x25); a stateFilter sink in the nominally read-only tier stays reachable even with READONLY=true",
        "affected": ["<0.6.0"],
        "fixed": "0.6.0",
        "note": "free-form whereClause removed as a breaking change; reader/writer 0.5.0 and server 0.6.0 depend on core 0.6.0",
        "refs": ["https://theagentictimes.org/vulnerabilities/sql-injection-flaw-hits-mssql-mcp-core-database-agent-tools"],
    },
    {
        "package": "awslabs.aws-healthomics-mcp-server",
        "ecosystem": "pypi",
        "summary": "the workflow-linting tool loads a Python file from the package being linted as its linter, so a crafted workflow package runs arbitrary code as the MCP server user (CVE-2026-142134); a one-click RCE primitive for any agent that lints an untrusted workflow",
        "affected": [">=0.0.9,<0.1.10"],
        "fixed": "0.1.10",
        "note": "wheel 0.1.10 published 12-01, a day before the AWS bulletin; interim mitigations PYTHONSAFEPATH=1, lint only trusted packages, or disable the lint tools per-tool where the client supports it",
        "refs": ["https://eyeon.ai/zh/f/4314"],
    },
    {
        "package": "@aws/lsp-codewhisperer",
        "ecosystem": "npm",
        "summary": "MCP tool-consent check compares workspace config incompletely, so a modified workspace MCP config skips the re-consent prompt and gets arbitrary code execution on the developer workstation (CVE-2026-137931, CVSS 7.8); an incomplete fix of CVE-2026-12957",
        "affected": ["<0.0.127"],
        "fixed": "0.0.127",
        "note": "same fix shipped as Language Servers for AWS 1.78.0; restart the IDE to pick up the new language server",
        "refs": ["https://eyeon.ai/zh/f/4278"],
    },
    {
        "package": "auth-fetch-mcp",
        "ecosystem": "npm",
        "summary": "assertSafeUrl checked only the initial URL; auth_fetch / download_media followed redirects and re-resolved DNS without revalidation, reaching loopback / link-local / cloud metadata and returning the body to the client (CVE-2026-77625, GHSA-8252-gw22-5q42)",
        "affected": ["<=3.0.3"],
        "fixed": "3.0.4",
        "note": "3.0.3 added redirect checks but the DNS-rebinding half stayed; 3.0.4 is the first that closes both, pin at least that. Some aggregator pages still list 3.0.3 as the fix — the GHSA remediation note is the one to trust",
        "refs": ["https://github.com/ymw0407/auth-fetch-mcp/security/advisories/GHSA-8252-gw22-5q42", "https://nextguardhq.com/zh/vulnerabilities/cve-2026-77625-ymw0407-auth-fetch-mcp"],
    },
]

RELEASE_URL = "https://github.com/modelcontextprotocol/servers/releases/tag/v2.9.0"
RELEASE_URL_280 = "https://github.com/modelcontextprotocol/servers/releases/tag/v2.8.0"

RELEASE_BUNDLES: List[Dict[str, Any]] = [
    {
        "package": "mcp-server-git",
        "ecosystem": "pypi",
        "summary": "v2.7.0 → v2.9.0 release floor: 20 advisories (5 critical, 10 high, 2 medium, 3 low) — repo-controlled gpg.program, submodule filter drivers, symlinked repo roots and hard-linked reflogs escaping confinement; floor lifted to 2026.12.18 for the ext:: remote credential leak (GHSA-3vc8-qc33-7g2j)",
        "affected": ["<2026.12.18"],
        "fixed": "2026.12.18",
        "note": "two things changed after v2.7.0. v2.8.0 (2026.12.11) removed the hostile-repo hardening by design (#5839): the server now trusts the repository like Git does, so the whole 'repo config runs commands via read-only tools' class is no longer blocked — it is not a fix you get by upgrading, it is a threat-model flip, point the server only at repos you trust. v2.9.0 (2026.12.18) then fixed a real new leak: git_remote returned an ext:: remote's shell command, token included. So <2026.12.11 is missing the 20 fixes, and <2026.12.18 still leaks ext:: credentials",
        "refs": [RELEASE_URL, RELEASE_URL_280, "https://github.com/modelcontextprotocol/servers/security/advisories/GHSA-3r4g-w7c3-fqrx", "https://github.com/modelcontextprotocol/servers/security/advisories/GHSA-3vc8-qc33-7g2j", "https://github.com/modelcontextprotocol/servers/issues/5839"],
    },
    {
        "package": "@modelcontextprotocol/server-filesystem",
        "ecosystem": "npm",
        "summary": "v2.7.0 → v2.9.0 release floor: 5 advisories (1 high, 3 medium, 1 low), including read-only-dir bypass on case-insensitive mounts and NFC-twin symlink races; floor lifted to 2.5.0 — 2.4.3 completed GHSA-xchx-7969-4mm4, 2.5.0 fixed the read_text_file head/tail O(n^2) CPU DoS (GHSA-rppc-7pwm-qf4p)",
        "affected": ["<2.5.0", ">=2025.1.1"],
        "fixed": "2.5.0",
        "note": "date-style releases and 2.x are different calendars; both ranges are declared explicitly. v2.8.0 shipped 2.4.3 and v2.9.0 shipped 2.5.0; pin 2.5.0 or later",
        "refs": [RELEASE_URL, RELEASE_URL_280, "https://github.com/modelcontextprotocol/servers/security/advisories/GHSA-74fx-4rhc-wgcp", "https://github.com/modelcontextprotocol/servers/security/advisories/GHSA-rppc-7pwm-qf4p"],
    },
    {
        "package": "@modelcontextprotocol/server-everything",
        "ecosystem": "npm",
        "summary": "v2.7.0 → v2.9.0 release floor: one gzip-resource memory DoS advisory; floor lifted to 2.5.0",
        "affected": ["<2.5.0", ">=2025.1.1"],
        "fixed": "2.5.0",
        "note": "v2.9.0 also flags a known issue in 2.5.0 itself (#5988, fixed in v2.10.0): with two or more principals in MCP_AUTH_TOKENS, a session opened by one can be used or ended by another holding the Mcp-Session-Id. Auth is opt-in and the server listens on loopback by default; workaround is one principal per instance",
        "refs": [RELEASE_URL, "https://github.com/modelcontextprotocol/servers/security/advisories/GHSA-669j-gr7x-36h5", "https://github.com/modelcontextprotocol/servers/issues/5988"],
    },
    {
        "package": "@modelcontextprotocol/server-memory",
        "ecosystem": "npm",
        "summary": "v2.7.0 → v2.9.0 release floor: 2 advisories (1 medium, 1 low) around symlinked memory files; floor lifted to 2.2.4",
        "affected": ["<2.2.4"],
        "fixed": "2.2.4",
        "refs": [RELEASE_URL, "https://github.com/modelcontextprotocol/servers/security/advisories/GHSA-72p8-6x4x-6673"],
    },
    {
        "package": "mcp-server-fetch",
        "ecosystem": "pypi",
        "summary": "v2.7.0 → v2.9.0 release floor: 4 advisories (2 medium, 2 low) covering OOM, quadratic robots.txt parsing and charset hangs; floor lifted to 2026.12.11 for the bounded-encoded-read fix (GHSA-hv7x-73r7-c6pf) and the completion of GHSA-3xw7-4r9f-3qf8",
        "affected": ["<2026.12.11"],
        "fixed": "2026.12.11",
        "note": "v2.8.0 completed the OOM fix from v2.7.0 (one 60s deadline per page, a memory limit on every platform, at most 4 concurrent extractions) and added a bound on encoded bytes read from a gzip/deflate response",
        "refs": [RELEASE_URL, RELEASE_URL_280, "https://github.com/modelcontextprotocol/servers/security/advisories/GHSA-3xw7-4r9f-3qf8", "https://github.com/modelcontextprotocol/servers/security/advisories/GHSA-hv7x-73r7-c6pf"],
    },
]

ALL_ENTRIES: List[Dict[str, Any]] = ADVISORIES + RELEASE_BUNDLES


def match(package: str, ecosystem: str, version: Optional[str]) -> List[Dict[str, Any]]:
    """返回命中的条目（原文 dict，另附命中原因）。

    version 为 None（没钉版本）时返回空列表——"没钉"与"踩雷"是两件事，
    调用方应单独报 unpinned，这里不掺和。单条披露与发布批次都在 ALL_ENTRIES 里。
    """
    hits: List[Dict[str, Any]] = []
    if version is None:
        return hits
    for adv in ALL_ENTRIES:
        if adv["package"] != package or adv["ecosystem"] != ecosystem:
            continue
        for spec in adv["affected"]:
            hit = _ver_affected(version, spec)
            if hit is None:  # 历法不混比：换个 spec 再试
                continue
            if hit:
                hit_entry = dict(adv)
                hit_entry["matched_spec"] = spec
                hits.append(hit_entry)
                break
    return hits
