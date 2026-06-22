# nuScenes 数据集 ML-FMEA 分析（NUSCENES ML Data FMEA, 全活动 / All Activities）

- **work_product_id**: NUSCENES-ML-FMEA-001
- **dataset / 数据集**: nuScenes (https://www.nuscenes.org/)
- **scope / 范围**: 覆盖 ML 数据流水线活动 0–6（Define Scope、Collect Data Requests、Collect Data、Ingest Data、Validate Data、Construct Ground-Truth、Preprocess Data）的全部需求（NUSC-001 … NUSC-604，见 NUSCENES-DATA-REQ-001）。
- **assumption / 前提假设**: 数据集用于**模型训练**；失效影响（FE）分析的是需求失效后**对训练所得模型**（及整车/用户）的影响。
- **method / 方法**: 对每条需求逐一套用统一的 **10 个引导词**（见下表）推导失效模式；仅展开可信失效模式，其余在该需求末行以 `N/A` 说明。
- **measures / 措施**: "建议措施 Action"以**需求句式**给出（应=shall / 宜=should）；其**参考来源**（ISO/IEC 5259、Automotive SPICE 等）在每行 **Ref / 备注** 列标注。各活动的"现行控制 Current Controls"在活动标题下统一说明。
- **rating / 评分**: Sev/Occ/Det 取 1–10，`RPN = S × O × D`（工程示例，需评审校准）。
- **FMEA Id 规则**: `ML_FMEA_<需求号>-<引导词缩写>`，缩写：No/Le(Less)/Mo(More)/Wr(Wrong)/Pa(Part)/Ex(Extra)/Ot(Other)/In(Inconsistent)/Ti(Timing)/Am(Ambiguous)。

## 引导词清单 / Guide-Word Set

| # | 引导词 GW | 含义 / 数据活动中的体现 |
|---|---|---|
| 1 | 无 No | 完全缺失/未做：需求未定义、模态/标注/数据缺失 |
| 2 | 过少 Less | 数量/覆盖/分辨率/多样性不足：场景少、长尾欠采、点云稀疏 |
| 3 | 过多 More | 过量/冗余/超采集：重复帧、噪声过多、过度处理 |
| 4 | 错误 Wrong | 内容/取值/类别错误：标定错、标签错、坐标/单位错 |
| 5 | 不完整 Part of | 部分规定/部分采集：需求半截、关键帧缺模态、属性漏标 |
| 6 | 额外/混入 As well as | 计划外内容：超 ODD 场景、污染、隐私数据未除 |
| 7 | 相异/替代 Other than | 与意图不同：不同域/不同配置/格式不符 |
| 8 | 不一致 Inconsistent | 内部矛盾/跨源不匹配：时间-坐标不一致、token 不闭合、标注者不一致 |
| 9 | 时序错误 Timing | 不同步/乱序/过时：传感器异步、时间戳乱序、概念漂移 |
| 10 | 含糊 Ambiguous | 表述不清/不可验证：需求歧义、ODD 边界模糊、验收不可度量 |

> 表列对应图 2：FMEA Id / Failure Mode(含 Guide Word) / Failure Cause / Failure Effect(→训练后模型) / Sev / Occ / Det / RPN / Actions(需求句式) / Ref(备注)。Focus Step 与 Function&Requirement 以小节标题给出；Owner 与 Actions Taken 统一为 TBD/open。

---

## 活动 0 — Define Scope（定义范围）
**现行控制 / Current Controls**: 问题定义与目标对齐评审、需求评审与可验证性检查 / problem-definition & goal-alignment review, requirement review and verifiability checks.

### NUSC-001 应明确 ML 任务范围并据此导出模态与标注 / Define ML task scope
| FMEA Id | 失效模式 FM (引导词) | 原因 FC | 对训练后模型影响 FE | S | O | D | RPN | 建议措施 Action [应/shall] | Ref |
|---|---|---|---|---|---|---|---|---|---|
| ML_FMEA_001-No | 无 No：任务范围完全未定义 / scope undefined | 未做范围定义 | 无依据导出数据/标注，开发盲目，能力缺失 / no basis, blind dev | 9 | 3 | 4 | 108 | 应在项目启动前定义并评审 ML 任务范围 / scope shall be defined & reviewed before start | 5259-3 §7.3.1.1；ASPICE MLE.1 |
| ML_FMEA_001-Le | 过少 Less：范围过窄漏任务(如漏跟踪) / scope too narrow | 任务识别不全 | 模型缺该能力(如无跟踪) / missing capability | 9 | 4 | 5 | 180 | 应基于系统目标完整识别 ML 任务并评审完整性 / all ML tasks shall be identified & reviewed | 5259-3 §7.3.1.1；ASPICE MLE.1 |
| ML_FMEA_001-Wr | 错误 Wrong：选错任务目标 / wrong tasks | 与目标未对齐 | 模型针对错误目标训练 / trained for wrong objective | 9 | 3 | 5 | 135 | 应将任务范围与项目目标对齐并经评审确认 / scope shall be aligned with goals & confirmed | 5259-3 §7.3.1.1；ASPICE MLE.1 |
| ML_FMEA_001-Am | 含糊 Ambiguous：范围不可验证 / ambiguous scope | 表述不清 | 数据/标注需求解释不一，下游推导分歧 / inconsistent derivation | 7 | 5 | 6 | 210 | 应以可验证、无歧义的方式表述范围 / scope shall be stated verifiably & unambiguously | 5259-3 §12.3.2；ASPICE SYS.2.BP1 |
| — | N/A：More/Part/Extra/Other/Inconsistent/Timing 对"范围定义"不构成可信独立失效模式 | | | | | | | | |

### NUSC-002 应界定 ODD / Define ODD
| FMEA Id | 失效模式 FM (引导词) | 原因 FC | 对训练后模型影响 FE | S | O | D | RPN | 建议措施 Action [应/shall] | Ref |
|---|---|---|---|---|---|---|---|---|---|
| ML_FMEA_002-No | 无 No：ODD 未定义 / ODD undefined | 未分析运行环境 | 训练数据无代表性基准，部署域不可控 / no representativeness baseline | 9 | 4 | 5 | 180 | 应界定并文档化 ODD 各维度边界 / ODD boundaries shall be defined | 5259-3 §7.3.2；PAS 8800 |
| ML_FMEA_002-Le | 过少 Less：ODD 过窄(漏夜间/雨天) / ODD too narrow | 工况覆盖不足 | 未覆盖工况无数据→部署该工况失效 / fails in uncovered conditions | 9 | 5 | 6 | 270 | 应覆盖全部目标工况并转为代表性目标 / all conditions shall be covered as targets | 5259-3 §7.3.2.3；PAS 8800 |
| ML_FMEA_002-Mo | 过多 More：ODD 过宽(超采集能力) / ODD too broad | 边界过度扩张 | 各域数据被稀释，关键域代表性不足 / diluted coverage | 6 | 4 | 5 | 120 | 应将 ODD 限定于可采集且相关的范围 / ODD shall be bounded to feasible/relevant | 5259-3 §7.3.2 |
| ML_FMEA_002-Am | 含糊 Ambiguous：ODD 边界模糊 / ODD boundaries vague | 不可度量 | 覆盖度无法验收，盲区难识别 / coverage unverifiable | 8 | 5 | 6 | 240 | 应以可度量参数界定 ODD 边界 / ODD shall be bounded by measurable params | 5259-3 §7.3.2.3 |
| — | N/A：Wrong/Extra/Other/Timing 与 Less/Ambiguous 重叠或不显著 | | | | | | | | |

### NUSC-003 应记录角色/接口/边界 / Document roles, interfaces, boundaries
| FMEA Id | 失效模式 FM (引导词) | 原因 FC | 对训练后模型影响 FE | S | O | D | RPN | 建议措施 Action [应/shall] | Ref |
|---|---|---|---|---|---|---|---|---|---|
| ML_FMEA_003-No | 无 No：接口/坐标系未定义 / interfaces undefined | 缺架构定义 | 多源集成无约定，坐标/标签错配 / integration mismatch | 8 | 4 | 5 | 160 | 应统一定义坐标系、接口与元数据格式 / frames/interfaces/metadata shall be defined | 5259-3 §7.3.2.2；ASPICE MLE.2 |
| ML_FMEA_003-Am | 含糊 Ambiguous：边界/接口含糊 / ambiguous | 描述不清 | 不同团队理解不一致，集成缺陷 / inconsistent integration | 7 | 5 | 5 | 175 | 应明确接口约定并建立双向追溯 / interfaces shall be specified & traced | 5259-3 §7.3.2.2；ASPICE SYS.3 |
| ML_FMEA_003-In | 不一致 Inconsistent：接口定义与实现不一致 / spec-impl mismatch | 变更未同步 | 实际数据与约定不符→错配 / mismatch | 8 | 4 | 6 | 192 | 应通过配置/变更管理保持接口一致 / consistency shall be maintained via CM | 5259-3 §8.3.2 |
| — | N/A：Less/More/Wrong/Part/Extra/Other/Timing 不构成独立可信模式 | | | | | | | | |

### NUSC-004 应记录用途/许可/已知限制 / Document intended use, license, limitations
| FMEA Id | 失效模式 FM (引导词) | 原因 FC | 对训练后模型影响 FE | S | O | D | RPN | 建议措施 Action [应/shall] | Ref |
|---|---|---|---|---|---|---|---|---|---|
| ML_FMEA_004-No | 无 No：用途/限制未记录 / not documented | 缺限制管理 | 模型在有效域外被训练/部署，超域外推不安全 / unsafe extrapolation | 7 | 4 | 6 | 168 | 应建立并维护已知限制清单与用途边界 / known-limitation list shall be maintained | 5259-3 §12.2.3 |
| ML_FMEA_004-Pa | 不完整 Part：限制清单不全 / partial limitations | 识别不全 | 部分超域使用未被告知，残留风险 / residual misuse risk | 6 | 5 | 6 | 180 | 应随认知更新持续补全限制清单 / limitations shall be updated as identified | 5259-3 §12.2.3 |
| ML_FMEA_004-Ot | 相异 Other：按非商用许可数据用于量产 / license misuse | 许可边界未审 | 合规风险，量产数据不可用 / compliance risk | 5 | 4 | 5 | 100 | 应明确许可适用范围并纳入发布/使用审查 / license scope shall be reviewed | 5259-3 §12.2.3；EU AI Act 2024 |
| — | N/A：Less/More/Wrong/Extra/Inconsistent/Timing/Ambiguous 影响较小 | | | | | | | | |

---

## 活动 1 — Collect Data Requests（收集数据需求）
**现行控制 / Current Controls**: 问题定义与目标对齐、数据量/多样性预算评审、标注规范评审 / goal alignment, data budget review, annotation-spec review.

### NUSC-101 应含 1000×20s 场景且覆盖多样工况 / Diverse scenes & conditions
| FMEA Id | 失效模式 FM (引导词) | 原因 FC | 对训练后模型影响 FE | S | O | D | RPN | 建议措施 Action [应/shall] | Ref |
|---|---|---|---|---|---|---|---|---|---|
| ML_FMEA_101-Le | 过少 Less：数据量/多样性不足 / insufficient | 需求不充分 | 欠拟合、泛化差、罕见工况不安全 / underfit, unsafe edge cases | 8 | 6 | 5 | 240 | 应量化数据量与多样性/代表性目标并据此验收 / volume & diversity targets shall be quantified | 5259-3 §7.3.2.3；ASPICE MLE.1/SUP.11 |
| ML_FMEA_101-Pa | 不完整 Part：漏某工况(如夜间/雨天) / missing condition | 工况清单不全 | 该工况无样本→部署失效 / fails in missing condition | 8 | 5 | 5 | 200 | 应按 ODD 列全工况并逐项纳入需求 / all ODD conditions shall be requested | 5259-3 §7.3.2.3 |
| ML_FMEA_101-Mo | 过多 More：冗余/重复场景过多 / redundant | 采集无去重策略 | 分布偏置、训练低效、过拟合常见场景 / bias to common | 5 | 5 | 5 | 125 | 宜规定去重与分布均衡目标 / dedup & balance targets should be set | 5259-3 §7.3.5.2 |
| ML_FMEA_101-Ex | 额外 Extra：混入超 ODD 场景 / out-of-ODD mixed in | 边界未约束 | 域外样本干扰，分布漂移 / distribution drift | 6 | 4 | 5 | 120 | 应约束采集范围在 ODD 内并标注来源 / collection shall be bounded to ODD | 5259-3 §7.3.4.1 |
| — | N/A：No/Wrong/Other/Inconsistent/Timing/Ambiguous 与上重叠或低风险 | | | | | | | | |

### NUSC-102 应提供完整环视传感器套件 / Full sensor suite
| FMEA Id | 失效模式 FM (引导词) | 原因 FC | 对训练后模型影响 FE | S | O | D | RPN | 建议措施 Action [应/shall] | Ref |
|---|---|---|---|---|---|---|---|---|---|
| ML_FMEA_102-No | 无 No：缺某模态(如毫米波) / modality missing | 需求遗漏 | 缺输入模态→鲁棒性降(恶劣天气/测速) / reduced robustness | 8 | 4 | 5 | 160 | 应在数据规范明确全部模态 / all modalities shall be specified | 5259-3 §7.3.2；ASPICE MLE.1 |
| ML_FMEA_102-Wr | 错误 Wrong：规格/分辨率错 / wrong spec | 规格未对齐架构 | 输入分布与部署不符→性能偏差 / train-deploy mismatch | 7 | 4 | 5 | 140 | 应规定并核对各传感器规格 / sensor specs shall be specified & checked | 5259-3 §7.3.2.2 |
| ML_FMEA_102-Pa | 不完整 Part：部分关键帧缺某相机 / partial coverage | 配置不全 | 环视盲区→该方向漏检 / blind sector | 8 | 4 | 5 | 160 | 应要求每关键帧全模态齐备 / full modality per keyframe required | 5259-3 §7.3.2 |
| — | N/A：Less/More/Extra/Other/Inconsistent/Timing/Ambiguous 较弱 | | | | | | | | |

### NUSC-103 应规定标注内容(类/属性/可见性/lidarseg) / Annotation content
| FMEA Id | 失效模式 FM (引导词) | 原因 FC | 对训练后模型影响 FE | S | O | D | RPN | 建议措施 Action [应/shall] | Ref |
|---|---|---|---|---|---|---|---|---|---|
| ML_FMEA_103-No | 无 No：未规定标注体系 / no taxonomy | 缺标注规范 | 无监督信号或类别缺失 / no/insufficient supervision | 9 | 4 | 5 | 180 | 应制定完整标签体系与标注规范 / taxonomy & spec shall be defined | 5259-3 §7.3.6.2；ASPICE SUP.11 |
| ML_FMEA_103-Pa | 不完整 Part：漏某类/属性/可见性 / missing class/attr | 体系不全 | 该类学不到→漏检(如骑行者) / missed detections | 9 | 5 | 5 | 225 | 应覆盖全部 23 类、8 属性与可见性 / all classes/attrs shall be covered | 5259-3 §7.3.6.2 |
| ML_FMEA_103-Wr | 错误 Wrong：类别定义错/边界不清 / wrong class def | 定义歧义 | 类间混淆→误分类 / misclassification | 8 | 4 | 5 | 160 | 应明确各类定义与互斥边界 / class definitions shall be unambiguous | 5259-3 §7.3.6.2 |
| ML_FMEA_103-Am | 含糊 Ambiguous：可见性/属性判定不可验证 / ambiguous criteria | 准则不明 | 标注不一致→标签噪声 / label noise | 7 | 5 | 6 | 210 | 应给出可度量的标注判定准则 / measurable annotation criteria | 5259-3 §12.3.2 |
| — | N/A：Less/More/Extra/Other/Inconsistent/Timing 由 Part/Ambiguous 涵盖 | | | | | | | | |

### NUSC-104 应规定按场景不重叠的划分与格式 / Splits & format
| FMEA Id | 失效模式 FM (引导词) | 原因 FC | 对训练后模型影响 FE | S | O | D | RPN | 建议措施 Action [应/shall] | Ref |
|---|---|---|---|---|---|---|---|---|---|
| ML_FMEA_104-No | 无 No：未规定划分策略 / no split policy | 缺策略 | 随意划分→泄漏/评估失真 / leakage | 7 | 5 | 7 | 245 | 应定义按场景的划分策略 / per-scene split policy shall be defined | 5259-3 §7.3.2.3；ASPICE MLE.3 |
| ML_FMEA_104-In | 不一致 Inconsistent：子集相交(场景跨集) / overlapping subsets | 划分粒度错(按帧) | 场景级泄漏→评估虚高、过拟合 / over-optimistic eval | 7 | 5 | 7 | 245 | 应保证子集不相交并自动校验无泄漏 / subsets shall be non-overlapping & checked | 5259-3 §7.3.2.3 |
| ML_FMEA_104-Wr | 错误 Wrong：格式未定义/错误 / format wrong | 格式未规定 | 加载/解析错误→训练管道故障 / pipeline failure | 5 | 4 | 4 | 80 | 应定义并校验发布数据格式 / release format shall be defined & validated | 5259-3 §7.3.2.2 |
| — | N/A：Less/More/Part/Extra/Other/Timing/Ambiguous 风险低 | | | | | | | | |

### NUSC-105（宜）应规定语义地图图层 / Map layers (should)
| FMEA Id | 失效模式 FM (引导词) | 原因 FC | 对训练后模型影响 FE | S | O | D | RPN | 建议措施 Action [宜/should] | Ref |
|---|---|---|---|---|---|---|---|---|---|
| ML_FMEA_105-No | 无 No：未请求地图图层 / map layers omitted | 可选需求被忽视 | 预测/场景理解缺上下文→精度降 / degraded prediction | 5 | 5 | 5 | 125 | 当预测任务在范围内时宜纳入地图图层 / map layers should be included if prediction in scope | 5259-3 §7.3.2 |
| — | N/A：其余引导词对可选地图需求不显著 | | | | | | | | |

---

## 活动 2 — Collect Data（采集数据）
**现行控制 / Current Controls**: 传感器标定流程、时间同步触发机制、采集监控与偏差记录 / sensor calibration, sync triggering, collection monitoring.

### NUSC-201 应用完整套件采集且完成标定 / Collect with full suite & calibration
| FMEA Id | 失效模式 FM (引导词) | 原因 FC | 对训练后模型影响 FE | S | O | D | RPN | 建议措施 Action [应/shall] | Ref |
|---|---|---|---|---|---|---|---|---|---|
| ML_FMEA_201-No | 无 No：某传感器未采集/未标定 / sensor not collected/calibrated | 配置缺失 | 缺模态或标定缺失→输入失真 / distorted input | 8 | 4 | 5 | 160 | 采集前应完成全套件标定并随数据记录参数 / suite shall be calibrated & params recorded | 5259-3 §7.3.4.3 |
| ML_FMEA_201-Wr | 错误 Wrong：外参/内参标定错误 / wrong calibration | 标定流程缺陷 | 跨模态错位→标签-传感器错配污染训练 / corrupted signal | 8 | 4 | 6 | 192 | 应核验标定正确性并设容差门限 / calibration shall be verified to tolerance | 5259-3 §7.3.4.3 |
| ML_FMEA_201-In | 不一致 Inconsistent：场景间标定不一致 / inconsistent across scenes | 重标未管控 | 域内几何不一致→模型不稳定 / unstable | 7 | 4 | 6 | 168 | 应对标定变更实施配置管理与一致性核查 / calibration under CM | 5259-3 §8.3.2 |
| — | N/A：Less/More/Part/Extra/Other/Timing/Ambiguous 较弱或并入上述 | | | | | | | | |

### NUSC-202 应实现传感器时间同步 / Time synchronization
| FMEA Id | 失效模式 FM (引导词) | 原因 FC | 对训练后模型影响 FE | S | O | D | RPN | 建议措施 Action [应/shall] | Ref |
|---|---|---|---|---|---|---|---|---|---|
| ML_FMEA_202-No | 无 No：无时间同步 / no sync | 缺触发机制 | 多模态错位→标注与帧不齐 / misalignment | 8 | 3 | 5 | 120 | 应实现相机-激光同步触发 / camera-LiDAR sync triggering shall be implemented | 5259-3 §7.3.4.3 |
| ML_FMEA_202-Ti | 时序错误 Timing：同步偏差/抖动 / sync offset-jitter | 时钟漂移 | 运动目标错位→框-点-像素不齐→标签噪声 / label noise | 8 | 5 | 6 | 240 | 应规定并监控同步误差上限 / max sync error shall be specified & monitored | 5259-3 §7.3.4.3 |
| ML_FMEA_202-In | 不一致 Inconsistent：模态间同步不一致 / per-modality inconsistency | 部分通道异常 | 部分模态错位，融合学习受扰 / fusion disturbed | 7 | 4 | 6 | 168 | 应逐模态校验同步一致性 / per-modality sync shall be verified | 5259-3 §8.3.1.1 |
| — | N/A：Less/More/Wrong/Part/Extra/Other/Ambiguous 由 Timing 涵盖 | | | | | | | | |

### NUSC-203 应连续记录20s及ego-pose与原生采样率 / Continuous capture & ego-pose
| FMEA Id | 失效模式 FM (引导词) | 原因 FC | 对训练后模型影响 FE | S | O | D | RPN | 建议措施 Action [应/shall] | Ref |
|---|---|---|---|---|---|---|---|---|---|
| ML_FMEA_203-No | 无 No：缺 ego-pose / no ego-pose | 定位未记录 | 无法全局对齐/运动补偿→几何任务受损 / no global alignment | 7 | 3 | 4 | 84 | 应逐帧记录 ego-pose / ego-pose shall be recorded per frame | 5259-3 §7.3.4.3 |
| ML_FMEA_203-Le | 过少 Less：采样率不足/丢帧 / dropped frames | 带宽/存储不足 | sweeps 稀疏→时序/聚合模型欠数据 / sparse temporal data | 6 | 5 | 5 | 150 | 应保证原生采样率与丢帧上限 / native rates & max drop shall be ensured | 5259-3 §7.3.4.4 |
| ML_FMEA_203-Pa | 不完整 Part：场景不足20s/中断 / truncated scene | 采集中断 | 序列截断→跟踪/预测训练受损 / broken sequences | 6 | 4 | 5 | 120 | 应校验场景时长完整性 / scene-duration completeness shall be checked | 5259-3 §8.3.1.2 |
| — | N/A：More/Wrong/Extra/Other/Inconsistent/Timing/Ambiguous 较弱 | | | | | | | | |

### NUSC-204（宜）应偏采复杂场景 / Favor complex scenes (should)
| FMEA Id | 失效模式 FM (引导词) | 原因 FC | 对训练后模型影响 FE | S | O | D | RPN | 建议措施 Action [宜/should] | Ref |
|---|---|---|---|---|---|---|---|---|---|
| ML_FMEA_204-Le | 过少 Less：复杂/罕见场景过少 / too few complex | 选取偏保守 | 长尾欠采样→罕见类/复杂场景性能差 / poor on rare cases | 6 | 6 | 5 | 180 | 宜设定罕见场景/类别的最低采集占比 / min ratio for rare cases should be set | 5259-3 §7.3.2.3 |
| ML_FMEA_204-Mo | 过多 More：过度偏采复杂场景 / over-sampling complex | 选取偏激进 | 分布偏移→常见场景代表性下降 / common cases under-represented | 5 | 4 | 5 | 100 | 宜平衡常见与罕见场景比例 / balance common vs rare | 5259-3 §7.3.2.3 |
| ML_FMEA_204-Ot | 相异 Other：采到与目标 ODD 不同场景 / out-of-domain | 选取标准偏离 | 域偏移→无效或干扰样本 / domain shift | 5 | 4 | 5 | 100 | 宜按 ODD 约束场景选取标准 / selection should follow ODD | 5259-3 §7.3.4.1 |
| — | N/A：No/Wrong/Part/Extra/Inconsistent/Timing/Ambiguous 不显著 | | | | | | | | |

---

## 活动 3 — Ingest Data（数据接入/入库）
**现行控制 / Current Controls**: schema 校验、token 引用检查、版本控制与唯一命名 / schema validation, token checks, version control.

### NUSC-301 应组织为 token 关系型 schema / Token relational schema
| FMEA Id | 失效模式 FM (引导词) | 原因 FC | 对训练后模型影响 FE | S | O | D | RPN | 建议措施 Action [应/shall] | Ref |
|---|---|---|---|---|---|---|---|---|---|
| ML_FMEA_301-No | 无 No：未按 schema 组织 / no schema | 入库流程缺陷 | 训练管道无法读取/解析 / pipeline cannot read | 7 | 3 | 3 | 63 | 应将数据组织为规定的关系型 schema / data shall follow the schema | 5259-3 §7.3.4.4 |
| ML_FMEA_301-Wr | 错误 Wrong：token 关联错误 / wrong links | 关联逻辑错 | 数据-标注错配→错误监督 / data-label mismatch | 8 | 3 | 5 | 120 | 应校验 token 关联正确性 / token links shall be verified | 5259-3 §7.3.4.4 |
| ML_FMEA_301-In | 不一致 Inconsistent：引用不闭合(悬空 token) / dangling refs | 入库不完整 | 样本缺失/加载崩溃→训练中断 / missing samples | 7 | 4 | 4 | 112 | 应校验引用闭合(无悬空) / closed references shall be verified | 5259-3 §8.3.1.2 |
| — | N/A：Less/More/Part/Extra/Other/Timing/Ambiguous 由上涵盖 | | | | | | | | |

### NUSC-302 应抽取2Hz关键帧并入库sweeps / Keyframes & sweeps
| FMEA Id | 失效模式 FM (引导词) | 原因 FC | 对训练后模型影响 FE | S | O | D | RPN | 建议措施 Action [应/shall] | Ref |
|---|---|---|---|---|---|---|---|---|---|
| ML_FMEA_302-Wr | 错误 Wrong：关键帧抽取错(错帧) / wrong keyframe | 抽帧逻辑错 | 标注与帧错位→标签噪声 / annotation-frame misalignment | 7 | 3 | 5 | 105 | 应校验关键帧与同步传感器对齐 / keyframe alignment shall be verified | 5259-3 §8.3.1.2 |
| ML_FMEA_302-Le | 过少 Less：sweeps 丢失 / sweeps lost | 入库丢数据 | 多帧聚合数据不足→点云稀疏 / insufficient aggregation | 6 | 4 | 5 | 120 | 应保留规定的 sweeps 并校验数量 / sweeps shall be retained & checked | 5259-3 §7.3.4.4 |
| ML_FMEA_302-No | 无 No：未区分 sample/sweeps / no split | 入库未分层 | 同步关键帧集缺失→训练集不可用 / no sync keyframe set | 6 | 3 | 4 | 72 | 应按 2Hz 区分 sample 与 sweeps / sample vs sweeps shall be separated | 5259-3 §7.3.4.4 |
| — | N/A：More/Part/Extra/Other/Inconsistent/Timing/Ambiguous 较弱 | | | | | | | | |

### NUSC-303 应存储标定/位姿/地图 / Store calibration/ego-pose/map
| FMEA Id | 失效模式 FM (引导词) | 原因 FC | 对训练后模型影响 FE | S | O | D | RPN | 建议措施 Action [应/shall] | Ref |
|---|---|---|---|---|---|---|---|---|---|
| ML_FMEA_303-No | 无 No：未存标定/位姿 / not stored | 入库遗漏 | 无法变换/对齐→几何任务不可训 / no transforms | 7 | 3 | 4 | 84 | 应随数据存储标定与逐帧位姿 / calibration & pose shall be stored | 5259-3 §7.3.4.4 |
| ML_FMEA_303-Wr | 错误 Wrong：存错标定/位姿值 / wrong values | 写入错误 | 几何错误系统性传播→训练偏差 / systematic geometric error | 8 | 3 | 6 | 144 | 应校验所存标定/位姿数值正确 / stored values shall be verified | 5259-3 §8.3.1.1 |
| — | N/A：Less/More/Part/Extra/Other/Inconsistent/Timing/Ambiguous 较弱 | | | | | | | | |

### NUSC-304 应具版本标识与唯一可定位 / Versioning & locatability
| FMEA Id | 失效模式 FM (引导词) | 原因 FC | 对训练后模型影响 FE | S | O | D | RPN | 建议措施 Action [应/shall] | Ref |
|---|---|---|---|---|---|---|---|---|---|
| ML_FMEA_304-No | 无 No：无版本标识 / no version id | 缺配置管理 | 混版训练、实验不可复现 / non-reproducible | 5 | 4 | 5 | 100 | 应为数据集赋唯一版本标识 / dataset shall carry version id | 5259-3 §8.3.2 |
| ML_FMEA_304-Wr | 错误 Wrong：路径错/文件重名 / wrong path-naming | 命名冲突 | 加载错数据→错误样本入训 / wrong data loaded | 6 | 3 | 5 | 90 | 应保证文件唯一命名与可定位 / unique naming & locatability | 5259-3 §7.3.4.4 |
| ML_FMEA_304-In | 不一致 Inconsistent：路径与记录不一致 / path-record mismatch | 同步缺失 | 加载失败/错配 / load failure | 5 | 3 | 4 | 60 | 应校验记录与实际文件一致 / records-files consistency checked | 5259-3 §8.3.1.2 |
| — | N/A：Less/More/Part/Extra/Other/Timing/Ambiguous 不显著 | | | | | | | | |

---

## 活动 4 — Validate Data（数据验证）
**现行控制 / Current Controls**: 完整性/一致性自动校验、nuScenes devkit 校验、质量门禁 / automated checks, devkit validation, quality gates.

### NUSC-401 应校验完整性(6+1+5齐备、可解码) / Completeness check
| FMEA Id | 失效模式 FM (引导词) | 原因 FC | 对训练后模型影响 FE | S | O | D | RPN | 建议措施 Action [应/shall] | Ref |
|---|---|---|---|---|---|---|---|---|---|
| ML_FMEA_401-No | 无 No：未做完整性校验 / no check | 缺质量门禁 | 缺帧/坏文件流入训练→噪声 / corrupt data in training | 8 | 4 | 5 | 160 | 应在标注前执行完整性校验门禁 / completeness gate shall run before labeling | 5259-3 §8.3.1.2 |
| ML_FMEA_401-Pa | 不完整 Part：部分模态缺失未检出 / missing modality undetected | 校验覆盖不足 | 训练样本不完整→环视盲区 / incomplete samples | 8 | 4 | 5 | 160 | 应逐关键帧校验全模态齐备 / per-keyframe modality completeness | 5259-3 §8.3.1.2 |
| ML_FMEA_401-Wr | 错误 Wrong：损坏/不可解码文件未检出 / corrupt undetected | 解码校验缺失 | 噪声样本→训练退化 / degraded training | 7 | 4 | 5 | 140 | 应校验文件可解码与无损坏 / decodability shall be verified | 5259-3 §8.3.1.1 |
| — | N/A：Less/More/Extra/Other/Inconsistent/Timing/Ambiguous 由上涵盖 | | | | | | | | |

### NUSC-402 应校验引用与时间一致性 / Referential & temporal consistency
| FMEA Id | 失效模式 FM (引导词) | 原因 FC | 对训练后模型影响 FE | S | O | D | RPN | 建议措施 Action [应/shall] | Ref |
|---|---|---|---|---|---|---|---|---|---|
| ML_FMEA_402-No | 无 No：未校验引用/时间 / no check | 缺校验 | 错配/乱序数据入训 / mismatched data in training | 7 | 4 | 5 | 140 | 应校验 token 闭合与时间戳单调 / refs & timestamps shall be checked | 5259-3 §8.3.1.2 |
| ML_FMEA_402-In | 不一致 Inconsistent：跨模态时间戳超差未检出 / cross-modal offset undetected | 容差未设 | 标签噪声→精度下降 / label noise | 7 | 5 | 6 | 210 | 应设置并校验跨模态同步容差 / cross-modal tolerance shall be checked | 5259-3 §8.3.1.1 |
| ML_FMEA_402-Ti | 时序错误 Timing：时间戳乱序未检出 / out-of-order undetected | 排序校验缺失 | 序列/跟踪模型学习错误时序 / wrong temporal order | 6 | 4 | 5 | 120 | 应校验时间戳单调递增 / monotonic timestamps shall be verified | 5259-3 §8.3.1.2 |
| — | N/A：Less/More/Wrong/Part/Extra/Other/Ambiguous 较弱 | | | | | | | | |

### NUSC-403 应校验空间标定一致性 / Spatial calibration consistency
| FMEA Id | 失效模式 FM (引导词) | 原因 FC | 对训练后模型影响 FE | S | O | D | RPN | 建议措施 Action [应/shall] | Ref |
|---|---|---|---|---|---|---|---|---|---|
| ML_FMEA_403-No | 无 No：未校验投影对齐 / no projection check | 缺校验 | 错位数据入训→标签-传感器错配 / misaligned data | 8 | 4 | 5 | 160 | 应校验传感器→车体→全局变换链 / transform chain shall be verified | 5259-3 §8.3.1.1 |
| ML_FMEA_403-Wr | 错误 Wrong：容差设过松/校验方法错 / loose tolerance | 阈值不当 | 漏检错位→几何噪声入训 / geometric noise | 7 | 4 | 6 | 168 | 应设定合理投影对齐容差并验证方法 / projection tolerance shall be set | 5259-3 §8.3.1.1 |
| — | N/A：Less/More/Part/Extra/Other/Inconsistent/Timing/Ambiguous 较弱 | | | | | | | | |

### NUSC-404（宜）应用devkit自动校验 / Devkit validation (should)
| FMEA Id | 失效模式 FM (引导词) | 原因 FC | 对训练后模型影响 FE | S | O | D | RPN | 建议措施 Action [宜/should] | Ref |
|---|---|---|---|---|---|---|---|---|---|
| ML_FMEA_404-No | 无 No：未用 devkit 校验 / no devkit check | 工具未用 | 结构/字段问题漏检→隐性缺陷入训 / latent defects | 5 | 4 | 5 | 100 | 宜用 devkit 自动校验结构与字段合规 / devkit should validate structure/fields | 5259-3 §8.3.1.1；ASPICE SUP.11 |
| ML_FMEA_404-Le | 过少 Less：校验覆盖不足 / partial coverage | 用例不全 | 部分缺陷漏检 / some defects missed | 5 | 4 | 5 | 100 | 宜扩充校验用例覆盖关键字段 / checks should cover key fields | 5259-3 §8.3.1.2 |
| — | N/A：More/Wrong/Part/Extra/Other/Inconsistent/Timing/Ambiguous 不显著 | | | | | | | | |

---

## 活动 5 — Construct Ground-Truth（构建真值）
**现行控制 / Current Controls**: 标注规范、多轮质检、标注者间一致性度量、实例 ID 管理 / annotation spec, multi-round QC, IAA, instance-ID management.

### NUSC-501 应标注全23类3D框含属性与可见性 / 3D boxes all classes
| FMEA Id | 失效模式 FM (引导词) | 原因 FC | 对训练后模型影响 FE | S | O | D | RPN | 建议措施 Action [应/shall] | Ref |
|---|---|---|---|---|---|---|---|---|---|
| ML_FMEA_501-No | 无 No：关键帧未标注 / unlabeled keyframes | 标注遗漏 | 无监督信号→该帧无效 / no supervision | 9 | 3 | 4 | 108 | 应保证全部关键帧完成标注 / all keyframes shall be labeled | 5259-3 §7.3.6.2 |
| ML_FMEA_501-Le | 过少 Less：漏标目标(欠标) / under-labeling | 漏检目标 | 假阴性学习→漏检(行人/骑行者)→安全危害 / false negatives | 9 | 5 | 6 | 270 | 应度量召回率并设漏标率上限 / annotation recall threshold shall be set | 5259-3 §7.3.6.2；ASPICE SUP.11 |
| ML_FMEA_501-Wr | 错误 Wrong：类别/属性标错 / wrong class-attr | 标注错误 | 学错类别→误检/误分类 / misclassification | 9 | 4 | 5 | 180 | 应通过质检核验类别/属性正确率 / class/attr correctness shall be QC'd | 5259-3 §7.3.6.2 |
| ML_FMEA_501-Pa | 不完整 Part：属性/可见性漏标 / missing attr-visibility | 规范执行不全 | 属性预测能力缺失/可见性偏差 / missing attribute learning | 7 | 5 | 5 | 175 | 应要求属性与可见性逐目标完整 / attrs/visibility shall be complete | 5259-3 §7.3.6.2 |
| ML_FMEA_501-In | 不一致 Inconsistent：标注者间不一致 / low IAA | 准则理解不一 | 标签噪声→精度与稳定性下降 / label noise | 8 | 5 | 5 | 200 | 应度量并控制标注者间一致性 / IAA shall be measured & controlled | 5259-3 §7.3.6.2 |
| — | N/A：More/Extra/Other/Timing/Ambiguous 由上涵盖 | | | | | | | | |

### NUSC-502 应用实例token保跨帧连续 / Instance token across frames
| FMEA Id | 失效模式 FM (引导词) | 原因 FC | 对训练后模型影响 FE | S | O | D | RPN | 建议措施 Action [应/shall] | Ref |
|---|---|---|---|---|---|---|---|---|---|
| ML_FMEA_502-No | 无 No：无跨帧实例 ID / no instance id | 未关联 | 无跟踪真值→跟踪不可训 / no tracking GT | 7 | 3 | 4 | 84 | 应为同一目标分配一致实例 token / consistent instance token shall be assigned | 5259-3 §7.3.6.2 |
| ML_FMEA_502-Wr | 错误 Wrong：ID 错配/跳变 / id swap-jump | 关联错误 | 错误关联→跟踪学习错误轨迹 / wrong association | 7 | 4 | 6 | 168 | 应校验跨帧实例关联正确性 / instance association shall be verified | 5259-3 §8.3.1.1 |
| ML_FMEA_502-In | 不一致 Inconsistent：ID 帧间不一致 / inconsistent id | 中断/遮挡处理不当 | 轨迹真值断裂→跟踪召回降 / broken tracks | 6 | 4 | 5 | 120 | 应规定遮挡/重现的 ID 一致规则 / id continuity rules shall be defined | 5259-3 §7.3.6.2 |
| — | N/A：Less/More/Part/Extra/Other/Timing/Ambiguous 较弱 | | | | | | | | |

### NUSC-503 应由专业标注员质检并达验收阈值 / QC & acceptance thresholds
| FMEA Id | 失效模式 FM (引导词) | 原因 FC | 对训练后模型影响 FE | S | O | D | RPN | 建议措施 Action [应/shall] | Ref |
|---|---|---|---|---|---|---|---|---|---|
| ML_FMEA_503-No | 无 No：无质检 / no QC | 流程缺失 | 标签噪声不可控→精度不可保证 / uncontrolled noise | 8 | 4 | 5 | 160 | 应建立多轮标注质检流程 / multi-round QC shall be established | 5259-3 §7.3.6.2；ASPICE SUP.11 |
| ML_FMEA_503-Le | 过少 Less：抽检不足/技能不足 / insufficient QC-skill | 资源不足 | 残留错误标签入训→精度降 / residual errors | 7 | 5 | 6 | 210 | 应规定质检抽样比例与标注员资质 / QC sampling & skills shall be specified | 5259-3 §6.3.4 |
| ML_FMEA_503-Wr | 错误 Wrong：验收阈值过松 / loose threshold | 阈值不当 | 低质量标注通过→噪声入训 / low-quality passes | 7 | 4 | 6 | 168 | 应基于安全目标设定验收阈值 / acceptance thresholds shall be safety-based | 5259-3 §7.3.6.2 |
| — | N/A：More/Part/Extra/Other/Inconsistent/Timing/Ambiguous 较弱 | | | | | | | | |

### NUSC-504 应提供lidarseg点级标注 / Lidarseg point-level labels
| FMEA Id | 失效模式 FM (引导词) | 原因 FC | 对训练后模型影响 FE | S | O | D | RPN | 建议措施 Action [应/shall] | Ref |
|---|---|---|---|---|---|---|---|---|---|
| ML_FMEA_504-No | 无 No：未提供点级标注 / no point labels | 未标注 | 分割任务无真值→不可训 / no segmentation GT | 7 | 3 | 4 | 84 | 应提供 32 类点级语义标注 / point-level labels shall be provided | 5259-3 §7.3.6.2 |
| ML_FMEA_504-Le | 过少 Less：点标注稀疏/漏类 / sparse-missing class | 标注不全 | 分割欠拟合/类别缺失 / segmentation underfit | 6 | 4 | 5 | 120 | 应覆盖全部 32 类并校验点覆盖率 / 32 classes & coverage shall be ensured | 5259-3 §7.3.6.2 |
| ML_FMEA_504-Wr | 错误 Wrong：点类别标错 / wrong point class | 标注错误 | 分割学习错误边界 / wrong segmentation | 6 | 4 | 6 | 144 | 应质检点级类别正确率 / point-class correctness shall be QC'd | 5259-3 §7.3.6.2 |
| ML_FMEA_504-Mo | 过多 More：边界过度标注/误标 / over-labeling | 边界判定松 | 类别边界噪声→分割边缘退化 / boundary noise | 5 | 4 | 5 | 100 | 宜规定边界标注准则 / boundary rules should be defined | 5259-3 §7.3.6.2 |
| — | N/A：Part/Extra/Other/Inconsistent/Timing/Ambiguous 较弱 | | | | | | | | |

---

## 活动 6 — Preprocess Data（数据预处理）
**现行控制 / Current Controls**: 去识别流程、运动补偿/坐标变换工具、损坏帧剔除、变换记录与配置管理 / de-id, transforms, frame removal, CM.

### NUSC-601 应对图像去识别 / De-identification
| FMEA Id | 失效模式 FM (引导词) | 原因 FC | 对训练后模型影响 FE | S | O | D | RPN | 建议措施 Action [应/shall] | Ref |
|---|---|---|---|---|---|---|---|---|---|
| ML_FMEA_601-No | 无 No：未去识别 / no de-id | 流程缺失 | 隐私合规风险；发布受阻(模型间接) / privacy risk | 6 | 4 | 4 | 96 | 应对全部图像执行人脸/车牌去识别 / face/plate de-id shall be applied | 5259-3 §7.3.5.2 |
| ML_FMEA_601-Pa | 不完整 Part：部分图像漏去识别 / partial de-id | 覆盖不足 | 残留隐私数据；合规风险 / residual privacy | 6 | 5 | 5 | 150 | 应校验去识别覆盖率达 100% / de-id coverage shall be verified | 5259-3 §8.3.1.2 |
| ML_FMEA_601-Mo | 过多 More：过度模糊误伤目标 / over-blurring | 模糊过强 | 破坏有效像素→检测/分割性能下降 / valid pixels destroyed | 6 | 4 | 5 | 120 | 应限定去识别区域避免误伤目标 / de-id shall not affect objects | 5259-3 §7.3.5.2 |
| — | N/A：Less/Wrong/Extra/Other/Inconsistent/Timing/Ambiguous 较弱 | | | | | | | | |

### NUSC-602 应提供运动补偿/多sweep聚合/坐标变换 / Motion comp & transforms
| FMEA Id | 失效模式 FM (引导词) | 原因 FC | 对训练后模型影响 FE | S | O | D | RPN | 建议措施 Action [应/shall] | Ref |
|---|---|---|---|---|---|---|---|---|---|
| ML_FMEA_602-No | 无 No：未做运动补偿 / no motion comp | 工具缺失 | 高速点云拖影→几何失真→训练误差 / smearing | 7 | 4 | 5 | 140 | 应提供点云运动补偿能力 / motion compensation shall be provided | 5259-3 §7.3.5.2 |
| ML_FMEA_602-Wr | 错误 Wrong：变换错误(用错外参/坐标) / wrong transform | 参数误用 | 系统性几何偏差→标签错位 / systematic bias | 8 | 3 | 6 | 144 | 应校验坐标变换正确性 / transforms shall be verified | 5259-3 §8.3.1.1 |
| ML_FMEA_602-Le | 过少 Less：聚合 sweep 不足 / too few sweeps | 配置不足 | 点云稀疏→远距/小目标特征弱 / sparse cloud | 5 | 4 | 5 | 100 | 宜规定聚合 sweep 数量 / sweep count should be specified | 5259-3 §7.3.5.2 |
| — | N/A：More/Part/Extra/Other/Inconsistent/Timing/Ambiguous 较弱 | | | | | | | | |

### NUSC-603 应剔除损坏并保证可复现 / Remove corrupt & reproducible
| FMEA Id | 失效模式 FM (引导词) | 原因 FC | 对训练后模型影响 FE | S | O | D | RPN | 建议措施 Action [应/shall] | Ref |
|---|---|---|---|---|---|---|---|---|---|
| ML_FMEA_603-No | 无 No：未剔除损坏/异常帧 / no removal | 检测缺失 | 噪声样本入训→训练退化 / noisy training | 6 | 5 | 5 | 150 | 应检测并剔除损坏/异常帧 / corrupt frames shall be removed | 5259-3 §7.3.5.2 |
| ML_FMEA_603-Mo | 过多 More：过度剔除误删有效数据 / over-removal | 阈值过严 | 数据量下降/分布偏移 / data loss, drift | 5 | 4 | 5 | 100 | 应记录并复核剔除准则避免误删 / removal criteria shall be reviewed | 5259-3 §7.3.5.2 |
| ML_FMEA_603-Wr | 错误 Wrong：预处理参数错 / wrong params | 参数错误 | 系统性失真传播至全集 / systematic distortion | 7 | 3 | 6 | 126 | 应验证预处理参数并出基线 / params shall be validated | 5259-3 §8.3.1.1 |
| ML_FMEA_603-No2 | 无 No(复现)：未记录变换→不可复现 / not reproducible | 未记录 | 实验不可复现，问题不可追溯 / not reproducible | 5 | 5 | 5 | 125 | 应记录全部变换/工具/参数 / transforms shall be logged | 5259-3 §7.3.5.2；§8.3.2 |
| — | N/A：Less/Part/Extra/Other/Inconsistent/Timing/Ambiguous 较弱 | | | | | | | | |

### NUSC-604（宜）应按划分组织并随发devkit/文档 / Splits & docs (should)
| FMEA Id | 失效模式 FM (引导词) | 原因 FC | 对训练后模型影响 FE | S | O | D | RPN | 建议措施 Action [宜/should] | Ref |
|---|---|---|---|---|---|---|---|---|---|
| ML_FMEA_604-Wr | 错误 Wrong：划分实现错误(泄漏) / split impl leakage | 实现缺陷 | 场景泄漏→评估虚高、过拟合未被发现 / leakage | 7 | 4 | 7 | 196 | 应按场景实现划分并校验无泄漏 / split shall be leakage-free | 5259-3 §7.3.2.3；ASPICE MLE.3 |
| ML_FMEA_604-No | 无 No：缺文档/devkit / no docs-devkit | 发布不完整 | 使用者误用→不当训练/评估 / misuse | 5 | 4 | 5 | 100 | 宜随数据提供 devkit、文档与样例 / devkit/docs/samples should ship | 5259-3 §7.3.7.3 |
| ML_FMEA_604-Pa | 不完整 Part：文档/样例不全 / partial docs | 文档缺漏 | 适用性无法判断→误用风险 / fitness unclear | 4 | 4 | 5 | 80 | 宜文档化使用范围、统计特性与限制 / scope/stats/limits should be documented | 5259-3 §7.3.7.3 |
| — | N/A：Less/More/Extra/Other/Inconsistent/Timing/Ambiguous 不显著 | | | | | | | | |

---

## 高风险项汇总 / High-risk Summary（RPN ≥ 190，按降序 / descending）

| RPN | FMEA Id | 活动 Activity | 失效模式 Failure Mode | 优先措施方向 Priority action |
|---|---|---|---|---|
| 270 | ML_FMEA_002-Le | Define Scope | ODD 过窄漏工况 / ODD too narrow | 全工况覆盖+代表性目标 |
| 270 | ML_FMEA_501-Le | Construct GT | 漏标(欠标) / under-labeling | 召回率门限+漏标率上限 |
| 245 | ML_FMEA_104-No | Collect Requests | 无划分策略(泄漏) / no split policy | 按场景划分策略 |
| 245 | ML_FMEA_104-In | Collect Requests | 子集相交泄漏 / overlapping subsets | 自动无泄漏校验 |
| 240 | ML_FMEA_002-Am | Define Scope | ODD 边界模糊 / ODD ambiguous | 可度量边界参数 |
| 240 | ML_FMEA_101-Le | Collect Requests | 数据量/多样性不足 / insufficient | 量化量与多样性目标 |
| 240 | ML_FMEA_202-Ti | Collect Data | 同步偏差 / sync offset | 同步误差上限+监控 |
| 225 | ML_FMEA_103-Pa | Collect Requests | 漏类/属性 / missing class-attr | 覆盖全类全属性 |
| 210 | ML_FMEA_001-Am | Define Scope | 范围不可验证 / ambiguous scope | 可验证无歧义表述 |
| 210 | ML_FMEA_103-Am | Collect Requests | 标注准则不可验证 / ambiguous criteria | 可度量标注准则 |
| 210 | ML_FMEA_402-In | Validate Data | 跨模态时间超差漏检 / offset undetected | 同步容差校验 |
| 210 | ML_FMEA_503-Le | Construct GT | 质检/技能不足 / insufficient QC | 抽检比例+资质要求 |
| 200 | ML_FMEA_101-Pa | Collect Requests | 漏某工况 / missing condition | 按 ODD 列全工况 |
| 200 | ML_FMEA_501-In | Construct GT | 标注者间不一致 / low IAA | IAA 度量与控制 |
| 196 | ML_FMEA_604-Wr | Preprocess | 划分实现泄漏 / split leakage | 无泄漏校验 |
| 192 | ML_FMEA_003-In | Define Scope | 接口规范-实现不一致 / spec-impl mismatch | 配置管理一致性 |
| 192 | ML_FMEA_201-Wr | Collect Data | 标定错误 / wrong calibration | 标定校验+容差 |

> 主题归纳 / Themes：最高风险集中在 **代表性与 ODD 覆盖**（002/101）、**数据泄漏**（104/604）、**标注完整性与一致性**（501/103/503）、**时间/空间一致性**（202/402/201）。这些应作为数据质量计划的优先治理项。

## 统计 / Stats
- 覆盖需求 / requirements covered: 29（NUSC-001 … NUSC-604，活动 0–6 全覆盖）。
- 展开 FMEA 失效模式条目 / expanded failure modes: 约 90 条；每条需求逐一套用 10 个引导词，未展开者在该需求末行标 `N/A`。

## 备注 / Notes
- 评分（S/O/D）为基于"用于模型训练"假设的工程示例判断，需在项目 FMEA 评审中结合具体目标与历史经验校准。/ Ratings are example judgments to be calibrated in the project FMEA review.
- 每行 **Action** 以需求句式（应/宜）给出，其 **参考来源** 在该行 **Ref** 列标注，对应项目 `knowledge/standards/`（ISO/IEC 5259-3:2024、Automotive SPICE 4.0、ISO/PAS 8800:2024、EU AI Act 2024），可用 `python main.py search` 检索核对。/ Actions are requirement-form; references are in the per-row Ref column.
- 各活动的现行控制（Current Controls）在活动标题下统一给出；Owner 与 Actions Taken 默认 TBD/open，待评审填写。/ Current controls are listed under each activity heading; Owner & Actions Taken are TBD/open.
