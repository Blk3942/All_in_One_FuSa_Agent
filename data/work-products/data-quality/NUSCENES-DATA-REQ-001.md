# nuScenes 数据集 功能/需求规范（NUSCENES Function/Requirement）

- **work_product_id**: NUSCENES-DATA-REQ-001
- **dataset**: nuScenes (https://www.nuscenes.org/)
- **objective / 目标**: 针对图片中 ML 数据流水线的各活动（Define Scope、Collect Data Requests、Collect Data、Ingest Data、Validate Data、Construct Ground-Truth、Preprocess Data），逐一提出**面向 nuScenes 数据集本身**的具体需求，使各活动的产出最终汇集形成完整的 nuScenes 数据集。
- **需求形式 / form**: 与项目提取需求一致，每条含 `requirement_id` / `statement_type` / `modal_verb` / `text_cn` / `source_text_en`。
- **编号约定 / id**: Step N → `NUSC-Nxx`（如 Step 0 → NUSC-0xx，Step 1 → NUSC-1xx）。
- **情态动词 / modal verbs**: 应 = shall（强制）、宜 = should（推荐）、可 = may（允许）。

---

## 活动 0 — Define Scope（定义范围）

> 目的：清晰记录数据集所支撑 ML 组件的角色、接口与边界，为后续活动确立范围。

**NUSC-001 [应 / shall]**
- **CN**：应明确数据集所支撑的 ML 任务范围，至少包括 3D 目标检测、3D 多目标跟踪、激光雷达点云语义分割与轨迹预测，并据此确定所需的传感器模态与标注内容。
- **EN**：The ML task scope supported by the dataset shall be defined, including at least 3D object detection, 3D multi-object tracking, LiDAR point-cloud semantic segmentation and trajectory prediction, and the required sensor modalities and annotation content shall be derived accordingly.

**NUSC-002 [应 / shall]**
- **CN**：应界定数据集的运行设计域（ODD）：波士顿（Seaport）与新加坡（One North、Queenstown、Holland Village）城市道路，覆盖昼/夜与晴/雨工况，并包含左舵（波士顿）与右舵（新加坡）交通。
- **EN**：The operational design domain (ODD) of the dataset shall be defined: urban roads in Boston (Seaport) and Singapore (One North, Queenstown, Holland Village), covering day/night and clear/rain conditions, and including left-hand (Boston) and right-hand (Singapore) traffic.

**NUSC-003 [应 / shall]**
- **CN**：应清晰记录各 ML 组件与数据要素的角色、接口与边界，包括传感器套件构成、统一坐标系定义（传感器/车体/全局）、标注接口（类别、属性、可见性）与数据 schema 边界。
- **EN**：The roles, interfaces and boundaries of ML components and data elements shall be clearly documented, including the sensor-suite composition, unified coordinate-frame definitions (sensor/ego/global), the annotation interface (categories, attributes, visibility) and the data-schema boundaries.

**NUSC-004 [应 / shall]**
- **CN**：应记录数据集的预期用途、许可与已知边界：采用 CC BY-NC-SA 4.0（非商用）许可，仅覆盖两座城市、无中国道路场景，并维护一份随认知更新的已知限制清单。
- **EN**：The intended use, license and known boundaries of the dataset shall be documented: it is released under CC BY-NC-SA 4.0 (non-commercial), covers only two cities with no China-road scenes, and a list of known limitations shall be maintained and updated as new ones are identified.

## 活动 1 — Collect Data Requests（收集数据需求）

> 目的：定义 nuScenes 需要"采什么"，输出数据需求规范。

**NUSC-101 [应 / shall]**
- **CN**：数据集应由 1000 个驾驶场景组成，每个场景时长 20 秒，分别采集自波士顿（Seaport）与新加坡（One North、Queenstown、Holland Village），并应覆盖昼间/夜间、晴天/雨天及不同交通密度等多样工况。
- **EN**：The dataset shall consist of 1000 driving scenes of 20 seconds each, collected in Boston (Seaport) and Singapore (One North, Queenstown, Holland Village), and shall cover diverse conditions including day/night, clear/rain and varying traffic density.

**NUSC-102 [应 / shall]**
- **CN**：数据集应提供完整环视传感器套件的数据：6 个相机（1600×900，覆盖 360°）、1 个 32 线旋转激光雷达（20 Hz，360°）、5 个毫米波雷达，以及 GPS/IMU 定位。
- **EN**：The dataset shall provide data from a full surround sensor suite: 6 cameras (1600×900, 360° coverage), 1 spinning 32-beam LiDAR (20 Hz, 360°), 5 radars, and GPS/IMU localization.

**NUSC-103 [应 / shall]**
- **CN**：数据需求应规定标注内容：在 2 Hz 关键帧上提供 3D 边界框标注，覆盖 23 个目标类别与 8 种属性，并标注目标可见性等级；同时应规定 nuScenes-lidarseg 点级语义标注（32 类）。
- **EN**：The data requests shall specify annotation content: 3D bounding-box annotations on 2 Hz keyframes covering 23 object categories and 8 attributes with object visibility levels, and shall specify nuScenes-lidarseg point-level semantic annotation (32 classes).

**NUSC-104 [应 / shall]**
- **CN**：数据需求应规定数据集的标准划分（train / val / test，以及用于快速验证的 mini 子集）与发布格式（基于 token 关联的关系型 schema），并确保划分按场景进行、各子集互不重叠。
- **EN**：The data requests shall specify the standard splits (train/val/test, plus a mini subset for quick verification) and the release format (a token-linked relational schema), ensuring splits are made per scene with no overlap between subsets.

**NUSC-105 [宜 / should]**
- **CN**：数据需求宜规定语义地图图层（如可行驶区域、车道、人行道等）以支撑场景理解与预测任务。
- **EN**：The data requests should specify semantic map layers (e.g. drivable area, lanes, sidewalks) to support scene understanding and prediction tasks.

## 活动 2 — Collect Data（采集数据）

> 目的：按需求实地采集原始多模态数据。

**NUSC-201 [应 / shall]**
- **CN**：应使用搭载完整传感器套件的采集车在目标城市道路采集原始数据；所有相机、激光雷达与毫米波雷达在采集前应完成内参与外参标定，并随数据记录其标定参数。
- **EN**：Raw data shall be collected on target city roads using a vehicle equipped with the full sensor suite; all cameras, LiDAR and radars shall be intrinsically and extrinsically calibrated before collection, with calibration parameters recorded alongside the data.

**NUSC-202 [应 / shall]**
- **CN**：采集时各传感器应实现时间同步——相机曝光应在激光雷达扫到其视场中心时触发，以保证多模态数据在关键帧上的对齐。
- **EN**：During collection the sensors shall be time-synchronized — camera exposure shall be triggered when the LiDAR sweeps the center of the camera's field of view — to ensure multimodal alignment at keyframes.

**NUSC-203 [应 / shall]**
- **CN**：每个 20 秒场景应连续记录全部传感器数据流与车辆自身位姿轨迹（ego-pose），并保证激光雷达、毫米波雷达与相机的原生采样率（约 20 Hz / 13 Hz / 12 Hz）数据完整。
- **EN**：Each 20-second scene shall continuously record all sensor streams and the vehicle ego-pose trajectory, ensuring complete data at the native sampling rates of LiDAR, radar and cameras (approx. 20 Hz / 13 Hz / 12 Hz).

**NUSC-204 [宜 / should]**
- **CN**：场景选取宜偏向有价值与高复杂度的片段（如高密度交通、行人与骑行者密集、罕见类别、复杂路口），以提升数据的多样性与代表性。
- **EN**：Scene selection should favor interesting and high-complexity segments (e.g. dense traffic, many pedestrians and cyclists, rare categories, complex intersections) to increase data diversity and representativeness.

## 活动 3 — Ingest Data（数据接入/入库）

> 目的：把原始采集数据组织成可用的 nuScenes 数据结构。

**NUSC-301 [应 / shall]**
- **CN**：应将原始多模态数据组织为基于 token 关联的关系型 schema（`scene` / `sample` / `sample_data` / `ego_pose` / `calibrated_sensor` / `sensor` / `map` / `log` 等表），每条记录具有唯一 token 并可相互引用。
- **EN**：Raw multimodal data shall be organized into a token-linked relational schema (tables such as `scene`/`sample`/`sample_data`/`ego_pose`/`calibrated_sensor`/`sensor`/`map`/`log`), where each record has a unique token and is mutually referenceable.

**NUSC-302 [应 / shall]**
- **CN**：应以 2 Hz 抽取关键帧作为 `sample`（含全套同步传感器数据），其余非关键帧数据作为 `sweeps` 入库，以支持多帧聚合。
- **EN**：Keyframes shall be extracted at 2 Hz as `sample` records (with the full set of synchronized sensor data), and the remaining non-keyframe data shall be ingested as `sweeps` to support multi-frame aggregation.

**NUSC-303 [应 / shall]**
- **CN**：入库时应一并存储每个传感器的标定信息（`calibrated_sensor`：平移、旋转四元数、相机内参）与逐帧车辆位姿（`ego_pose`），并存储对应的语义地图图层。
- **EN**：On ingestion, the per-sensor calibration (`calibrated_sensor`: translation, rotation quaternion, camera intrinsics) and per-frame vehicle pose (`ego_pose`) shall be stored, together with the corresponding semantic map layers.

**NUSC-304 [应 / shall]**
- **CN**：入库的数据集应具有版本标识与唯一文件命名，原始文件路径应可由 `sample_data` 记录唯一定位。
- **EN**：The ingested dataset shall carry a version identifier and unique file naming, and raw file paths shall be uniquely locatable from the `sample_data` records.

## 活动 4 — Validate Data（数据验证）

> 目的：在标注前确认入库数据的完整、一致与可用。

**NUSC-401 [应 / shall]**
- **CN**：应校验数据完整性：每个关键帧（`sample`）应齐备 6 路相机、1 路激光雷达与 5 路毫米波雷达数据，且所有文件存在、可解码、无损坏。
- **EN**：Data completeness shall be verified: each keyframe (`sample`) shall contain all 6 camera, 1 LiDAR and 5 radar feeds, and all files shall exist, be decodable and free of corruption.

**NUSC-402 [应 / shall]**
- **CN**：应校验 schema 的引用一致性与时间一致性：全部 token 引用闭合（无悬空引用），时间戳单调递增，且同一关键帧内各模态时间戳满足同步误差要求。
- **EN**：Referential and temporal consistency of the schema shall be verified: all token references are closed (no dangling references), timestamps are monotonically increasing, and per-keyframe cross-modal timestamps meet the synchronization-error requirement.

**NUSC-403 [应 / shall]**
- **CN**：应校验空间标定一致性：传感器→车体→全局坐标的变换链可还原，激光雷达点云与相机图像的投影对齐在容差范围内。
- **EN**：Spatial calibration consistency shall be verified: the sensor→ego→global transform chain is recoverable, and LiDAR-to-camera projection alignment is within tolerance.

**NUSC-404 [宜 / should]**
- **CN**：宜使用 nuScenes devkit 对入库数据进行自动化结构与字段合规性校验，对未通过项生成异常报告并修复后复验。
- **EN**：The nuScenes devkit should be used to automatically check structural and field compliance of the ingested data, generating an anomaly report for failures to be fixed and re-verified.

## 活动 5 — Construct Ground-Truth（构建真值）

> 目的：生成 nuScenes 的标注真值（监督学习真值）。

**NUSC-501 [应 / shall]**
- **CN**：应在每个 2 Hz 关键帧上对全部 23 类目标进行 3D 边界框标注，每个目标应标注其所属类别、适用属性（共 8 种，如行人 moving/standing、车辆 parked/stopped/moving 等）及可见性等级。
- **EN**：On each 2 Hz keyframe, 3D bounding boxes shall be annotated for all 23 object categories, each labeled with its category, applicable attributes (8 in total, e.g. pedestrian moving/standing, vehicle parked/stopped/moving) and visibility level.

**NUSC-502 [应 / shall]**
- **CN**：同一物理目标在场景内的跨帧标注应共享同一实例标识（`instance` token），以保证 3D 多目标跟踪真值的时序连续性。
- **EN**：Annotations of the same physical object across frames within a scene shall share the same instance identifier (`instance` token) to ensure temporal continuity of 3D multi-object-tracking ground truth.

**NUSC-503 [应 / shall]**
- **CN**：标注应由经培训的专业标注员完成并经过多轮质量检查；3D 框应紧致贴合目标，类别与属性标注正确率与跨标注员一致性应达到既定验收阈值。
- **EN**：Annotation shall be performed by trained professional annotators with multiple rounds of quality control; 3D boxes shall fit objects tightly, and category/attribute correctness and inter-annotator agreement shall meet defined acceptance thresholds.

**NUSC-504 [应 / shall]**
- **CN**：应提供 nuScenes-lidarseg 点级语义标注，为关键帧激光雷达点云逐点赋予 32 类语义标签。
- **EN**：nuScenes-lidarseg point-level semantic annotation shall be provided, assigning each keyframe LiDAR point one of 32 semantic class labels.

## 活动 6 — Preprocess Data（数据预处理）

> 目的：对采集与标注数据做必要处理，产出可发布、合规、可复现的最终数据集。

**NUSC-601 [应 / shall]**
- **CN**：发布前应对全部相机图像执行去识别处理（人脸与车牌模糊），以满足隐私合规要求。
- **EN**：Prior to release, all camera images shall undergo de-identification (face and license-plate blurring) to meet privacy-compliance requirements.

**NUSC-602 [应 / shall]**
- **CN**：应提供激光雷达点云的运动补偿与多 `sweeps` 聚合能力，以及传感器→车体→全局的坐标变换与相机-激光投影工具，使下游可重建稠密点云与对齐的多模态输入。
- **EN**：Motion compensation and multi-`sweep` aggregation for LiDAR point clouds shall be provided, together with sensor→ego→global coordinate transforms and camera-LiDAR projection tools, enabling downstream reconstruction of dense point clouds and aligned multimodal inputs.

**NUSC-603 [应 / shall]**
- **CN**：应剔除或修复损坏/异常帧，剔除不需要的数据，并保证预处理过程可追溯、可复现（记录所用变换、工具与参数）。
- **EN**：Corrupted/abnormal frames shall be removed or repaired, not-needed data shall be removed, and the preprocessing shall be traceable and reproducible (recording the transforms, tools and parameters used).

**NUSC-604 [宜 / should]**
- **CN**：预处理后宜按 train/val/test（及 mini）划分组织最终数据集，并随数据提供官方 devkit、说明文档与数据样例，确保使用者可判断其适用性。
- **EN**：After preprocessing, the final dataset should be organized into train/val/test (and mini) splits, and shipped with the official devkit, documentation and data samples so that users can determine its fitness for use.

---

## 备注 / Notes

- 图片展示到 Step 6（Preprocess Data）；上述活动 0–6 的产出依次汇集即形成最终发布的 nuScenes 数据集。如需扩展后续活动（如数据增广 Augment、数据划分 Split、数据发布 Provision、数据退役 Decommission），可按相同形式补充。
- nuScenes 采用 CC BY-NC-SA 4.0（非商用）许可；以上需求基于 nuScenes 公开规格整理，具体数值（如同步误差、标注验收阈值）应在项目数据规范中给定量化目标值。
