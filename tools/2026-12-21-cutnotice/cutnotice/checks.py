"""审计工具结果截断通知的可行动性。

核心判断：一句截断通知只有能回答三件事才算有用——
  1. 丢了什么 / 还剩多少（数量）；
  2. 剩下的和丢掉的各在哪（头尾 + 可恢复路径）；
  3. 下一跳还认不认这句话（summary / handoff 里还带着没有）。

只审被截断的结果；没截断的结果不产生发现。每条发现带 severity 与来源链接。
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from .model import Hop, Result, Transcript

_DIGIT = re.compile(r"\d")
# 能打开"完整输出文件"的工具名。桥接 agent 常常一个都没有（oh-my-pi #22175）。
_READ_TOOLS = {
    "read", "read_file", "open", "cat", "get_file", "view_file", "file_read",
    "read_text_file", "fs_read", "sed", "head", "tail",
}
# 下一跳里只要出现这些信号之一，就算通知活下来了
_SURVIVAL = re.compile(r"truncat|partial|omitted|more|of\s+\d+|showing|截断|省略|部分", re.I)


@dataclass
class Finding:
    where: str
    kind: str            # countless / count-wrong / tail-lost / dead-path / rerun-dead / notice-dropped
    severity: str        # high / medium / low
    detail: str
    refs: List[str] = field(default_factory=list)

    def as_dict(self) -> Dict[str, Any]:
        return {
            "where": self.where, "kind": self.kind, "severity": self.severity,
            "detail": self.detail, **({"refs": self.refs} if self.refs else {}),
        }


def _has_number(text: str) -> bool:
    return bool(_DIGIT.search(text))


def check_result(res: Result, agent_tools: List[str]) -> List[Finding]:
    """审一条被截断的工具结果。"""
    out: List[Finding] = []
    if not res.truncated:
        return out

    # 1. 数量：通知里一个数字都没有，模型无从判断丢了什么。
    # "showing 50 of 312" 比 "truncated" 强，因为模型会拿那个数去答。
    if not _has_number(res.notice):
        out.append(Finding(
            where=res.id, kind="countless", severity="high",
            detail="%s: truncated result notice has no number — the model cannot tell "
                   "how much is missing, so it may treat the part as the whole" % res.tool,
            refs=["https://theowf.org/viewtopic.php?t=2950"],
        ))

    # 2. 数量对不上：通知自称的缺失行数与实际不符。
    # 最阴的一种是 JSON 信封把换行写成两字节 \n，数行数时数成了 1（hermes 那例 2000→1）。
    if res.claimed_missing_lines is not None and res.full_lines is not None and res.shown_lines is not None:
        actual = res.full_lines - res.shown_lines
        if res.claimed_missing_lines != actual:
            hint = ""
            if res.claimed_missing_lines <= 1 and actual > 10:
                hint = ("; claimed 1 while %d lines are missing — classic escaped-\\n "
                        "count on a JSON envelope, newlines written as two characters" % actual)
            out.append(Finding(
                where=res.id, kind="count-wrong", severity="high",
                detail="%s: notice claims %d missing line(s), actual is %d%s" % (
                    res.tool, res.claimed_missing_lines, actual, hint),
                refs=["https://hermes-agent-lab.com/zh/blog/hermes-unread-tool-round-pressure-pass"],
            ))

    # 3. 只留头不留尾：错误、总数、退出码都在尾上（openclaw #206880）。
    if res.kept == "head":
        out.append(Finding(
            where=res.id, kind="tail-lost", severity="high",
            detail="%s: truncation kept only the head; the tail (errors, totals, exit status) "
                   "is gone and there is no path to recover it" % res.tool,
            refs=["https://github.com/openclaw/openclaw/pull/206880"],
        ))

    # 4. 给了恢复路径，但接收方根本没有能打开它的工具 → 反复重读同一段（oh-my-pi #22175）。
    if res.recovery_path:
        readable = [t for t in agent_tools if t.lower() in _READ_TOOLS]
        if not readable:
            out.append(Finding(
                where=res.id, kind="dead-path", severity="high",
                detail="%s: notice points to %s for the full output, but the receiving agent "
                       "has no file-reading tool (available: %s) — it can only re-run the same "
                       "call and get truncated again" % (
                           res.tool, res.recovery_path, ", ".join(agent_tools) or "none"),
                refs=["https://github.com/can1357/oh-my-pi/issues/22175"],
            ))

    # 5. 建议"用更窄的参数重跑"，但工具没有分页 / limit 可调 → 死建议。
    if res.advises_rerun and not res.narrowable:
        out.append(Finding(
            where=res.id, kind="rerun-dead", severity="medium",
            detail="%s: notice advises rerunning with narrower arguments, but the tool has no "
                   "pagination or limit parameter to narrow with" % res.tool,
            refs=["https://github.com/openclaw/openclaw/pull/206880"],
        ))

    return out


def check_hop(hop: Hop, t: Transcript) -> List[Finding]:
    """审下一跳：它引用了被截断的结果，却没把截断这件事传下去。"""
    out: List[Finding] = []
    cut_refs = [r for r in hop.refs if r in t.result_ids]
    if not cut_refs:
        return out
    if _SURVIVAL.search(hop.text):
        return out
    if len(cut_refs) > 1:
        out.append(Finding(
            where=hop.id, kind="notice-dropped", severity="high",
            detail="%s: merges %d truncated results (%s) but carries no truncation marker — "
                   "both notices are lost at the merge" % (
                       hop.kind, len(cut_refs), ", ".join(cut_refs)),
            refs=["https://theowf.org/viewtopic.php?t=2950"],
        ))
    else:
        out.append(Finding(
            where=hop.id, kind="notice-dropped", severity="medium",
            detail="%s: references truncated result %s but drops the truncation marker; "
                   "downstream readers will see a clean-looking result" % (
                       hop.kind, cut_refs[0]),
            refs=["https://theowf.org/viewtopic.php?t=2950"],
        ))
    return out


def audit(t: Transcript) -> List[Finding]:
    out: List[Finding] = []
    for res in t.results:
        out.extend(check_result(res, t.agent_tools))
    for hop in t.hops:
        out.extend(check_hop(hop, t))
    order = {"high": 0, "medium": 1, "low": 2}
    out.sort(key=lambda f: (order.get(f.severity, 9), f.where, f.kind))
    return out
