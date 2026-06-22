# -*- coding: utf-8 -*-
"""生成 Safety Plan 格式检查 + 技术检查 Excel（中英双语）→ 桌面。
依据: ISO/PAS 8800:2024, ISO 26262-2:2018, ASPICE 4.0
"""
from pathlib import Path

DESKTOP = Path(r"C:\Users\ASUS\Desktop")

# ── 格式检查 ────────────────────────────────────────────────────────────────
FORMAT_CHECKS = [
    # (编号, 中文检查项, EN Check Item, 参考依据, ASIL, 严重度)
    ("F-01",
     "文档标题页包含：项目名称、文档编号、版本号、作者、审核人、批准人",
     "Title page shall include: project name, document ID, version, author, reviewer, approver",
     "ISO 26262-2:2018 §6.4.6.5; ISO/PAS 8800:2024 §7.3.4",
     "A/B/C/D", "Critical"),
    ("F-02",
     "文档变更历史完整，每次版本变更均有日期、版本号、变更描述和责任人",
     "Change history is complete with date, version, change description and responsible person for each revision",
     "ISO 26262-2:2018 §6.4.6; ASPICE MAN.3",
     "A/B/C/D", "Critical"),
    ("F-03",
     "文档范围章节明确定义了 Safety Plan 所适用的 item/element，包括 ASIL 等级",
     "Scope section explicitly defines the item/element covered by the Safety Plan, including ASIL rating",
     "ISO 26262-2:2018 §6.4.6.5; ISO/PAS 8800:2024 §7.2",
     "A/B/C/D", "Critical"),
    ("F-04",
     "文档包含术语与缩略语定义列表（或引用），AI 相关术语按 ISO/PAS 8800:2024 Clause 3 使用",
     "Document contains a glossary/abbreviations list (or reference); AI-related terms follow ISO/PAS 8800:2024 Clause 3",
     "ISO/PAS 8800:2024 §3; ISO 26262-1:2018 §3",
     "A/B/C/D", "Major"),
    ("F-05",
     "所有章节编号与目录一致，无缺失章节",
     "All section numbers are consistent with the table of contents; no missing sections",
     "ISO 26262-2:2018 §6.4.6.5",
     "A/B/C/D", "Major"),
    ("F-06",
     "文档中所有交叉引用（内部及外部标准条款）均有效且可追溯",
     "All cross-references (internal and to external standard clauses) are valid and traceable",
     "ISO 26262-2:2018 §6.4.6.5; ISO/PAS 8800:2024 §5.2",
     "A/B/C/D", "Major"),
    ("F-07",
     "安全计划与其引用的上游工作产品（Item Definition、HARA 等）版本一致",
     "Safety Plan version is consistent with referenced upstream work products (Item Definition, HARA, etc.)",
     "ISO 26262-2:2018 §6.4.6.5; ASPICE SUP.8",
     "A/B/C/D", "Major"),
    ("F-08",
     "表格和图形均有编号及标题，图注语言与文档语言一致",
     "All tables and figures have sequential numbers and captions; annotation language matches document language",
     "ISO 26262-8:2018 §10",
     "A/B/C/D", "Minor"),
    ("F-09",
     "文档中 ISO 26262 与 ISO/PAS 8800 的条款引用格式规范（如：ISO 26262-2:2018 §6.4.6.5）",
     "Standard clause citations follow a consistent format (e.g. ISO 26262-2:2018 §6.4.6.5)",
     "ISO 26262-2:2018; ISO/PAS 8800:2024",
     "A/B/C/D", "Minor"),
    ("F-10",
     "如有裁剪（tailoring），裁剪声明位于独立章节，格式符合 ISO 26262-2 §6.4.5 要求",
     "If tailoring is applied, tailoring statements reside in a dedicated section formatted per ISO 26262-2 §6.4.5",
     "ISO 26262-2:2018 §6.4.5",
     "A/B/C/D", "Major"),
    ("F-11",
     "文档配置状态（草稿/已批准/已废止）在标题页或页眉明确标注",
     "Document configuration status (Draft/Approved/Obsolete) is clearly marked on title page or header",
     "ASPICE SUP.8; ISO 26262-2:2018 §6.4.6",
     "A/B/C/D", "Major"),
    ("F-12",
     "AI 安全活动章节（如有）在目录中单独列出，不与功能安全活动混淆",
     "AI safety activity sections (if present) are listed separately in the TOC and not conflated with functional safety activities",
     "ISO/PAS 8800:2024 §7.3.4(f)",
     "A/B/C/D", "Minor"),
]

