# 三标准合订 PPT —— 配图 Prompt 清单（共 5 张）

> 对应 deck：`STANDARDS-TRILOGY.deck.yaml`。每张图独立一个 prompt。
> **统一风格基调段见 `PPT-STYLE-SPEC.md` 第 5 节**——每个 prompt 末尾已内嵌对应基调段（5a 抽象信息图 / 5b 半写实示例图），保证跨图、跨模型一致。
> 配色一律 IQ 深宝蓝系（#081DB3 / #5360CF / #E7E9F8），**禁 cyan/teal/green/neon**。

## 出图后接入

1. 按下表把图存到 `data/work-products/ppt/media/<文件名>`（建议 1920×1080 PNG，白底）。
2. 重渲：`python main.py ppt --deck data/work-products/ppt/STANDARDS-TRILOGY.deck.yaml --style vivid_gradient --brand iq_light --out-name STANDARDS-TRILOGY_vivid-iqlight.pptx`
3. 占位框自动替换为实图，图注沿用 deck `caption`。

| 图 | 文件名 | 用于页 | 类型 |
|---|---|---|---|
| IMG-01 | aspice-mle-flow.png | MLE 主链与 SUP.11 数据流 | 抽象信息图(5a) |
| IMG-02 | aspice-bev-workflow.png | BEV 开发的 MLE 工作流 | 抽象信息图(5a) |
| IMG-03 | 5259-annotation-scene.png | nuScenes 标注示例 | 半写实示例图(5b) |
| IMG-04 | 8800-safety-monitor.png | AI 输出 + 安全监督器 | 抽象信息图(5a) |
| IMG-05 | 8800-ood-scene.png | 漏检/OOD 安全兜底 | 半写实示例图(5b) |

---

## IMG-01 — MLE 主链与 SUP.11 数据流（抽象信息图）
**文件名**：`aspice-mle-flow.png`

```
A horizontal process-flow diagram titled "Automotive SPICE MLE process group", on a
pure white background.
Top row: a left-to-right main chain of four rounded rectangular nodes connected by
rightward arrows, labeled in order: "MLE.1 ML Requirements Analysis",
"MLE.2 ML Architecture", "MLE.3 ML Training", "MLE.4 ML Model Testing".
Far left: a small input node "ML-related Software Requirements" arrows into MLE.1.
Far right: an output node "Verified deployed ML model" receives an arrow from MLE.4.
Bottom row: one wide rounded panel labeled "SUP.11 ML Data Management" containing
three small chips "Training set", "Validation set", "Test set". Upward feed arrows go
from the SUP.11 panel into MLE.3 and MLE.4; a thin dashed return arrow goes from MLE.4
back to SUP.11 labeled "data quality feedback".
Fill the four main-chain nodes with a royal-blue-to-indigo gradient (#081DB3 → #5360CF);
render the SUP.11 panel in light blue-tint (#E7E9F8) with royal-blue text; all arrows
indigo (#5360CF).

Visual style: clean modern corporate tech infographic, flat vector illustration,
flat 2D diagram (no 3D, no isometric). Color palette — royal blue primary (#081DB3),
deep blue (#05158A), indigo accent (#5360CF), very light blue-tint fills (#E7E9F8),
near-black blue-ink text (#161A33), pure white background (#FFFFFF). Gradients run
ONLY within the blue family (royal blue → indigo), never into cyan/teal/green. Thin
rounded-rectangle nodes, 2px rounded indigo connector arrows, subtle soft drop shadows,
generous white space, balanced grid alignment, clean sans-serif typography (bilingual
labels allowed). No photorealism, no 3D render, no neon, no cyan, no clutter, no
watermark, no people. 16:9 landscape, high resolution.
```

---

## IMG-02 — BEV 开发的 MLE 工作流（抽象信息图）
**文件名**：`aspice-bev-workflow.png`

```
A horizontal 4-step workflow diagram titled "BEV perception development on nuScenes —
the MLE workflow", on a pure white background. Four rounded rectangular step cards
left-to-right, connected by indigo arrows, each with a small icon and a one-line caption:
  Step 1 "Write ML requirements" — caption "surround-view 3D detection: classes, range,
    recall target";
  Step 2 "Design BEVFormer architecture" — caption "BEV grid 200x200, backbone,
    hyperparameter ranges";
  Step 3 "Train on nuScenes" — caption "pull train/val split, train & optimize";
  Step 4 "Independent testing" — caption "evaluate mAP / NDS, pass-fail criteria".
Below the four steps, a light blue-tint band (#E7E9F8) labeled "SUP.11 — nuScenes data
management" with upward arrows feeding Step 3 and Step 4.
Fill the four step cards with royal-blue-to-indigo gradient (#081DB3 → #5360CF); white
icons and white step titles; captions in near-black blue ink.

Visual style: clean modern corporate tech infographic, flat vector illustration,
flat 2D diagram (no 3D, no isometric). Color palette — royal blue primary (#081DB3),
deep blue (#05158A), indigo accent (#5360CF), very light blue-tint fills (#E7E9F8),
near-black blue-ink text (#161A33), pure white background (#FFFFFF). Gradients run
ONLY within the blue family (royal blue → indigo), never into cyan/teal/green. Thin
rounded-rectangle nodes, 2px rounded indigo connector arrows, subtle soft drop shadows,
generous white space, balanced grid alignment, clean sans-serif typography. No
photorealism, no 3D render, no neon, no cyan, no clutter, no watermark, no people.
16:9 landscape, high resolution.
```

