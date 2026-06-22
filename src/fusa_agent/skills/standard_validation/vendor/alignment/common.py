# -*- coding: utf-8 -*-
"""ISO/PAS 8800 中英对照分析 —— 公共工具。

约定：
  - EN 权威版：ISO PAS 8800-2024.pdf（184 页）
  - CN 报批稿：《道路车辆 人工智能...》_20260608.pdf（307 页，英中逐段对照、带行号）
"""
from __future__ import annotations
import re
from pathlib import Path

DESKTOP = Path(r"C:\Users\ASUS\Desktop\StandardRef\ISO_8800_CN&EN")
EN_PDF = DESKTOP / "ISO PAS 8800-2024.pdf"
CN_PDF = DESKTOP / "《道路车辆 人工智能功能安全和预期功能安全》_20260608.pdf"

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "data" / "8800_alignment"

CJK_RE = re.compile(r"[一-鿿　-〿＀-￯]")


def has_cjk(s: str) -> bool:
    """是否包含中日韩字符或中文标点。"""
    return bool(CJK_RE.search(s))


def cjk_ratio(s: str) -> float:
    s = s.strip()
    if not s:
        return 0.0
    cjk = sum(1 for c in s if "一" <= c <= "鿿")
    return cjk / len(s)


# 章节号锚点：3 / 5.2 / 9.3.1 / 15.6 / A.1 / Table 9-1 等
CLAUSE_NUM_RE = re.compile(r"^(\d{1,2}(?:\.\d{1,3}){0,3})\b")
APPENDIX_NUM_RE = re.compile(r"^([A-H](?:\.\d{1,3}){0,3})\b")
# 列表项前缀：a) b) — - •
LIST_PREFIX_RE = re.compile(r"^(?:[a-z]\)|[—\-••]|\([a-z0-9]+\)|\d+\))\s*")
# 行号列（纯数字，最左侧）
LINENO_RE = re.compile(r"^[\d\s]+$")


def clause_sort_key(cid: str):
    """把条款号转成可排序的元组，附录排在数字之后。"""
    m = re.match(r"^([A-H])\.?(.*)$", cid)
    if m and m.group(1) in "ABCDEFGH":
        prefix = (1, ord(m.group(1)))
        rest = m.group(2)
    else:
        prefix = (0, 0)
        rest = cid
    parts = []
    for p in re.split(r"[.\-]", rest):
        parts.append(int(p) if p.isdigit() else 0)
    return (prefix, tuple(parts))
