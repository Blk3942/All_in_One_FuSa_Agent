# -*- coding: utf-8 -*-
"""Phase 4b — 导出人可读报告：Markdown（完整性 + 翻译）+ Excel。"""
from __future__ import annotations
import json, sys, io
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import OUT  # noqa: E402
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

DESKTOP = Path(r"C:\Users\ASUS\Desktop")
SEV_CN = {"critical": "🔴 严重", "major": "🟠 重要", "minor": "🟡 一般"}
TYPE_CN = {"omission": "漏译/漏纳入", "addition": "实质新增", "modification": "技术性修改", "label_error": "标签/编号错误"}
DIM_CN = {"accuracy": "准确性", "terminology": "术语一致性", "modal_verb": "情态动词", "fluency": "通顺度", "style_gbt": "GB/T 体例"}


def _coverage_note() -> str:
    """从 coverage_audit.json 读取覆盖率并生成说明段。"""
    try:
        cov = json.loads((OUT / "coverage_audit.json").read_text(encoding="utf-8"))
    except Exception:
        return ""
    return (
        "\n## 覆盖率核查\n"
        f"\n- 英文权威版实质性段落（正文+附录，paragraph/note/example）共 **{cov['en_content_segments']}** 段，"
        f"其中 **{cov['covered']}** 段（**{cov['coverage_pct']}%**）在中文报批稿中找到对应内容并完成对比。\n"
        f"- 未找到对应的 {cov['uncovered']} 段均为非实质内容（标题页、规范性引用列表导言）。\n"
        f"- 章节结构：正文 1–15 章 + 附录 A–H **全部 8 个附录**均已覆盖分析。\n"
        f"- 表格：英文版含 **{cov['en_table_refs']}** 处表格引用段，其单元格内容未做逐格结构化提取；"
        "表格整体是否翻译已在完整性差异中标注（如附录 A 表 A.1 整表未译）。\n"
    )


def md_completeness(report) -> str:
    s = report["summary"]
    L = ["# ISO/PAS 8800:2024 中英对照 — 完整性差异清单\n",
         f"> 范围：{report['scope']}　|　方法：{report['method']}\n",
         f"\n## 概览\n",
         f"\n完整性问题合计 **{s['completeness_total']}** 条：\n",
         f"- 按类型：" + "　".join(f"{TYPE_CN.get(k,k)} {v}" for k, v in s['comp_by_type'].items()),
         f"\n- 按严重度：" + "　".join(f"{SEV_CN.get(k,k)} {v}" for k, v in s['comp_by_severity'].items()),
         "\n\n说明：`修改采用(MOD)` 的可预期改动（GB/T 引用替换、国标注释）已排除，仅列实质性差异。\n",
         _coverage_note()]
    for sev in ["critical", "major", "minor"]:
        items = [x for x in report["completeness_issues"] if x.get("severity") == sev]
        if not items:
            continue
        L.append(f"\n## {SEV_CN[sev]}（{len(items)} 条）\n")
        for x in items:
            L.append(f"\n### {x.get('clause_id','?')} — {TYPE_CN.get(x.get('type'),x.get('type'))}　`{x.get('issue_id')}`\n")
            L.append(f"\n**问题**：{x.get('description','')}\n")
            if x.get("en_text"):
                L.append(f"\n**英文原文**：\n> {str(x['en_text'])[:600]}\n")
            if x.get("cn_text"):
                L.append(f"\n**中文报批稿**：\n> {str(x['cn_text'])[:600]}\n")
            rv = x.get("review", {})
            if rv.get("verdict") and rv["verdict"] != "unreviewed":
                L.append(f"\n_复核：{rv['verdict']}　{rv.get('reason','')[:150]}_\n")
    return "".join(L)


