# All-in-One FuSa Agent

功能安全（Functional Safety）提效平台。把**标准编写/校验、文档生成、PPT 生成、自动化工具开发**统一在一个可扩展的 Agent 平台里，依托结构化的功能安全标准库与积累的领域经验。

> 免责声明：本仓库的说明与生成内容**不构成**正式的安全评估、认证或法律依据。量产与认证请以 OEM/Tier1 流程及具备资质的审核为准。

## 架构（四层）

```
编排层 Orchestrator      意图识别 → 技能路由 → 多步骤工作流
       ↓
技能层 Skills            标准编写 / 标准校验 / 文档生成 / PPT 生成 / 工具开发
       ↓
能力层 Capabilities      混合检索 · 可追溯引擎 · 模板引擎 · 校验器
       ↓
知识底座 Knowledge        标准条款库 · 框架 · 合规矩阵 · 翻译库 · 经验库（唯一真相源）
```

核心原则：`knowledge/` 是全局唯一真相源，所有技能通过 `capabilities/retrieval` 共享访问，绝不复制；每次产出都记录可追溯信息（产物 ↔ 标准条款 ↔ 经验来源）。

## 目录结构

```
All_in_One_FuSa_Agent/
├── knowledge/                  # 知识底座（唯一真相源）
│   ├── standards/              #   15 个标准 JSON（含 EU AI Act）
│   ├── frameworks/             #   ML 安全框架
│   ├── compliance/             #   合规追溯矩阵
│   ├── translation/            #   中文翻译参考库
│   ├── experience/             #   历史 HARA/FMEA/评审经验（待沉淀）
│   └── index/                  #   混合检索索引（TF-IDF + 稠密向量）
├── src/fusa_agent/
│   ├── orchestrator/           # 编排层（关键词路由占位，待升级 LLM/LangGraph）
│   ├── capabilities/
│   │   ├── retrieval/          #   chunker / embedder / index / store（统一检索入口）
│   │   ├── validators/         #   标准 JSON 结构校验（硬规则）
│   │   ├── traceability/       #   可追溯引擎
│   │   └── template_engine/    #   文档/PPT 模板
│   ├── skills/                 # 技能层（统一 Skill 基类，vendor 成品链路 + 薄封装）
│   │   ├── doc_generation/     #   YAML → MD/DOCX/XLSX（含 mermaid 图）
│   │   ├── ppt_generation/     #   Deck(内容) × Style(风格) × Brand(品牌色) 渲染
│   │   ├── standard_authoring/ #   标准条款生成/映射
│   │   └── standard_validation/#   中英对照校对流水线
│   ├── llm/                    # LLM 接入层
│   └── cli.py
├── data/work-products/         # 工作成果单一真源（YAML）
├── templates/  assets/  out/   # 模板 / 资产 / 渲染产物唯一出口
└── tests/
```

## 安装

需要 Python 3.10+。

```powershell
# 1.（可选）虚拟环境
python -m venv .venv
.venv\Scripts\activate

# 2. 核心 + 各功能依赖（按需选装）
pip install -e ".[doc,ppt,semantic,dev]"

# 3. 配置环境变量
copy .env.example .env   # 编辑填入 LLM 密钥等
```

可选依赖组：

| 组 | 用途 | 关键依赖 |
|------|------|---------|
| `doc` | 文档生成链路 | python-docx, openpyxl |
| `ppt` | PPT 生成链路 | python-pptx |
| `semantic` | 语义检索的稠密层 | sentence-transformers（bge-m3） |
| `orchestrator` | 编排层 | langgraph, litellm |
| `dev` | 测试/lint | pytest, ruff |

### 语义检索的 GPU 加速（重要）

混合检索的稠密层用 **bge-m3**（中英双语）。装好 `semantic` 后 PyTorch 默认是 **CPU 版**，能跑但慢（全量编码 1408 chunk 约 110 秒）。

如有 NVIDIA 显卡，强烈建议装 GPU 版 torch：

```powershell
# 通用（CUDA 12.x）
pip uninstall -y torch torchvision
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu128
```

> **RTX 50 系（Blackwell, sm_120）必须用 cu128 或更新的构建**——cu121/cu124 不支持这张卡，装了也跑不起来。这是最容易踩的坑。

GPU 启用后同样的全量索引重建从 ~110 秒降到 ~22 秒，`pytest -m slow` 从 ~130 秒降到 ~30 秒。验证：

```powershell
python -c "import torch; print(torch.cuda.is_available(), torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU')"
```

mermaid 图渲染（文档链路用）依赖本机 Node + mermaid-cli + Chrome，已自动探测本地缓存与系统浏览器，无需联网。可用 `FUSA_MMDC` / `FUSA_CHROME` 环境变量覆盖路径。

## 快速开始

