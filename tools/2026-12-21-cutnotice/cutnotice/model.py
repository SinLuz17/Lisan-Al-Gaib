"""把 transcript 读成规范化事件。

输入是 JSON：{"agent_tools": [...], "events": [...]}。
event 有两种：kind=tool_result（模型看到的工具结果）与 kind=hop（summary / handoff / 下一步）。

字段缺失一律按"不知道"处理，不猜。审计只对写明的事实下结论。
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class Result:
    id: str
    tool: str
    truncated: bool
    full_bytes: Optional[int] = None
    shown_bytes: Optional[int] = None
    full_lines: Optional[int] = None
    shown_lines: Optional[int] = None
    claimed_missing_lines: Optional[int] = None
    notice: str = ""
    kept: str = "unknown"            # head / head+tail / full / unknown
    recovery_path: Optional[str] = None
    advises_rerun: bool = False
    narrowable: bool = True
    # 来源链接，审计发现里会带上，方便回看是哪个案例的形状
    refs: List[str] = field(default_factory=list)


@dataclass
class Hop:
    id: str
    kind: str                        # summary / handoff / final / 其它自定义
    text: str
    refs: List[str] = field(default_factory=list)


@dataclass
class Transcript:
    agent_tools: List[str]
    results: List[Result]
    hops: List[Hop]

    @property
    def result_ids(self) -> set:
        return {r.id for r in self.results}


def _as_int(v: Any) -> Optional[int]:
    if isinstance(v, bool):
        return None
    if isinstance(v, int):
        return v
    if isinstance(v, str) and v.strip().lstrip("-").isdigit():
        return int(v.strip())
    return None


def load(data: Dict[str, Any]) -> Transcript:
    if not isinstance(data, dict):
        raise ValueError("transcript root must be a JSON object")
    events = data.get("events")
    if not isinstance(events, list):
        raise ValueError("transcript needs an 'events' list")
    agent_tools = [str(t) for t in (data.get("agent_tools") or [])]
    results: List[Result] = []
    hops: List[Hop] = []
    for i, ev in enumerate(events):
        if not isinstance(ev, dict):
            raise ValueError("event %d is not an object" % i)
        kind = str(ev.get("kind") or "tool_result")
        eid = str(ev.get("id") or "event-%d" % i)
        if kind == "tool_result":
            results.append(Result(
                id=eid,
                tool=str(ev.get("tool") or "?"),
                truncated=bool(ev.get("truncated", False)),
                full_bytes=_as_int(ev.get("full_bytes")),
                shown_bytes=_as_int(ev.get("shown_bytes")),
                full_lines=_as_int(ev.get("full_lines")),
                shown_lines=_as_int(ev.get("shown_lines")),
                claimed_missing_lines=_as_int(ev.get("claimed_missing_lines")),
                notice=str(ev.get("notice") or ""),
                kept=str(ev.get("kept") or "unknown"),
                recovery_path=(str(ev["recovery_path"]) if ev.get("recovery_path") else None),
                advises_rerun=bool(ev.get("advises_rerun", False)),
                narrowable=bool(ev.get("narrowable", True)),
                refs=[str(r) for r in (ev.get("refs") or [])],
            ))
        else:
            hops.append(Hop(
                id=eid,
                kind=kind,
                text=str(ev.get("text") or ""),
                refs=[str(r) for r in (ev.get("refs") or [])],
            ))
    return Transcript(agent_tools=agent_tools, results=results, hops=hops)


def load_path(path: str) -> Transcript:
    with open(path, "r", encoding="utf-8") as fh:
        return load(json.load(fh))
