"""文档生成技能 —— 对 the_grand 的 render_from_yaml 链路做薄封装。

策略：vendor 代码对相对路径（`docs/templates/`、`out/`）有强耦合，
因此通过子进程在 vendor 目录内调用，零改动成品代码；
仅负责入参整形、输出落到平台统一 out/ 出口、记录可追溯信息。
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from typing import Iterable

from config.settings import DOC_VENDOR, OUT_DIR

RENDER_SCRIPT = DOC_VENDOR / "scripts" / "render_from_yaml.py"
VALIDATE_YAML = DOC_VENDOR / "scripts" / "validate_fusa_yaml.py"
VALIDATE_DOCS = DOC_VENDOR / "scripts" / "validate_fusa_docs.py"


def render(
    input_yaml: str | Path,
    *,
    formats: Iterable[str] = ("md", "docx", "xlsx"),
    out_dir: str | Path | None = None,
    flat: bool = False,
) -> Path:
    """将一个 work-product YAML 渲染为 MD/DOCX/XLSX。

    返回输出目录。底层调用 vendor/scripts/render_from_yaml.py。
    """
    input_yaml = Path(input_yaml).resolve()
    if not input_yaml.exists():
        raise FileNotFoundError(f"找不到输入 YAML：{input_yaml}")

    out_dir = Path(out_dir).resolve() if out_dir else OUT_DIR
    out_dir.mkdir(parents=True, exist_ok=True)

    cmd = [
        sys.executable,
        str(RENDER_SCRIPT),
        "--input",
        str(input_yaml),
        "--out-dir",
        str(out_dir),
        "--formats",
        ",".join(formats),
    ]
    if flat:
        cmd.append("--flat-output")

    # vendor 脚本以 parents[1] 定位模板，故 cwd 必须是 vendor 根
    subprocess.run(cmd, cwd=str(DOC_VENDOR), check=True)
    return out_dir


def validate(target: str | Path | None = None) -> int:
    """对 work-product YAML 做结构校验（调用 vendor/validate_fusa_yaml.py）。

    target 可为单个 YAML 或目录；省略时校验 vendor 默认的 data/work-products。
    """
    cmd = [sys.executable, str(VALIDATE_YAML)]
    if target is not None:
        cmd += ["--target", str(Path(target).resolve())]
    return subprocess.run(cmd, cwd=str(DOC_VENDOR)).returncode
