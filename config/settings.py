"""全局配置：从环境变量加载运行参数，并集中管理平台路径。"""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

# 平台根目录（config/ 的上一级）
ROOT = Path(__file__).resolve().parents[1]

# 知识底座（唯一真相源）
KNOWLEDGE_DIR = ROOT / "knowledge"
STANDARDS_DIR = KNOWLEDGE_DIR / "standards"
FRAMEWORKS_DIR = KNOWLEDGE_DIR / "frameworks"
COMPLIANCE_DIR = KNOWLEDGE_DIR / "compliance"
TRANSLATION_DIR = KNOWLEDGE_DIR / "translation"
EXPERIENCE_DIR = KNOWLEDGE_DIR / "experience"
INDEX_DIR = KNOWLEDGE_DIR / "index"

# 工作成果单一真源（YAML）
WORK_PRODUCTS_DIR = ROOT / "data" / "work-products"
# PPT 内容真源（Deck 大纲 YAML，由 agent 从输入文件转换得到）
PPT_DECKS_DIR = WORK_PRODUCTS_DIR / "ppt"

# 渲染产物唯一出口
OUT_DIR = ROOT / "out"

# 资产
ASSETS_DIR = ROOT / "assets"
# PPT 主题资源（风格与品牌色分离存放）
PPT_THEMES_DIR = ASSETS_DIR / "ppt_themes"
PPT_STYLES_DIR = PPT_THEMES_DIR / "styles"
PPT_BRANDS_DIR = PPT_THEMES_DIR / "brands"
# PPT 图标库（单色线性 PNG，渲染时按 brand 主色动态染色）
PPT_ICONS_DIR = PPT_THEMES_DIR / "icons"

# 技能 vendor 路径
SKILLS_DIR = ROOT / "src" / "fusa_agent" / "skills"
DOC_VENDOR = SKILLS_DIR / "doc_generation" / "vendor"
PPT_VENDOR = SKILLS_DIR / "ppt_generation" / "vendor"


@dataclass(frozen=True)
class Settings:
    """运行期配置。LLM 字段从环境变量读取，便于部署时覆盖。"""

    llm_provider: str = os.getenv("LLM_PROVIDER", "openai")
    llm_api_key: str = os.getenv("LLM_API_KEY", "")
    llm_base_url: str = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")
    llm_model: str = os.getenv("LLM_MODEL", "gpt-4o-mini")
    log_level: str = os.getenv("LOG_LEVEL", "INFO")


settings = Settings()
