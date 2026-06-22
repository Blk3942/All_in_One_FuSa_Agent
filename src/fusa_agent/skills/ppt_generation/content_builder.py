"""内容生成层：输入文件 -> Deck 大纲（离线、规则法兜底路径）。

说明：本项目的「主路径」是由 agent（在对话中）阅读输入文件后**手写** Deck YAML，
质量最好且零 API。本模块提供**无 LLM、纯规则**的自动兜底：按 Markdown 标题层级 /
YAML 章节机械切片成幻灯片，保证离线 / 批量场景下也能从文件直接出 PPT 草稿。

输出的是普通 dict（Deck），可直接交给 renderer，也可 dump 成 .deck.yaml 供人工精修。
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml

_MAX_BULLETS = 6          # 单页最多要点
_MAX_BULLET_LEN = 110     # 单条要点最长字符（超出截断）


def build_deck_from_file(path: str | Path) -> dict[str, Any]:
    """从输入文件构造 Deck（规则法）。支持 .md/.markdown/.txt/.yaml/.yml/.docx。"""
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"输入文件不存在：{p}")
    suffix = p.suffix.lower()
    if suffix in (".md", ".markdown", ".txt"):
        text = p.read_text(encoding="utf-8")
        return _markdown_to_deck(text, fallback_title=p.stem, source=str(p))
    if suffix in (".yaml", ".yml"):
        return _yaml_to_deck(p)
    if suffix == ".docx":
        text = _docx_to_text(p)
        return _markdown_to_deck(text, fallback_title=p.stem, source=str(p))
    raise ValueError(f"不支持的输入类型：{suffix}（支持 md/txt/yaml/docx）")


# --------------------------------------------------------------------------- #
# Markdown / 纯文本
# --------------------------------------------------------------------------- #
def _markdown_to_deck(text: str, *, fallback_title: str, source: str) -> dict[str, Any]:
    lines = text.splitlines()
    title = fallback_title
    # 标题：第一处 H1
    for ln in lines:
        m = re.match(r"^#\s+(.*)$", ln.strip())
        if m:
            title = _clean(m.group(1))
            break

    sections = _split_sections(lines)
    slides: list[dict[str, Any]] = [
        {"layout": "cover", "title": title, "subtitle": "自动生成草稿（规则法）"}
    ]

    for heading, body in sections:
        bullets = _body_to_bullets(body)
        if not bullets:
            continue
        # 超过单页上限则分页（续）
        for i in range(0, len(bullets), _MAX_BULLETS):
            chunk = bullets[i : i + _MAX_BULLETS]
            suffix = "" if i == 0 else "（续）"
            slides.append(
                {"layout": "bullet_list", "title": _clean(heading) + suffix, "bullets": chunk}
            )

    slides.append(
        {"layout": "closing", "title": "谢谢", "subtitle": title}
    )

    return {
        "title": title,
        "meta": {"source": source, "author": "content_builder(rule)"},
        "slides": slides,
    }


def _split_sections(lines: list[str]) -> list[tuple[str, list[str]]]:
    """按 H2(##) 切分；H2 之前的内容归入「概述」。"""
    sections: list[tuple[str, list[str]]] = []
    cur_head = "概述"
    cur_body: list[str] = []
    seen_h2 = False
    for ln in lines:
        h2 = re.match(r"^##\s+(.*)$", ln.strip())
        if h2:
            if cur_body:
                sections.append((cur_head, cur_body))
            cur_head = h2.group(1)
            cur_body = []
            seen_h2 = True
            continue
        if re.match(r"^#\s+", ln.strip()):  # 跳过 H1（已作标题）
            continue
        cur_body.append(ln)
    if cur_body and (seen_h2 or _has_content(cur_body)):
        sections.append((cur_head, cur_body))
    return sections


def _body_to_bullets(body: list[str]) -> list[str]:
    """从段落体里抽要点：优先列表项 / 加粗引导项，否则取非空段落首句。"""
    bullets: list[str] = []
    for raw in body:
        s = raw.strip()
        if not s or s.startswith(">"):  # 跳过空行与引用块（目的说明）
            continue
        # 列表项
        m = re.match(r"^[-*]\s+(.*)$", s)
        if m:
            bullets.append(_clip(_clean(m.group(1))))
            continue
        # 加粗引导（如 **NUSC-001 [应/shall]**），取加粗内的标识做要点
        m = re.match(r"^\*\*(.+?)\*\*\s*(.*)$", s)
        if m:
            text = m.group(1) + ("：" + m.group(2) if m.group(2) else "")
            bullets.append(_clip(_clean(text)))
            continue
        # 普通段落：取首句
        if not s.startswith("#"):
            bullets.append(_clip(_clean(s)))
    return bullets


def _has_content(body: list[str]) -> bool:
    return any(ln.strip() and not ln.strip().startswith("#") for ln in body)


# --------------------------------------------------------------------------- #
# YAML（含 work-product 三段式 meta/base/content）
# --------------------------------------------------------------------------- #
def _yaml_to_deck(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as fh:
        data = yaml.safe_load(fh) or {}
    # 已经是 Deck 直接返回
    if isinstance(data, dict) and "slides" in data:
        return data
    meta = data.get("meta", {}) if isinstance(data, dict) else {}
    title = meta.get("title") or data.get("title") or path.stem
    slides: list[dict[str, Any]] = [{"layout": "cover", "title": title}]

    content = data.get("content", data) if isinstance(data, dict) else {}
    if isinstance(content, dict):
        for key, val in content.items():
            bullets = _value_to_bullets(val)
            if bullets:
                slides.append(
                    {"layout": "bullet_list", "title": str(key), "bullets": bullets[:_MAX_BULLETS]}
                )
    slides.append({"layout": "closing", "title": "谢谢", "subtitle": title})
    return {"title": title, "meta": {"source": str(path)}, "slides": slides}


def _value_to_bullets(val: Any) -> list[str]:
    out: list[str] = []
    if isinstance(val, str):
        out.append(_clip(val))
    elif isinstance(val, list):
        for item in val:
            if isinstance(item, str):
                out.append(_clip(item))
            elif isinstance(item, dict):
                out.append(_clip("，".join(f"{k}:{v}" for k, v in item.items())))
    elif isinstance(val, dict):
        for k, v in val.items():
            out.append(_clip(f"{k}：{v}" if not isinstance(v, (list, dict)) else str(k)))
    return out


# --------------------------------------------------------------------------- #
# docx
# --------------------------------------------------------------------------- #
def _docx_to_text(path: Path) -> str:
    try:
        from docx import Document  # python-docx
    except ImportError as exc:  # pragma: no cover
        raise RuntimeError("解析 .docx 需要 python-docx：pip install -e '.[doc]'") from exc
    doc = Document(str(path))
    out: list[str] = []
    for para in doc.paragraphs:
        txt = para.text.strip()
        if not txt:
            continue
        style = (para.style.name or "").lower()
        if "heading 1" in style or style == "title":
            out.append(f"# {txt}")
        elif "heading" in style:
            out.append(f"## {txt}")
        else:
            out.append(f"- {txt}")
    return "\n".join(out)


# --------------------------------------------------------------------------- #
# 文本清洗
# --------------------------------------------------------------------------- #
def _clean(text: str) -> str:
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)   # 去粗体
    text = re.sub(r"`(.+?)`", r"\1", text)          # 去行内代码
    text = re.sub(r"\[(.+?)\]\((.+?)\)", r"\1", text)  # 链接取文字
    text = re.sub(r"[*_]{1,3}", "", text)
    return text.strip()


def _clip(text: str) -> str:
    text = text.strip()
    return text if len(text) <= _MAX_BULLET_LEN else text[: _MAX_BULLET_LEN - 1] + "…"