```powershell
# 知识底座规模概览
python main.py stats

# 构建/重建语义检索索引（全量；装了 semantic 即用 bge-m3，否则纯 TF-IDF）
python main.py index

# 混合语义检索（alpha=稠密权重，0=纯关键词，1=纯语义）
python main.py search "训练数据要有代表性" --top-k 5 --alpha 0.8
python main.py search "robustness" --standard "ISO 26262-4"

# 渲染工作成果 YAML 为文档
python main.py doc --input data/work-products/concept/item-definition/ITEM-AEB-001.yaml --formats md,docx

# 生成 PPT（风格 × 品牌色 × 内容，三者解耦）
python main.py ppt --list-themes                                  # 看可用风格/品牌色
# 主路径：渲染 agent 手写的 Deck 内容真源（零 API）
python main.py ppt --deck data/work-products/ppt/NUSCENES-DATA-REQ.deck.yaml --style business_card --brand initiative_qi
# 兜底：直接吃原始文件，规则法自动切片成草稿
python main.py ppt --input data/work-products/data-quality/NUSCENES-DATA-REQ-001.md --style pure_white --brand safety_green
# 同一份内容换皮：换 --style / --brand / --page-size 即可
python main.py ppt --deck data/work-products/ppt/NUSCENES-DATA-REQ.deck.yaml --style business_card --brand sgs_dark   # 深色模板
python main.py ppt --variant a4_portrait                          # [legacy] 原写死脚本

# 自然语言任务路由（编排层演示）
python main.py route "帮我做一个项目汇报 PPT"
```

安装后也可用 `fusa <子命令>` 入口（等价于 `python main.py`）。

## 混合检索说明

检索融合两路，按需取长：

- **稀疏（TF-IDF, char n-gram）**：精确匹配条款号、术语、中英字面
- **稠密（bge-m3）**：跨措辞、跨中英文的语义召回（如中文「鲁棒性」命中英文 "robustness"）

`search --alpha` 控制权重：精确定位场景调低 alpha，语义泛化场景调高。**未装 bge-m3 时自动降级为纯 TF-IDF**，骨架离线即可跑。

可扩展性：
- 新增 knowledge → `add_to_index()` 仅编码新 chunk，老向量不动
- 换 embedding 模型 → 索引 `model_version` 元数据变化，`needs_rebuild()` 触发全量重建

## PPT 生成（风格 × 品牌色 × 内容，三者解耦）

PPT 技能把一套 PPT 拆成三个互相独立的维度，自由组合（M 风格 × N 品牌 × 任意内容）：

```
输入文件(md/txt/yaml/docx)
   └─(agent 手写 / 规则法)─▶ Deck 大纲(.deck.yaml, 纯内容)
                                 └─ + Style + Brand ─▶ renderer ─▶ .pptx
```

- **内容（Deck）**：与风格/品牌无关的「演示蓝图」。**主路径由 agent 在对话中阅读输入文件后手写** `*.deck.yaml`（质量最好、零 API）；离线兜底走规则法（`content_builder` 按标题层级机械切片）。Deck 是可审阅、可版本管理的内容真源，落在 `data/work-products/ppt/`。
- **风格（Style）**：纯版式/排版（页眉样式、卡片造型、字号层级、留白、装饰），**不含任何颜色**（颜色用语义名占位）。放在 `assets/ppt_themes/styles/*.style.yaml`。
- **品牌（Brand）**：纯品牌色调（颜色、字体、logo、页面尺寸），**不含任何版式**。放在 `assets/ppt_themes/brands/*.brand.yaml`。

Deck 内容契约见 `assets/ppt_themes/schemas/deck.schema.json`。支持的版式（layout）：
`cover`、`toc`（目录）、`section`、`bullet_list`、`kpi_cards`、`two_column`、`process`、`table`、`timeline`、`image`、`closing`。
其中 `image` 支持 `placeholder` 占位文字（缺图时显示提示框），便于「先占位、后配图」的工作流。

```powershell
python main.py ppt --list-themes        # 列出可用 style / brand
python main.py ppt --deck data/work-products/ppt/TEMPLATE-BLANK.deck.yaml --style business_elegant --brand neutral_gray
python main.py ppt --input <任意 md/docx/yaml> --style tech_future --brand initiative_qi   # 规则法草稿
# 参考模板同款质感（渐变/柔投影/装饰几何/图标）：
python main.py ppt --deck <deck> --style tech_future --brand sci_cyan        # 技术科幻（青霓虹深色）
python main.py ppt --deck <deck> --style business_elegant --brand slate_blue  # 商业极简（板岩蓝灰）
python main.py ppt --deck <deck> --style mono_dark --brand catarc_dark        # 暗夜极简（深底灰阶/点阵）
python main.py ppt --deck <deck> --style vivid_gradient --brand sci_cyan       # 流光渐变（深蓝暖金/光晕）
```

现成资源：