# ── 技术检查 ────────────────────────────────────────────────────────────────
TECH_CHECKS = [
    # ── 基础管理要素 (ISO 26262-2 §6) ──
    ("T-01",
     "任命了安全经理（Safety Manager），其职责与权限在 Safety Plan 中明确说明",
     "A Safety Manager is appointed; responsibilities and authority are explicitly stated in the Safety Plan",
     "ISO 26262-2:2018 §6.4.2.1/6.4.2.2",
     "A/B/C/D", "Critical"),
    ("T-02",
     "Safety Plan 包含对 item 层级影响分析（Impact Analysis）的结果引用，确认开发分类（新开发/修改/沿用）",
     "Safety Plan references the result of item-level impact analysis and confirms development classification (new/modified/reuse)",
     "ISO 26262-2:2018 §6.4.3.1/6.4.3.2/6.4.3.3",
     "A/B/C/D", "Critical"),
    ("T-03",
     "Safety Plan 涵盖整个安全生命周期各阶段的安全活动（概念、系统、硬件、软件、生产、运行、停用）",
     "Safety Plan covers safety activities across all safety lifecycle phases (concept, system, HW, SW, production, operation, decommissioning)",
     "ISO 26262-2:2018 §6.4.6.5",
     "A/B/C/D", "Critical"),
    ("T-04",
     "Safety Plan 明确规定了确认措施计划（Confirmation Measures），包括确认评审、功能安全审核和功能安全评估的时间节点与独立性级别",
     "Safety Plan specifies Confirmation Measures plan including scheduled confirmation reviews, functional safety audit and assessment with independence levels",
     "ISO 26262-2:2018 §6.4.9; Table 1",
     "B/C/D", "Critical"),
    ("T-05",
     "Safety Plan 包含裁剪声明（如适用），并为每项裁剪提供合理性论证",
     "Safety Plan includes tailoring statements (if applicable) with a rationale demonstrating each tailoring is appropriate",
     "ISO 26262-2:2018 §6.4.5.1",
     "A/B/C/D", "Major"),
    ("T-06",
     "Safety Plan 包含 Safety Case 的开发计划（工作产品清单、里程碑、进展更新机制）",
     "Safety Plan includes a development plan for the Safety Case (list of work products, milestones, update mechanism)",
     "ISO 26262-2:2018 §6.4.8.1/6.4.8.2",
     "A/B/C/D", "Major"),
    ("T-07",
     "Safety Plan 定义了安全异常（Safety Anomaly）的管理流程，含升级路径",
     "Safety Plan defines a safety anomaly management process including escalation path",
     "ISO 26262-2:2018 §5.4.3.1-5.4.3.5",
     "A/B/C/D", "Major"),
    ("T-08",
     "Safety Plan 列出了所有适用的工作产品（Work Products），包含 ISO 26262-2 Table 1 要求的条目",
     "Safety Plan lists all applicable work products including entries required by ISO 26262-2 Table 1",
     "ISO 26262-2:2018 §6.4.6.5; Table 1",
     "A/B/C/D", "Critical"),
    ("T-09",
     "各阶段安全活动有明确的输入/输出工作产品、责任角色和进度里程碑",
     "Each safety activity has clearly defined input/output work products, responsible roles and schedule milestones",
     "ISO 26262-2:2018 §6.4.6.5; ASPICE MAN.3",
     "A/B/C/D", "Major"),
    ("T-10",
     "Safety Plan 说明了能力管理（Competence Management）措施，确保安全活动人员具备所需资质",
     "Safety Plan describes competence management measures ensuring personnel performing safety activities have required qualifications",
     "ISO 26262-2:2018 §5.4.4.1",
     "A/B/C/D", "Major"),
    # ── AI 安全扩展 (ISO/PAS 8800 §7) ──
    ("T-11",
     "Safety Plan 扩展了 AI 安全生命周期，覆盖 ISO/PAS 8800:2024 §7.3.4(a)–(g) 要求的所有 AI 安全管理活动",
     "Safety Plan extends to the AI safety lifecycle covering all AI safety management activities per ISO/PAS 8800:2024 §7.3.4(a)–(g)",
     "ISO/PAS 8800:2024 §7.3.4",
     "A/B/C/D", "Critical"),
    ("T-12",
     "Safety Plan 定义了 AI 安全生命周期（AI Safety Lifecycle），并与包含系统的 ISO 26262 安全生命周期协调",
     "Safety Plan defines the AI Safety Lifecycle and coordinates it with the ISO 26262 safety lifecycle of the encompassing system",
     "ISO/PAS 8800:2024 §7.3.1/7.3.3",
     "A/B/C/D", "Critical"),
    ("T-13",
     "Safety Plan 为每个 AI 安全生命周期阶段定义了工作产品，支持安全保证论证（Assurance Argument）",
     "Safety Plan defines work products for each AI safety lifecycle phase to support the assurance argument",
     "ISO/PAS 8800:2024 §7.3.2",
     "A/B/C/D", "Critical"),
    ("T-14",
     "Safety Plan 包含 AI 安全需求派生活动的计划（Clause 9），含输入空间精化和可追溯性要求",
     "Safety Plan includes plan for AI safety requirements derivation activities (Clause 9), including input space refinement and traceability",
     "ISO/PAS 8800:2024 §9.3.1/9.3.2",
     "A/B/C/D", "Major"),
    ("T-15",
     "Safety Plan 包含数据集生命周期计划（Dataset Lifecycle），含数据采集、安全分析、验证和维护活动",
     "Safety Plan includes a dataset lifecycle plan covering data collection, safety analysis, verification and maintenance",
     "ISO/PAS 8800:2024 §11.3.1/11.3.3",
     "A/B/C/D", "Major"),
    ("T-16",
     "Safety Plan 规划了 AI 系统架构及开发措施选择活动（Clause 10），明确架构/开发措施的有效性论证要求",
     "Safety Plan plans for AI technology and architectural/development measure selection activities (Clause 10), including justification of measure effectiveness",
     "ISO/PAS 8800:2024 §10.3.1/10.3.5",
     "A/B/C/D", "Major"),
    ("T-17",
     "Safety Plan 包含 AI 系统 V&V 计划（Clause 12），含组件级测试、集成验证和系统安全确认",
     "Safety Plan includes AI system V&V plan (Clause 12) covering component testing, integration verification and system safety validation",
     "ISO/PAS 8800:2024 §12.3.1/12.3.7/12.3.8",
     "A/B/C/D", "Critical"),
    ("T-18",
     "Safety Plan 包含 AI 安全分析计划（Clause 13），规划识别 AI 错误根因及防止/缓解措施",
     "Safety Plan includes an AI safety analysis plan (Clause 13) for identifying AI error root causes and prevention/mitigation measures",
     "ISO/PAS 8800:2024 §13.3.1/13.3.4",
     "A/B/C/D", "Major"),
    ("T-19",
     "Safety Plan 规划了运行期 AI 安全措施（Clause 14），含现场事件监控、反措执行和有效性评估",
     "Safety Plan plans for AI safety measures during operation (Clause 14) including field event monitoring, countermeasure execution and effectiveness evaluation",
     "ISO/PAS 8800:2024 §14.3.1/14.3.3/14.3.5",
     "A/B/C/D", "Major"),
    ("T-20",
     "Safety Plan 包含 AI 开发框架与工具置信度评估计划（Clause 15），识别工具误用的潜在错误源",
     "Safety Plan includes a confidence evaluation plan for AI development frameworks and tools (Clause 15) identifying potential error sources from tool misuse",
     "ISO/PAS 8800:2024 §15.3.1/15.3.2",
     "A/B/C/D", "Major"),
    ("T-21",
     "Safety Plan 为 AI 安全工作产品规定了确认措施及独立性等级，参照 ISO/PAS 8800:2024 Table 7-1",
     "Safety Plan specifies confirmation measures and independence levels for AI safety work products per ISO/PAS 8800:2024 Table 7-1",
     "ISO/PAS 8800:2024 Table 7-1; §7.3.4(e)",
     "A/B/C/D", "Critical"),
    ("T-22",
     "Safety Plan 计划了安全保证论证（Assurance Argument）的开发，含论证结构、证据类型和确认措施",
     "Safety Plan plans development of the assurance argument, including argument structure, evidence types and confirmation measures",
     "ISO/PAS 8800:2024 §8.3.1/8.3.2/8.3.3",
     "A/B/C/D", "Major"),
    # ── ASPICE 过程整合 ──
    ("T-23",
     "Safety Plan 与项目管理计划（ASPICE MAN.3）协调一致，安全活动纳入项目总体进度计划",
     "Safety Plan is aligned with the project management plan (ASPICE MAN.3); safety activities are integrated into the overall project schedule",
     "ASPICE MAN.3; ISO 26262-2:2018 §6.4.6.5",
     "A/B/C/D", "Major"),
    ("T-24",
     "Safety Plan 说明了安全相关工作产品的配置管理方法（基线、变更控制），符合 ASPICE SUP.8",
     "Safety Plan describes configuration management approach for safety-related work products (baselining, change control) per ASPICE SUP.8",
     "ASPICE SUP.8; ISO 26262-2:2018 §6.4.6",
     "A/B/C/D", "Major"),
    ("T-25",
     "Safety Plan 纳入了问题解决管理流程（ASPICE SUP.9），安全异常的解决与项目问题管理流程集成",
     "Safety Plan incorporates a problem resolution management process (ASPICE SUP.9); safety anomaly resolution is integrated with the project's problem management",
     "ASPICE SUP.9; ISO 26262-2:2018 §5.4.3",
     "A/B/C/D", "Major"),
    ("T-26",
     "Safety Plan 定义了机器学习工程相关活动（MLE.1–MLE.4）与 AI 安全活动的接口与协调机制",
     "Safety Plan defines the interface and coordination mechanism between ML engineering activities (MLE.1–MLE.4) and AI safety activities",
     "ASPICE MLE.1-MLE.4; ISO/PAS 8800:2024 §10.3.8",
     "A/B/C/D", "Major"),
    ("T-27",
     "Safety Plan 说明了 ML 数据管理（ASPICE SUP.11）与 AI 安全数据集需求（ISO/PAS 8800 Clause 11）的对应关系",
     "Safety Plan describes the mapping between ML data management (ASPICE SUP.11) and AI safety dataset requirements (ISO/PAS 8800 Clause 11)",
     "ASPICE SUP.11; ISO/PAS 8800:2024 §11.3.1/11.3.7",
     "A/B/C/D", "Major"),
    ("T-28",
     "Safety Plan 包含软件工具置信度评估（SCL/TCL）计划，覆盖 AI 开发工具链",
     "Safety Plan includes software tool confidence level (SCL/TCL) evaluation plan covering the AI development toolchain",
     "ISO 26262-8:2018 §11; ISO/PAS 8800:2024 §15.3.2",
     "A/B/C/D", "Major"),
    ("T-29",
     "Safety Plan 涵盖供应商管理接口（如适用），明确与 Tier-1/Tier-2 供应商的安全活动边界",
     "Safety Plan covers supplier management interface (if applicable) and defines safety activity boundaries with Tier-1/Tier-2 suppliers",
     "ISO 26262-2:2018 §6.4.6.5; ASPICE ACQ.4",
     "A/B/C/D", "Major"),
    ("T-30",
     "Safety Plan 在量产发布（Release for Production）前规定了安全放行条件，含确认措施全部完成的确认",
     "Safety Plan specifies release-for-production conditions before SOP, including confirmation that all confirmation measures are completed",
     "ISO 26262-2:2018 §6.4.13.3",
     "A/B/C/D", "Critical"),
]

