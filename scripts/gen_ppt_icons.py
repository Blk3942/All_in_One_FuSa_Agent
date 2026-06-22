"""一次性图标生成器：用 PIL 画一组单色线性图标（白色描边 + 透明底）。

产物落在 assets/ppt_themes/icons/*.png，渲染时由 theme.load_icon 按 brand 主色染色。
图标为 256×256、纯白线条/填充、透明背景，功能安全 PPT 常用语义集。
重跑幂等（覆盖）。运行：python scripts/gen_ppt_icons.py
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

SIZE = 256
W = "#FFFFFF"
LW = 16  # 线宽
OUT = Path(__file__).resolve().parents[1] / "assets" / "ppt_themes" / "icons"


def _canvas():
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img)


def _line(d, pts, width=LW):
    d.line(pts, fill=W, width=width, joint="curve")


def _poly(d, pts, width=LW, fill=None):
    d.polygon(pts, outline=W, width=width, fill=fill)


def _circle(d, box, width=LW, fill=None):
    d.ellipse(box, outline=W, width=width, fill=fill)


def _round(d, box, r, width=LW, fill=None):
    d.rounded_rectangle(box, radius=r, outline=W, width=width, fill=fill)


def shield(d):
    _poly(d, [(128, 28), (216, 64), (216, 140), (128, 228), (40, 140), (40, 64)])


def check(d):
    _circle(d, (32, 32, 224, 224))
    _line(d, [(82, 132), (116, 168), (180, 92)], width=20)


def gear(d):
    import math
    cx = cy = 128
    R, r = 92, 64
    pts = []
    teeth = 8
    for i in range(teeth * 2):
        ang = math.pi * i / teeth
        rad = R if i % 2 == 0 else r + 14
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    _poly(d, pts, width=12)
    _circle(d, (cx - 30, cy - 30, cx + 30, cy + 30), width=14)


def target(d):
    _circle(d, (36, 36, 220, 220))
    _circle(d, (78, 78, 178, 178))
    _circle(d, (114, 114, 142, 142), fill=W, width=0)


def document(d):
    _round(d, (64, 36, 192, 220), 14)
    for y in (96, 128, 160):
        _line(d, [(92, y), (164, y)], width=12)


def chart(d):
    _line(d, [(48, 40), (48, 208), (216, 208)], width=16)
    for i, h in enumerate((70, 120, 90, 150)):
        x = 78 + i * 36
        d.rectangle((x, 208 - h, x + 22, 208), fill=W)


def database(d):
    _circle(d, (56, 40, 200, 84), width=14)
    _line(d, [(56, 62), (56, 194)], width=14)
    _line(d, [(200, 62), (200, 194)], width=14)
    d.arc((56, 172, 200, 216), 0, 180, fill=W, width=14)
    d.arc((56, 106, 200, 150), 0, 180, fill=W, width=14)


def process(d):
    _round(d, (32, 100, 104, 156), 12)
    _round(d, (152, 100, 224, 156), 12)
    _line(d, [(104, 128), (152, 128)], width=14)
    d.polygon([(152, 116), (152, 140), (170, 128)], fill=W)


def warning(d):
    _poly(d, [(128, 36), (224, 212), (32, 212)])
    _line(d, [(128, 104), (128, 156)], width=18)
    _circle(d, (118, 176, 138, 196), fill=W, width=0)


def lock(d):
    _round(d, (60, 116, 196, 216), 16)
    d.arc((84, 56, 172, 156), 180, 360, fill=W, width=16)
    _circle(d, (118, 150, 138, 170), fill=W, width=0)


def eye(d):
    d.arc((36, 76, 220, 260), 180, 360, fill=W, width=16)
    d.arc((36, -4, 220, 180), 0, 180, fill=W, width=16)
    _circle(d, (104, 104, 152, 152), width=16)


def link(d):
    _round(d, (40, 104, 140, 152), 24)
    _round(d, (116, 104, 216, 152), 24)


def layers(d):
    _poly(d, [(128, 36), (220, 88), (128, 140), (36, 88)])
    _line(d, [(36, 128), (128, 180), (220, 128)], width=14)
    _line(d, [(36, 168), (128, 220), (220, 168)], width=14)


def clock(d):
    _circle(d, (36, 36, 220, 220))
    _line(d, [(128, 128), (128, 76)], width=14)
    _line(d, [(128, 128), (168, 150)], width=14)


def users(d):
    _circle(d, (78, 50, 150, 122))
    d.arc((52, 130, 176, 250), 180, 360, fill=W, width=16)
    _circle(d, (158, 70, 210, 122), width=14)


def flag(d):
    _line(d, [(64, 32), (64, 224)], width=16)
    _poly(d, [(64, 48), (200, 48), (168, 92), (200, 136), (64, 136)])


def search(d):
    _circle(d, (52, 52, 168, 168))
    _line(d, [(158, 158), (212, 212)], width=20)


def bolt(d):
    _poly(d, [(140, 28), (72, 140), (120, 140), (108, 228), (188, 104), (132, 104)], fill=W)


def cloud(d):
    d.arc((40, 110, 130, 200), 90, 270, fill=W, width=16)
    d.arc((96, 70, 200, 174), 200, 360, fill=W, width=16)
    _line(d, [(85, 200), (176, 200)], width=16)


def cube(d):
    _poly(d, [(128, 32), (216, 84), (216, 172), (128, 224), (40, 172), (40, 84)])
    _line(d, [(40, 84), (128, 132), (216, 84)], width=14)
    _line(d, [(128, 132), (128, 224)], width=14)


def standard(d):
    """书本/规范"""
    _round(d, (52, 44, 204, 212), 12)
    _line(d, [(128, 52), (128, 204)], width=14)
    for y in (88, 120, 152):
        _line(d, [(74, y), (110, y)], width=10)
        _line(d, [(146, y), (182, y)], width=10)


# ----------------------------------------------------------------------- #
# 扩充集：AI 安全 / 标准编制 / 数据质量语境（2026-06 新增）
# ----------------------------------------------------------------------- #
def translate(d):
    """翻译：文/A 双字符 + 转换箭头"""
    _line(d, [(54, 70), (118, 70)], width=14)
    _line(d, [(86, 70), (86, 150)], width=14)
    d.arc((54, 96, 118, 168), 0, 150, fill=W, width=14)
    _poly(d, [(150, 200), (180, 120), (210, 200)], width=0, fill=W)
    _line(d, [(160, 176), (200, 176)], width=12)
    _line(d, [(128, 118), (128, 150)], width=10)
    d.polygon([(116, 140), (140, 140), (128, 158)], fill=W)


def language(d):
    """语言：地球经纬"""
    _circle(d, (40, 40, 216, 216))
    _line(d, [(40, 128), (216, 128)], width=12)
    d.arc((86, 40, 170, 216), 0, 360, fill=W, width=12)
    _line(d, [(128, 40), (128, 216)], width=10)


def book(d):
    """打开的书 / 条款"""
    _line(d, [(128, 64), (128, 196)], width=14)
    d.arc((40, 50, 130, 150), 250, 360, fill=W, width=14)
    _line(d, [(40, 64), (40, 196)], width=14)
    _line(d, [(40, 196), (128, 196)], width=14)
    d.arc((126, 50, 216, 150), 180, 290, fill=W, width=14)
    _line(d, [(216, 64), (216, 196)], width=14)
    _line(d, [(128, 196), (216, 196)], width=14)


def scale(d):
    """天平：权衡 / 合规"""
    _line(d, [(128, 40), (128, 200)], width=14)
    _line(d, [(64, 76), (192, 76)], width=14)
    _circle(d, (118, 30, 138, 50), fill=W, width=0)
    d.arc((40, 76, 88, 140), 0, 180, fill=W, width=12)
    d.arc((168, 76, 216, 140), 0, 180, fill=W, width=12)
    _line(d, [(88, 200), (168, 200)], width=14)


def merge(d):
    """合并 / 融合：两路汇一"""
    _line(d, [(56, 48), (56, 96)], width=16)
    _line(d, [(200, 48), (200, 96)], width=16)
    d.arc((56, 96, 128, 168), 270, 360, fill=W, width=16)
    d.arc((128, 96, 200, 168), 180, 270, fill=W, width=16)
    _line(d, [(128, 150), (128, 216)], width=16)
    d.polygon([(108, 196), (148, 196), (128, 226)], fill=W)


def lifecycle(d):
    """生命周期：循环箭头"""
    import math
    cx = cy = 128
    d.arc((48, 48, 208, 208), 30, 300, fill=W, width=16)
    a = math.radians(300)
    tx, ty = cx + 80 * math.cos(a), cy + 80 * math.sin(a)
    d.polygon([(tx - 18, ty - 6), (tx + 6, ty - 22), (tx + 14, ty + 12)], fill=W)


def model(d):
    """神经网络 / AI 模型"""
    nodes = [(56, 72), (56, 184), (128, 128), (200, 72), (200, 184)]
    for a in (0, 1):
        for b in (3, 4):
            _line(d, [nodes[a], nodes[2]], width=8)
            _line(d, [nodes[2], nodes[b]], width=8)
    for x, y in nodes:
        _circle(d, (x - 18, y - 18, x + 18, y + 18), fill=W, width=0)


def dataset(d):
    """数据集：堆叠卡片"""
    _round(d, (60, 52, 196, 104), 8)
    _round(d, (60, 104, 196, 156), 8)
    _round(d, (60, 156, 196, 208), 8)
    for y in (78, 130, 182):
        _circle(d, (84, y - 8, 100, y + 8), fill=W, width=0)


def feedback(d):
    """反馈：对话气泡 + 回弧"""
    _round(d, (40, 52, 184, 152), 16)
    d.polygon([(72, 152), (72, 188), (104, 152)], fill=W)
    for x in (78, 112, 146):
        _circle(d, (x - 7, 95, x + 7, 109), fill=W, width=0)
    d.arc((150, 120, 222, 200), 200, 20, fill=W, width=12)


def calendar(d):
    """日历 / 里程碑"""
    _round(d, (44, 60, 212, 208), 12)
    _line(d, [(44, 100), (212, 100)], width=12)
    _line(d, [(84, 44), (84, 76)], width=14)
    _line(d, [(172, 44), (172, 76)], width=14)
    for r in (130, 168):
        for c in (78, 128, 178):
            _circle(d, (c - 9, r - 9, c + 9, r + 9), fill=W, width=0)


def compare(d):
    """对比：双栏天平柱"""
    d.rectangle((56, 110, 102, 208), outline=W, width=14)
    d.rectangle((154, 70, 200, 208), outline=W, width=14)
    _line(d, [(40, 208), (216, 208)], width=14)


def gap(d):
    """缺口：断裂 / 缺失"""
    _line(d, [(40, 128), (104, 128)], width=18)
    _line(d, [(152, 128), (216, 128)], width=18)
    _line(d, [(120, 96), (120, 160)], width=10)
    _line(d, [(136, 96), (136, 160)], width=10)


def fmt(d):
    """格式规范：带角标的文档"""
    _poly(d, [(64, 40), (164, 40), (196, 72), (196, 216), (64, 216)])
    _line(d, [(164, 40), (164, 72)], width=12)
    _line(d, [(164, 72), (196, 72)], width=12)
    for y in (108, 140, 172):
        _line(d, [(88, y), (172, y)], width=10)


def audit(d):
    """审查：放大镜 + 勾"""
    _circle(d, (52, 52, 156, 156))
    _line(d, [(148, 148), (208, 208)], width=18)
    _line(d, [(78, 104), (98, 124)], width=12)
    _line(d, [(98, 124), (132, 84)], width=12)


def puzzle(d):
    """拼图：补充 / 融合块"""
    _round(d, (56, 56, 200, 200), 12)
    _circle(d, (110, 36, 146, 72), fill=W, width=0)
    _circle(d, (182, 110, 218, 146), fill=W, width=0)


def target_check(d):
    """达标：同心靶 + 中心实心点"""
    _circle(d, (40, 40, 216, 216))
    _circle(d, (78, 78, 178, 178))
    _circle(d, (110, 110, 146, 146), fill=W, width=0)


def branch(d):
    """分支：架构 / 派生"""
    _circle(d, (104, 36, 152, 84), width=14)
    _circle(d, (40, 172, 88, 220), width=14)
    _circle(d, (168, 172, 216, 220), width=14)
    _line(d, [(128, 84), (128, 128)], width=12)
    _line(d, [(64, 172), (64, 140), (192, 140), (192, 172)], width=12)


def shield_check(d):
    """安全验证：盾 + 勾"""
    _poly(d, [(128, 32), (210, 64), (210, 134), (128, 220), (46, 134), (46, 64)])
    _line(d, [(94, 122), (118, 148)], width=16)
    _line(d, [(118, 148), (166, 90)], width=16)


def network(d):
    """系统集成：节点网络"""
    pts = [(128, 44), (56, 128), (200, 128), (96, 208), (160, 208)]
    for a, b in [(0, 1), (0, 2), (1, 3), (2, 4), (3, 4), (1, 2)]:
        _line(d, [pts[a], pts[b]], width=8)
    for x, y in pts:
        _circle(d, (x - 16, y - 16, x + 16, y + 16), fill=W, width=0)


def rule(d):
    """规则兜底：盾形栅栏"""
    _poly(d, [(128, 36), (206, 66), (206, 140), (128, 220), (50, 140), (50, 66)])
    for x in (98, 128, 158):
        _line(d, [(x, 80), (x, 168)], width=10)
    _line(d, [(86, 124), (170, 124)], width=10)


def filter_funnel(d):
    """筛选 / 数据处理：漏斗"""
    _poly(d, [(48, 56), (208, 56), (148, 132), (148, 200), (108, 224), (108, 132)])


def metric(d):
    """指标 / 验收准则：仪表"""
    d.arc((44, 64, 212, 232), 180, 360, fill=W, width=16)
    import math
    a = math.radians(225)
    _line(d, [(128, 148), (128 + 64 * math.cos(a), 148 + 64 * math.sin(a))], width=14)
    _circle(d, (116, 136, 140, 160), fill=W, width=0)


def alert_doc(d):
    """问题清单：文档 + 感叹"""
    _round(d, (52, 40, 176, 216), 10)
    _line(d, [(132, 92), (132, 140)], width=14)
    _circle(d, (123, 160, 141, 178), fill=W, width=0)
    for y in (92, 124, 156):
        _line(d, [(78, y), (104, y)], width=8)


def handshake(d):
    """协作 / 分工"""
    d.arc((40, 96, 130, 186), 200, 340, fill=W, width=14)
    d.arc((126, 96, 216, 186), 200, 340, fill=W, width=14)
    _line(d, [(108, 150), (148, 150)], width=18)


def roadmap(d):
    """后续计划：路径 + 节点"""
    _line(d, [(48, 200), (108, 200), (108, 128), (168, 128), (168, 64), (208, 64)],
          width=14)
    for x, y in [(48, 200), (108, 128), (168, 64)]:
        _circle(d, (x - 14, y - 14, x + 14, y + 14), fill=W, width=0)


ICONS = {
    "shield": shield, "check": check, "gear": gear, "target": target,
    "document": document, "chart": chart, "database": database, "process": process,
    "warning": warning, "lock": lock, "eye": eye, "link": link, "layers": layers,
    "clock": clock, "users": users, "flag": flag, "search": search, "bolt": bolt,
    "cloud": cloud, "cube": cube, "standard": standard,
    # 扩充集（AI 安全 / 标准编制 / 数据质量语境）
    "translate": translate, "language": language, "book": book, "scale": scale,
    "merge": merge, "lifecycle": lifecycle, "model": model, "dataset": dataset,
    "feedback": feedback, "calendar": calendar, "compare": compare, "gap": gap,
    "format": fmt, "audit": audit, "puzzle": puzzle, "target_check": target_check,
    "branch": branch, "shield_check": shield_check, "network": network, "rule": rule,
    "filter": filter_funnel, "metric": metric, "alert_doc": alert_doc,
    "handshake": handshake, "roadmap": roadmap,
}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in ICONS.items():
        img, d = _canvas()
        fn(d)
        img.save(OUT / f"{name}.png")
    print(f"生成 {len(ICONS)} 个图标 -> {OUT}")


if __name__ == "__main__":
    main()
