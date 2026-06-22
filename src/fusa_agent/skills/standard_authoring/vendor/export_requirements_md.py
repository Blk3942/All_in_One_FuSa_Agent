"""将知识库中的需求条款导出为 Markdown。

用法::

    python scripts/export_requirements_md.py [part] [输出路径]

    part 可为：
      - ISO 26262: 2 / 3 / 4 / 6
      - ISO PAS 8800: 8800
      - ISO/IEC TS 22440-1: 22440-1
      - ISO/IEC 5259: 5259-2 / 5259-3 / 5259-4 / 5259-5
      - all（导出全部 part 到桌面）

    默认 part=2，默认输出到当前用户桌面：<Desktop>/<标准号>_<版本>_需求条款.md
"""
from __future__ import annotations

import json
import re
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from fusa_standard_tool.domain import StandardKnowledgeBase, load_knowledge_base  # noqa: E402
from fusa_standard_tool.domain.models import Requirement  # noqa: E402

DATA_DIR = ROOT / "data" / "standards"

# part 号 -> 数据文件（仅收录含需求条款的 part）
PART_FILES = {
    # ISO 26262 series
    "2": DATA_DIR / "iso_26262-2_2018.json",
    "3": DATA_DIR / "iso_26262-3_2018.json",
    "4": DATA_DIR / "iso_26262-4_2018.json",
    "6": DATA_DIR / "iso_26262-6_2018.json",
    # ISO PAS 8800
    "8800": DATA_DIR / "iso_pas_8800_2024.json",
    # ISO/IEC TS 22440-1
    "22440-1": DATA_DIR / "iso_iec_ts_22440-1_2025.json",
    # ISO/IEC 5259 series
    "5259-2": DATA_DIR / "iso_iec_5259-2_2024.json",
    "5259-3": DATA_DIR / "iso_iec_5259-3_2024.json",
    "5259-4": DATA_DIR / "iso_iec_5259-4_2024.json",
    "5259-5": DATA_DIR / "iso_iec_5259-5_2025.json",
}

STATEMENT_TYPE_ZH = {
    "requirement": "要求",
    "recommendation": "推荐",
    "permission": "许可",
    "capability": "能力",
    "note": "注",
    "example": "示例",
    "definition": "定义",
    "rationale": "理由",
}


def _natural_key(text: str) -> list[object]:
    """自然排序键：6.4.12.2 排在 6.4.12.10 之前。"""
    return [int(tok) if tok.isdigit() else tok for tok in re.split(r"(\d+)", text)]


def _render_requirement(req: Requirement) -> str:
    lines: list[str] = []
    type_zh = STATEMENT_TYPE_ZH.get(req.statement_type.value, req.statement_type.value)
    lines.append(f"#### {req.source.clause_id} — {type_zh}（{req.modal_verb.value}）")
    lines.append("")

    asil = ", ".join(req.applicability.asil) if req.applicability.asil else "未限定"
    meta = [f"**适用 ASIL**：{asil}"]
    if req.applicability.object_type:
        meta.append(f"**对象**：{req.applicability.object_type}")
    lines.append(" ｜ ".join(meta))
    lines.append("")

    lines.append(f"> {req.text}")
    lines.append("")

    if req.references:
        refs = ", ".join(f"`{r}`" for r in req.references)
        lines.append(f"**引用**：{refs}")
        lines.append("")
    if req.terms_used:
        terms = ", ".join(req.terms_used)
        lines.append(f"**涉及术语**：{terms}")
        lines.append("")
    return "\n".join(lines)


def build_markdown(
    kb: StandardKnowledgeBase, *, standard: str, edition: str, title: str
) -> str:
    reqs = sorted(
        kb.requirements.all(), key=lambda r: _natural_key(r.source.clause_id)
    )

    # 两级分组：顶级条款 -> 包含需求的直接小标题（clause_path 末项）。
    groups: dict[str, dict[str, list[Requirement]]] = {}
    for req in reqs:
        path = req.source.clause_path or ["其它"]
        top = path[0]
        sub = path[-1]
        groups.setdefault(top, {}).setdefault(sub, []).append(req)

    counts = {"requirement": 0, "recommendation": 0, "permission": 0}
    for req in reqs:
        counts[req.statement_type.value] = counts.get(req.statement_type.value, 0) + 1

    out: list[str] = []
    out.append(f"# {standard}:{edition} 需求条款")
    out.append("")
    if title:
        out.append(title)
        out.append("")
    out.append(
        f"> 导出时间：{datetime.now():%Y-%m-%d %H:%M}　|　共 {len(reqs)} 条"
        f"（要求 {counts.get('requirement', 0)} ｜ 推荐 {counts.get('recommendation', 0)}"
        f" ｜ 许可 {counts.get('permission', 0)}）"
    )
    out.append(">")
    out.append(
        "> 说明：条文为面向内部索引的凝练改写（paraphrase），非 ISO 原文逐字内容；"
        f"权威措辞以官方 {standard}:{edition} 为准。"
    )
    out.append("")

    for top in sorted(groups, key=_natural_key):
        out.append(f"## {top}")
        out.append("")
        sub_groups = groups[top]
        for sub in sorted(sub_groups, key=_natural_key):
            if sub != top:
                out.append(f"### {sub}")
                out.append("")
            for req in sub_groups[sub]:
                out.append(_render_requirement(req))
    return "\n".join(out).rstrip() + "\n"


def _meta(path: Path) -> tuple[str, str, str]:
    """从数据文件读取 standard、edition 与 title。"""
    data = json.loads(path.read_text(encoding="utf-8"))
    return (
        data.get("standard", path.stem),
        str(data.get("edition", "")),
        data.get("title", ""),
    )


def export_part(part: str, target: Path | None = None) -> Path:
    path = PART_FILES[part]
    standard, edition, title = _meta(path)
    kb = load_knowledge_base(path)
    markdown = build_markdown(kb, standard=standard, edition=edition, title=title)
    if target is None:
        safe = standard.replace(" ", "_").replace("/", "_")
        target = Path.home() / "Desktop" / f"{safe}_{edition}_需求条款.md"
    target.write_text(markdown, encoding="utf-8")
    print(f"[{standard}] 已导出 {len(kb.requirements)} 条需求条款 -> {target}")
    return target


def main() -> None:
    args = sys.argv[1:]
    part = args[0] if args else "2"

    if part == "all":
        for p in PART_FILES:
            export_part(p)
        return

    if part not in PART_FILES:
        raise SystemExit(
            f"未知 part：{part}；可选 {', '.join(PART_FILES)} 或 all"
        )

    target = Path(args[1]) if len(args) > 1 else None
    export_part(part, target)


if __name__ == "__main__":
    main()
