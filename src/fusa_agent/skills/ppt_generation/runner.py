"""PPT 生成编排：解析内容来源(Deck) → 加载 style/brand → 渲染为 pptx。

内容来源优先级（三选一）：
  1. deck         直接内联的 Deck dict（agent 在对话中手写后传入，主路径、质量最好）
  2. deck_file    指向 .deck.yaml（agent 写好的内容真源，可审阅/版本管理）
  3. input_file   原始输入文件，走 content_builder 规则法自动切片（离线兜底/草稿）

风格(style) 与 品牌(brand) 独立选择，自由组合。全程不调用任何外部 API。

另保留 legacy vendor 路径（build_ppt*.py 三个写死脚本），供 `--variant` 向后兼容。
"""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import yaml

from config.settings import OUT_DIR, PPT_VENDOR

from . import content_builder, theme
from .renderer import render_deck

# ---- legacy vendor 变体（向后兼容） ----
_VARIANTS = {
    "default": "build_ppt.py",
    "a4": "build_ppt_a4.py",
    "a4_portrait": "build_ppt_a4_portrait.py",
}


def list_variants() -> list[str]:
    return list(_VARIANTS)


def render(
    *,
    deck: dict[str, Any] | None = None,
    deck_file: str | Path | None = None,
    input_file: str | Path | None = None,
    style: str = "business_card",
    brand: str = "initiative_qi",
    page_size: str | None = None,
    out_name: str | None = None,
    out_dir: str | Path | None = None,
) -> tuple[Path, dict[str, Any]]:
    """渲染一套 PPT，返回 (产物路径, 元信息)。"""
    resolved, source = _resolve_deck(deck=deck, deck_file=deck_file, input_file=input_file)
    st = theme.load_style(style)
    br = theme.load_brand(brand)

    dest_dir = Path(out_dir) if out_dir else (OUT_DIR / "ppt")
    name = out_name or _slug(resolved.get("title", "deck")) + ".pptx"
    if not name.lower().endswith(".pptx"):
        name += ".pptx"
    out_path = render_deck(resolved, st, br, page_size=page_size, out_path=dest_dir / name)

    meta = {
        "style": st["name"],
        "brand": br["name"],
        "page_size": page_size or resolved.get("page_hint") or br.get("page_size")
        or st["page"]["default_size"],
        "slides": len(resolved.get("slides", [])),
        "source": source,
        "title": resolved.get("title", ""),
    }
    return out_path, meta


def _resolve_deck(
    *,
    deck: dict[str, Any] | None,
    deck_file: str | Path | None,
    input_file: str | Path | None,
) -> tuple[dict[str, Any], str]:
    if deck is not None:
        return deck, "inline-deck"
    if deck_file is not None:
        p = Path(deck_file)
        if not p.exists():
            raise FileNotFoundError(f"Deck 文件不存在：{p}")
        with p.open("r", encoding="utf-8") as fh:
            data = yaml.safe_load(fh) or {}
        if "slides" not in data:
            raise ValueError(f"{p} 不是合法 Deck（缺少 slides）")
        return data, str(p)
    if input_file is not None:
        return content_builder.build_deck_from_file(input_file), str(input_file)
    raise ValueError("必须提供 deck / deck_file / input_file 之一")


def _slug(text: str) -> str:
    text = re.sub(r"\s+", "-", text.strip())
    text = re.sub(r'[\\/:*?"<>|]+', "", text)
    return text[:60] or "deck"


# --------------------------------------------------------------------------- #
# legacy vendor 路径（写死脚本，向后兼容 --variant）
# --------------------------------------------------------------------------- #
def render_vendor(variant: str = "default", out_dir: Path | None = None) -> list[Path]:
    if variant not in _VARIANTS:
        raise ValueError(f"未知 PPT 变体：{variant}；可选 {list_variants()}")
    script = _VARIANTS[variant]
    if not (PPT_VENDOR / script).exists():
        raise FileNotFoundError(f"PPT 脚本不存在：{PPT_VENDOR / script}")
    before = {p.name for p in PPT_VENDOR.glob("*.pptx")} | {p.name for p in PPT_VENDOR.glob("*.pdf")}
    proc = subprocess.run(
        [sys.executable, script], cwd=str(PPT_VENDOR), capture_output=True, text=True
    )
    if proc.returncode != 0:
        raise RuntimeError(f"PPT 生成失败（variant={variant}）：\n{proc.stdout}\n{proc.stderr}")
    dest_dir = Path(out_dir) if out_dir else (OUT_DIR / "ppt")
    dest_dir.mkdir(parents=True, exist_ok=True)
    produced: list[Path] = []
    for p in list(PPT_VENDOR.glob("*.pptx")) + list(PPT_VENDOR.glob("*.pdf")):
        if p.name not in before:
            dest = dest_dir / p.name
            shutil.move(str(p), str(dest))
            produced.append(dest)
    return produced
