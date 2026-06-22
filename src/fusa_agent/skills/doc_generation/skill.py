"""文档生成技能：把 work-product YAML 渲染为 MD/DOCX/XLSX（含 UML 图）。"""
from __future__ import annotations

from pathlib import Path
from typing import Any

from ..base import Skill, SkillResult, TraceLink
from . import runner


class DocGenerationSkill(Skill):
    name = "doc_generation"
    description = "将功能安全工作成果（YAML 单一真源）渲染为 MD/DOCX/XLSX 文档"

    def run(self, request: dict[str, Any]) -> SkillResult:
        input_yaml = request.get("input_yaml")
        if not input_yaml:
            return SkillResult(self.name, ok=False, message="缺少 input_yaml")

        formats = request.get("formats", ("md", "docx", "xlsx"))
        try:
            out = runner.render(
                input_yaml,
                formats=formats,
                out_dir=self.out_dir,
                flat=bool(request.get("flat", False)),
            )
        except Exception as exc:  # noqa: BLE001
            return SkillResult(self.name, ok=False, message=f"渲染失败：{exc}")

        doc_id = Path(input_yaml).stem
        produced = sorted((out / doc_id).glob("*")) if (out / doc_id).exists() else sorted(out.glob(f"{doc_id}*"))
        return SkillResult(
            self.name,
            ok=True,
            outputs=[p for p in produced if p.is_file()],
            traces=[TraceLink(output_ref=doc_id, note="source: work-product YAML")],
            message=f"已渲染 {doc_id} -> {out}",
        )
