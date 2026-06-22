"""Build the EU AI Act compliance traceability matrix.

Three-layer trace:  EU AI Act article (legal "what")  ->
                    technical standards clauses (the "how")  ->
                    ML safety framework chapter  ->  coverage status + evidence.

Mappings are curated at article level by safety-engineering judgment, anchored
to the standards already extracted in data/standards/ and the 9-chapter
framework. Status: covered / partial / gap.

Outputs:
  data/eu_ai_act_compliance_matrix.json
  C:\\Users\\ASUS\\Desktop\\EU_AI_Act_Compliance_Matrix.md
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.normpath(os.path.join(HERE, "..", "data"))
DESKTOP = os.path.join(os.path.expanduser("~"), "Desktop")

eu = json.load(open(os.path.join(DATA, "standards", "eu_ai_act_2024.json"), encoding="utf-8"))

# count EU clauses per article for reference
from collections import Counter
import re
art_count = Counter()
for r in eu["requirements"] + eu["classification_rules"]:
    cid = r["source"]["clause_id"]
    m = re.match(r"(Art\.\d+)", cid)
    key = m.group(1) if m else cid.split(".")[0]
    art_count[key] += 1

# Curated matrix rows: (eu_article, legal_requirement_cn, tech_standards, fw_chapter, evidence, status)
# status: covered / partial / gap
ROWS = [
    ("Art.5", "禁止的AI行为（潜意识操纵、脆弱性利用、社会评分、实时远程生物识别等）",
     ["（无直接技术标准对应——属法律红线）"], "—",
     "禁止行为合规核查清单、用例排查记录", "gap"),
    ("Art.6", "高风险AI系统分类规则（安全部件 / Annex III 用例）",
     ["ISO/PAS 8800 Cl.6（AI安全相关性判定）", "ISO 26262-3 危害分析与风险评估"],
     "Ch1/Ch3", "高风险分类判定记录、危害分析报告", "partial"),
    ("Art.7", "Annex III 高风险清单的修订机制", ["（监管程序，无技术标准对应）"], "—",
     "—", "gap"),
    ("Art.8", "高风险AI系统应满足第2节全部要求（符合性）",
     ["ISO/PAS 8800 Cl.5（符合性要求）", "ISO 26262-2 Cl.4"], "Ch1",
     "符合性声明、需求覆盖矩阵", "covered"),
    ("Art.9", "全生命周期迭代风险管理系统（识别/评估/缓解/残余风险可接受）",
     ["ISO/PAS 8800 Cl.7 AI安全管理", "ISO 26262-2 安全管理", "ISO 26262-3 HARA",
      "ISO/IEC TS 22440-1 Cl.8/9 失效模式与缓解"], "Ch1/Ch2",
     "风险管理计划、HARA、残余风险评估报告、保证论证", "covered"),
    ("Art.10", "数据与数据治理（训练/验证/测试集质量、偏差检测、代表性/完备性）",
     ["ISO/IEC 5259-3 数据质量管理", "ISO/IEC 5259-2 数据质量度量",
      "ISO/IEC 5259-4 数据过程框架", "ISO/PAS 8800 Cl.11 数据相关考量",
      "ASPICE SUP.11 ML数据管理"], "Ch8",
     "数据质量报告、偏差分析、数据治理记录、数据集安全分析", "covered"),
    ("Art.11", "技术文档（上市前编制并保持更新，详见 Annex IV）",
     ["ISO/PAS 8800 工作产物要求", "ASPICE 信息项(Information Items)",
      "ISO 26262-2 文档管理"], "Ch1",
     "技术文档包、工作产物清单", "covered"),
    ("Art.12", "记录保存（自动日志记录能力）",
     ["ISO/PAS 8800 Cl.14 运行期措施", "ASPICE SUP.8 配置管理"], "Ch7",
     "日志记录设计规格、可追溯记录", "partial"),
    ("Art.13", "透明度与向部署者提供信息（使用说明）",
     ["ISO/PAS 8800 Cl.8 保证论证", "ISO/IEC 22989 透明度概念"], "Ch2/Ch3",
     "使用说明书、系统能力与局限声明", "partial"),
    ("Art.14", "人类监督（设计阶段嵌入有效人类监督措施）",
     ["ISO/PAS 8800 Cl.10 架构与开发措施", "ISO 26262-6 Cl.7 软件架构设计"],
     "Ch4", "架构设计文档、人类监督机制规格", "partial"),
    ("Art.15", "准确性、鲁棒性与网络安全（性能指标声明、对抗防护）",
     ["ISO/IEC TS 22440-1 Cl.8 失效模式", "ISO/PAS 8800 Cl.12 V&V",
      "ISO 26262-6 Cl.9/10 验证", "ISO/IEC 5259-2 度量"], "Ch5/Ch6",
     "性能指标声明、鲁棒性/对抗测试报告、网络安全评估", "covered"),
    ("Art.16", "提供者义务（QMS、技术文档、合格评定、CE标志、纠正措施等）",
     ["ASPICE SUP.1 质量保证", "ISO 26262-2 安全管理", "ISO/PAS 8800 Cl.7"],
     "Ch1", "QMS文档、合格评定记录、CE符合性声明", "partial"),
    ("Art.17", "质量管理体系（QMS）",
     ["ASPICE（过程能力）", "ISO 26262-2 Cl.5 整体安全管理"], "Ch1",
     "QMS手册、过程定义、合规策略", "covered"),
    ("Art.18", "文档保存（合格评定后10年）", ["ASPICE SUP.8 配置管理"], "Ch1",
     "文档归档记录", "partial"),
    ("Art.19", "自动生成日志的保存", ["ISO/PAS 8800 Cl.14", "ASPICE SUP.8"],
     "Ch7", "日志保存策略", "partial"),
    ("Art.20", "纠正措施与信息义务",
     ["ASPICE SUP.9 问题解决", "ASPICE SUP.10 变更管理", "ISO/PAS 8800 Cl.14"],
     "Ch7", "纠正措施记录、召回流程", "partial"),
    ("Art.21", "与主管机关合作", ["（行政义务，无技术标准对应）"], "—",
     "信息提供记录", "gap"),
    ("Art.22", "提供者授权代表", ["（行政/法律义务）"], "—", "授权委托书", "gap"),
    ("Art.23", "进口商义务", ["（供应链合规，部分对应 ASPICE ACQ）"], "Ch1",
     "进口合规核查记录", "gap"),
    ("Art.24", "分销商义务", ["（供应链合规）"], "—", "分销合规核查", "gap"),
    ("Art.25", "AI价值链责任",
     ["ASPICE ACQ.4 供应商监督", "ISO 26262-2 DIA(开发接口协议)"], "Ch1",
     "价值链协议、接口责任划分", "partial"),
    ("Art.26", "部署者义务（按说明使用、人类监督、输入数据、监测）",
     ["ISO/PAS 8800 Cl.14 运行期", "ISO/IEC 22989 生命周期"], "Ch7",
     "部署使用记录、监测记录", "partial"),
    ("Art.27", "基本权利影响评估（FRIA）",
     ["（无直接技术标准对应——AI伦理/权利领域）"], "—",
     "FRIA报告", "gap"),
    ("Art.51", "GPAI模型系统性风险分类（算力阈值）",
     ["ISO/IEC TS 22440-1 Cl.6 分类方案（部分相关）"], "—",
     "GPAI能力评估、算力记录", "gap"),
    ("Art.52", "GPAI系统性风险分类程序", ["（监管程序）"], "—", "通知记录", "gap"),
    ("Art.53", "GPAI模型提供者义务（技术文档、版权、训练内容摘要）",
     ["ISO/PAS 8800（部分，未覆盖大模型）", "ISO/IEC 22989 AI概念"], "Ch9",
     "GPAI技术文档、版权合规策略", "gap"),
    ("Art.54", "GPAI提供者授权代表", ["（法律义务）"], "—", "授权委托书", "gap"),
    ("Art.55", "系统性风险GPAI额外义务（模型评估、对抗测试、事件报告、网络安全）",
     ["ISO/IEC TS 22440-1 Cl.10 验证确认与监控（部分）",
      "ISO/PAS 8800 Cl.12 V&V（部分）"], "Ch6",
     "模型评估报告、对抗测试、事件报告流程", "partial"),
    ("Art.72", "提供者上市后监测与监测计划",
     ["ISO/PAS 8800 Cl.14 运行期措施", "ISO/IEC TS 22440-1 Cl.10 监控",
      "ISO/IEC 5259-3 数据维护"], "Ch7",
     "上市后监测计划、现场数据分析报告", "covered"),
    ("Art.73", "严重事件报告",
     ["ASPICE SUP.9 问题解决", "ISO 26262-7 运行期（生产运行）"], "Ch7",
     "严重事件报告流程与记录", "partial"),
    ("AnnexIII", "高风险AI用例清单（8大领域）",
     ["ISO/PAS 8800 Cl.6 安全相关性判定"], "Ch1/Ch3",
     "高风险用例适用性判定", "partial"),
    ("AnnexIV", "技术文档内容清单",
     ["ISO/PAS 8800 工作产物", "ASPICE 信息项", "ISO 26262-2 文档"], "Ch1",
     "技术文档包(按Annex IV 9项)", "covered"),
]


def main():
    rows = []
    for art, req_cn, stds, ch, evidence, status in ROWS:
        rows.append({
            "eu_clause": art,
            "eu_clause_count": art_count.get(art, None),
            "legal_requirement_cn": req_cn,
            "technical_standards": stds,
            "framework_chapter": ch,
            "compliance_evidence_cn": evidence,
            "coverage_status": status,
        })
    summary = Counter(r["coverage_status"] for r in rows)
    doc = {
        "title": "EU AI Act 合规追溯矩阵",
        "description": "三层追溯：EU AI Act 法律要求（做什么）↔ 技术标准实现（怎么做）↔ "
                       "ML安全框架章节，并标注覆盖状态与合规证据。状态：covered 已覆盖 / "
                       "partial 部分覆盖 / gap 缺口（法律有要求但现有技术标准未覆盖）。",
        "date": "2026-06-07",
        "legend": {"covered": "现有技术标准充分支撑该法律要求",
                   "partial": "部分支撑，需补充措施或标准",
                   "gap": "现有技术标准未覆盖，属合规缺口（多为伦理/权利/行政或大模型新领域）"},
        "summary": dict(summary),
        "rows": rows,
    }
    jpath = os.path.join(DATA, "eu_ai_act_compliance_matrix.json")
    json.dump(doc, open(jpath, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"JSON: {jpath}")
    print(f"rows: {len(rows)}  summary: {dict(summary)}")

    # ---- Markdown ----
    badge = {"covered": "✅ 已覆盖", "partial": "⚠️ 部分", "gap": "❌ 缺口"}
    L = []
    L.append("# EU AI Act 合规追溯矩阵")
    L.append("")
    L.append("> " + doc["description"])
    L.append("")
    L.append(f"日期：{doc['date']}　|　矩阵行数：{len(rows)}　|　"
             f"✅ 已覆盖 {summary['covered']} · ⚠️ 部分 {summary['partial']} · ❌ 缺口 {summary['gap']}")
    L.append("")
    L.append("## 三层追溯说明")
    L.append("")
    L.append("**EU AI Act 法律要求（做什么）→ 技术标准实现（怎么做）→ ML 安全框架章节 → 合规证据/状态**")
    L.append("")
    L.append("- ✅ **covered**：现有技术标准充分支撑该法律要求")
    L.append("- ⚠️ **partial**：部分支撑，需补充措施或标准")
    L.append("- ❌ **gap**：现有技术标准未覆盖，属合规缺口（多为伦理/基本权利/行政义务或大模型新领域）")
    L.append("")
    L.append("---")
    L.append("")
    L.append("## 追溯矩阵")
    L.append("")
    L.append("| EU AI Act | 法律要求（做什么） | 对应技术标准（怎么做） | 框架章节 | 合规证据 | 状态 |")
    L.append("|-----------|------------------|---------------------|---------|---------|------|")
    for r in rows:
        stds = "；".join(r["technical_standards"])
        L.append(f"| **{r['eu_clause']}** | {r['legal_requirement_cn']} | {stds} | "
                 f"{r['framework_chapter']} | {r['compliance_evidence_cn']} | {badge[r['coverage_status']]} |")
    L.append("")
    L.append("---")
    L.append("")
    L.append("## 合规缺口分析（gap analysis）")
    L.append("")
    L.append("以下法律要求在现有技术标准体系中**无直接对应**，是需重点补充的合规缺口：")
    L.append("")
    for r in rows:
        if r["coverage_status"] == "gap":
            L.append(f"- **{r['eu_clause']}**　{r['legal_requirement_cn']}")
    L.append("")
    L.append("> 缺口主要集中在三类：(1) 基本权利/伦理评估（Art.27 FRIA、Art.5 禁止行为）；"
             "(2) 行政与供应链合规（Art.21/22/23/24）；(3) 通用目的AI模型（GPAI，Art.51–54）——"
             "现有 ISO/PAS 8800、22440 等技术标准尚未覆盖大模型维度。建议优先针对 GPAI 与 FRIA 补充内部要求或跟踪新标准。")
    L.append("")
    L.append("---")
    L.append("")
    L.append("## 已充分覆盖的核心技术要求（covered）")
    L.append("")
    L.append("以下高风险技术要求已被现有标准体系充分支撑，可直接复用作为合规证据：")
    L.append("")
    for r in rows:
        if r["coverage_status"] == "covered":
            L.append(f"- **{r['eu_clause']}**　{r['legal_requirement_cn']}　→　{'；'.join(r['technical_standards'][:2])} 等")
    L.append("")
    L.append("---")
    L.append("")
    L.append("*本矩阵为内部合规分析用途；EU AI Act 权威文本以欧盟官方公报为准，技术标准措辞以官方发布版本为准。*")
    L.append("*数据来源：`data/standards/eu_ai_act_2024.json`（250 条结构化提取）+ `data/ml_safety_standard_framework.json`。*")

    mpath = os.path.join(DESKTOP, "EU_AI_Act_Compliance_Matrix.md")
    open(mpath, "w", encoding="utf-8").write("\n".join(L))
    print(f"MD  : {mpath}")
    return doc


if __name__ == "__main__":
    main()
