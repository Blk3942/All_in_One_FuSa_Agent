"""PPT 主题与渲染冒烟测试。

覆盖：
- style / brand 加载与默认值补全、非法值报错
- content_builder 规则法从 md 切片成 Deck
- renderer 端到端（Deck × Style × Brand → pptx），多组合矩阵
- 样例 deck 文件可渲染

渲染相关用例依赖 python-pptx；未安装时自动 skip。
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
for p in (str(ROOT), str(ROOT / "src")):
    if p not in sys.path:
        sys.path.insert(0, p)

pptx = pytest.importorskip("pptx", reason="未安装 python-pptx（pip install -e '.[ppt]'）")


def test_theme_lists_and_load():
    from fusa_agent.skills.ppt_generation import theme

    styles = theme.list_styles()
    brands = theme.list_brands()
    assert "business_card" in styles and "pure_white" in styles
    assert "initiative_qi" in brands

    st = theme.load_style("business_card")
    assert st["name"] == "business_card"
    assert st["page"]["default_size"] in theme.VALID_PAGE_SIZES
    assert "cover_title" in st["fonts"]["sizes"]

    br = theme.load_brand("initiative_qi")
    # 全套语义色齐备（缺失会被回退补全）
    for key in theme.REQUIRED_COLOR_KEYS:
        assert br["colors"][key].startswith("#")


def test_theme_unknown_raises():
    from fusa_agent.skills.ppt_generation import theme

    with pytest.raises(theme.ThemeError):
        theme.load_style("no_such_style")
    with pytest.raises(theme.ThemeError):
        theme.load_brand("no_such_brand")


def test_style_effect_defaults():
    """新增视觉效果开关：缺省补全为保守值；现有 style 显式打开。"""
    from fusa_agent.skills.ppt_generation import theme

    # tech_future 应开渐变/阴影/幽灵数字 + hex 背景（对齐技术科幻模板）
    tech = theme.load_style("tech_future")
    assert tech["effects"]["gradient"] is True
    assert tech["effects"]["shadow"] is True
    assert tech["effects"]["ghost_number"] is True
    assert tech["decor"]["bg"] == "hex"

    # business_elegant：阴影 + circles 背景，但不满铺渐变
    biz = theme.load_style("business_elegant")
    assert biz["effects"]["shadow"] is True
    assert biz["decor"]["bg"] == "circles"

    # 任意 style 都被补全出完整 effects 键（保守默认）
    for key in ("gradient", "shadow", "alpha", "ghost_number", "icons"):
        assert key in tech["effects"]


def test_new_reference_brands_load():
    """参考模板同款品牌可加载且色值合法。"""
    from fusa_agent.skills.ppt_generation import theme

    brands = theme.list_brands()
    assert "sci_cyan" in brands and "slate_blue" in brands
    for name in ("sci_cyan", "slate_blue"):
        br = theme.load_brand(name)
        for key in theme.REQUIRED_COLOR_KEYS:
            assert br["colors"][key].startswith("#")


def test_icon_listing_and_tint(tmp_path: Path):
    """图标库存在；load_icon 染色产出可读 PNG，且按颜色缓存到不同文件。"""
    from fusa_agent.skills.ppt_generation import theme

    icons = theme.list_icons()
    assert icons, "图标库为空（应有 assets/ppt_themes/icons/*.png）"
    assert "shield" in icons and "check" in icons

    p1 = theme.load_icon("shield", "#3D5BF0")
    p2 = theme.load_icon("shield", "#FF0000")
    assert p1 is not None and p1.exists()
    assert p2 is not None and p2.exists()
    assert p1 != p2  # 不同颜色 → 不同缓存文件

    from PIL import Image

    im = Image.open(p1).convert("RGBA")
    assert im.mode == "RGBA"
    # 染色后不透明像素应为目标色（含 alpha>0 的点）
    r, g, b, _ = (61, 91, 240, 0)
    px = [im.getpixel((x, y)) for x in range(0, im.width, 16)
          for y in range(0, im.height, 16)]
    assert any(a > 0 and (cr, cg, cb) == (r, g, b) for cr, cg, cb, a in px)

    # 未知图标 → None（调用方降级不画）
    assert theme.load_icon("definitely_no_such_icon", "#000000") is None


def test_render_with_all_effects(tmp_path: Path):
    """开启全部视觉效果 + 图标的端到端渲染：产物存在且 XML 含渐变/投影。"""
    import zipfile

    from fusa_agent.skills.ppt_generation import runner

    deck = {
        "title": "全效果",
        "slides": [
            {"layout": "cover", "title": "封面", "kicker": "K"},
            {"layout": "section", "title": "节", "no": "01"},
            {"layout": "kpi_cards", "title": "KPI", "cards": [
                {"num": "9", "label": "甲", "icon": "check"},
                {"num": "8", "label": "乙", "icon": "shield"}]},
            {"layout": "process", "title": "流程", "steps": [
                {"name": "采", "icon": "database"}, {"name": "验", "icon": "check"}]},
            {"layout": "closing", "title": "谢谢"},
        ],
    }
    out, meta = runner.render(
        deck=deck, style="tech_future", brand="sci_cyan",
        out_name="all_effects.pptx", out_dir=tmp_path,
    )
    assert out.exists()
    z = zipfile.ZipFile(out)
    # 至少有一张幻灯片含渐变与投影 XML
    grad = shadow = pics = 0
    for n in z.namelist():
        if n.startswith("ppt/slides/slide") and n.endswith(".xml"):
            x = z.read(n).decode("utf-8")
            grad += x.count("gradFill")
            shadow += x.count("outerShdw")
    pics = len([n for n in z.namelist() if n.startswith("ppt/media/")])
    assert grad > 0, "未注入渐变填充"
    assert shadow > 0, "未注入柔和投影"
    assert pics > 0, "图标未嵌入为图片"


def test_content_builder_from_markdown(tmp_path: Path):
    from fusa_agent.skills.ppt_generation import content_builder

    md = tmp_path / "demo.md"
    md.write_text(
        "# 演示标题\n\n## 第一节\n- 要点一\n- 要点二\n\n## 第二节\n正文段落一句话。\n",
        encoding="utf-8",
    )
    deck = content_builder.build_deck_from_file(md)
    assert deck["title"] == "演示标题"
    layouts = [s["layout"] for s in deck["slides"]]
    assert layouts[0] == "cover" and layouts[-1] == "closing"
    assert any(s["layout"] == "bullet_list" for s in deck["slides"])


@pytest.mark.parametrize("style,brand", [
    ("business_card", "initiative_qi"),
    ("pure_white", "safety_green"),
    ("tech_future", "sci_cyan"),
    ("business_elegant", "slate_blue"),
])
def test_render_matrix(tmp_path: Path, style: str, brand: str):
    from fusa_agent.skills.ppt_generation import runner

    deck = {
        "title": "组合渲染测试",
        "slides": [
            {"layout": "cover", "title": "封面"},
            {"layout": "kpi_cards", "title": "KPI",
             "cards": [{"num": "10", "label": "甲", "icon": "check"},
                       {"num": "20", "label": "乙"}]},
            {"layout": "bullet_list", "title": "要点", "bullets": ["一", "二", "三"]},
            {"layout": "two_column", "title": "对比",
             "left": {"heading": "左", "bullets": ["a", "b"]},
             "right": {"heading": "右", "bullets": ["c", "d"]}},
            {"layout": "process", "title": "流程",
             "steps": [{"no": "1", "name": "甲"}, {"no": "2", "name": "乙"}]},
            {"layout": "table", "title": "表", "columns": ["x", "y"],
             "rows": [["1", "2"], ["3", "4"]]},
            {"layout": "closing", "title": "谢谢"},
        ],
    }
    out_path, meta = runner.render(
        deck=deck, style=style, brand=brand,
        out_name=f"{style}-{brand}.pptx", out_dir=tmp_path,
    )
    assert out_path.exists() and out_path.suffix == ".pptx"
    assert meta["style"] == style and meta["brand"] == brand
    assert meta["slides"] == 7


def test_render_pagesize_override(tmp_path: Path):
    from fusa_agent.skills.ppt_generation import runner

    deck = {"title": "尺寸", "slides": [{"layout": "cover", "title": "封面"}]}
    out, meta = runner.render(
        deck=deck, page_size="a4_portrait", out_name="size.pptx", out_dir=tmp_path
    )
    assert out.exists()
    assert meta["page_size"] == "a4_portrait"


def test_render_sample_deck(tmp_path: Path):
    from config.settings import PPT_DECKS_DIR
    from fusa_agent.skills.ppt_generation import runner

    sample = PPT_DECKS_DIR / "NUSCENES-DATA-REQ.deck.yaml"
    if not sample.exists():
        pytest.skip("样例 deck 不存在")
    out, meta = runner.render(deck_file=sample, out_dir=tmp_path)
    assert out.exists()
    assert meta["slides"] > 5


def test_skill_run_with_deck_file(tmp_path: Path):
    from config.settings import PPT_DECKS_DIR
    from fusa_agent.skills.ppt_generation.skill import PptGenerationSkill

    sample = PPT_DECKS_DIR / "NUSCENES-DATA-REQ.deck.yaml"
    if not sample.exists():
        pytest.skip("样例 deck 不存在")
    res = PptGenerationSkill(out_dir=tmp_path).run(
        {"deck_file": str(sample), "style": "pure_white", "brand": "neutral_gray"}
    )
    assert res.ok, res.message
    assert res.outputs and res.outputs[0].exists()
    assert res.traces
