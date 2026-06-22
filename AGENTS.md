# AGENTS.md — 项目记忆 / 约定

面向在本仓库工作的 AI agent。记录架构约定与易踩的坑，**改动前先读**。

## 项目概览

All-in-One FuSa Agent：功能安全提效平台。四层架构
`Orchestrator(编排) → Skills(技能) → Capabilities(能力) → Knowledge(知识底座)`。

- 执行单元是 **Skill**（不是 Task）；基类 `src/fusa_agent/skills/base.py`：`run(request: dict) -> SkillResult`。
- 技能在 `orchestrator/router.py` 的 `_load_skills()` 里延迟注册；CLI 入口 `src/fusa_agent/cli.py`（`python main.py <cmd>` 或 `fusa <cmd>`）。
- 路径常量统一在 `config/settings.py`，**不要硬编码路径**。
- `knowledge/` 是唯一真相源，技能通过 `capabilities/retrieval` 访问，**绝不复制**。
- 产物统一写到 `out/`；每次产出在 `SkillResult.traces` 记可追溯信息。

## 核心原则

- **离线优先**：骨架在无网络、无模型、无 LLM key 时也能跑（检索降级纯 TF-IDF；PPT 内容走规则法兜底）。
- **零外部 API 生成内容**：需要"理解/生成"的内容由 **agent 在对话中亲自产出**（手写真源文件），而非运行期调 LLM API。`src/fusa_agent/llm/` 至今未实现，刻意不引入。
- **单一真源 → 渲染多形态**：doc_generation 是 YAML→MD/DOCX/XLSX；ppt_generation 是 Deck(YAML)→PPTX。

## PPT 子系统（ppt_generation）— 重点

设计：一套 PPT = **内容(Deck) × 风格(Style) × 品牌(Brand)** 三者解耦，自由组合。

```
输入文件 ─(agent 手写 / content_builder 规则法)→ Deck(.deck.yaml) ─ +Style +Brand → renderer → .pptx
```

文件位置：
- 内容真源 Deck：`data/work-products/ppt/*.deck.yaml`（schema：`assets/ppt_themes/schemas/deck.schema.json`）
- 纯风格（版式，**无颜色**，颜色用语义名）：`assets/ppt_themes/styles/*.style.yaml`
- 纯品牌（**颜色/字体/logo/页面尺寸，无版式**）：`assets/ppt_themes/brands/*.brand.yaml`
- 代码：`src/fusa_agent/skills/ppt_generation/{theme,content_builder,renderer,runner,skill}.py`
- 旧写死脚本 `vendor/build_ppt*.py` 保留作 `--variant` 回归基线，**不要删**。

关键约定：
- **风格绝不含颜色**；**品牌绝不含版式**。这是这套系统的命脉，新增主题务必遵守。
- 内容主路径 = agent 手写 Deck（质量最好）；规则法（`content_builder`）只是离线/批量兜底草稿。
- 支持的 layout：`cover/toc/section/bullet_list/kpi_cards/two_column/process/table/closing/timeline/image`。
- 新增 **风格/品牌** → 只加 yaml，**无需改代码**。可参考 .pptx 用 `python-pptx` 读字号层级/造型来提炼版式（一次性脚本用完即删）。
- 新增 **layout** → `renderer.py` 加 `_xxx` 方法 + 登记 `_KNOWN_LAYOUTS`/dispatch + 更新 `deck.schema.json`。
- **视觉效果原语**（`renderer.py`）：`_grad_fill`/`_radial_glow`/`_alpha_fill`/`_soft_shadow` 直接注入 DrawingML（python-pptx 无高层 API），经 `_rect(..., grad=/fill_alpha=/shadow=/glow=)` 调用；背景装饰 `_bg_decor`；图标 `_icon`（`theme.load_icon` 按品牌色染色）。新效果都应受 `style.effects.*` 开关控制，缺省关。
- **新增图标** → 在 `scripts/gen_ppt_icons.py` 加一个画函数（白线+透明底），重跑生成 PNG 到 `assets/ppt_themes/icons/`。
- request 契约（`PptGenerationSkill.run`）：内容三选一 `deck`/`deck_file`/`input_file`；组合 `style`/`brand`/`page_size`/`out_name`；无内容来源时回退 legacy `variant`。
- CLI：`python main.py ppt --list-themes` / `--deck` / `--input` / `--style` / `--brand` / `--page-size`。

