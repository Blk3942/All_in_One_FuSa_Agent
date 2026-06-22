# 三标准合订 PPT（加强版/RICH）—— 配图 Prompt 清单（共 8 张）

> 对应 deck：`STANDARDS-TRILOGY-RICH.deck.yaml`。每张图独立一个 prompt。
> **统一风格基调段见 `PPT-STYLE-SPEC.md` 第 5 节**——每个 prompt 末尾已内嵌对应基调段（5a 抽象信息图 / 5b 半写实示例图）。
> 配色一律 IQ 深宝蓝系（#081DB3 / #5360CF / #E7E9F8），**禁 cyan/teal/green/neon**。

## 出图后接入

1. 按下表把图存到 `data/work-products/ppt/media/<文件名>`（建议 1920×1080 PNG，白底）。
2. 重渲：`python main.py ppt --deck data/work-products/ppt/STANDARDS-TRILOGY-RICH.deck.yaml --style vivid_gradient --brand iq_light --out-name STANDARDS-TRILOGY-RICH_vivid-iqlight.pptx`
3. 占位框自动替换为实图，图注沿用 deck `caption`。

| 图 | 文件名 | 用于 | 类型 |
|---|---|---|---|
| IMG-01 | rich-aspice-mle-flow.png | MLE 主链与 SUP.11 数据流 | 抽象信息图(5a) |
| IMG-02 | rich-bevformer-arch.png | BEVFormer 架构 ↔ MLE.2 映射 | 抽象信息图(5a) |
| IMG-03 | rich-aspice-bev-workflow.png | BEV 开发的 MLE 工作流 | 抽象信息图(5a) |
| IMG-04 | rich-5259-dqpf.png | 数据质量过程框架(生命周期环) | 抽象信息图(5a) |
| IMG-05 | rich-5259-annotation-scene.png | nuScenes 标注示例场景 | 半写实示例图(5b) |
| IMG-06 | rich-8800-safety-monitor.png | AI 输出 + 安全监督器 | 抽象信息图(5a) |
| IMG-07 | rich-8800-assurance-tree.png | 安全论据论证树 | 抽象信息图(5a) |
| IMG-08 | rich-8800-ood-scene.png | 漏检/OOD 安全兜底场景 | 半写实示例图(5b) |

---

## IMG-01 — MLE 主链与 SUP.11 数据流（抽象信息图）
**文件名**：`rich-aspice-mle-flow.png`

```
A horizontal process-flow diagram titled "Automotive SPICE MLE process group", on a
pure white background.
Top row: four rounded rectangular nodes connected left-to-right by rightward arrows,
labeled "MLE.1 ML Requirements Analysis", "MLE.2 ML Architecture", "MLE.3 ML Training",
"MLE.4 ML Model Testing". Far left, an input node "ML-related Software Requirements"
arrows into MLE.1; far right, an output node "Verified deployed ML model" receives an
arrow from MLE.4.
Bottom row: one wide rounded panel "SUP.11 ML Data Management" containing three chips
"Training set", "Validation set", "Test set". Upward feed arrows from the panel into
MLE.3 and MLE.4; a dashed return arrow from MLE.4 back to the panel labeled
"data quality feedback".
Fill the four main-chain nodes with a royal-blue-to-indigo gradient (#081DB3 → #5360CF);
SUP.11 panel in light blue-tint (#E7E9F8) with royal-blue text; all arrows indigo (#5360CF).

Visual style: clean modern corporate tech infographic, flat vector illustration, flat 2D
diagram (no 3D, no isometric). Color palette — royal blue primary (#081DB3), deep blue
(#05158A), indigo accent (#5360CF), very light blue-tint fills (#E7E9F8), near-black
blue-ink text (#161A33), pure white background (#FFFFFF). Gradients run ONLY within the
blue family (royal blue → indigo), never into cyan/teal/green. Thin rounded-rectangle
nodes, 2px rounded indigo connector arrows, subtle soft drop shadows, generous white
space, balanced grid alignment, clean sans-serif typography (bilingual labels allowed).
No photorealism, no 3D render, no neon, no cyan, no clutter, no watermark, no people.
16:9 landscape, high resolution.
```