---

## IMG-03 — nuScenes 标注示例（半写实示例图）
**文件名**：`5259-annotation-scene.png`
**意图**：用"一帧被标注好的真实街景"直观说明 5259 的 准确/完整/一致 落到数据上的样子。

```
A semi-realistic urban driving street scene viewed from a car's front camera (muted,
clean, illustrative — NOT a photograph), used as a data-annotation example for an
engineering slide. Several cars, a pedestrian, and a cyclist on the road are each
wrapped in a crisp 3D bounding box drawn in brand blue (#081DB3 / #5360CF). Each box
has a small rounded blue tag with white text showing class + attributes, e.g.
"car · moving · 18m", "pedestrian · visible · 9m", "cyclist · 24m". A small corner
legend lists the label fields: "class / attribute / visibility / instance-ID". The
annotation layer (boxes, tags, legend) is entirely in the blue family and clearly
stands out as the machine-readable layer over the scene.

Style: semi-realistic but clean technical illustration for an engineering slide, NOT a
photograph. Muted realistic base scene with a crisp annotation overlay drawn on top in
the brand blue system — royal blue (#081DB3) and indigo (#5360CF) bounding boxes / grid
lines / labels, white label text on small rounded blue tags, thin clean strokes. Pure
or light background outside the scene (#FFFFFF / #E7E9F8). Overall palette stays in the
blue family; NO cyan, teal, green or neon. Diagram-clean, uncluttered, high legibility,
16:9 landscape, high resolution. The blue annotation layer must clearly stand out as the
"machine-readable / labeled" layer over the scene.
```

---

## IMG-04 — AI 输出 + 安全监督器（抽象信息图）
**文件名**：`8800-safety-monitor.png`

```
A block diagram titled "AI output with a safety supervisor (ISO/PAS 8800)", on a pure
white background. Left: a node "BEV perception model" (royal-blue-to-indigo gradient
fill, white text) outputs an arrow to the right into a larger rounded panel labeled
"Safety supervisor". Inside the safety-supervisor panel, three stacked sub-blocks in
light blue-tint (#E7E9F8) with royal-blue text: "Plausibility check", "Out-of-
distribution (OOD) detection", "Uncertainty estimation". The supervisor outputs an
arrow to a final node "Safe decision / degradation". Below, a thin parallel path labeled
"redundant / diverse channel" arrows into the safe-decision node (drawn dashed in
indigo). All connector arrows indigo (#5360CF).

Visual style: clean modern corporate tech infographic, flat vector illustration,
flat 2D diagram (no 3D, no isometric). Color palette — royal blue primary (#081DB3),
deep blue (#05158A), indigo accent (#5360CF), very light blue-tint fills (#E7E9F8),
near-black blue-ink text (#161A33), pure white background (#FFFFFF). Gradients run
ONLY within the blue family (royal blue → indigo), never into cyan/teal/green. Thin
rounded-rectangle nodes, 2px rounded indigo connector arrows, subtle soft drop shadows,
generous white space, balanced grid alignment, clean sans-serif typography. No
photorealism, no 3D render, no neon, no cyan, no clutter, no watermark, no people.
16:9 landscape, high resolution.
```

---

## IMG-05 — 漏检/OOD 的安全兜底（半写实示例图）
**文件名**：`8800-ood-scene.png`
**意图**：用一帧场景对比"正常检出"与"被监督器标记为低置信/OOD 需降级"，直观说明 8800 运行期措施。

```
A semi-realistic urban driving street scene from a car's front camera (muted, clean,
illustrative — NOT a photograph), used as a safety example for an engineering slide.
Two highlighted objects: (1) a normal, clearly visible car wrapped in a SOLID royal-blue
3D bounding box (#081DB3) with a small blue tag "car · detected · high confidence";
(2) a partially occluded / unusual object (e.g. a person stepping out from behind a van)
wrapped in a DASHED indigo bounding box (#5360CF) with a warning tag "low confidence ·
OOD → degrade". A small corner badge reads "Safety supervisor active". The contrast
between the solid (confident) and dashed (flagged) blue boxes is the focus.

Style: semi-realistic but clean technical illustration for an engineering slide, NOT a
photograph. Muted realistic base scene with a crisp annotation overlay drawn on top in
the brand blue system — royal blue (#081DB3) and indigo (#5360CF) bounding boxes / grid
lines / labels, white label text on small rounded blue tags, thin clean strokes. Pure
or light background outside the scene (#FFFFFF / #E7E9F8). Overall palette stays in the
blue family; NO cyan, teal, green or neon. Diagram-clean, uncluttered, high legibility,
16:9 landscape, high resolution. The blue annotation layer must clearly stand out as the
"machine-readable / labeled" layer over the scene.
```