### Agent 写 Deck / 生成 PPT 的硬性约定

**风格 × 品牌配对**

| style | 中文名 | 定位/特征 | 推荐品牌 |
|---|---|---|---|
| `tech_future` | 科技未来风 | 满铺封面/分节、霓虹 KPI、六边形、高密度 | `_dark`（`catarc_dark`/`sci_cyan`） |
| `vivid_gradient` | 流光渐变风 | 深蓝底+暖金、渐变全开、圆形光晕、幽灵数字 | 深蓝/暖金系 `_dark`（`sci_cyan`） |
| `mono_dark` | 暗夜极简风 | 深底灰阶、全大写、点阵、纯负空间、无渐变 | `_dark`（`catarc_dark`） |
| `business_card` | 商务卡片风 | 左竖条页眉、圆角卡片、顶部色条、密度适中 | `_light`（`initiative_qi`/`iq_light`） |
| `business_elegant` | 商务雅致风 | 大留白、细下划线、扁平描边卡片、连字符 | `_light`（`slate_blue`） |
| `pure_white` | 纯净留白风 | 方角无色条、无背景装饰、最克制 | `_light`（`safety_green`） |

- `tech_future`（科技未来风）**必须配 `_dark` 品牌**（如 `catarc_dark`、`sci_cyan`）：满铺封面/分节、霓虹 KPI、深底浅字；配浅色品牌会像商务极简。
- `business_elegant` / `business_card` / `pure_white` 配 `_light` 品牌（如 `slate_blue`、`iq_light`）；`mono_dark`（暗夜极简）为深底极简，配 `_dark` 品牌；`vivid_gradient`（流光渐变）配深蓝/暖金系深色品牌。
- **参考模板同款**：`--style tech_future --brand sci_cyan`（技术科幻：青霓虹+深藏蓝+珊瑚点缀）；`--style business_elegant --brand slate_blue`（商业极简：板岩蓝灰+长春花蓝）。以上提炼自 `SlidesRef/` 参考模板；另有 `mono_dark` / `vivid_gradient` 提炼自 `SlidesRef/` 极简科技 / 渐变炫彩 模板。

**视觉效果与图标（已实现，由 style.effects + style.decor.bg 控制）**
- 效果开关在 `*.style.yaml` 的 `effects:` 块：`gradient`（封面/分节/卡片渐变）、`shadow`（卡片柔投影）、`alpha`（半透明叠色）、`ghost_number`（KPI/分节超大幽灵数字水印）、`icons`（是否渲染图标）。背景装饰在 `decor.bg`：`none|circles|dots|diagonal|hex`。这些**只在 style 里配**，写 Deck 时不用管。
- **图标**：在 `kpi_cards` 的 card、`process` 的 step 上加 `icon: <名>`（如 `shield/check/database/chart/gear/target/clock/users/lock/flag/document/process/warning/eye/link/layers/search/bolt/cloud/cube/standard`，全集见 `assets/ppt_themes/icons/`）。图标自动按品牌 `primary`/`on_primary` 染色。功能安全语境建议：数据→`database`、校验→`check`、防护→`shield`、流程→`process`、合规→`standard`、风险→`warning`。
- **section 幽灵序号**：分节页加 `no: "01"`（或 `index`），在 `ghost_number=true` 的 style（如 tech_future）上渲染为超大半透明背景水印。

**页眉层级（kicker / title）**
- **kicker（小标题）** = 目录中对应章节名，全文一致（如「标准状态与整体进展介绍」），禁止每页自拟「草案进展」「按问题类别统计」等。
- **title（大标题）** = 本页具体内容主题（如「标准整体时间计划」「按问题类别统计」）。
- 分节页 `section`：title 用章节名；kicker 可用「01/02…」或留空。