SEV_ORDER = {"Critical": 0, "Major": 1, "Minor": 2}
ASIL_NOTE = {
    "Critical": "🔴 Critical",
    "Major":    "🟠 Major",
    "Minor":    "🟡 Minor",
}

def build_excel():
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    except ImportError:
        print("请先安装 openpyxl: pip install openpyxl")
        return

    wb = Workbook()
    HDR_FILL = PatternFill("solid", fgColor="0921B7")
    HDR_FONT = Font(bold=True, color="FFFFFF", size=10)
    THIN = Side(style="thin", color="CCCCCC")
    BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

    def style_ws(ws, col_widths):
        for cell in ws[1]:
            cell.font = HDR_FONT
            cell.fill = HDR_FILL
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        ws.freeze_panes = "A2"
        ws.row_dimensions[1].height = 30
        for i, w in enumerate(col_widths, 1):
            ws.column_dimensions[chr(64 + i)].width = w
        for row in ws.iter_rows(min_row=2):
            for c in row:
                c.alignment = Alignment(wrap_text=True, vertical="top")
                c.border = BORDER

    SEV_COLOR = {"Critical": "FFD0D0", "Major": "FFE8C0", "Minor": "FFFACC"}

    def fill_sheet(ws, rows, headers):
        ws.append(headers)
        for r in rows:
            ws.append(list(r) + ["", ""])  # 检查结果 + 备注
            last = ws.max_row
            sev = r[5]
            fc = SEV_COLOR.get(sev)
            if fc:
                f = PatternFill("solid", fgColor=fc)
                for c in ws[last]:
                    c.fill = f

    # ── Sheet 1: 格式检查 ──────────────────────────────────────
    ws1 = wb.active
    ws1.title = "格式检查 Format Checks"
    headers1 = [
        "编号\nID",
        "格式检查项（中文）\nFormat Check Item (CN)",
        "Format Check Item (EN)",
        "参考依据\nReference",
        "适用 ASIL\nASIL",
        "严重度\nSeverity",
        "检查结果\nResult\n(✅/⚠️/❌/N/A)",
        "备注 / Evidence",
    ]
    fill_sheet(ws1, FORMAT_CHECKS, headers1)
    style_ws(ws1, [8, 42, 42, 38, 10, 10, 14, 28])

    # ── Sheet 2: 技术检查 ──────────────────────────────────────
    ws2 = wb.create_sheet("技术检查 Technical Checks")
    headers2 = [
        "编号\nID",
        "技术检查项（中文）\nTechnical Check Item (CN)",
        "Technical Check Item (EN)",
        "参考依据\nReference",
        "适用 ASIL\nASIL",
        "严重度\nSeverity",
        "检查结果\nResult\n(✅/⚠️/❌/N/A)",
        "备注 / Evidence",
    ]
    fill_sheet(ws2, TECH_CHECKS, headers2)
    style_ws(ws2, [8, 50, 50, 42, 10, 10, 14, 30])

    # ── Sheet 3: 汇总说明 ──────────────────────────────────────
    ws3 = wb.create_sheet("使用说明 Guide")
    guide = [
        ["Safety Plan 确认报告检查表 — 使用说明"],
        [""],
        ["【检查结果填写规则】"],
        ["✅", "符合 (Conform)", "检查项完全满足，有充分证据"],
        ["⚠️", "部分符合 (Partial)", "检查项基本满足但存在小偏差或遗漏，需跟踪整改"],
        ["❌", "不符合 (Non-conform)", "检查项不满足，存在重大缺失，需立即整改"],
        ["N/A", "不适用 (Not Applicable)", "经裁剪或项目特性，该检查项不适用，需有书面依据"],
        [""],
        ["【严重度说明】"],
        ["🔴 Critical", "不满足可能导致安全目标无法达成，SOP 前必须关闭"],
        ["🟠 Major",    "影响安全论证完整性，SOP 前宜关闭"],
        ["🟡 Minor",    "文档规范性问题，可接受书面豁免"],
        [""],
        ["【标准依据】"],
        ["ISO/PAS 8800:2024", "Road vehicles — Safety and artificial intelligence"],
        ["ISO 26262-2:2018",  "Road vehicles — Functional safety — Part 2: Management of functional safety"],
        ["ASPICE 4.0",        "Automotive SPICE Process Assessment / Reference Model v4.0"],
        [""],
        ["【格式检查 (F-XX)】", f"共 {len(FORMAT_CHECKS)} 条，覆盖文档结构、版本管理、引用规范等"],
        ["【技术检查 (T-XX)】", f"共 {len(TECH_CHECKS)} 条，覆盖功能安全管理 + AI 安全扩展 + ASPICE 过程整合"],
        [""],
        ["Critical 条目合计",
         f"格式: {sum(1 for r in FORMAT_CHECKS if r[5]=='Critical')} 条 | "
         f"技术: {sum(1 for r in TECH_CHECKS if r[5]=='Critical')} 条"],
        ["Major 条目合计",
         f"格式: {sum(1 for r in FORMAT_CHECKS if r[5]=='Major')} 条 | "
         f"技术: {sum(1 for r in TECH_CHECKS if r[5]=='Major')} 条"],
    ]
    for row in guide:
        ws3.append(row)
    ws3["A1"].font = Font(bold=True, size=13)
    ws3.column_dimensions["A"].width = 22
    ws3.column_dimensions["B"].width = 70

    out = DESKTOP / "Safety_Plan_Confirmation_Checklist.xlsx"
    wb.save(out)
    print(f"✅ Safety Plan 检查表已生成 → {out}")
    fc_c = sum(1 for r in FORMAT_CHECKS if r[5]=="Critical")
    tc_c = sum(1 for r in TECH_CHECKS  if r[5]=="Critical")
    print(f"   格式检查: {len(FORMAT_CHECKS)} 条（{fc_c} Critical）")
    print(f"   技术检查: {len(TECH_CHECKS)} 条（{tc_c} Critical）")

if __name__ == "__main__":
    import sys, io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    build_excel()