| 类型 | 名称 |
|------|------|
| 风格 style | `business_card`（商务卡片风）、`pure_white`（纯净留白风）、`business_elegant`（商务雅致风）、`tech_future`（科技未来风）、`mono_dark`（暗夜极简风）、`vivid_gradient`（流光渐变风） |
| 品牌 brand | 通用：`initiative_qi`、`safety_green`、`neutral_gray`；浅深双模式：`catarc`/`iq`/`senseauto`/`sgs` 各 `_light`/`_dark`；参考模板同款：`sci_cyan`（科技青）、`slate_blue`（商务蓝灰） |
| 模板 deck | `TEMPLATE-BLANK.deck.yaml`（封面/目录/内容页/封底空白骨架） |
| 图标 icon | `assets/ppt_themes/icons/*.png` 46 个单色图标，渲染时按品牌色染色；用 `scripts/gen_ppt_icons.py` 扩充 |

**视觉质感**（贴近参考模板）：渐变填充、卡片柔和投影、半透明背景装饰几何（圆/点阵/斜切/六边形）、KPI 幽灵数字水印、卡片/步骤图标——全部由 `style.effects.*` 与 `style.decor.bg` 开关控制，颜色仍只来自 brand，**不破坏内容/风格/品牌三层解耦**。满铺渐变终点可经 `style.effects.gradient_to` 配置（缺省 `primary_dark`；如 `vivid_gradient` 设为 `primary_mid`，使 `iq_light` 这类主色/深色近同的品牌也能出现可见的封面「蓝→靛」纵深）。

### 示例成果：汽车 AI 三标准合订 PPT

`data/work-products/ppt/` 下有一套以 **BEV 多相机感知 + nuScenes 数据集**为贯穿案例、覆盖 **ASPICE(MLE/SUP.11) → ISO/IEC 5259 → ISO/PAS 8800** 三标准（过程 / 数据 / 安全 逐层递进）的合订 PPT，采用 `vivid_gradient × iq_light`：

| 文件 | 说明 |
|------|------|
| `STANDARDS-TRILOGY.deck.yaml` | 精炼版（24 页）内容真源 |
| `STANDARDS-TRILOGY-RICH.deck.yaml` | 加强版（40 页）内容真源，含量化指标表、活动逐项详解、架构/论据图位 |
| `*.image-prompts.md` | 配套配图生成 prompt（每图一段，统一深宝蓝调） |
| `PPT-STYLE-SPEC.md` | 图文统一风格/配色规格基准（所有 image-prompt 引用） |

配图工作流：deck 中 `image` 版式先用 `placeholder` 占位，按 `*.image-prompts.md` 用外部模型出图后存入 `data/work-products/ppt/media/`，重渲即自动替换占位框。

```powershell
python main.py ppt --deck data/work-products/ppt/STANDARDS-TRILOGY-RICH.deck.yaml --style vivid_gradient --brand iq_light
```

扩展方式：
- **新增风格/品牌** → 在 `assets/ppt_themes/` 丢一个 yaml，**无需改代码**。可让 agent 参考一份 .pptx 自动提炼版式（`python-pptx` 读取字号层级/造型）或按文字描述生成。
- **新增版式 layout** → 在 `renderer.py` 加一个 `_xxx` 方法并登记到 `_KNOWN_LAYOUTS`/dispatch，同步 `deck.schema.json`。
- 全程**零外部 API**：内容由 agent 生成、规则法兜底；`--variant` 保留旧写死脚本的回归基线。

### 浅色 / 深色双模式

每个品牌可提供浅、深两套配色（落地为两个 brand yaml，如 `--brand sgs_dark`）：

- 浅色：白底深字，主用主题色的**同类色/邻近色**；深色：深底浅字，为可读性可叠加**对比/互补色**（互补色多作流程箭头点缀）。
- 渲染支撑两个向后兼容的语义色：`canvas`（整页背景，每页满铺，缺省=白底）、`row_alt`（表格隔行底色，缺省=`primary_light`）。旧品牌无需改动即保持原样。
- 深色品牌请搭配 `full_bleed`/`side_band` 封面装饰，**勿用** `decor=light`（浅底会与浅字冲突）。

## 测试

```powershell
# 默认：快速、离线（强制纯 TF-IDF，不加载模型），约 8 秒
pytest

# 验证 bge-m3 稠密语义路径（加载模型；GPU ~30s / CPU ~130s）
pytest -m slow
```

测试默认设 `FUSA_DISABLE_DENSE=1` 走降级路径，与是否装模型无关；依赖模型的用例标 `@pytest.mark.slow`，默认跳过。该开关**只影响测试**，实际使用仍走 bge-m3。

## 知识底座规模

15 个标准/法规（ISO 26262 系列、ISO/PAS 8800、ISO/IEC 5259 系列、ASPICE 4.0、EU AI Act 等），约 641 条要求 + 658 条术语，索引 1408 chunk。EU AI Act 已完整纳入（legal_obligation/legal_permission、actor/ai_category、classification_rules 等法规扩展），全部标准通过结构校验。
