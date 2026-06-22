"""All-in-One FuSa Agent 命令行入口。

子命令：
  stats                       打印知识底座规模概览
  doc   --input <yaml>        渲染 work-product YAML 为 MD/DOCX/XLSX
  ppt   --deck/--input ...    按风格×品牌渲染 PPT（--list-themes 看可选项）
  route "<自然语言任务>"       意图路由（演示编排层）
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

# 确保 src/ 与项目根在 path 上（直接 python -m 或 python src/.../cli.py 均可用）
ROOT = Path(__file__).resolve().parents[2]
for p in (str(ROOT), str(ROOT / "src")):
    if p not in sys.path:
        sys.path.insert(0, p)


def cmd_stats(_: argparse.Namespace) -> int:
    from fusa_agent.capabilities.retrieval.store import stats

    s = stats()
    print("知识底座概览：")
    for k, v in s.items():
        print(f"  {k:18s}: {v}")
    return 0


def cmd_doc(args: argparse.Namespace) -> int:
    from fusa_agent.skills.doc_generation.skill import DocGenerationSkill

    formats = tuple(f.strip() for f in args.formats.split(",") if f.strip())
    res = DocGenerationSkill().run({"input_yaml": args.input, "formats": formats})
    print(res.message)
    for o in res.outputs:
        print(f"  -> {o}")
    return 0 if res.ok else 1


def cmd_ppt(args: argparse.Namespace) -> int:
    from fusa_agent.skills.ppt_generation import theme
    from fusa_agent.skills.ppt_generation.skill import PptGenerationSkill

    if args.list_themes:
        print("可用风格（style）：")
        for s in theme.list_styles():
            try:
                desc = theme.load_style(s).get("description", "")
            except Exception:
                desc = ""
            print(f"  - {s:18s} {desc}")
        print("可用品牌色（brand）：")
        for b in theme.list_brands():
            try:
                desc = theme.load_brand(b).get("description", "")
            except Exception:
                desc = ""
            print(f"  - {b:18s} {desc}")
        return 0

    req: dict = {"style": args.style, "brand": args.brand}
    if args.page_size:
        req["page_size"] = args.page_size
    if args.out_name:
        req["out_name"] = args.out_name
    if args.deck:
        req["deck_file"] = args.deck
    elif args.input:
        req["input_file"] = args.input
    else:
        req["variant"] = args.variant  # 向后兼容：无内容来源走 legacy 写死脚本

    res = PptGenerationSkill().run(req)
    print(res.message)
    for o in res.outputs:
        print(f"  -> {o}")
    return 0 if res.ok else 1


def cmd_index(args: argparse.Namespace) -> int:
    from fusa_agent.capabilities.retrieval.store import build_index

    print("构建混合索引（TF-IDF + bge-m3，若模型未装则降级纯 TF-IDF）...")
    result = build_index()
    for k, v in result.items():
        print(f"  {k}: {v}")
    return 0


def cmd_search(args: argparse.Namespace) -> int:
    from fusa_agent.capabilities.retrieval.store import search

    results = search(args.query, top_k=args.top_k, alpha=args.alpha, standard=args.standard)
    if not results:
        print("无结果（索引可能未构建，先运行：fusa-agent index）")
        return 1
    for i, r in enumerate(results, 1):
        ch = r["chunk"]
        print(f"[{i}] score={r['score']:.3f} (dense={r['dense']:.3f} sparse={r['sparse']:.3f})")
        print(f"    {ch.anchor}  [{ch.kind}]")
        print(f"    {ch.text[:120].replace(chr(10), ' ')}")
    return 0


def cmd_route(args: argparse.Namespace) -> int:
    from fusa_agent.orchestrator.router import Orchestrator

    skill_name = Orchestrator().route(args.task)
    print(f"任务路由 -> {skill_name}")
    return 0


def main() -> int:
    p = argparse.ArgumentParser(prog="fusa-agent", description="All-in-One 功能安全提效 Agent")
    sub = p.add_subparsers(dest="cmd", required=True)

    sp = sub.add_parser("stats", help="知识底座规模概览")
    sp.set_defaults(func=cmd_stats)

    sp = sub.add_parser("doc", help="渲染 work-product YAML")
    sp.add_argument("--input", required=True, help="work-product YAML 路径")
    sp.add_argument("--formats", default="md,docx,xlsx", help="输出格式，逗号分隔")
    sp.set_defaults(func=cmd_doc)

    sp = sub.add_parser("ppt", help="生成 PPT（风格×品牌×内容）")
    sp.add_argument("--deck", help="Deck 大纲 .deck.yaml 路径（内容真源）")
    sp.add_argument("--input", help="原始输入文件（md/txt/yaml/docx），规则法自动切片")
    sp.add_argument("--style", default="business_card", help="风格名（见 --list-themes）")
    sp.add_argument("--brand", default="initiative_qi", help="品牌色名（见 --list-themes）")
    sp.add_argument("--page-size", dest="page_size", default=None,
                    help="16:9 / a4 / a4_portrait，覆盖默认尺寸")
    sp.add_argument("--out-name", dest="out_name", default=None, help="产物文件名")
    sp.add_argument("--list-themes", action="store_true", help="列出可用风格与品牌色")
    sp.add_argument("--variant", default="a4_portrait",
                    help="[legacy] 无 --deck/--input 时走写死脚本：default/a4/a4_portrait")
    sp.set_defaults(func=cmd_ppt)

    sp = sub.add_parser("route", help="自然语言任务路由（演示）")
    sp.add_argument("task", help="任务描述")
    sp.set_defaults(func=cmd_route)

    sp = sub.add_parser("index", help="构建/重建语义检索索引（全量）")
    sp.set_defaults(func=cmd_index)

    sp = sub.add_parser("search", help="混合语义检索")
    sp.add_argument("query", help="检索查询")
    sp.add_argument("--top-k", type=int, default=5)
    sp.add_argument("--alpha", type=float, default=0.5, help="稠密权重 0~1（0=纯TF-IDF）")
    sp.add_argument("--standard", default=None, help="按来源标准过滤")
    sp.set_defaults(func=cmd_search)

    args = p.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
