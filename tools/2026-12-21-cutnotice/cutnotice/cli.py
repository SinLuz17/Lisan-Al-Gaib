"""check / demo 两个子命令；退出码 0=干净 1=有发现 2=用法错误。"""
from __future__ import annotations

import argparse
import json
import sys
from typing import List, Sequence

from .checks import Finding, audit
from .model import load_path


def _render_text(findings: List[Finding]) -> str:
    if not findings:
        return "clean: no actionable truncation-notice problem found"
    lines = []
    for f in findings:
        lines.append("[%s] %s @ %s" % (f.severity.upper(), f.kind, f.where))
        lines.append("    " + f.detail)
        for r in f.refs:
            lines.append("    ref: " + r)
    return "\n".join(lines)


def _cmd_check(argv: Sequence[str]) -> int:
    p = argparse.ArgumentParser(prog="cutnotice check")
    p.add_argument("transcript", help="JSON transcript file")
    p.add_argument("--json", action="store_true", help="emit findings as JSON")
    args = p.parse_args(list(argv))
    try:
        t = load_path(args.transcript)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("cannot read transcript: %s" % exc, file=sys.stderr)
        return 2
    findings = audit(t)
    if args.json:
        print(json.dumps(
            {"count": len(findings), "findings": [f.as_dict() for f in findings]},
            ensure_ascii=False, indent=2,
        ))
    else:
        print(_render_text(findings))
    return 1 if findings else 0


_DEMO = {
    "agent_tools": ["grep"],
    "events": [
        {
            "kind": "tool_result",
            "id": "r1",
            "tool": "exec",
            "truncated": True,
            "full_lines": 2000,
            "shown_lines": 50,
            "claimed_missing_lines": 1,
            "notice": "1 lines output",
            "kept": "head",
            "advises_rerun": True,
            "narrowable": False,
            "refs": ["https://hermes-agent-lab.com/zh/blog/hermes-unread-tool-round-pressure-pass"],
        },
        {
            "kind": "tool_result",
            "id": "r2",
            "tool": "read",
            "truncated": True,
            "notice": "truncated",
            "full_lines": 312,
            "shown_lines": 50,
            "recovery_path": "file:///brain/steps/9/output.txt",
            "refs": ["https://github.com/can1357/oh-my-pi/issues/22175"],
        },
        {
            "kind": "summary",
            "id": "h1",
            "text": "The log had 50 errors; here is the summary.",
            "refs": ["r1", "r2"],
        },
    ],
}


def _cmd_demo(argv: Sequence[str]) -> int:
    p = argparse.ArgumentParser(prog="cutnotice demo")
    p.add_argument("--json", action="store_true", help="emit findings as JSON")
    args = p.parse_args(list(argv))
    from .model import load
    t = load(_DEMO)
    findings = audit(t)
    if args.json:
        print(json.dumps(
            {"count": len(findings), "findings": [f.as_dict() for f in findings]},
            ensure_ascii=False, indent=2,
        ))
    else:
        print(_render_text(findings))
    return 1 if findings else 0


def main(argv: Sequence[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv:
        print("usage: cutnotice {check,demo} ...", file=sys.stderr)
        return 2
    cmd, rest = argv[0], argv[1:]
    if cmd == "check":
        return _cmd_check(rest)
    if cmd == "demo":
        return _cmd_demo(rest)
    print("unknown command: %s" % cmd, file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