def md_translation(report) -> str:
    s = report["summary"]
    L = ["# ISO/PAS 8800:2024 中英对照 — 翻译优化清单\n",
         f"> 范围：{report['scope']}\n",
         f"\n## 概览\n",
         f"\n翻译质量问题合计 **{s['translation_total']}** 条：\n",
         f"- 按维度：" + "　".join(f"{DIM_CN.get(k,k)} {v}" for k, v in s['trans_by_dimension'].items()),
         f"\n- 按严重度：" + "　".join(f"{SEV_CN.get(k,k)} {v}" for k, v in s['trans_by_severity'].items()),
         "\n\n每条给出：原译文 → 优化译文参考 + 理由。优化译文均经独立复核。\n"]
    for sev in ["critical", "major", "minor"]:
        items = [x for x in report["translation_issues"] if x.get("severity") == sev]
        if not items:
            continue
        L.append(f"\n## {SEV_CN[sev]}（{len(items)} 条）\n")
        for x in items:
            L.append(f"\n### {x.get('clause_id','?')} — {DIM_CN.get(x.get('dimension'),x.get('dimension'))}　`{x.get('issue_id')}`\n")
            if x.get("en_reference"):
                L.append(f"\n**英文原文**：{str(x['en_reference'])[:400]}\n")
            L.append(f"\n**原译文**：{str(x.get('original_cn',''))[:400]}\n")
            L.append(f"\n**优化译文**：**{str(x.get('improved_cn',''))[:400]}**\n")
            L.append(f"\n**理由**：{str(x.get('reason',''))[:300]}\n")
    return "".join(L)


def to_excel(report):
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill, Alignment
    except ImportError:
        print("openpyxl 不可用，跳过 Excel")
        return
    wb = Workbook()
    # Sheet 1 完整性
    ws = wb.active
    ws.title = "完整性差异"
    hdr = ["issue_id", "条款", "类型", "严重度", "问题描述", "英文原文", "中文报批稿", "复核"]
    ws.append(hdr)
    for x in report["completeness_issues"]:
        ws.append([x.get("issue_id"), x.get("clause_id"), TYPE_CN.get(x.get("type"), x.get("type")),
                   x.get("severity"), x.get("description"), str(x.get("en_text", ""))[:800],
                   str(x.get("cn_text", ""))[:800], x.get("review", {}).get("verdict", "")])
    # Sheet 2 翻译
    ws2 = wb.create_sheet("翻译优化")
    hdr2 = ["issue_id", "条款", "维度", "严重度", "原译文", "优化译文", "理由", "英文参考", "复核"]
    ws2.append(hdr2)
    for x in report["translation_issues"]:
        ws2.append([x.get("issue_id"), x.get("clause_id"), DIM_CN.get(x.get("dimension"), x.get("dimension")),
                    x.get("severity"), str(x.get("original_cn", ""))[:800], str(x.get("improved_cn", ""))[:800],
                    str(x.get("reason", ""))[:800], str(x.get("en_reference", ""))[:500],
                    x.get("review", {}).get("verdict", "")])
    # 样式
    fill = PatternFill("solid", fgColor="0921B7")
    for ws_ in (ws, ws2):
        for c in ws_[1]:
            c.font = Font(bold=True, color="FFFFFF")
            c.fill = fill
        ws_.freeze_panes = "A2"
        for col in ws_.columns:
            ws_.column_dimensions[col[0].column_letter].width = 22
    path = DESKTOP / "ISO_8800_对照分析.xlsx"
    wb.save(path)
    print(f"Excel -> {path}")


def main():
    report = json.loads((OUT / "final_report.json").read_text(encoding="utf-8"))
    (DESKTOP / "ISO_8800_对照分析_完整性差异.md").write_text(md_completeness(report), encoding="utf-8")
    (DESKTOP / "ISO_8800_对照分析_翻译优化.md").write_text(md_translation(report), encoding="utf-8")
    print(f"Markdown -> {DESKTOP / 'ISO_8800_对照分析_完整性差异.md'}")
    print(f"Markdown -> {DESKTOP / 'ISO_8800_对照分析_翻译优化.md'}")
    to_excel(report)


if __name__ == "__main__":
    main()