---

## IMG-02 — BEVFormer 架构 ↔ MLE.2 映射（抽象信息图）
**文件名**：`rich-bevformer-arch.png`
**意图**：画 BEVFormer 内部结构，并标出哪些块对应 MLE.2 要求的"模型/前后处理/超参"。

```
A left-to-right neural-network architecture diagram titled "BEVFormer mapped to MLE.2
architecture elements", on a pure white background.
Pipeline stages as rounded blocks connected by indigo arrows:
  (1) "6 surround-view cameras" (six small camera thumbnails stacked) →
  (2) "Image backbone (ResNet / V2-99)" — note "multi-scale features" →
  (3) "BEV queries — 200x200 grid" (draw a small top-down grid icon) →
  (4) "Spatial cross-attention" (each BEV query attends to camera regions) →
  (5) "Temporal self-attention" (fuses history BEV, show a faded previous-frame layer) →
  (6) "Detection / segmentation head" → output "3D boxes + map segmentation" (a small
      bird's-eye-view tile with blue boxes).
Below the pipeline, three small callout tags pointing up to the relevant blocks, labeled:
"pre-processing" (→ backbone), "ML model + hyperparameters: BEV grid size, layers"
(→ BEV queries / attention), "post-processing" (→ head). These tags show the MLE.2
architecture-element mapping.
Fill the main pipeline blocks with royal-blue-to-indigo gradient (#081DB3 → #5360CF),
white text; callout tags in light blue-tint (#E7E9F8) with royal-blue text; arrows indigo.

Visual style: clean modern corporate tech infographic, flat vector illustration, flat 2D
diagram (no 3D, no isometric). Color palette — royal blue primary (#081DB3), deep blue
(#05158A), indigo accent (#5360CF), very light blue-tint fills (#E7E9F8), near-black
blue-ink text (#161A33), pure white background (#FFFFFF). Gradients run ONLY within the
blue family (royal blue → indigo), never into cyan/teal/green. Thin rounded-rectangle
nodes, 2px rounded indigo connector arrows, subtle soft drop shadows, generous white
space, clean sans-serif typography. No photorealism, no 3D render, no neon, no cyan, no
clutter, no watermark, no people. 16:9 landscape, high resolution.
```

---

## IMG-03 — BEV 开发的 MLE 工作流（抽象信息图）
**文件名**：`rich-aspice-bev-workflow.png`

```
A horizontal 4-step workflow diagram titled "BEV perception development on nuScenes —
the MLE workflow", on a pure white background. Four rounded step cards left-to-right,
connected by indigo arrows, each with a small white icon and a one-line caption:
  Step 1 "Write ML requirements" — "surround-view 3D detection: classes, range, recall";
  Step 2 "Design BEVFormer architecture" — "BEV grid 200x200, backbone, hyperparameters";
  Step 3 "Train on nuScenes" — "pull train/val split, train & optimize";
  Step 4 "Independent testing" — "evaluate mAP / NDS, pass-fail criteria".
Below, a light blue-tint band (#E7E9F8) labeled "SUP.11 — nuScenes data management" with
upward arrows feeding Step 3 and Step 4.
Step cards filled with royal-blue-to-indigo gradient (#081DB3 → #5360CF), white icons and
titles; captions in near-black blue ink.

Visual style: clean modern corporate tech infographic, flat vector illustration, flat 2D
diagram (no 3D, no isometric). Color palette — royal blue primary (#081DB3), deep blue
(#05158A), indigo accent (#5360CF), very light blue-tint fills (#E7E9F8), near-black
blue-ink text (#161A33), pure white background (#FFFFFF). Gradients run ONLY within the
blue family, never into cyan/teal/green. Thin rounded-rectangle nodes, 2px rounded indigo
arrows, subtle soft drop shadows, generous white space, clean sans-serif typography. No
photorealism, no 3D, no neon, no cyan, no clutter, no watermark, no people. 16:9 landscape,
high resolution.
```

