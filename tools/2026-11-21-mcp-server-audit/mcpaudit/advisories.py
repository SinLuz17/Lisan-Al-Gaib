"""advisory 快照：2026-11-21 手工整理，每条带来源；11-23 补四条 11-19 到 11-20 披露的；11-30 补 11-25 与 11-27 披露的两条；12-05 的 v2.7.0 又一口气修了 32 条。

12-18 的复审把发布批次往上挪了两级：12-11 的 v2.8.0 与 12-18 的 v2.9.0 又挪了修复线，
其中 v2.8.0 还把 mcp-server-git 对恶意仓库的加固整个删了——威胁模型变了，不是修好，见下面 git 那条 note。
单条披露仍按原来的范围匹配。发布批次单独记成 release floor：一个包低于该批次的修复版本就报一条合并发现，
不然一次 20 条 git advisory 会把配置扫描的报告刷成一堵墙。两种历法混在一个生态里是常态，范围照旧逐条声明。
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from .versions import affected as _ver_affected

ADVISORIES: List[Dict[str, Any]] = []
RELEASE_BUNDLES: List[Dict[str, Any]] = []
ALL_ENTRIES: List[Dict[str, Any]] = ADVISORIES + RELEASE_BUNDLES
