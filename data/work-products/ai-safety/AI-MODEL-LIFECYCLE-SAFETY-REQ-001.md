# AI 模型生命周期 安全需求规范（AI Model Lifecycle Safety Requirements）

- **work_product_id**: AI-MODEL-LIFECYCLE-SAFETY-REQ-001
- **objective / 目标**: 针对 AI 组件开发的四个关键活动（AI 架构设计、模型设计、模型训练、模型调优与验证），给出面向**功能安全**的安全需求示例，使各活动产出可追溯至标准条款。
- **primary_standard / 主依据**: ISO/PAS 8800:2024（Clause 9 安全需求派生、Clause 10 架构与开发措施、Clause 11 数据、Clause 12 验证与确认）
- **supporting / 辅助依据**: ISO/IEC 5259-2、5259-4（数据质量）、ISO 26262-4 / -6、ISO/IEC 22989
- **需求形式 / form**: 每条含 `requirement_id` / `statement_type` / `modal_verb` / `text_cn` / `source_text_en` / `source_clause`。
- **编号约定 / id**: 活动 → 前缀（架构 ARC / 模型设计 MOD / 训练 TRN / 调优验证 VV）。
- **情态动词 / modal verbs**: 应 = shall（强制）、宜 = should（推荐）、可 = may（允许）。
- **免责声明**: 本示例不构成正式安全评估或认证依据；量产/认证以 OEM/Tier1 流程及具备资质的评审为准。

---

## 活动 1 — AI 架构设计（AI Architecture Design）

> 目的：将系统级安全需求分配到 AI 组件，并通过架构措施控制 AI 错误带来的风险。

**AISR-ARC-01 [应 / shall]**
- **CN**：应将分配至 AI 系统的安全需求逐项分配到各 AI 组件；针对 AI 组件可能产生的 AI 错误（误检/漏检/分布外失效等），应定义充分的架构措施（如安全监督器、冗余/多样性、合理性检查、分布外检测），将由此导致的残余风险降至可接受水平。
- **EN**：AI safety requirements shall be allocated to the AI components, and sufficient architectural measures (e.g. safety supervisor, redundancy/diversity, plausibility checks, out-of-distribution detection) shall be defined to reduce the risk resulting from contributing AI errors to an acceptable level.
- **source_clause**：ISO/PAS 8800:2024 §10.3.2 / §10.3.3 / §10.3.4

**AISR-ARC-02 [应 / shall]**
- **CN**：应识别开发环境与目标执行环境之间的差异（算力、算子支持、量化、时序），评估其对安全需求的影响，必要时定义相应的架构与开发措施；并对 AI 系统输出（及在合理可行时对架构元素）执行安全分析，确认分配的安全需求可达成。
- **EN**：Differences between the development and target execution environments shall be identified and evaluated for impact on safety requirements (defining measures as needed), and safety analysis of the AI system outputs (and, where reasonably practicable, architectural elements) shall confirm the allocated safety requirements can be met.
- **source_clause**：ISO/PAS 8800:2024 §10.3.7 / §10.3.6

## 活动 2 — 模型设计（Model Design）

> 目的：选择并论证能满足安全需求的模型方法，并内建支撑安全的设计措施。

**AISR-MOD-01 [应 / shall]**
- **CN**：应论证所选 AI 模型类型与方法（网络结构、学习范式等）有能力在规定的运行设计域（ODD）/输入空间内满足分配给该 AI 组件的安全需求，并形成可评审的论据。
- **EN**：A justification shall be provided that the selected AI model type and methods (network structure, learning paradigm, etc.) are capable of fulfilling the AI safety requirements allocated to the AI component within the specified ODD/input space.
- **source_clause**：ISO/PAS 8800:2024 §10.3.1（结合 §9 安全需求派生）

