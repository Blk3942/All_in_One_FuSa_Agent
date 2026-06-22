"""平台运行入口。"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))

from fusa_agent.cli import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
