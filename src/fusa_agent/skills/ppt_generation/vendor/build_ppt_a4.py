# -*- coding: utf-8 -*-
"""重构 先起公司业务介绍 PPT —— A4 横版（297×210mm），主题色 #0921b7。
基于 build_ppt.py 重排为 A4 比例：页面更窄更高，采用边距+网格系统重新布局。
含三项内容优化：补 ISO/PAS 8800 标准号、恢复功能安全产品覆盖、客户名填充 Logo 墙。"""
import re
from pptx import Presentation
from pptx.util import Inches, Pt, Mm
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

# ---------- 设计系统 ----------
PRIMARY = RGBColor(0x09, 0x21, 0xB7)      # 主题色
PRIMARY_LT = RGBColor(0xE8, 0xEA, 0xF7)   # 主题色浅底
PRIMARY_MD = RGBColor(0x6B, 0x78, 0xD6)   # 中间调
INK = RGBColor(0x1A, 0x1A, 0x2E)          # 正文深色
GRAY = RGBColor(0x66, 0x66, 0x70)         # 次要灰
LINE_GRAY = RGBColor(0xD8, 0xD8, 0xE0)    # 分隔线
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
PLACE = RGBColor(0xEF, 0xF0, 0xF6)        # 占位色块底
PLACE_LINE = RGBColor(0xB9, 0xC0, 0xE6)   # 占位色块描边

FONT = "微软雅黑"

prs = Presentation()
prs.slide_width = Mm(297)      # A4 横版宽
prs.slide_height = Mm(210)     # A4 横版高
BLANK = prs.slide_layouts[6]

PAGE_W = prs.slide_width / 914400.0    # ≈ 11.69 in
PAGE_H = prs.slide_height / 914400.0   # ≈ 8.27 in
MX = 0.6                                # 左右页边距
CL = MX                                 # 内容左边界
CW = PAGE_W - 2 * MX                    # 内容宽 ≈ 10.49
CR = PAGE_W - MX                        # 内容右边界


def slide():
    return prs.slides.add_slide(BLANK)


def _set_font(run, size, color, bold, name):
    run.font.size = Pt(size)
    run.font.color.rgb = color
    run.font.bold = bold
    run.font.name = name
    rPr = run._r.get_or_add_rPr()
    ea = rPr.find(qn('a:ea'))
    if ea is None:
        ea = rPr.makeelement(qn('a:ea'), {})
        rPr.append(ea)
    ea.set('typeface', name)


def textbox(s, x, y, w, h, anchor=MSO_ANCHOR.TOP):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    return tb, tf


def add_para(tf, text, size, color=INK, bold=False, align=PP_ALIGN.LEFT,
             name=FONT, space_after=4, space_before=0, line=1.15, first=False,
             bullet=False, level=0):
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
    _set_font(r, size, color, bold, name)
    if bullet:
        _add_bullet(p, color)
    else:
        _no_bullet(p)
    return p


def _no_bullet(p):
    pPr = p._p.get_or_add_pPr()
    for tag in ('a:buChar', 'a:buAutoNum', 'a:buNone'):
        e = pPr.find(qn(tag))
        if e is not None:
            pPr.remove(e)
    pPr.append(pPr.makeelement(qn('a:buNone'), {}))


def _add_bullet(p, color):
    pPr = p._p.get_or_add_pPr()
    pPr.set('indent', '-182880')
    pPr.set('marL', '182880')
    for tag in ('a:buChar', 'a:buAutoNum', 'a:buNone'):
        e = pPr.find(qn(tag))
        if e is not None:
            pPr.remove(e)
    buFont = pPr.makeelement(qn('a:buFont'), {'typeface': 'Arial'})
    buChar = pPr.makeelement(qn('a:buChar'), {'char': '▪'})
    pPr.append(buFont)
    pPr.append(buChar)


def rect(s, x, y, w, h, fill, line=None, line_w=0, shape=MSO_SHAPE.RECTANGLE):
    sp = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is None:
        sp.fill.background()
    else:
        sp.fill.solid()
        sp.fill.fore_color.rgb = fill
    if line is None:
        sp.line.fill.background()
    else:
        sp.line.color.rgb = line
        sp.line.width = Pt(line_w)
    sp.shadow.inherit = False
    return sp


def shape_text(sp, lines, default_size=12):
    tf = sp.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.12)
    tf.margin_right = Inches(0.12)
    tf.margin_top = Inches(0.06)
    tf.margin_bottom = Inches(0.06)
    first = True
    for ln in lines:
        add_para(tf, ln['text'], ln.get('size', default_size),
                 ln.get('color', INK), ln.get('bold', False),
                 ln.get('align', PP_ALIGN.CENTER), FONT,
                 ln.get('space_after', 2), ln.get('space_before', 0),
                 ln.get('line', 1.1), first=first)
        first = False