**版式选择**
- 源文件为**表格/多维对比** → 保留 `table`，**不得**为「好看」改成 KPI/框图导致信息丢失。
- 时间计划/里程碑 → 优先 `timeline`；步骤流程 → `process`；要点 → `bullet_list` / `two_column`。
- 配图须与源框架**一致**（如 8800 生命周期章节号/名称）；不可用 AI 随意编造步骤；重绘后图注纠正模型误标。

**排版（renderer 已实现，写 Deck 时亦遵守）**
- 正文字号下限 **14pt**（`style.fonts.min_body`，默认 14）；标题层级可更大。
- 段落类正文（要点、表格数据格、图注）**两端对齐**；居中标题/表头/KPI 数字除外。

**产物**
- Deck 真源写 `data/work-products/ppt/`；用户指定路径时复制 pptx 到目标目录（如桌面）。

品牌语义色（`brand.colors`，renderer 用 `self.c(name)` 取色）：
- 必备：`primary`（唯一强制）；其余缺失由 `theme._derive_missing_colors` 回退补全。
- 全集：`primary / primary_dark / primary_light / primary_mid / ink / gray / line / surface / on_primary / placeholder / placeholder_line / canvas / row_alt`。
- **`primary_light` 现仅用作"主色块上的副文本"**（封面/结尾副标题、KPI 标签、section kicker），故它必须**在 primary 上可读**。
- **`on_primary`** = 主色块（KPI/表头/卡片顶带/封面满铺）上的主文本色；亮底品牌（如橙）应设深色而非白色。

### 浅深双模式（已实现）
- 为支持**整页深色背景**，新增两个语义色（均向后兼容，旧品牌不受影响）：
  - `canvas`：整页背景色，`renderer._slide()` 每页满铺。缺省回退 `surface`（旧品牌=白底，渲染零变化）。
  - `row_alt`：表格隔行底色。缺省回退 `primary_light`（旧品牌表格零变化）。新增此键是因为深色下 `primary_light`（浅）与表格浅色正文冲突，需独立的深色隔行底。
- **落地方式 = 每个品牌拆成两个 yaml**（`xxx_light` / `xxx_dark`），而非 `--mode` 开关；选择即 `--brand xxx_dark`。
- 配色规则：浅色模板主用主题色的**同类色/邻近色**（白底深字）；深色模板为可读性可用**同类/邻近 + 对比/互补色**（深底浅字，互补色多落在 `primary_mid` 作箭头点缀）。
- 现有 4 套品牌（共 8 个 yaml）：`catarc`(深蓝#0D3873)、`iq`(先起宝蓝#081DB3)、`senseauto`(绝影深紫#310064/浅紫#BA7DF4)、`sgs`(橙#FC7D35) 各 `_light`/`_dark`；源 logo/主题色在 `C:\Users\ASUS\Desktop\BRAND`。
- ⚠️ 深色品牌**不要**配 `style.decor.cover/section=light`（该装饰用 `primary_light` 浅底铺满，会与浅字冲突）；用 `full_bleed`/`side_band`。

## 测试

- 默认：`pytest`（离线、约数秒，设 `FUSA_DISABLE_DENSE=1`）。慢用例 `pytest -m slow`。
- PPT 测试：`tests/test_ppt_themes.py`（主题加载、规则法、风格×品牌渲染矩阵；依赖 `python-pptx`，未装则 skip）。
- **已知无关失败**：`tests/test_smoke.py::test_knowledge_base_loads` 断言标准数 == 15，但当前有 16 个标准 JSON。与 PPT 改动无关；如要修，把断言更新为实际数量。

## 风格

- 全部对话与说明用**简体中文**回复。
- 注释只解释"为什么/约束/权衡"，不复述代码在做什么。
- 不主动新建文档文件（README 等），除非用户明确要求。