---

## IMG-04 — 数据质量过程框架 DQPF（抽象信息图）
**文件名**：`rich-5259-dqpf.png`
**意图**：数据生命周期闭环，每阶段挂一个质量门禁。

```
A circular life-cycle loop diagram titled "ISO/IEC 5259 Data Quality Process Framework",
on a pure white background. Five rounded nodes arranged in a clockwise ring, connected by
curved indigo arrows: "1 Define requirements", "2 Collect", "3 Validate", "4 Annotate",
"5 Release". On the outer edge of each node, attach a small shield/checkpoint icon labeled
"quality gate". Inside the ring, a center label "Data quality characteristics" with small
chips around it: "Accuracy", "Completeness", "Consistency", "Representativeness",
"Traceability".
Fill the five ring nodes with royal-blue-to-indigo gradient (#081DB3 → #5360CF), white
text; center chips in light blue-tint (#E7E9F8) with royal-blue text; arrows and gate
icons indigo (#5360CF).

Visual style: clean modern corporate tech infographic, flat vector illustration, flat 2D
diagram (no 3D, no isometric). Color palette — royal blue primary (#081DB3), deep blue
(#05158A), indigo accent (#5360CF), very light blue-tint fills (#E7E9F8), near-black
blue-ink text (#161A33), pure white background (#FFFFFF). Gradients run ONLY within the
blue family, never into cyan/teal/green. Thin rounded nodes, 2px rounded indigo arrows,
subtle soft drop shadows, generous white space, clean sans-serif typography. No
photorealism, no 3D, no neon, no cyan, no clutter, no watermark, no people. 16:9 landscape,
high resolution.
```

---

## IMG-05 — nuScenes 标注示例场景（半写实示例图）
**文件名**：`rich-5259-annotation-scene.png`

```
A semi-realistic urban driving street scene from a car's front camera (muted, clean,
illustrative — NOT a photograph), used as a data-annotation example for an engineering
slide. Several cars, a pedestrian, and a cyclist are each wrapped in a crisp 3D bounding
box in brand blue (#081DB3 / #5360CF). Each box has a small rounded blue tag with white
text showing class + attributes, e.g. "car · moving · 18m", "pedestrian · visible · 9m",
"cyclist · 24m". A small corner legend lists the label fields: "class / attribute /
visibility / instance-ID". The annotation layer (boxes, tags, legend) is entirely in the
blue family and clearly stands out as the machine-readable layer over the scene.

Style: semi-realistic but clean technical illustration for an engineering slide, NOT a
photograph. Muted realistic base scene with a crisp annotation overlay drawn on top in the
brand blue system — royal blue (#081DB3) and indigo (#5360CF) bounding boxes / grid lines /
labels, white label text on small rounded blue tags, thin clean strokes. Pure or light
background outside the scene (#FFFFFF / #E7E9F8). Overall palette stays in the blue family;
NO cyan, teal, green or neon. Diagram-clean, uncluttered, high legibility, 16:9 landscape,
high resolution. The blue annotation layer must clearly stand out as the "machine-readable /
labeled" layer over the scene.
```

---

## IMG-06 — AI 输出 + 安全监督器（抽象信息图）
**文件名**：`rich-8800-safety-monitor.png`