def placeholder(s, x, y, w, h, label, sub=""):
    sp = rect(s, x, y, w, h, PLACE, PLACE_LINE, 1.25)
    ln = sp.line._get_or_add_ln()
    d = ln.makeelement(qn('a:prstDash'), {'val': 'dash'})
    ln.append(d)
    tf = sp.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    add_para(tf, label, 13, PRIMARY, True, PP_ALIGN.CENTER, FONT, 2, first=True)
    if sub:
        add_para(tf, sub, 10, GRAY, False, PP_ALIGN.CENTER, FONT, 0)
    return sp


def client_wall(s, x, y, w, h, names, cols=4, gap=0.12, fs=9):
    """客户名填充墙：网格化白底圆角卡片，替代空占位框。"""
    rows = (len(names) + cols - 1) // cols
    cw = (w - gap * (cols - 1)) / cols
    ch = (h - gap * (rows - 1)) / rows
    if ch > 0.66:           # 短列表时避免卡片过高显空
        ch = 0.66
    k = 0
    for r in range(rows):
        for c in range(cols):
            if k >= len(names):
                break
            bx = x + c * (cw + gap)
            by = y + r * (ch + gap)
            box = rect(s, bx, by, cw, ch, WHITE, PLACE_LINE, 1.0,
                       MSO_SHAPE.ROUNDED_RECTANGLE)
            shape_text(box, [{'text': names[k], 'size': fs, 'color': GRAY,
                              'bold': False, 'line': 1.0}])
            k += 1


