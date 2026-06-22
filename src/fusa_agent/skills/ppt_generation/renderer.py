"""渲染引擎：Deck(内容) × Style(版式) × Brand(品牌色) -> .pptx。

- 内容来自 Deck（与风格/品牌无关）。
- 版式几何/字号来自 style（无颜色，用语义色名）。
- 颜色/字体来自 brand（无版式）。

通用 python-pptx 辅助函数取自成熟的 vendor/build_ppt.py，但全部参数化：
不再硬编码任何颜色或文案，几何按页面尺寸自适应。
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Mm, Pt

_PAGE_SIZES = {
    "16:9": (Emu(12192000), Emu(6858000)),
    "a4": (Mm(297), Mm(210)),            # 横版 A4
    "a4_portrait": (Mm(210), Mm(297)),   # 竖版 A4
}

_KNOWN_LAYOUTS = {
    "cover", "toc", "section", "bullet_list", "kpi_cards",
    "two_column", "process", "table", "closing", "timeline", "image",
}


def _rgb(hex_str: str) -> RGBColor:
    return RGBColor.from_string(hex_str.lstrip("#"))


def render_deck(
    deck: dict[str, Any],
    style: dict[str, Any],
    brand: dict[str, Any],
    *,
    page_size: str | None = None,
    out_path: str | Path,
) -> Path:
    """渲染 Deck 为 pptx，返回产物路径。"""
    renderer = Renderer(deck, style, brand, page_size=page_size)
    renderer.build()
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    renderer.prs.save(str(out))
    return out


class Renderer:
    def __init__(
        self,
        deck: dict[str, Any],
        style: dict[str, Any],
        brand: dict[str, Any],
        *,
        page_size: str | None = None,
    ) -> None:
        self.deck = deck
        self.style = style
        self.brand = brand
        self.colors = {k: _rgb(v) for k, v in brand["colors"].items()}
        self.font = brand["fonts"]["cn"]
        self.sizes = style["fonts"]["sizes"]
        self.line = style["fonts"].get("line_spacing", 1.2)
        self.min_body_pt = style.get("fonts", {}).get("min_body", 14)
        self.is_tech = style.get("name") == "tech_future"
        self.bullet_char = style.get("bullets", {}).get("char", "▪")

        # 品牌 logo（brand.logo 相对 assets/ppt_themes/，或绝对路径）；含宽高比缓存
        self.logo_path, self.logo_ar = self._resolve_logo(brand.get("logo"))

        # 视觉效果开关（style 注入，缺省保守=关；现有 style YAML 显式打开）
        eff = style.get("effects", {}) or {}
        self.fx_gradient = bool(eff.get("gradient", False))
        self.fx_shadow = bool(eff.get("shadow", False))
        self.fx_alpha = bool(eff.get("alpha", False))
        self.fx_ghost_num = bool(eff.get("ghost_number", False))
        self.fx_icons = bool(eff.get("icons", True))
        # 满铺渐变（封面/分节/收尾）的终点语义色：缺省 primary_dark（与 primary 同类，
        # 渐变克制）。可在 style.effects.gradient_to 改为 primary_mid 等，使深底背景
        # 出现可见的"主色→邻近色"纵深（如 vivid_gradient 蓝→靛）。
        self.grad_to = eff.get("gradient_to", "primary_dark")
        self.bg_decor = style.get("decor", {}).get("bg", "none")

        # 页面尺寸优先级：请求 > deck.page_hint > brand.page_size > style.page.default_size
        size = (
            page_size
            or deck.get("page_hint")
            or brand.get("page_size")
            or style["page"]["default_size"]
        )
        if size not in _PAGE_SIZES:
            size = "16:9"
        self.page_size = size

        self.prs = Presentation()
        w, h = _PAGE_SIZES[size]
        self.prs.slide_width = w
        self.prs.slide_height = h
        self.BLANK = self.prs.slide_layouts[6]

        self.pw = self.prs.slide_width / 914400.0
        self.ph = self.prs.slide_height / 914400.0
        self.mx = style["margins"]["x"]
        self.mtop = style["margins"]["top"]
        self.mfoot = style["margins"]["footer"]
        self.cw = self.pw - 2 * self.mx
        self._page_no = 0

    # ------------------------------------------------------------------ #
    # 构建
    # ------------------------------------------------------------------ #
    def build(self) -> None:
        dispatch = {
            "cover": self._cover,
            "toc": self._toc,
            "section": self._section,
            "bullet_list": self._bullet_list,
            "kpi_cards": self._kpi_cards,
            "two_column": self._two_column,
            "process": self._process,
            "table": self._table,
            "closing": self._closing,
            "timeline": self._timeline,
            "image": self._image,
        }
        for spec in self.deck.get("slides", []):
            layout = spec.get("layout", "bullet_list")
            if layout not in _KNOWN_LAYOUTS:
                layout = "bullet_list"  # 未知版式降级
            dispatch[layout](spec)

    # ------------------------------------------------------------------ #
    # python-pptx 基础原语（参数化版）
    # ------------------------------------------------------------------ #
    def c(self, name: str) -> RGBColor:
        return self.colors[name]

    def _pt(self, size: float, *, body: bool = False) -> float:
        if body:
            return max(size, self.min_body_pt)
        return size

    def _tech_page_decor(self, s) -> None:
        """tech_future 内容页装饰：顶栏强调线 + 右上直角框，与 business_elegant 拉开差异。"""
        if not self.is_tech:
            return
        self._rect(s, 0, 0, self.pw, 0.055, self.c("primary_mid"))
        br, t = 0.42, 0.028
        y0 = 0.055
        self._rect(s, self.pw - br, y0, br, t, self.c("primary"))
        self._rect(s, self.pw - t, y0, t, br, self.c("primary"))

    def _slide(self):
        s = self.prs.slides.add_slide(self.BLANK)
        # 整页背景 canvas：浅色品牌=白（与旧版固定白底一致），深色品牌=深底。
        # cover/section/closing 的满铺装饰会再覆盖其上，故对其无影响。
        self._rect(s, 0, 0, self.pw, self.ph, self.c("canvas"))
        # 内容页背景氛围装饰（受 style.decor.bg 控制；none 时无操作）
        self._bg_decor(s)
        return s

    def _set_font(self, run, size, color, bold):
        run.font.size = Pt(size)
        run.font.color.rgb = color
        run.font.bold = bold
        run.font.name = self.font
        rPr = run._r.get_or_add_rPr()
        ea = rPr.find(qn("a:ea"))
        if ea is None:
            ea = rPr.makeelement(qn("a:ea"), {})
            rPr.append(ea)
        ea.set("typeface", self.font)

    def _textbox(self, s, x, y, w, h, anchor=MSO_ANCHOR.TOP):
        tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = anchor
        tf.margin_left = 0
        tf.margin_right = 0
        tf.margin_top = 0
        tf.margin_bottom = 0
        return tb, tf

    def _para(self, tf, text, size, color=None, bold=False, align=PP_ALIGN.LEFT,
              space_after=4, space_before=0, line=None, first=False, bullet=False,
              level=0, body=False):
        color = color if color is not None else self.c("ink")
        line = line if line is not None else self.line
        if body and align == PP_ALIGN.LEFT:
            align = PP_ALIGN.JUSTIFY
        p = tf.paragraphs[0] if first and not tf.paragraphs[0].runs else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(space_after)
        p.space_before = Pt(space_before)
        p.level = level
        try:
            p.line_spacing = line
        except Exception:
            pass
        r = p.add_run()
        r.text = text
        self._set_font(r, self._pt(size, body=body), color, bold)
        if bullet:
            self._add_bullet(p, color)
        else:
            self._no_bullet(p)
        return p

    def _no_bullet(self, p):
        pPr = p._p.get_or_add_pPr()
        for tag in ("a:buChar", "a:buAutoNum", "a:buNone"):
            e = pPr.find(qn(tag))
            if e is not None:
                pPr.remove(e)
        pPr.append(pPr.makeelement(qn("a:buNone"), {}))

    def _add_bullet(self, p, color):
        pPr = p._p.get_or_add_pPr()
        pPr.set("indent", "-182880")
        pPr.set("marL", "182880")
        for tag in ("a:buChar", "a:buAutoNum", "a:buNone"):
            e = pPr.find(qn(tag))
            if e is not None:
                pPr.remove(e)
        pPr.append(pPr.makeelement(qn("a:buFont"), {"typeface": "Arial"}))
        pPr.append(pPr.makeelement(qn("a:buChar"), {"char": self.bullet_char}))

    def _rect(self, s, x, y, w, h, fill, line_color=None, line_w=0,
              shape=MSO_SHAPE.RECTANGLE, *, grad=None, fill_alpha=None,
              shadow=False, glow=None):
        """画形状。新增可选视觉效果（全部纯 OOXML 注入，参数化）：
        - grad=(c1, c2, angle)  线性渐变填充（覆盖 fill）
        - fill_alpha=0..100     半透明实心填充（基于 fill）
        - shadow=True/dict      柔和外投影
        - glow=(color, alpha)   径向光晕填充（覆盖 fill，用于背景氛围）
        """
        sp = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
        if grad is not None:
            self._grad_fill(sp, grad[0], grad[1], grad[2] if len(grad) > 2 else 90)
        elif glow is not None:
            self._radial_glow(sp, glow[0], glow[1] if len(glow) > 1 else 60)
        elif fill is None:
            sp.fill.background()
        elif fill_alpha is not None:
            self._alpha_fill(sp, fill, fill_alpha)
        else:
            sp.fill.solid()
            sp.fill.fore_color.rgb = fill
        if line_color is None:
            sp.line.fill.background()
        else:
            sp.line.color.rgb = line_color
            sp.line.width = Pt(line_w)
        sp.shadow.inherit = False
        if shadow:
            opts = shadow if isinstance(shadow, dict) else {}
            self._soft_shadow(sp, **opts)
        return sp

    # ------------------------------------------------------------------ #
    # OOXML 视觉效果原语（python-pptx 无高层 API，直接写 DrawingML）
    # ------------------------------------------------------------------ #
    def _hex6(self, color: RGBColor) -> str:
        return str(color)

    def _spPr(self, sp):
        return sp._element.spPr

    def _grad_fill(self, sp, c1: RGBColor, c2: RGBColor, angle: float = 90) -> None:
        """线性双色渐变填充。angle 为度（0=向右，90=向下）。"""
        spPr = self._spPr(sp)
        for tag in ("a:noFill", "a:solidFill", "a:gradFill", "a:blipFill", "a:pattFill"):
            e = spPr.find(qn(tag))
            if e is not None:
                spPr.remove(e)
        grad = spPr.makeelement(qn("a:gradFill"), {"flip": "none", "rotWithShape": "1"})
        gsLst = grad.makeelement(qn("a:gsLst"), {})
        for pos, col in ((0, c1), (100000, c2)):
            gs = grad.makeelement(qn("a:gs"), {"pos": str(pos)})
            clr = grad.makeelement(qn("a:srgbClr"), {"val": self._hex6(col)})
            gs.append(clr)
            gsLst.append(gs)
        grad.append(gsLst)
        ang = int(angle * 60000) % 21600000
        lin = grad.makeelement(qn("a:lin"), {"ang": str(ang), "scaled": "1"})
        grad.append(lin)
        # 插在 ln 之前（schema 要求 fill 在 ln 之前）
        ln = spPr.find(qn("a:ln"))
        if ln is not None:
            ln.addprevious(grad)
        else:
            spPr.append(grad)

    def _radial_glow(self, sp, color: RGBColor, alpha: int = 60) -> None:
        """径向光晕填充：中心半透明色 → 边缘全透明。用于背景氛围块。"""
        spPr = self._spPr(sp)
        for tag in ("a:noFill", "a:solidFill", "a:gradFill", "a:blipFill", "a:pattFill"):
            e = spPr.find(qn(tag))
            if e is not None:
                spPr.remove(e)
        grad = spPr.makeelement(qn("a:gradFill"), {"rotWithShape": "1"})
        gsLst = grad.makeelement(qn("a:gsLst"), {})
        for pos, a in ((0, int(alpha * 1000)), (100000, 0)):
            gs = grad.makeelement(qn("a:gs"), {"pos": str(pos)})
            clr = grad.makeelement(qn("a:srgbClr"), {"val": self._hex6(color)})
            clr.append(grad.makeelement(qn("a:alpha"), {"val": str(a)}))
            gs.append(clr)
            gsLst.append(gs)
        grad.append(gsLst)
        path = grad.makeelement(qn("a:path"), {"path": "circle"})
        path.append(grad.makeelement(
            qn("a:fillToRect"), {"l": "50000", "t": "50000", "r": "50000", "b": "50000"}))
        grad.append(path)
        ln = spPr.find(qn("a:ln"))
        if ln is not None:
            ln.addprevious(grad)
        else:
            spPr.append(grad)

    def _alpha_fill(self, sp, color: RGBColor, alpha: int) -> None:
        """半透明实心填充。alpha=0..100（100=不透明）。"""
        spPr = self._spPr(sp)
        for tag in ("a:noFill", "a:solidFill", "a:gradFill", "a:blipFill", "a:pattFill"):
            e = spPr.find(qn(tag))
            if e is not None:
                spPr.remove(e)
        solid = spPr.makeelement(qn("a:solidFill"), {})
        clr = solid.makeelement(qn("a:srgbClr"), {"val": self._hex6(color)})
        clr.append(solid.makeelement(qn("a:alpha"), {"val": str(int(alpha * 1000))}))
        solid.append(clr)
        ln = spPr.find(qn("a:ln"))
        if ln is not None:
            ln.addprevious(solid)
        else:
            spPr.append(solid)

    def _soft_shadow(self, sp, *, blur: float = 0.07, dist: float = 0.035,
                     dir: int = 5400000, color: str = "000000", alpha: int = 28) -> None:
        """柔和外投影。blur/dist 单位为英寸。alpha=0..100（透明度→不透明度）。"""
        spPr = self._spPr(sp)
        e = spPr.find(qn("a:effectLst"))
        if e is not None:
            spPr.remove(e)
        eff = spPr.makeelement(qn("a:effectLst"), {})
        shdw = eff.makeelement(qn("a:outerShdw"), {
            "blurRad": str(int(blur * 914400)),
            "dist": str(int(dist * 914400)),
            "dir": str(int(dir)),
            "rotWithShape": "0",
            "algn": "tl",
        })
        clr = shdw.makeelement(qn("a:srgbClr"), {"val": color.lstrip("#")})
        clr.append(shdw.makeelement(qn("a:alpha"), {"val": str(int(alpha * 1000))}))
        shdw.append(clr)
        eff.append(shdw)
        spPr.append(eff)

    # ------------------------------------------------------------------ #
    # 背景装饰层（按 style.decor.bg 在内容页/封面铺一层氛围几何）
    # ------------------------------------------------------------------ #
    def _bg_decor(self, s, *, mode: str | None = None, on_primary: bool = False) -> None:
        """在当前页底层铺一层半透明装饰几何。on_primary=True 时用于满色封面，
        装饰色取 on_primary 的低透明度，避免压过主色。"""
        m = mode if mode is not None else self.bg_decor
        if not m or m == "none":
            return
        tint = self.c("on_primary") if on_primary else self.c("primary")
        accent = self.c("primary_mid")
        pw, ph = self.pw, self.ph
        if m == "circles":
            self._rect(s, pw - 2.4, -1.6, 4.0, 4.0, None,
                       glow=(tint, 10 if on_primary else 16), shape=MSO_SHAPE.OVAL)
            self._rect(s, -1.4, ph - 2.6, 3.6, 3.6, None,
                       glow=(accent, 9 if on_primary else 13), shape=MSO_SHAPE.OVAL)
        elif m == "dots":
            r = 0.05
            gap = 0.32
            ox, oy = pw - 2.1, ph - 1.7
            for ri in range(5):
                for ci in range(6):
                    self._rect(s, ox + ci * gap, oy + ri * gap, r, r, tint,
                               fill_alpha=14 if on_primary else 22, shape=MSO_SHAPE.OVAL)
        elif m == "diagonal":
            band = self._rect(s, pw - 3.2, -1.0, 2.2, ph + 2.0, tint,
                              fill_alpha=8 if on_primary else 12)
            band.rotation = 18
            band2 = self._rect(s, pw - 2.0, -1.0, 0.9, ph + 2.0, accent,
                               fill_alpha=8 if on_primary else 12)
            band2.rotation = 18
        elif m == "hex":
            specs = [(pw - 1.7, -0.7, 2.0), (pw - 0.6, ph - 1.4, 1.5),
                     (-0.7, ph * 0.5, 1.7)]
            for hx, hy, hs in specs:
                self._rect(s, hx, hy, hs, hs, tint,
                           fill_alpha=9 if on_primary else 13, shape=MSO_SHAPE.HEXAGON)

    def _ghost_number(self, s, text, x, y, w, h, *, on_primary: bool = False) -> None:
        """超大半透明"幽灵数字"水印（背景层，营造信息层次）。"""
        if not self.fx_ghost_num or not text:
            return
        col = self.c("on_primary") if on_primary else self.c("primary")
        tb, tf = self._textbox(s, x, y, w, h, MSO_ANCHOR.MIDDLE)
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        self._no_bullet(p)
        r = p.add_run()
        r.text = str(text)
        r.font.size = Pt(min(h * 72 * 1.1, 96))
        r.font.bold = True
        r.font.name = self.font
        # 半透明字色：注入 a:alpha
        r.font.color.rgb = col
        rPr = r._r.get_or_add_rPr()
        fill = rPr.find(qn("a:solidFill"))
        if fill is None:
            fill = rPr.makeelement(qn("a:solidFill"), {})
            clr = fill.makeelement(qn("a:srgbClr"), {"val": str(col)})
            fill.append(clr)
            rPr.insert(0, fill)
        clr = fill.find(qn("a:srgbClr"))
        if clr is not None:
            clr.append(clr.makeelement(qn("a:alpha"), {"val": "9000"}))

    # ------------------------------------------------------------------ #
    # 品牌 logo
    # ------------------------------------------------------------------ #
    def _resolve_logo(self, logo):
        """把 brand.logo 解析成 (绝对路径, 宽高比)。缺省或不存在则 (None, None)。"""
        if not logo:
            return None, None
        from config.settings import PPT_THEMES_DIR
        p = Path(logo)
        if not p.is_absolute():
            p = PPT_THEMES_DIR / logo
        if not p.exists():
            return None, None
        ar = None
        try:
            from PIL import Image
            iw, ih = Image.open(p).size
            ar = iw / ih if ih else None
        except Exception:
            ar = None
        return p, ar

    def _logo(self, s, x, y, *, h=None, w=None, anchor="left"):
        """按给定高(或宽)等比放置 logo。anchor=left|right 决定 x 为左缘或右缘。"""
        if not self.logo_path:
            return
        ar = self.logo_ar or 2.0
        if h is not None:
            w = h * ar
        elif w is not None:
            h = w / ar
        else:
            return
        if anchor == "right":
            x = x - w
        try:
            s.shapes.add_picture(str(self.logo_path), Inches(x), Inches(y),
                                 Inches(w), Inches(h))
        except Exception:
            pass

    def _icon(self, s, name, x, y, size, color=None):
        """在 (x,y) 放一个按品牌色染色的图标，边长 size 英寸。失败则静默跳过。"""
        if not name or not self.fx_icons:
            return
        from . import theme as _theme
        col = color if color is not None else self.c("primary")
        path = _theme.load_icon(name, str(col))
        if path is None:
            return
        try:
            s.shapes.add_picture(str(path), Inches(x), Inches(y),
                                 Inches(size), Inches(size))
        except Exception:
            pass

    def _shape_text(self, sp, lines, default_size=12):
        tf = sp.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = Inches(0.12)
        tf.margin_right = Inches(0.12)
        tf.margin_top = Inches(0.06)
        tf.margin_bottom = Inches(0.06)
        first = True
        for ln in lines:
            align = ln.get("align", PP_ALIGN.CENTER)
            body = ln.get("body", align == PP_ALIGN.LEFT)
            self._para(
                tf, ln["text"], ln.get("size", default_size),
                ln.get("color", self.c("ink")), ln.get("bold", False),
                align, ln.get("space_after", 2),
                ln.get("space_before", 0), ln.get("line", 1.1), first=first,
                body=body,
            )
            first = False

    def _card_shape(self):
        return (
            MSO_SHAPE.ROUNDED_RECTANGLE
            if self.style["cards"]["shape"] == "rounded"
            else MSO_SHAPE.RECTANGLE
        )

    # ------------------------------------------------------------------ #
    # 页眉 / 页脚（普通内容页）
    # ------------------------------------------------------------------ #
    def _header(self, s, kicker, title) -> float:
        """画页眉，返回正文起始 y。"""
        self._tech_page_decor(s)
        hstyle = self.style["header"]["style"]
        x = self.mx
        bar_w = 0.16 if self.is_tech else 0.12
        if hstyle == "bar":
            self._rect(s, x, self.mtop + 0.05, bar_w, 0.62, self.c("primary"))
            tx = x + bar_w + 0.12
        else:
            tx = x
        # 页眉右上角品牌 logo（内容页），并为标题预留右侧避让宽度
        logo_h = 0.34
        logo_reserve = (logo_h * (self.logo_ar or 2.0) + 0.25) if self.logo_path else 0
        self._logo(s, self.mx + self.cw, self.mtop + 0.04, h=logo_h, anchor="right")
        tb, tf = self._textbox(s, tx, self.mtop, self.cw - (tx - x) - logo_reserve, 0.9)
        if kicker:
            self._para(tf, kicker, self.sizes["kicker"], self.c("primary"), True,
                       PP_ALIGN.LEFT, 1, first=True)
            self._para(tf, title, self.sizes["h1"], self.c("ink"), True, PP_ALIGN.LEFT, 0)
        else:
            self._para(tf, title, self.sizes["h1"], self.c("ink"), True, PP_ALIGN.LEFT, 0,
                       first=True)
        rule_y = self.mtop + 0.95
        if self.style["header"].get("rule") or hstyle == "underline":
            self._rect(s, x, rule_y, self.cw, 0.022, self.c("line"))
        if self.is_tech:
            self._rect(s, x, rule_y + 0.04, self.cw * 0.28, 0.018, self.c("primary_mid"))
        return rule_y + 0.18

    def _footer(self, s):
        self._page_no += 1
        foot = self.deck.get("footer", {})
        left = foot.get("left", self.deck.get("title", ""))
        right = foot.get("right", "")
        y = self.ph - 0.4
        tb, tf = self._textbox(s, self.mx, y, self.cw * 0.7, 0.3)
        self._para(tf, left, self.sizes["footer"], self.c("gray"), False,
                   PP_ALIGN.LEFT, 0, first=True)
        tb2, tf2 = self._textbox(s, self.mx + self.cw * 0.7, y, self.cw * 0.3, 0.3)
        rt = (right + "   " if right else "") + str(self._page_no)
        self._para(tf2, rt, self.sizes["footer"], self.c("gray"), False,
                   PP_ALIGN.RIGHT, 0, first=True)

    def _content_band(self, top: float) -> tuple[float, float]:
        """返回 (正文顶, 正文底)。"""
        return top, self.ph - self.mfoot - 0.15

    # ------------------------------------------------------------------ #
    # 各 layout
    # ------------------------------------------------------------------ #
    def _cover(self, spec):
        s = self._slide()
        decor = self.style["decor"].get("cover", "full_bleed")
        title = spec.get("title", self.deck.get("title", ""))
        subtitle = spec.get("subtitle", self.deck.get("subtitle", ""))
        kicker = spec.get("kicker", "")
        if decor == "full_bleed":
            if self.fx_gradient:
                self._rect(s, 0, 0, self.pw, self.ph, self.c("primary"),
                           grad=(self.c("primary"), self.c(self.grad_to), 115))
            else:
                self._rect(s, 0, 0, self.pw, self.ph, self.c("primary"))
            self._bg_decor(s, on_primary=True)
            self._rect(s, self.pw - 0.32, 0, 0.32, self.ph, self.c("primary_dark"))
            title_color = self.c("on_primary")
            sub_color = self.c("primary_light")
        elif decor == "side_band":
            self._rect(s, 0, 0, self.pw, self.ph, self.c("surface"))
            self._bg_decor(s)
            if self.fx_gradient:
                self._rect(s, 0, 0, 0.45, self.ph, self.c("primary"),
                           grad=(self.c("primary"), self.c("primary_dark"), 90))
            else:
                self._rect(s, 0, 0, 0.45, self.ph, self.c("primary"))
            title_color = self.c("ink")
            sub_color = self.c("gray")
        else:  # light
            self._rect(s, 0, 0, self.pw, self.ph, self.c("primary_light"))
            self._bg_decor(s)
            self._rect(s, self.mx, self.ph * 0.34, 0.7, 0.12, self.c("primary"))
            title_color = self.c("ink")
            sub_color = self.c("gray")
        tx = self.mx + (0.2 if decor == "side_band" else 0)
        # 封面品牌 logo：放在标题区上方左对齐
        self._logo(s, tx, self.ph * 0.16, h=0.62, anchor="left")
        tb, tf = self._textbox(s, tx, self.ph * 0.36, self.pw - tx - self.mx,
                               self.ph * 0.4, MSO_ANCHOR.TOP)
        if kicker:
            self._para(tf, kicker, self.sizes["cover_subtitle"], sub_color, True,
                       PP_ALIGN.LEFT, 8, first=True)
        self._para(tf, title, self.sizes["cover_title"], title_color, True,
                   PP_ALIGN.LEFT, 10, first=not kicker, line=1.05)
        if subtitle:
            self._para(tf, subtitle, self.sizes["cover_subtitle"], sub_color, False,
                       PP_ALIGN.LEFT, 0, line=1.25)

    def _section(self, spec):
        s = self._slide()
        decor = self.style["decor"].get("section", "side_band")
        if decor == "side_band":
            self._rect(s, 0, 0, self.pw, self.ph, self.c("surface"))
            self._bg_decor(s)
            self._rect(s, 0, self.ph * 0.5 - 0.06, self.pw, 0.12, self.c("primary_light"))
            self._rect(s, self.mx, self.ph * 0.42, 0.6, 0.1, self.c("primary"))
            title_color = self.c("ink")
            ghost_on_primary = False
        else:  # plain
            if self.fx_gradient:
                self._rect(s, 0, 0, self.pw, self.ph, self.c("primary"),
                           grad=(self.c("primary"), self.c(self.grad_to), 115))
            else:
                self._rect(s, 0, 0, self.pw, self.ph, self.c("primary"))
            self._bg_decor(s, on_primary=True)
            title_color = self.c("on_primary")
            ghost_on_primary = True
        # 超大幽灵序号水印（若启用且 spec 提供 no/index）
        self._ghost_number(s, spec.get("no", spec.get("index", "")),
                           self.pw - 3.0, self.ph * 0.08, 2.6, self.ph * 0.5,
                           on_primary=ghost_on_primary)
        kicker = spec.get("kicker", "")
        tb, tf = self._textbox(s, self.mx, self.ph * 0.46, self.cw, self.ph * 0.3)
        if kicker:
            kc = self.c("primary") if decor == "side_band" else self.c("primary_light")
            self._para(tf, kicker, self.sizes["kicker"], kc, True, PP_ALIGN.LEFT, 6,
                       first=True)
        self._para(tf, spec.get("title", ""), self.sizes["section_title"], title_color,
                   True, PP_ALIGN.LEFT, 0, first=not kicker, line=1.05)

    def _toc(self, spec):
        s = self._slide()
        title = spec.get("title", "目录")
        kicker = spec.get("kicker", "CONTENTS")
        top = self._header(s, kicker, title)
        c_top, c_bot = self._content_band(top)
        items = [it.get("text") if isinstance(it, dict) else str(it)
                 for it in spec.get("items", [])]
        if not items:
            self._footer(s)
            return
        n = len(items)
        two_col = n > 5
        cols = 2 if two_col else 1
        per_col = (n + cols - 1) // cols
        gap = 0.5
        col_w = (self.cw - gap * (cols - 1)) / cols
        row_h = min(1.0, (c_bot - c_top) / per_col)
        for idx, text in enumerate(items):
            col = idx // per_col
            row = idx % per_col
            x = self.mx + col * (col_w + gap)
            y = c_top + row * row_h
            nb, nf = self._textbox(s, x, y, 1.0, row_h, MSO_ANCHOR.MIDDLE)
            self._para(nf, f"{idx + 1:02d}", self.sizes["kpi_num"] - 2,
                       self.c("primary"), True, PP_ALIGN.LEFT, 0, first=True)
            self._rect(s, x + 0.95, y + row_h * 0.22, 0.02, row_h * 0.56, self.c("line"))
            tb, tf = self._textbox(s, x + 1.12, y, col_w - 1.2, row_h, MSO_ANCHOR.MIDDLE)
            self._para(tf, text, self.sizes["card_title"], self.c("ink"), True,
                       PP_ALIGN.LEFT, 0, first=True, line=1.15)
        self._footer(s)

    def _bullet_list(self, spec):
        s = self._slide()
        top = self._header(s, spec.get("kicker", ""), spec.get("title", ""))
        c_top, c_bot = self._content_band(top)
        bullets = _norm_bullets(spec.get("bullets", []))
        box = self._rect(s, self.mx, c_top, self.cw, c_bot - c_top, self.c("surface"),
                         self.c("line") if self.style["cards"]["border"] else None,
                         1.0, self._card_shape(), shadow=self.fx_shadow)
        tf = box.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.TOP
        tf.margin_left = Inches(0.3)
        tf.margin_right = Inches(0.3)
        tf.margin_top = Inches(0.22)
        tf.margin_bottom = Inches(0.15)
        first = True
        for text, level in bullets:
            self._para(tf, text, self.sizes["bullet"], self.c("ink"), False,
                       PP_ALIGN.LEFT, 9, first=first, line=1.25, bullet=True, level=level,
                       body=True)
            first = False
        self._footer(s)

    def _kpi_cards(self, spec):
        s = self._slide()
        top = self._header(s, spec.get("kicker", ""), spec.get("title", ""))
        c_top, c_bot = self._content_band(top)
        cards = spec.get("cards", [])[:6]
        if not cards:
            self._footer(s)
            return
        n = len(cards)
        gap = 0.25
        cw = (self.cw - gap * (n - 1)) / n
        ch = min(2.0, c_bot - c_top)
        cy = c_top
        cx = self.mx
        for card in cards:
            grad = ((self.c("primary"), self.c("primary_dark"), 115)
                    if self.fx_gradient else None)
            box = self._rect(s, cx, cy, cw, ch, self.c("primary"),
                             shape=self._card_shape(), grad=grad, shadow=self.fx_shadow)
            # 背景幽灵数字水印（在卡内，文字之下）
            self._ghost_number(s, card.get("num", ""), cx, cy, cw, ch, on_primary=True)
            # 顶部图标（若提供）
            icon = card.get("icon")
            if icon and self.fx_icons:
                isz = min(0.5, cw * 0.3)
                self._icon(s, icon, cx + cw / 2 - isz / 2, cy + 0.18, isz,
                           color=self.c("on_primary"))
                icon_off = isz + 0.1
            else:
                icon_off = 0
            tf = box.text_frame
            tf.word_wrap = True
            tf.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf.margin_top = Inches(0.05 + icon_off)
            tf.margin_bottom = Inches(0.05)
            self._para(tf, str(card.get("num", "")), self.sizes["kpi_num"],
                       self.c("on_primary"), True, PP_ALIGN.CENTER, 2, first=True, line=1.0)
            if card.get("label"):
                self._para(tf, card["label"], self.sizes["kpi_label"],
                           self.c("primary_light"), False, PP_ALIGN.CENTER, 0, line=1.05)
            cx += cw + gap
        self._footer(s)

    def _two_column(self, spec):
        s = self._slide()
        top = self._header(s, spec.get("kicker", ""), spec.get("title", ""))
        c_top, c_bot = self._content_band(top)
        gap = 0.4
        col_w = (self.cw - gap) / 2
        for i, key in enumerate(("left", "right")):
            col = spec.get(key) or {}
            x = self.mx + i * (col_w + gap)
            box = self._rect(s, x, c_top, col_w, c_bot - c_top, self.c("surface"),
                             self.c("line") if self.style["cards"]["border"] else None,
                             1.0, self._card_shape(), shadow=self.fx_shadow)
            if self.style["cards"].get("top_band"):
                grad = ((self.c("primary"), self.c("primary_dark"), 0)
                        if self.fx_gradient else None)
                self._rect(s, x, c_top, col_w, 0.55, self.c("primary"),
                           shape=self._card_shape(), grad=grad)
                hb, hf = self._textbox(s, x + 0.2, c_top + 0.08, col_w - 0.4, 0.4,
                                       MSO_ANCHOR.MIDDLE)
                self._para(hf, col.get("heading", ""), self.sizes["card_title"],
                           self.c("on_primary"), True, PP_ALIGN.LEFT, 0, first=True)
                body_top = c_top + 0.7
            else:
                hb, hf = self._textbox(s, x + 0.25, c_top + 0.18, col_w - 0.5, 0.4)
                self._para(hf, col.get("heading", ""), self.sizes["card_title"],
                           self.c("primary"), True, PP_ALIGN.LEFT, 0, first=True)
                body_top = c_top + 0.7
            tb, tf = self._textbox(s, x + 0.28, body_top, col_w - 0.56, c_bot - body_top - 0.1)
            first = True
            for text, level in _norm_bullets(col.get("bullets", [])):
                self._para(tf, text, self.sizes["bullet"], self.c("ink"), False,
                           PP_ALIGN.LEFT, 8, first=first, line=1.22, bullet=True, level=level,
                           body=True)
                first = False
        self._footer(s)

    def _process(self, spec):
        s = self._slide()
        top = self._header(s, spec.get("kicker", ""), spec.get("title", ""))
        c_top, c_bot = self._content_band(top)
        steps = spec.get("steps", [])[:5]
        if not steps:
            self._footer(s)
            return
        n = len(steps)
        gap = 0.4
        cw = (self.cw - gap * (n - 1)) / n
        ch = min(2.85, c_bot - c_top)
        cy = c_top + max(0, (c_bot - c_top - ch) / 2)
        cx = self.mx
        for i, st in enumerate(steps):
            card = self._rect(s, cx, cy, cw, ch, self.c("surface"),
                              self.c("line") if self.style["cards"]["border"] else None,
                              1.0, self._card_shape(), shadow=self.fx_shadow)
            if self.style["cards"].get("top_band"):
                self._rect(s, cx, cy, cw, 0.16, self.c("primary"))
            cgrad = ((self.c("primary"), self.c("primary_dark"), 115)
                     if self.fx_gradient else None)
            circ = self._rect(s, cx + cw / 2 - 0.45, cy + 0.35, 0.9, 0.9,
                              self.c("primary"), shape=MSO_SHAPE.OVAL, grad=cgrad,
                              shadow=self.fx_shadow)
            # 步骤图标优先于序号（若提供 icon）
            if st.get("icon") and self.fx_icons:
                self._icon(s, st["icon"], cx + cw / 2 - 0.24, cy + 0.5, 0.48,
                           color=self.c("on_primary"))
            else:
                self._shape_text(circ, [{"text": str(st.get("no", str(i + 1))),
                                         "size": 22, "color": self.c("on_primary"),
                                         "bold": True}])
            tb, tf = self._textbox(s, cx + 0.15, cy + 1.45, cw - 0.3, ch - 1.5)
            self._para(tf, st.get("name", ""), self.sizes["card_title"], self.c("primary"),
                       True, PP_ALIGN.CENTER, 6, first=True)
            if st.get("desc"):
                self._para(tf, st["desc"], self.sizes["kpi_label"] + 0.5, self.c("gray"),
                           False, PP_ALIGN.CENTER, 0, line=1.2)
            if i < n - 1:
                ax = cx + cw + 0.06
                self._rect(s, ax, cy + ch / 2 - 0.14, gap - 0.12, 0.28,
                           self.c("primary_mid"), shape=MSO_SHAPE.RIGHT_ARROW)
            cx += cw + gap
        self._footer(s)

    def _table(self, spec):
        s = self._slide()
        top = self._header(s, spec.get("kicker", ""), spec.get("title", ""))
        c_top, c_bot = self._content_band(top)
        columns = spec.get("columns", [])
        rows = spec.get("rows", [])
        if not columns:
            self._footer(s)
            return
        ncol = len(columns)
        col_w = self.cw / ncol
        nrow = len(rows) + 1
        rh = min(0.6, (c_bot - c_top) / max(nrow, 1))
        ry = c_top
        # 表头
        hgrad = ((self.c("primary"), self.c("primary_dark"), 0)
                 if self.fx_gradient else None)
        for ci, col in enumerate(columns):
            cell = self._rect(s, self.mx + ci * col_w, ry, col_w, rh, self.c("primary"),
                              self.c("line"), 0.75, grad=hgrad)
            self._shape_text(cell, [{"text": str(col), "size": self.sizes["table"],
                                     "color": self.c("on_primary"), "bold": True,
                                     "align": PP_ALIGN.CENTER}])
        ry += rh
        for ri, row in enumerate(rows):
            fill = self.c("surface") if ri % 2 == 0 else self.c("row_alt")
            for ci in range(ncol):
                val = str(row[ci]) if ci < len(row) else ""
                cell = self._rect(s, self.mx + ci * col_w, ry, col_w, rh, fill,
                                  self.c("line"), 0.75)
                self._shape_text(cell, [{"text": val, "size": self.sizes["table"] - 0.5,
                                         "color": self.c("ink"),
                                         "align": PP_ALIGN.LEFT if ci else PP_ALIGN.CENTER,
                                         "body": ci > 0}])
            ry += rh
        self._footer(s)

    def _timeline(self, spec):
        """水平时间轴：一条主轴 + N 个节点（日期/名称/描述），奇偶交替上下排布。"""
        s = self._slide()
        top = self._header(s, spec.get("kicker", ""), spec.get("title", ""))
        c_top, c_bot = self._content_band(top)
        nodes = spec.get("nodes", [])[:7]
        if not nodes:
            self._footer(s)
            return
        n = len(nodes)
        axis_y = (c_top + c_bot) / 2
        self._rect(s, self.mx, axis_y - 0.015, self.cw, 0.03, self.c("primary"))
        colw = self.cw / n
        stem_h = 0.5
        dot = 0.2
        for i, nd in enumerate(nodes):
            cx = self.mx + (i + 0.5) * colw
            above = (i % 2 == 0)
            self._rect(s, cx - dot / 2, axis_y - dot / 2, dot, dot, self.c("primary"),
                       self.c("surface"), 1.0, MSO_SHAPE.OVAL)
            bw = colw - 0.18
            if above:
                self._rect(s, cx - 0.01, axis_y - stem_h, 0.02, stem_h, self.c("primary_mid"))
                by = c_top
                bh = (axis_y - stem_h) - c_top - 0.04
                anchor = MSO_ANCHOR.BOTTOM
            else:
                self._rect(s, cx - 0.01, axis_y, 0.02, stem_h, self.c("primary_mid"))
                by = axis_y + stem_h + 0.04
                bh = c_bot - by
                anchor = MSO_ANCHOR.TOP
            tb, tf = self._textbox(s, cx - bw / 2, by, bw, max(bh, 0.4), anchor)
            self._para(tf, str(nd.get("date", "")), self.sizes["card_title"],
                       self.c("primary"), True, PP_ALIGN.CENTER, 2, first=True, line=1.05)
            if nd.get("name"):
                self._para(tf, nd["name"], self.sizes["bullet"], self.c("ink"), True,
                           PP_ALIGN.CENTER, 2, line=1.12)
            if nd.get("desc"):
                self._para(tf, nd["desc"], self.sizes["kpi_label"], self.c("gray"), False,
                           PP_ALIGN.LEFT, 0, line=1.12, body=True)
        self._footer(s)

    def _image(self, spec):
        """配图页：页眉 + 等比缩放居中图片（+ 可选图注）；缺图时画占位框。"""
        s = self._slide()
        top = self._header(s, spec.get("kicker", ""), spec.get("title", ""))
        c_top, c_bot = self._content_band(top)
        caption = spec.get("caption", "")
        avail_w = self.cw
        avail_h = (c_bot - c_top) - (0.32 if caption else 0)
        path = spec.get("image") or spec.get("path")
        if path and Path(path).exists():
            ar = None
            try:
                from PIL import Image
                iw, ih = Image.open(path).size
                ar = iw / ih if ih else None
            except Exception:
                ar = None
            if ar:
                w = avail_w
                h = w / ar
                if h > avail_h:
                    h = avail_h
                    w = h * ar
            else:
                w, h = avail_w, avail_h
            x = self.mx + (avail_w - w) / 2
            y = c_top + (avail_h - h) / 2
            s.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w), Inches(h))
        else:
            self._rect(s, self.mx, c_top, avail_w, avail_h, self.c("placeholder"),
                       self.c("placeholder_line"), 1.0, self._card_shape())
            pb, pf = self._textbox(s, self.mx, c_top + avail_h / 2 - 0.25, avail_w, 0.5,
                                   MSO_ANCHOR.MIDDLE)
            self._para(pf, spec.get("placeholder", "（配图占位）"), self.sizes["body"],
                       self.c("gray"), False, PP_ALIGN.CENTER, 0, first=True)
        if caption:
            cb, cf = self._textbox(s, self.mx, c_bot - 0.3, self.cw, 0.3)
            self._para(cf, caption, self.sizes["kpi_label"], self.c("gray"), False,
                       PP_ALIGN.LEFT, 0, first=True, body=True)
        self._footer(s)

    def _closing(self, spec):
        s = self._slide()
        decor = self.style["decor"].get("closing", "full_bleed")
        title = spec.get("title", "谢谢")
        subtitle = spec.get("subtitle", "")
        if decor == "full_bleed":
            if self.fx_gradient:
                self._rect(s, 0, 0, self.pw, self.ph, self.c("primary"),
                           grad=(self.c("primary"), self.c(self.grad_to), 115))
            else:
                self._rect(s, 0, 0, self.pw, self.ph, self.c("primary"))
            self._bg_decor(s, on_primary=True)
            self._rect(s, 0, 0, 0.35, self.ph, self.c("primary_dark"))
            title_color = self.c("on_primary")
            sub_color = self.c("primary_light")
            card_fill = self.c("primary_dark")
        else:  # side_band
            self._rect(s, 0, 0, self.pw, self.ph, self.c("surface"))
            self._bg_decor(s)
            self._rect(s, 0, 0, 0.45, self.ph, self.c("primary"))
            title_color = self.c("ink")
            sub_color = self.c("gray")
            card_fill = self.c("primary_light")
        tx = self.mx + 0.25
        tb, tf = self._textbox(s, tx, self.ph * 0.28, self.pw - tx - self.mx, self.ph * 0.3)
        self._para(tf, title, self.sizes["cover_title"] - 8, title_color, True,
                   PP_ALIGN.LEFT, 10, first=True, line=1.05)
        if subtitle:
            self._para(tf, subtitle, self.sizes["cover_subtitle"], sub_color, False,
                       PP_ALIGN.LEFT, 0, line=1.3)
        contacts = spec.get("contacts", [])
        if contacts:
            cards = contacts[:3]
            n = len(cards)
            gap = 0.32
            cw = min(3.6, (self.pw - 2 * tx - gap * (n - 1)) / n)
            cy = self.ph * 0.6
            cx = tx
            for ct in cards:
                card = self._rect(s, cx, cy, cw, 1.4, card_fill, shape=self._card_shape())
                tfc = card.text_frame
                tfc.word_wrap = True
                tfc.vertical_anchor = MSO_ANCHOR.MIDDLE
                tfc.margin_left = Inches(0.25)
                tfc.margin_right = Inches(0.2)
                self._para(tfc, ct.get("label", ""), self.sizes["kicker"] + 2, title_color,
                           True, PP_ALIGN.LEFT, 6, first=True)
                self._para(tfc, ct.get("value", ""), self.sizes["body"] - 2, sub_color,
                           False, PP_ALIGN.LEFT, 0, line=1.2)
                cx += cw + gap


def _norm_bullets(items: Any) -> list[tuple[str, int]]:
    """把 bullets 规整成 [(text, level), ...]。元素可为 str 或 {text, level}。"""
    out: list[tuple[str, int]] = []
    for it in items or []:
        if isinstance(it, dict):
            out.append((str(it.get("text", "")), int(it.get("level", 0))))
        else:
            out.append((str(it), 0))
    return out
