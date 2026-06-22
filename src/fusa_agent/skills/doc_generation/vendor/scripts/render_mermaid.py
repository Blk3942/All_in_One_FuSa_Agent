#!/usr/bin/env python3
"""Render .mmd (Mermaid) to .png.

优先级（默认全程离线，不联网）：
1) 本机 mmdc（环境变量 FUSA_MMDC > 全局 mmdc > npx 缓存中已下载的 mmdc）
   + 本机 Chrome/Edge（puppeteer config，环境变量 FUSA_CHROME/PUPPETEER_EXECUTABLE_PATH > 常见安装路径）
2) 兜底 npx（可能联网，仅当本机 mmdc 不可用时）
3) HTTPS Kroki（需网络；部分环境可能被拦截）
4) `--offline-demo`：不解析 Mermaid，用 matplotlib 生成固定布局示意 PNG（需 pip install matplotlib）

可用环境变量覆盖：
  FUSA_MMDC   指定 mmdc 可执行文件路径
  FUSA_CHROME 指定本机 Chromium 系浏览器路径（供 puppeteer 复用，避免联网下载 Chrome）

示例：
  python scripts/render_mermaid.py -i path/to/diagram.mmd -o path/to/diagram.png
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]

DEFAULT_KROKI = "https://kroki.io/mermaid/png"

# 本机已安装的 Chromium 系浏览器候选（供 puppeteer 复用，避免联网下载）
_CHROME_CANDIDATES = [
    r"C:/Program Files/Google/Chrome/Application/chrome.exe",
    r"C:/Program Files (x86)/Google/Chrome/Application/chrome.exe",
    r"C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
    r"C:/Program Files/Microsoft/Edge/Application/msedge.exe",
    "/usr/bin/google-chrome",
    "/usr/bin/chromium",
    "/usr/bin/chromium-browser",
]


def _find_chrome() -> str | None:
    """定位本机浏览器：优先环境变量 FUSA_CHROME / PUPPETEER_EXECUTABLE_PATH，再查常见路径。"""
    for env in ("FUSA_CHROME", "PUPPETEER_EXECUTABLE_PATH"):
        v = os.environ.get(env)
        if v and Path(v).exists():
            return str(Path(v).as_posix())
    for cand in _CHROME_CANDIDATES:
        if Path(cand).exists():
            return cand
    found = shutil.which("chrome") or shutil.which("chromium") or shutil.which("google-chrome")
    return str(Path(found).as_posix()) if found else None


def _find_local_mmdc() -> str | None:
    """定位本机 mmdc（不走 npx 联网）：环境变量 > 全局 mmdc > npx 缓存。"""
    env = os.environ.get("FUSA_MMDC")
    if env and Path(env).exists():
        return env
    mmdc = shutil.which("mmdc")
    if mmdc:
        return mmdc
    # npx 缓存中已下载的 mmdc（Windows 优先 .cmd）
    cache_root = os.environ.get("LOCALAPPDATA", str(Path.home() / "AppData" / "Local"))
    patterns = [
        str(Path(cache_root) / "npm-cache" / "_npx" / "*" / "node_modules" / ".bin" / "mmdc.cmd"),
        str(Path(cache_root) / "npm-cache" / "_npx" / "*" / "node_modules" / ".bin" / "mmdc"),
        str(Path.home() / ".npm" / "_npx" / "*" / "node_modules" / ".bin" / "mmdc"),
    ]
    for pat in patterns:
        hits = sorted(glob.glob(pat))
        if hits:
            return hits[0]
    return None


def _puppeteer_config() -> Path | None:
    """生成临时 puppeteer 配置，指向本机 Chrome；无可用浏览器则返回 None。"""
    chrome = _find_chrome()
    if not chrome:
        return None
    cfg = {"executablePath": chrome, "args": ["--no-sandbox"]}
    fd, name = tempfile.mkstemp(suffix=".json", prefix="puppeteer_")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(cfg, f)
    return Path(name)


def _try_mermaid_cli(src: Path, dst: Path) -> bool:
    """Return True if PNG was written.

    顺序：本机 mmdc（缓存/全局）+ 本机 Chrome（puppeteer config，全程离线）
    -> 最后才回退 npx（联网，仅当本机 mmdc 不可用）。
    """
    src_s, dst_s = str(src), str(dst)
    pcfg = _puppeteer_config()
    candidates: list[tuple[list[str], Path | None]] = []

    local_mmdc = _find_local_mmdc()
    if local_mmdc:
        base = [local_mmdc, "-i", src_s, "-o", dst_s, "-b", "transparent"]
        if pcfg is not None:
            base += ["-p", str(pcfg)]
        candidates.append((base, None))

    # 兜底：npx（可能联网，仅在本机 mmdc 不可用或失败时尝试）
    npx = shutil.which("npx")
    if npx and not local_mmdc:
        base = [npx, "--yes", "@mermaid-js/mermaid-cli", "-i", src_s, "-o", dst_s, "-b", "transparent"]
        if pcfg is not None:
            base += ["-p", str(pcfg)]
        candidates.append((base, ROOT))

    try:
        for cmd, cwd in candidates:
            try:
                kw: dict = dict(check=True, capture_output=True, text=True, timeout=180)
                if cwd is not None:
                    kw["cwd"] = str(cwd)
                subprocess.run(cmd, **kw)
                if dst.is_file() and dst.stat().st_size > 0:
                    return True
            except (subprocess.CalledProcessError, FileNotFoundError, OSError):
                continue
    finally:
        if pcfg is not None:
            pcfg.unlink(missing_ok=True)
    return False


def _try_kroki(src: Path, dst: Path, kroki_url: str) -> bool:
    text = src.read_text(encoding="utf-8")
    req = Request(
        kroki_url,
        data=text.encode("utf-8"),
        headers={
            "Content-Type": "text/plain; charset=utf-8",
            "User-Agent": "Mozilla/5.0 (compatible; FuSa-agent-render/1.0)",
        },
        method="POST",
    )
    try:
        with urlopen(req, timeout=60) as resp:
            data = resp.read()
    except HTTPError:
        return False
    except URLError:
        return False
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(data)
    return dst.is_file() and len(data) > 0


def render_mmd_to_png(src_mmd: Path, dst_png: Path, kroki_url: str = DEFAULT_KROKI) -> bool:
    """将 Mermaid 源文件渲染为 PNG。依次尝试本地 CLI 与 Kroki。成功返回 True。"""
    dst_png.parent.mkdir(parents=True, exist_ok=True)
    if _try_mermaid_cli(src_mmd, dst_png):
        return True
    if _try_kroki(src_mmd, dst_png, kroki_url):
        return True
    return False


def render_no_demo_offline_png(out: Path) -> None:
    """离线生成与 noa-architecture.mmd 意图一致的演示 PNG（matplotlib）。"""
    try:
        import matplotlib.pyplot as plt
        from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
    except ImportError as e:
        raise RuntimeError("离线演示需要 matplotlib：pip install matplotlib") from e

    plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False

    fig, ax = plt.subplots(figsize=(11, 7))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    fig.patch.set_facecolor("white")

    def box(x, y, w, h, title, color="#E8F4FD"):
        p = FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle="round,pad=0.02,rounding_size=0.15",
            linewidth=1.2,
            edgecolor="#333333",
            facecolor=color,
        )
        ax.add_patch(p)
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center", fontsize=9, wrap=True)

    # 布局：左→右 感知 / 地图 / NOA / 输出
    box(0.3, 6.5, 2.2, 2.8, "感知与融合\n摄像头 / 雷达\n→ 融合", "#E3F2FD")
    box(0.3, 2.0, 2.2, 2.8, "地图与导航\n定位 / 路线拓扑", "#E8F5E9")
    box(3.2, 4.0, 2.8, 3.5, "NOA 核心\nODD · 状态机\n运动规划", "#FFF3E0")
    box(6.8, 5.5, 2.6, 2.5, "HMI\n提示 / 接管", "#FCE4EC")
    box(6.8, 2.0, 2.6, 2.5, "域控 / 执行\n横纵向请求", "#F3E5F5")
    box(3.5, 0.4, 2.4, 1.2, "外部环境\n道路 / 交通", "#EEEEEE")

    arr = FancyArrowPatch((2.5, 7.8), (3.2, 6.5), arrowstyle="->", mutation_scale=12, color="#444")
    ax.add_patch(arr)
    arr2 = FancyArrowPatch((2.5, 3.5), (3.2, 4.8), arrowstyle="->", mutation_scale=12, color="#444")
    ax.add_patch(arr2)
    arr3 = FancyArrowPatch((6.0, 5.8), (6.8, 6.2), arrowstyle="->", mutation_scale=12, color="#444")
    ax.add_patch(arr3)
    arr4 = FancyArrowPatch((6.0, 5.2), (6.8, 3.8), arrowstyle="->", mutation_scale=12, color="#444")
    ax.add_patch(arr4)
    arr5 = FancyArrowPatch((4.5, 4.0), (4.5, 1.6), arrowstyle="->", mutation_scale=12, color="#888")
    ax.add_patch(arr5)

    ax.text(5, 9.5, "L2 NOA 逻辑架构示意图（离线演示）", ha="center", fontsize=12, fontweight="bold")

    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def main() -> int:
    p = argparse.ArgumentParser(description="Render Mermaid .mmd to PNG.")
    p.add_argument("--input", "-i", required=True, type=Path, help="Input .mmd file")
    p.add_argument("--output", "-o", type=Path, help="Output .png path (default: next to input)")
    p.add_argument("--kroki-url", default=DEFAULT_KROKI, help="Kroki POST URL")
    p.add_argument(
        "--offline-demo",
        action="store_true",
        help="用 matplotlib 生成固定布局示意 PNG（不解析 Mermaid；需 matplotlib）",
    )
    args = p.parse_args()
    src = args.input.resolve()
    if not src.is_file():
        print(f"[ERROR] 找不到: {src}", file=sys.stderr)
        return 1
    out = args.output.resolve() if args.output else src.with_suffix(".png")

    if args.offline_demo:
        try:
            render_no_demo_offline_png(out)
            print(f"[OK] offline-demo -> {out}")
            return 0
        except RuntimeError as e:
            print(f"[ERROR] {e}", file=sys.stderr)
            return 1

    if _try_mermaid_cli(src, out):
        print(f"[OK] mermaid-cli -> {out}")
        return 0
    if _try_kroki(src, out, args.kroki_url):
        print(f"[OK] kroki -> {out}")
        return 0

    print(
        "[WARN] mermaid-cli 与 Kroki 均不可用或失败。\n"
        f"       可手动: npx @mermaid-js/mermaid-cli -i \"{src}\" -o \"{out}\"\n"
        f"       或离线示意图: python scripts/render_mermaid.py -i \"{src}\" --offline-demo -o \"{out}\"",
        file=sys.stderr,
    )
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