def tag_cloud(s, x, y, w, tags, fs=10.5, ph=0.42, gap=0.14, vgap=0.12):
    """标签云：自动换行的胶囊标签，用于功能安全产品覆盖。返回占用高度。"""
    cx, cy = x, y
    for t in tags:
        tw = 0.16 + len(t) * (fs / 72.0) * 1.05 + 0.2
        if cx + tw > x + w and cx > x:
            cx = x
            cy += ph + vgap
        cap = rect(s, cx, cy, tw, ph, PRIMARY_LT, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
        shape_text(cap, [{'text': t, 'size': fs, 'color': PRIMARY, 'bold': False}])
        cx += tw + gap
    return (cy + ph) - y


def page_header(s, kicker, title):
    rect(s, CL, 0.5, 0.12, 0.58, PRIMARY)
    tb, tf = textbox(s, CL + 0.25, 0.46, CW - 0.25, 0.78)
    add_para(tf, kicker, 10.5, PRIMARY, True, PP_ALIGN.LEFT, FONT, 1, first=True)
    add_para(tf, title, 21, INK, True, PP_ALIGN.LEFT, FONT, 0)
    rect(s, CL + 0.25, 1.28, CW - 0.25, 0.022, LINE_GRAY)


def footer(s, n):
    tb, tf = textbox(s, CL + 0.25, PAGE_H - 0.5, 7, 0.32)
    add_para(tf, "先起公司 Initiative-QI  |  汽车电子安全与质量技术服务",
             8, GRAY, False, PP_ALIGN.LEFT, FONT, 0, first=True)
    tb2, tf2 = textbox(s, CR - 3.0, PAGE_H - 0.5, 3.0, 0.32)
    add_para(tf2, "Copyright© 2026 先起公司   " + str(n),
             8, GRAY, False, PP_ALIGN.RIGHT, FONT, 0, first=True)


print("helpers ready  PAGE:", round(PAGE_W, 2), round(PAGE_H, 2))

# ============================================================
# 1. 封面
# ============================================================
s = slide()
rect(s, 0, 0, PAGE_W, PAGE_H, PRIMARY)
# 右侧装饰几何块
rect(s, PAGE_W - 3.4, 0, 3.4, PAGE_H, RGBColor(0x07, 0x1A, 0x93))
rect(s, PAGE_W - 1.8, 0, 1.8, PAGE_H, RGBColor(0x05, 0x14, 0x78))
# logo 占位
lg = rect(s, 0.9, 0.85, 2.2, 0.72, None, WHITE, 1.25)
shape_text(lg, [{'text': 'LOGO 占位', 'size': 12, 'color': WHITE, 'bold': True}])
# 主标题
tb, tf = textbox(s, 0.9, 2.9, 7.2, 3.0)
add_para(tf, "先起公司", 50, WHITE, True, PP_ALIGN.LEFT, FONT, 4, first=True, line=1.0)
add_para(tf, "业务介绍", 50, WHITE, True, PP_ALIGN.LEFT, FONT, 12, line=1.0)
add_para(tf, "Initiative-QI  |  汽车电子安全与质量技术服务",
         15, RGBColor(0xC9, 0xCF, 0xF2), False, PP_ALIGN.LEFT, FONT, 0)
# 底部能力关键词条
tb2, tf2 = textbox(s, 0.9, PAGE_H - 1.5, 7.4, 1.0)
add_para(tf2, "ASPICE  ·  功能安全 ISO 26262  ·  SOTIF", 13, WHITE, True,
         PP_ALIGN.LEFT, FONT, 5, first=True)
add_para(tf2, "AI Safety ISO/PAS 8800  ·  网络信息安全 ISO 21434", 13, WHITE,
         True, PP_ALIGN.LEFT, FONT, 0)

# ============================================================
# 2. 公司简介 + 业务版图总览
# ============================================================
s = slide()
page_header(s, "COMPANY OVERVIEW", "公司简介与业务版图")
tb, tf = textbox(s, CL + 0.25, 1.55, CW - 0.25, 1.3)
add_para(tf, "先起公司（Initiative-QI）是一家专业的汽车电子技术服务商，围绕汽车研发的"
         "「质量过程」与「安全合规」，提供咨询、培训、评估、认证及人员资质培养的一体化技术服务。",
         13, INK, False, PP_ALIGN.LEFT, FONT, 0, first=True, line=1.4)
# 5 条业务线卡片
lines = [
    ("ASPICE", "汽车软件过程", "90+", "服务客户"),
    ("功能安全", "ISO 26262", "400+", "客户项目"),
    ("SOTIF", "预期功能安全", "15+", "落地项目"),
    ("AI Safety", "ISO/PAS 8800", "7+", "服务客户"),
    ("网络信息安全", "ISO 21434 / R155", "50+", "服务客户"),
]
n = len(lines)
gap = 0.22
cw = (CW - gap * (n - 1)) / n
cx = CL
cy = 3.05
ch = 3.0
for (en, cn, num, lab) in lines:
    card = rect(s, cx, cy, cw, ch, WHITE, LINE_GRAY, 1.0, MSO_SHAPE.ROUNDED_RECTANGLE)
    rect(s, cx, cy, cw, 0.16, PRIMARY)
    tf = card.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = Inches(0.1); tf.margin_right = Inches(0.1)
    tf.margin_top = Inches(0.38); tf.margin_bottom = Inches(0.1)
    add_para(tf, en, 14, PRIMARY, True, PP_ALIGN.CENTER, FONT, 1, first=True, line=1.05)
    add_para(tf, cn, 10, GRAY, False, PP_ALIGN.CENTER, FONT, 14)
    add_para(tf, num, 32, INK, True, PP_ALIGN.CENTER, FONT, 0, space_before=4)
    add_para(tf, lab, 10, GRAY, False, PP_ALIGN.CENTER, FONT, 0)
    cx += cw + gap
# 一句话定位
band = rect(s, CL, 6.45, CW, 0.8, PRIMARY_LT, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
shape_text(band, [{'text': "一站式覆盖「过程能力 + 三大安全 + 信息安全」，是国内少数能提供多标准融合服务的第三方技术伙伴。",
                   'size': 13, 'color': PRIMARY, 'bold': True}])
footer(s, 2)

print("slide 1-2 done")

# ============================================================
# 3. 核心优势 / 为什么选我们
# ============================================================
s = slide()
page_header(s, "WHY US", "核心优势 · 为什么选择我们")
COLL = CL                       # 左列左边界
COLLW = CW * 0.5 - 0.18         # 左列宽
COLR = CL + CW * 0.5 + 0.18     # 右列左边界
COLRW = CW * 0.5 - 0.18         # 右列宽
# 左：融合能力
left = rect(s, COLL, 1.55, COLLW, 5.4, WHITE, LINE_GRAY, 1.0, MSO_SHAPE.ROUNDED_RECTANGLE)
rect(s, COLL, 1.55, COLLW, 0.6, PRIMARY, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
tbh, tfh = textbox(s, COLL + 0.22, 1.63, COLLW - 0.4, 0.45, MSO_ANCHOR.MIDDLE)
add_para(tfh, "全栈融合能力", 15, WHITE, True, PP_ALIGN.LEFT, FONT, 0, first=True)
tb, tf = textbox(s, COLL + 0.28, 2.45, COLLW - 0.56, 4.4)
fusion = [
    "国内少数同时具备 ASPICE 最高级评估师、功能安全、SOTIF、AI Safety、网络信息安全资质的团队",
    "可提供 ASPICE + ISO 26262 + 网络安全 + SOTIF 的多标准「融合辅导」，规避多学科实施冲突",
    "专家平均领域经验近 20 年，全部来自国内知名整车厂与一级供应商",
    "打通「培训赋能 → 合规咨询 → 工程落地 → 审核认证」全业务链条",
    "为客户输出可落地、可量产的一体化解决方案，而非单点合规",
]
first = True
for t in fusion:
    add_para(tf, t, 12, INK, False, PP_ALIGN.LEFT, FONT, 11, first=first, line=1.3, bullet=True)
    first = False
# 右：首发里程碑
tbr, tfr = textbox(s, COLR, 1.6, COLRW, 0.45)
add_para(tfr, "行业里程碑 · 多个「首个 / 首批」", 15, PRIMARY, True, PP_ALIGN.LEFT, FONT, 0, first=True)
miles = [
    ("2025.11", "全球首个 SOTIF 产品落地及认证项目（商汤绝影）"),
    ("2025", "国内首批取得 AI Safety Auditor 资质的专家团队"),
    ("2011", "核心专家自 2011 年即取得 Automotive SPICE® 评估师资质"),
    ("—", "中国大陆首批获 SGS 认证的汽车功能安全 Assessor / Auditor"),
    ("—", "拥有 6 名以中文为母语的 Principal Assessor（最高级评估师）"),
]
my = 2.25
bh = 0.82
for (yr, txt) in miles:
    rect(s, COLR, my, 0.14, bh, PRIMARY)
    badge = rect(s, COLR + 0.24, my, 1.12, bh, PRIMARY_LT, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    shape_text(badge, [{'text': yr, 'size': 12, 'color': PRIMARY, 'bold': True}])
    tbx, tfx = textbox(s, COLR + 1.5, my, COLRW - 1.5, bh, MSO_ANCHOR.MIDDLE)
    add_para(tfx, txt, 11.5, INK, False, PP_ALIGN.LEFT, FONT, 0, first=True, line=1.2)
    my += bh + 0.14
footer(s, 3)

# ============================================================
# 4. 团队资质矩阵 + 客户 Logo 墙
# ============================================================
s = slide()
page_header(s, "TEAM & CLIENTS", "团队资质矩阵与服务客户")
# 资质矩阵表（左）
tb, tf = textbox(s, COLL, 1.55, COLLW, 0.4)
add_para(tf, "专家资质矩阵", 14, PRIMARY, True, PP_ALIGN.LEFT, FONT, 0, first=True)
matrix = [
    ("领域", "团队规模 / 核心资质"),
    ("ASPICE", "3 Instructor · 6 Principal · 2 Competent Assessor"),
    ("功能安全 ISO 26262", "资深专家 7 名 · SGS 授权 Assessor/Auditor 3 名"),
    ("SOTIF", "安全工程师 6 名 · 含 Auditor 2 名"),
    ("AI Safety", "AI 安全专家 3 名 · 含 Auditor 1 名"),
    ("网络信息安全", "安全工程师 6 名 · 含 Auditor 3 名"),
]
mw1 = COLLW * 0.42
mw2 = COLLW - mw1
ry = 2.05
for i, (a, b) in enumerate(matrix):
    head = (i == 0)
    fillc = PRIMARY if head else (WHITE if i % 2 else PRIMARY_LT)
    rh = 0.52 if head else 0.78
    c1 = rect(s, COLL, ry, mw1, rh, fillc, LINE_GRAY, 0.75)
    c2 = rect(s, COLL + mw1, ry, mw2, rh, fillc, LINE_GRAY, 0.75)
    tc = WHITE if head else PRIMARY
    shape_text(c1, [{'text': a, 'size': 11 if head else 10.5, 'color': tc, 'bold': True,
                     'align': PP_ALIGN.CENTER}])
    shape_text(c2, [{'text': b, 'size': 11 if head else 9.5, 'color': WHITE if head else INK,
                     'bold': head, 'align': PP_ALIGN.LEFT, 'line': 1.1}])
    ry += rh
# 客户墙（右）
tb, tf = textbox(s, COLR, 1.55, COLRW, 0.4)
add_para(tf, "部分服务客户", 14, PRIMARY, True, PP_ALIGN.LEFT, FONT, 0, first=True)
clients = ["上汽大众","比亚迪","吉利汽车","理想汽车","蔚来","华为","商汤绝影","德赛西威",
           "中科创达","BOSCH","Continental","千寻位置","延锋伟世通","禾赛科技","宁德时代","东软睿驰",
           "赢彻科技","耐世特","UAES","普瑞均胜"]
client_wall(s, COLR, 2.05, COLRW, 4.4, clients, cols=4, gap=0.12, fs=9.5)
tb, tf = textbox(s, COLR, 6.55, COLRW, 0.32)
add_para(tf, "* 以上为部分已公开授权客户", 9, GRAY, False, PP_ALIGN.LEFT, FONT, 0, first=True)
footer(s, 4)

print("slide 3-4 done")

# ============================================================
# 5-14. 五条业务线 —— 统一 2 页模板（A4 版）
# ============================================================
def line_overview(name_cn, name_en, page, kpis, highlights):
    """第1页：概述 / 资质。kpis: [(num,label)...]  highlights: [str...]"""
    s = slide()
    page_header(s, name_en + " · 概述", name_cn + " — 团队与资质")
    # KPI 卡片行
    n = len(kpis)
    gap = 0.22
    cw = (CW - gap * (n - 1)) / n
    cx, cy, ch = CL, 1.65, 1.7
    for (num, lab) in kpis:
        card = rect(s, cx, cy, cw, ch, PRIMARY, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
        tf = card.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_top = Inches(0.05); tf.margin_bottom = Inches(0.05)
        add_para(tf, num, 30, WHITE, True, PP_ALIGN.CENTER, FONT, 2, first=True, line=1.0)
        add_para(tf, lab, 10.5, RGBColor(0xD5,0xD9,0xF2), False, PP_ALIGN.CENTER, FONT, 0, line=1.05)
        cx += cw + gap
    # 团队与资质亮点
    tb, tf = textbox(s, CL, 3.7, CW, 0.4)
    add_para(tf, "团队与资质亮点", 14, PRIMARY, True, PP_ALIGN.LEFT, FONT, 0, first=True)
    box = rect(s, CL, 4.15, CW, 2.95, WHITE, LINE_GRAY, 1.0, MSO_SHAPE.ROUNDED_RECTANGLE)
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = Inches(0.32); tf.margin_right = Inches(0.32)
    tf.margin_top = Inches(0.26); tf.margin_bottom = Inches(0.18)
    first = True
    for h in highlights:
        add_para(tf, h, 12.5, INK, False, PP_ALIGN.LEFT, FONT, 10, first=first, line=1.3, bullet=True)
        first = False
    footer(s, page)


def line_exp_service(name_cn, name_en, page, exp_intro, oem, sup,
                     clients_pub, services, products=None):
    """第2页：经验 + 服务。clients_pub: list[str] 客户名；products: 可选标签云。"""
    s = slide()
    page_header(s, name_en + " · 经验与服务", name_cn + " — 项目经验与可提供的服务")
    LW = CW * 0.62                  # 左栏宽
    RW = CW - LW - 0.25             # 右栏（可提供服务）宽
    RX = CL + LW + 0.25
    # 左上：经验简述
    tb, tf = textbox(s, CL, 1.55, LW, 1.3)
    add_para(tf, exp_intro, 11.5, INK, False, PP_ALIGN.LEFT, FONT, 0, first=True, line=1.3)
    # OEM / Supplier 两个小块
    yb = 2.95
    if oem or sup:
        ob = rect(s, CL, yb, 1.6, 0.82, PRIMARY_LT, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
        shape_text(ob, [{'text': oem, 'size': 16, 'color': PRIMARY, 'bold': True, 'space_after':1},
                        {'text': "OEM 主机厂", 'size': 9, 'color': GRAY}])
        sb = rect(s, CL + 1.75, yb, 1.6, 0.82, PRIMARY_LT, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
        shape_text(sb, [{'text': sup, 'size': 16, 'color': PRIMARY, 'bold': True, 'space_after':1},
                        {'text': "各级供应商", 'size': 9, 'color': GRAY}])
    # 产品覆盖标签云（仅功能安全用）
    cy = (yb + 1.0) if (oem or sup) else 2.95
    if products:
        tb, tf = textbox(s, CL, cy, LW, 0.32)
        add_para(tf, "产品覆盖", 12, PRIMARY, True, PP_ALIGN.LEFT, FONT, 0, first=True)
        used = tag_cloud(s, CL, cy + 0.42, LW, products, fs=10, ph=0.4, gap=0.12, vgap=0.1)
        cy = cy + 0.42 + used + 0.2
    # 左下：已公开客户墙
    tb, tf = textbox(s, CL, cy, LW, 0.32)
    add_para(tf, "通过评估并已公开授权的部分客户", 11.5, PRIMARY, True,
             PP_ALIGN.LEFT, FONT, 0, first=True)
    wall_h = 7.0 - (cy + 0.42)
    cols = 4 if len(clients_pub) > 10 else 3
    client_wall(s, CL, cy + 0.42, LW, max(wall_h, 1.0), clients_pub, cols=cols,
                gap=0.1, fs=9)
    # 右：可提供的服务
    rect(s, RX, 1.55, RW, 5.45, PRIMARY, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    tbh, tfh = textbox(s, RX + 0.28, 1.75, RW - 0.5, 0.45)
    add_para(tfh, "可提供的服务", 15, WHITE, True, PP_ALIGN.LEFT, FONT, 0, first=True)
    tb, tf = textbox(s, RX + 0.28, 2.5, RW - 0.56, 4.4)
    first = True
    for sv in services:
        add_para(tf, sv, 12, WHITE, False, PP_ALIGN.LEFT, FONT, 13, first=first, line=1.25, bullet=True)
        first = False
    footer(s, page)


print("templates ready")

# ---- 业务线数据 ----
# ASPICE
line_overview("Automotive SPICE", "ASPICE", 5,
    [("90+","服务客户"), ("11","评估师/讲师"), ("20+ 年","平均经验"), ("6","母语 Principal")],
    ["intacs 授权的 Training Provider；国内第三方中 ASPICE 评估师团队规模位居前列",
     "3 名 Instructor、6 名 Principal Assessor、2 名 Competent Assessor",
     "核心专家自 2011 年起即取得 Automotive SPICE® Assessor 资质",
     "拥有 6 名以中文为母语的 Principal Assessor（最高级评估师资质）",
     "同时具备 ASPICE 最高级评估师与 CMMI 主任评估师资质，并涵盖功能安全、网络安全评估资质"])
line_exp_service("Automotive SPICE", "ASPICE", 6,
    "自成立之初即为 90 余家客户提供 ASPICE 咨询与评估服务，多次辅导客户通过第二/第三方 "
    "CL-1 / CL-2 / CL-3 评估，满足 VW、BMW、BOSCH、奔驰、Continental、Audi、Stellantis 等对供应商的要求。",
    "16 家", "79 家",
    ["千寻位置","上汽大众","上汽大通","商汤科技","中科创达","德赛西威","移远通信","国汽智控",
     "上汽零束","比亚迪研究院","吉利研究院","延锋伟世通","东软集团","欣锐科技","博世华域","法雷奥"],
    ["达成 CL-1 / CL-2 / CL-3 的定制化咨询", "ASPICE 体系培训与公开课",
     "过程评估与差距分析（Gap Assessment）", "评估前预评估与改进辅导",
     "人员资质培训与能力培养", "多标准融合实施辅导"])

print("slide 5-6 (ASPICE) done")

# 功能安全 ISO 26262
line_overview("功能安全 ISO 26262", "Functional Safety", 7,
    [("400+","客户项目"), ("200+","通过三方认证"), ("70%+","国内发证占比"), ("7","资深专家")],
    ["中国大陆首批获得 SGS 认证的汽车功能安全专家",
     "SGS 授权的中国大陆首批汽车功能安全 Assessor 和 Auditor（3 名）",
     "同时拥有功能安全评估资质与 ASPICE 最高级评估师资质（Principal Assessor）",
     "资深专家 7 名，平均领域经验近 20 年",
     "为 30 余家客户提供 ASPICE + ISO 26262 融合的技术服务"])
line_exp_service("功能安全 ISO 26262", "Functional Safety", 8,
    "为 400 余家客户项目提供 ISO 26262 培训、咨询与认证服务，其中 200 多个项目成功通过第三方"
    "评估认证（占国内功能安全发证量 70% 以上）。",
    "", "",
    ["吉利","上汽乘用车","比亚迪","宇通客车","奇瑞","蔚来","理想","北汽福田",
     "BOSCH","APTIV","伟世通","华为","宁德时代","禾赛科技","耐世特","东软睿驰"],
    ["概念阶段 HARA 与安全目标定义", "系统/硬件/软件安全开发咨询",
     "功能安全体系建设与流程裁剪", "功能安全评估与认证支持",
     "ISO 26262 培训与人员能力培养", "ASPICE + 功能安全融合辅导"],
    products=["BMS 电池管理","电机控制器","整车控制器 VCU","DC/DC","发动机管理 EMS",
              "变速箱控制 TCU","电动助力转向 EPS","EPB","车用仪表","玻璃升降器",
              "ABS/ESP","BCM","ADAS","自动驾驶","域控制器","芯片 IP/IC"])

print("slide 7-8 (FuSa) done")

# SOTIF
line_overview("预期功能安全 SOTIF", "SOTIF", 9,
    [("15+","落地项目"), ("6","安全工程师"), ("2","SOTIF Auditor"), ("2019","起步年份")],
    ["国内最早取得 SOTIF Auditor 资质的专家团队",
     "现有 SOTIF 安全工程师 6 位，包括 SOTIF 审核员 2 位",
     "自 2019 年起协助客户开展 SOTIF 研究，成功应用于 AEB、HWP（L3 准入）、LiDAR、DMS 等",
     "2025 年 11 月，支持商汤绝影完成全球第一个 SOTIF 产品落地及认证项目",
     "已支持超过 15 个客户开展 SOTIF 项目研发"])
line_exp_service("预期功能安全 SOTIF", "SOTIF", 10,
    "凭借国内领先的专家团队，为 15 余家客户提供 SOTIF 培训、咨询与评估服务，客户涵盖 OEM 与各级"
    "供应商，多次辅导客户通过第二/第三方实施的 SOTIF 评估。",
    "6 家", "9 家",
    ["比亚迪","长安汽车","吉利汽车","理想汽车","极氪自动驾驶","华为","江铃 JMC",
     "滴滴自动驾驶","商汤绝影","上海智驾科技","中国汽研"],
    ["SOTIF 危害识别与场景分析", "触发条件与功能不足分析",
     "SOTIF 验证与确认策略", "SOTIF 评估与认证支持",
     "SOTIF 专项培训", "ASPICE / 功能安全 / SOTIF 多模型融合"])

print("slide 9-10 (SOTIF) done")

# AI Safety
line_overview("AI Safety 汽车 AI 安全", "AI Safety · ISO/PAS 8800", 11,
    [("7+","服务客户"), ("3","AI 安全专家"), ("1","AI Safety Auditor"), ("2025","深度参与")],
    ["国内首批取得 AI Safety Auditor 资质的专家团队",
     "对标 ISO/PAS 8800 汽车 AI 安全标准，现有 AI 安全专家 3 位（含审核员 1 位）",
     "自 2025 年起深度参与客户 AI Safety 体系建设与产品开发",
     "已服务 7 余家客户，覆盖体系搭建与产品开发全场景",
     "正在推进国内首个 AI Safety 产品开发与认证项目"])
line_exp_service("AI Safety 汽车 AI 安全", "AI Safety · ISO/PAS 8800", 12,
    "凭借国内领先的专家团队，已为 7 余家客户提供 AI Safety 培训、咨询与评估服务；正在推进及即将"
    "完成评估的客户超过 5 家，涵盖国际头部智能网联零部件供应商与头部传统 OEM。",
    "5 家", "2 家",
    ["吉利汽车","恒润科技","（多家客户评估中）"],
    ["AI Safety 体系搭建（ISO/PAS 8800）", "AI 安全产品开发咨询",
     "数据与模型安全保障实践", "AI Safety 评估与认证支持",
     "AI Safety 培训赋能", "与功能安全 / SOTIF 的融合实施"])

print("slide 11-12 (AI Safety) done")

# 网络信息安全 Cybersecurity
line_overview("网络信息安全 Cybersecurity", "Cybersecurity · ISO 21434 / R155", 13,
    [("50+","服务客户"), ("6","安全工程师"), ("3","CS Auditor"), ("2016","深耕起点")],
    ["国内同时具备功能安全、ASPICE 最高级评估师、网络信息安全评估资质的复合型专家",
     "现有汽车 Cybersecurity 安全工程师 6 位，包括审核员 3 位",
     "核心顾问均具备十年以上汽车研发经验，自 2016 年深耕汽车网络信息安全十余年",
     "聚焦智能网联汽车全生命周期合规与技术落地（ISO/SAE 21434、R155）",
     "打通培训、咨询、工程落地、审核认证全业务链条，提供一体化可量产方案"])
line_exp_service("网络信息安全 Cybersecurity", "Cybersecurity · ISO 21434 / R155", 14,
    "拥有体系建设、产品合规咨询、认证落地全流程经验，深度熟悉 OEM、Tier1、Tier2 及 IC/IP 芯片企业"
    "的研发流程与量产交付痛点，多次辅导客户通过第二/第三方实施的 Cybersecurity 评估，项目通过率高。",
    "3 家", "52 家",
    ["比亚迪","北汽研究院","吉利研究院","商汤绝影","东软睿驰","亿纬锂能","智新科技","千寻位置",
     "TCL","轻舟智航","菲仕绿能","立讯电子"],
    ["网络安全管理体系（CSMS）建设", "TARA 威胁分析与风险评估",
     "产品全生命周期合规咨询", "R155 / ISO 21434 认证支持",
     "网络信息安全培训赋能", "多标准融合一体化解决方案"])

print("slide 13-14 (Cybersecurity) done")

# ============================================================
# 15. 合作流程 / 服务模式
# ============================================================
s = slide()
page_header(s, "HOW WE WORK", "合作流程与服务模式")
tb, tf = textbox(s, CL, 1.55, CW, 0.6)
add_para(tf, "从能力赋能到合规交付，四步闭环、贯穿项目全生命周期。", 13.5, INK, False,
         PP_ALIGN.LEFT, FONT, 0, first=True)
steps = [
    ("01", "培训赋能", "标准导入与人员能力培养，建立团队共识"),
    ("02", "合规咨询", "差距分析、体系裁剪与方案设计"),
    ("03", "工程落地", "嵌入研发流程，输出可量产的工程交付"),
    ("04", "审核认证", "预评估、评估与第三方认证支持"),
]
n = len(steps)
gap = 0.36
cw = (CW - gap * (n - 1)) / n
cx, cy, ch = CL, 2.7, 3.4
for i, (no, t, d) in enumerate(steps):
    card = rect(s, cx, cy, cw, ch, WHITE, LINE_GRAY, 1.0, MSO_SHAPE.ROUNDED_RECTANGLE)
    rect(s, cx, cy, cw, 0.18, PRIMARY)
    circ = rect(s, cx + cw/2 - 0.5, cy + 0.5, 1.0, 1.0, PRIMARY, shape=MSO_SHAPE.OVAL)
    shape_text(circ, [{'text': no, 'size': 24, 'color': WHITE, 'bold': True}])
    tbx, tfx = textbox(s, cx + 0.15, cy + 1.8, cw - 0.3, 1.4)
    add_para(tfx, t, 15, PRIMARY, True, PP_ALIGN.CENTER, FONT, 8, first=True)
    add_para(tfx, d, 11, GRAY, False, PP_ALIGN.CENTER, FONT, 0, line=1.25)
    if i < n - 1:
        ax = cx + cw + 0.04
        rect(s, ax, cy + ch/2 - 0.15, gap - 0.08, 0.3, PRIMARY_MD, shape=MSO_SHAPE.RIGHT_ARROW)
    cx += cw + gap
# 融合服务条
band = rect(s, CL, 6.5, CW, 0.8, PRIMARY_LT, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
shape_text(band, [{'text': "多标准融合服务：ASPICE + 功能安全 + SOTIF + AI Safety + 网络信息安全，一支团队、统一规划，规避多学科实施冲突。",
                   'size': 12.5, 'color': PRIMARY, 'bold': True}])
footer(s, 15)

# ============================================================
# 16. 结尾页 / 联系方式 + CTA
# ============================================================
s = slide()
rect(s, 0, 0, PAGE_W, PAGE_H, PRIMARY)
rect(s, 0, 0, 0.32, PAGE_H, RGBColor(0x05, 0x14, 0x78))
tb, tf = textbox(s, 1.0, 2.0, PAGE_W - 2.0, 2.6)
add_para(tf, "让安全与质量，成为产品竞争力", 36, WHITE, True, PP_ALIGN.LEFT, FONT, 14, first=True, line=1.05)
add_para(tf, "无论您处于体系建设、产品研发还是合规认证的哪个阶段，先起公司都能提供"
         "「最适合」的一体化实施方案。", 15, RGBColor(0xD5,0xD9,0xF2), False,
         PP_ALIGN.LEFT, FONT, 0, line=1.35)
# 联系方式三块
contacts = [("联系电话", "电话占位 / xxx-xxxx-xxxx"),
            ("邮箱", "邮箱占位 / contact@xxx.com"),
            ("官网 / 公众号", "官网·公众号 占位")]
cnum = len(contacts)
cgap = 0.3
cw = (PAGE_W - 2.0 - cgap * (cnum - 1)) / cnum
cx, cy, ch = 1.0, 5.0, 1.6
for (t, d) in contacts:
    card = rect(s, cx, cy, cw, ch, RGBColor(0x07,0x1A,0x93), shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    tf = card.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.25); tf.margin_right = Inches(0.2)
    add_para(tf, t, 13, WHITE, True, PP_ALIGN.LEFT, FONT, 7, first=True)
    add_para(tf, d, 11, RGBColor(0xC9,0xCF,0xF2), False, PP_ALIGN.LEFT, FONT, 0, line=1.2)
    cx += cw + cgap
tb, tf = textbox(s, 1.0, PAGE_H - 0.8, PAGE_W - 2.0, 0.5)
add_para(tf, "先起公司 Initiative-QI    ·    Copyright© 2026", 11, RGBColor(0xC9,0xCF,0xF2),
         False, PP_ALIGN.LEFT, FONT, 0, first=True)

OUT = "先起公司业务介绍-重构版-A4.pptx"
prs.save(OUT)
print("SAVED:", OUT, "total slides:", len(prs.slides._sldIdLst))