**AISR-MOD-02 [宜 / should]**
- **CN**：模型设计宜内建支撑安全的开发措施，例如不确定性估计、分布外/新颖性检测与可解释性输出接口，以供运行期监控与降级策略使用。
- **EN**：The model design should incorporate safety-supporting development measures, e.g. uncertainty estimation, out-of-distribution/novelty detection and interpretable output interfaces, usable by runtime monitoring and degradation strategies.
- **source_clause**：ISO/PAS 8800:2024 §10.3.3 / §10.3.4

## 活动 3 — 模型训练（Model Training）

> 目的：在受控、可复现的条件下，用具代表性的数据训练模型。

**AISR-TRN-01 [应 / shall]**
- **CN**：AI 模型应使用经数据质量管控、且对 ODD/输入空间具代表性与充分覆盖的训练数据集进行训练；训练集与验证/测试集应按来源/场景隔离、互不重叠，避免数据泄漏。
- **EN**：AI models shall be trained on a quality-controlled training dataset that is representative of and adequately covers the ODD/input space; training and validation/test datasets shall be separated per source/scene with no overlap to avoid data leakage.
- **source_clause**：ISO/PAS 8800:2024 §10.3.8 / Clause 11；ISO/IEC 5259-2、5259-4

**AISR-TRN-02 [应 / shall]**
- **CN**：训练过程应可追溯、可复现：记录数据集版本、超参数、随机种子、训练环境与产出的模型权重版本，建立"模型产物 ↔ 训练配置 ↔ 数据集版本"的可追溯链。
- **EN**：The training process shall be traceable and reproducible, recording dataset version, hyperparameters, random seeds, training environment and the resulting model-weight version, establishing traceability from model artifact to training configuration and dataset version.
- **source_clause**：ISO/PAS 8800:2024 Clause 7（AI 安全管理）/ §10.3.8

## 活动 4 — 模型调优与验证（Model Tuning & Validation）

> 目的：以客观准则在独立数据上确认模型满足安全需求，并闭环管理已知不足。

**AISR-VV-01 [应 / shall]**
- **CN**：应为 AI 模型/系统定义客观可评估的性能与安全验收准则（每个测试用例含通过/失败判据），并在独立于训练的验证/测试集上评估候选模型，覆盖输入空间，包含边界、罕见与分布外场景。
- **EN**：Objectively assessable performance and safety acceptance criteria shall be defined (each test case with pass/fail criteria), and candidate models shall be evaluated on an independent validation/test dataset covering the input space, including boundary, rare and out-of-distribution scenarios.
- **source_clause**：ISO/PAS 8800:2024 §12.3.4 / §12.3.5 / §10.3.8；术语 §3.1.8 *AI model validation*

**AISR-VV-02 [应 / shall]**
- **CN**：应验证 AI 系统符合 AI 安全需求且不存在非预期功能/性质；对验证暴露的已知不足（known insufficiencies）应予以记录、评估其残余风险，并据此定义运行期措施或触发再调优/迭代的条件。
- **EN**：The AI system shall be verified for conformity to the AI safety requirements and absence of unintended functionality/properties; known insufficiencies revealed shall be recorded, their residual risk assessed, and runtime measures or re-tuning/iteration triggers defined accordingly.
- **source_clause**：ISO/PAS 8800:2024 §12.3.1 / Clause 9（已知不足）/ Clause 14（运行期措施）

---

## 备注 / Notes

- 上述四活动构成 AI 组件开发主链：架构设计分配并约束安全需求 → 模型设计选型与论证 → 训练产出模型 → 调优与验证确认满足需求并闭环已知不足。
- 各条 `source_clause` 指向 ISO/PAS 8800:2024 的规范性条款；具体量化目标值（如性能阈值、覆盖率、同步/标定容差）应在项目级安全需求中给定。
- 与既有数据需求（如 `NUSCENES-DATA-REQ-001`）配合使用：数据需求覆盖"数据从哪来、质量如何"，本规范覆盖"模型如何安全地设计、训练、验证"。