```
A block diagram titled "AI output with a safety supervisor (ISO/PAS 8800)", on a pure
white background. Left: a node "BEV perception model" (royal-blue-to-indigo gradient fill,
white text) outputs an arrow right into a larger rounded panel "Safety supervisor". Inside
the panel, three stacked sub-blocks in light blue-tint (#E7E9F8) with royal-blue text:
"Plausibility check", "Out-of-distribution (OOD) detection", "Uncertainty estimation". The
supervisor outputs an arrow to a final node "Safe decision / degradation". Below, a parallel
dashed indigo path labeled "redundant / diverse channel" arrows into the safe-decision node.
All connector arrows indigo (#5360CF).

Visual style: clean modern corporate tech infographic, flat vector illustration, flat 2D
diagram (no 3D, no isometric). Color palette — royal blue primary (#081DB3), deep blue
(#05158A), indigo accent (#5360CF), very light blue-tint fills (#E7E9F8), near-black
blue-ink text (#161A33), pure white background (#FFFFFF). Gradients run ONLY within the
blue family, never into cyan/teal/green. Thin rounded nodes, 2px rounded indigo arrows,
subtle soft drop shadows, generous white space, clean sans-serif typography. No
photorealism, no 3D, no neon, no cyan, no clutter, no watermark, no people. 16:9 landscape,
high resolution.
```

---

## IMG-07 — 安全论据论证树（抽象信息图）
**文件名**：`rich-8800-assurance-tree.png`
**意图**：声明—论证—证据的层级树（类 GSN 安全论据）。

```
A top-down hierarchical assurance-argument tree titled "Safety assurance argument for BEV
perception (ISO/PAS 8800)", on a pure white background.
Top: one rounded top-claim node "BEV perception is acceptably safe within the ODD"
(royal-blue-to-indigo gradient, white text).
Middle: three sub-claim nodes branching below it, connected by indigo lines:
  "Pedestrian/cyclist miss rate ≤ target",
  "OOD & low-confidence cases handled",
  "Training data representative of ODD".
Bottom: under each sub-claim, one or two small light blue-tint (#E7E9F8) evidence nodes
with royal-blue text, e.g. "Independent test report (mAP/NDS)", "Safety-supervisor
analysis", "Data coverage & split records". Use a subtle distinction in node shape between
claims (rounded rectangles) and evidence (rounded tags). Lines indigo (#5360CF).

Visual style: clean modern corporate tech infographic, flat vector illustration, flat 2D
diagram (no 3D, no isometric). Color palette — royal blue primary (#081DB3), deep blue
(#05158A), indigo accent (#5360CF), very light blue-tint fills (#E7E9F8), near-black
blue-ink text (#161A33), pure white background (#FFFFFF). Gradients run ONLY within the
blue family, never into cyan/teal/green. Thin rounded nodes, 2px indigo connectors, subtle
soft drop shadows, generous white space, clean sans-serif typography. No photorealism, no
3D, no neon, no cyan, no clutter, no watermark, no people. 16:9 landscape, high resolution.
```

---

## IMG-08 — 漏检/OOD 安全兜底场景（半写实示例图）
**文件名**：`rich-8800-ood-scene.png`

```
A semi-realistic urban driving street scene from a car's front camera (muted, clean,
illustrative — NOT a photograph), used as a safety example for an engineering slide. Two
highlighted objects: (1) a normal, clearly visible car wrapped in a SOLID royal-blue 3D
bounding box (#081DB3) with a small blue tag "car · detected · high confidence"; (2) a
partially occluded / unusual object (a person stepping out from behind a parked van)
wrapped in a DASHED indigo bounding box (#5360CF) with a warning tag "low confidence ·
OOD → degrade". A small corner badge reads "Safety supervisor active". The contrast between
the solid (confident) and dashed (flagged) blue boxes is the focus.

Style: semi-realistic but clean technical illustration for an engineering slide, NOT a
photograph. Muted realistic base scene with a crisp annotation overlay drawn on top in the
brand blue system — royal blue (#081DB3) and indigo (#5360CF) bounding boxes / labels, white
label text on small rounded blue tags, thin clean strokes. Pure or light background outside
the scene (#FFFFFF / #E7E9F8). Overall palette stays in the blue family; NO cyan, teal, green
or neon. Diagram-clean, uncluttered, high legibility, 16:9 landscape, high resolution. The
blue annotation layer must clearly stand out as the "machine-readable / labeled" layer over
the scene.
```
