"""PPT 主题加载层：风格(style) 与 品牌(brand) 解耦管理。

设计原则：
- style 只描述「版式/排版」（几何、字号、装饰），颜色用语义名，**不含任何 RGB**。
- brand 只描述「品牌色调」（颜色、字体、logo、页面尺寸），**不含任何版式**。
- 二者在 renderer 中按 deck 内容自由组合：M 风格 × N 品牌 × 任意内容。

本模块只做加载/校验/合并默认值，不依赖 python-pptx，便于 `--list-themes`
等纯查询在未装 ppt 依赖时也能用。颜色字符串到 RGBColor 的转换在 renderer 中完成。
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from config.settings import PPT_BRANDS_DIR, PPT_ICONS_DIR, PPT_STYLES_DIR

VALID_PAGE_SIZES = ("16:9", "a4", "a4_portrait")

# brand.colors 必须提供的语义色名（缺失则用回退推导，见 _fill_brand_defaults）
# canvas / row_alt 为浅深双模式新增：
# - canvas：整页背景色（renderer 每页满铺）。浅色品牌 = 白；深色品牌 = 深底。缺省回退到 surface，保证旧品牌渲染不变。
# - row_alt：表格隔行底色。缺省回退到 primary_light，保证旧品牌表格不变。
REQUIRED_COLOR_KEYS = (
    "primary", "primary_dark", "primary_light", "primary_mid",
    "ink", "gray", "line", "surface", "on_primary",
    "placeholder", "placeholder_line", "canvas", "row_alt",
)


class ThemeError(ValueError):
    """主题文件不存在或格式非法。"""


def _read_yaml(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as fh:
        data = yaml.safe_load(fh) or {}
    if not isinstance(data, dict):
        raise ThemeError(f"主题文件根节点必须是映射：{path}")
    return data


def list_styles() -> list[str]:
    if not PPT_STYLES_DIR.exists():
        return []
    return sorted(p.name.split(".")[0] for p in PPT_STYLES_DIR.glob("*.style.yaml"))


def list_brands() -> list[str]:
    if not PPT_BRANDS_DIR.exists():
        return []
    return sorted(p.name.split(".")[0] for p in PPT_BRANDS_DIR.glob("*.brand.yaml"))


def list_icons() -> list[str]:
    if not PPT_ICONS_DIR.exists():
        return []
    return sorted(p.stem for p in PPT_ICONS_DIR.glob("*.png"))


_ICON_CACHE: dict[tuple[str, str], Path] = {}


def load_icon(name: str, hex_color: str) -> Path | None:
    """把单色图标 PNG 染成指定颜色，返回临时 PNG 路径（带缓存）。

    图标源是白色线条 + 透明底；染色保留 alpha 通道、替换 RGB。
    缺少 PIL 或图标不存在时返回 None（调用方降级为不画图标）。
    """
    if not name:
        return None
    src = PPT_ICONS_DIR / f"{name}.png"
    if not src.exists():
        return None
    hex_clean = hex_color.lstrip("#").upper()
    key = (name, hex_clean)
    cached = _ICON_CACHE.get(key)
    if cached and cached.exists():
        return cached
    try:
        from PIL import Image
    except ImportError:
        return None
    import tempfile

    r, g, b = (int(hex_clean[i : i + 2], 16) for i in (0, 2, 4))
    img = Image.open(src).convert("RGBA")
    alpha = img.getchannel("A")
    tinted = Image.new("RGBA", img.size, (r, g, b, 0))
    tinted.putalpha(alpha)
    out_dir = Path(tempfile.gettempdir()) / "fusa_ppt_icons"
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"{name}_{hex_clean}.png"
    tinted.save(out)
    _ICON_CACHE[key] = out
    return out


def load_style(name: str) -> dict[str, Any]:
    """加载并补全一个风格定义。"""
    path = PPT_STYLES_DIR / f"{name}.style.yaml"
    if not path.exists():
        raise ThemeError(
            f"未知风格：{name}；可选 {list_styles()}（目录 {PPT_STYLES_DIR}）"
        )
    return _fill_style_defaults(_read_yaml(path))


def load_brand(name: str) -> dict[str, Any]:
    """加载并补全一个品牌定义。"""
    path = PPT_BRANDS_DIR / f"{name}.brand.yaml"
    if not path.exists():
        raise ThemeError(
            f"未知品牌：{name}；可选 {list_brands()}（目录 {PPT_BRANDS_DIR}）"
        )
    return _fill_brand_defaults(_read_yaml(path))


def _fill_style_defaults(style: dict[str, Any]) -> dict[str, Any]:
    style.setdefault("name", "unnamed")
    page = style.setdefault("page", {})
    page.setdefault("default_size", "16:9")
    if page["default_size"] not in VALID_PAGE_SIZES:
        raise ThemeError(
            f"风格 {style['name']} 的 page.default_size 非法："
            f"{page['default_size']}，可选 {VALID_PAGE_SIZES}"
        )
    m = style.setdefault("margins", {})
    m.setdefault("x", 0.85)
    m.setdefault("top", 0.5)
    m.setdefault("footer", 0.55)
    fonts = style.setdefault("fonts", {})
    sizes = fonts.setdefault("sizes", {})
    for k, v in _DEFAULT_SIZES.items():
        sizes.setdefault(k, v)
    fonts.setdefault("line_spacing", 1.2)
    header = style.setdefault("header", {})
    header.setdefault("style", "bar")
    header.setdefault("rule", True)
    cards = style.setdefault("cards", {})
    cards.setdefault("shape", "rounded")
    cards.setdefault("top_band", True)
    cards.setdefault("border", True)
    style.setdefault("bullets", {}).setdefault("char", "▪")
    decor = style.setdefault("decor", {})
    decor.setdefault("cover", "full_bleed")
    decor.setdefault("section", "side_band")
    decor.setdefault("closing", "full_bleed")
    decor.setdefault("bg", "none")            # 背景装饰几何：none/circles/dots/diagonal/hex
    # 视觉效果开关（缺省保守=关；现有 style YAML 显式打开以贴近参考模板质感）
    effects = style.setdefault("effects", {})
    effects.setdefault("gradient", False)     # 封面/分节/卡片 线性渐变
    effects.setdefault("gradient_to", "primary_dark")  # 满铺渐变终点语义色（primary_mid 可拉开纵深）
    effects.setdefault("shadow", False)       # 卡片柔和投影
    effects.setdefault("alpha", False)        # 半透明叠色
    effects.setdefault("ghost_number", False) # KPI/分节 超大幽灵数字水印
    effects.setdefault("icons", True)         # 是否渲染 deck 中的 icon 字段
    return style


def _fill_brand_defaults(brand: dict[str, Any]) -> dict[str, Any]:
    brand.setdefault("name", "unnamed")
    page_size = brand.get("page_size")
    if page_size is not None and page_size not in VALID_PAGE_SIZES:
        raise ThemeError(
            f"品牌 {brand['name']} 的 page_size 非法：{page_size}，可选 {VALID_PAGE_SIZES}"
        )
    fonts = brand.setdefault("fonts", {})
    fonts.setdefault("cn", "微软雅黑")
    fonts.setdefault("en", fonts["cn"])
    colors = brand.setdefault("colors", {})
    if "primary" not in colors:
        raise ThemeError(f"品牌 {brand['name']} 必须至少定义 colors.primary")
    # 缺失的语义色用安全回退，保证 renderer 永远拿得到全套色
    _derive_missing_colors(colors)
    for k in REQUIRED_COLOR_KEYS:
        _validate_hex(brand["name"], k, colors[k])
    return brand


def _derive_missing_colors(colors: dict[str, Any]) -> None:
    primary = colors["primary"]
    fallbacks = {
        "primary_dark": primary,
        "primary_light": "#ECECEC",
        "primary_mid": primary,
        "ink": "#1A1A2E",
        "gray": "#666670",
        "line": "#D8D8E0",
        "surface": "#FFFFFF",
        "on_primary": "#FFFFFF",
        "placeholder": "#EFF0F6",
        "placeholder_line": "#C2C7D2",
    }
    for k, v in fallbacks.items():
        colors.setdefault(k, v)
    # 双模式新增色：缺省回退到等价旧语义色，旧品牌行为完全不变
    colors.setdefault("canvas", colors["surface"])
    colors.setdefault("row_alt", colors["primary_light"])


def _validate_hex(brand_name: str, key: str, value: Any) -> None:
    if not isinstance(value, str) or not value.startswith("#") or len(value) != 7:
        raise ThemeError(
            f"品牌 {brand_name} 颜色 {key} 必须是 #RRGGBB 格式，得到：{value!r}"
        )
    try:
        int(value[1:], 16)
    except ValueError as exc:
        raise ThemeError(f"品牌 {brand_name} 颜色 {key} 非法十六进制：{value}") from exc


_DEFAULT_SIZES = {
    "cover_title": 48, "cover_subtitle": 16, "section_title": 34, "h1": 24,
    "kicker": 11, "body": 13.5, "bullet": 12.5, "kpi_num": 30, "kpi_label": 10.5,
    "card_title": 15, "table": 11, "footer": 8.5,
}
