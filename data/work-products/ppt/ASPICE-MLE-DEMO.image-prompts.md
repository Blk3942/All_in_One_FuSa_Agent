# ASPICE MLE Demo — 配图 Prompt 清单

> 用途：为 deck `ASPICE-MLE-DEMO.deck.yaml` 中的 `image` 占位槽生成示意图。
> 出图后保存为 `data/work-products/ppt/media/aspice-mle-flow.png`（建议 1920×1080，PNG，**白底**，与 iq_light 浅色模板一致），再重新渲染即可自动替换占位。
> 每张图独立一个 prompt；prompt 内固定写入统一的风格/色调/构图描述，保证后续不同图片、不同模型生成时整体观感一致。
>
> ⚠️ 配色已与 IQ 品牌（iq_light）对齐：主色 **宝蓝 #081DB3**、深蓝 #05158A、靛蓝 #5360CF、极浅蓝底 #E7E9F8、近黑文字 #161A33。
> **不要使用 cyan / 青色 / teal**——那会与 PPT 深宝蓝模板割裂。渐变在「宝蓝→靛蓝」之间走，保证图与封面/卡片渐变同源。

---

## 统一风格基调（写进每个 prompt 的固定段落）

> Visual style: clean modern corporate tech infographic, flat vector illustration, flat 2D diagram (no 3D, no isometric). Color palette — royal blue primary (#081DB3), deep blue (#05158A), indigo accent (#5360CF), very light blue-tint fills (#E7E9F8), near-black blue-ink text (#161A33), pure white background (#FFFFFF). Gradients run ONLY within the blue family (royal blue → indigo), never into cyan/teal/green. Thin rounded-rectangle nodes, 2px rounded indigo connector arrows, subtle soft drop shadows, generous white space, balanced grid alignment, clean sans-serif typography (bilingual labels allowed). No photorealism, no 3D render, no neon, no cyan, no clutter, no watermark, no people. 16:9 landscape, high resolution.

---

## IMG-01 — MLE 过程组与 SUP.11 数据流示意图

**文件名**：`aspice-mle-flow.png`
**用于**：第 6 页 `image` 版式（MLE 过程组与 SUP.11 数据流示意）

**Prompt（英文，可直接投喂出图模型）**：

```
A horizontal process-flow diagram for "Automotive SPICE MLE process group", on a
pure white background.
Top row: a left-to-right main chain of four rounded rectangular nodes connected by
rightward arrows, labeled in order:
  "MLE.1 ML Requirements Analysis",
  "MLE.2 ML Architecture",
  "MLE.3 ML Training",
  "MLE.4 ML Model Testing".
Bottom row: a single wide rounded container labeled "SUP.11 ML Data Management",
with three small data-set chips inside it labeled "Training set", "Validation set",
"Test set". Draw upward feed arrows from the SUP.11 container into MLE.3 (training/
validation data) and into MLE.4 (test data), and a thin dashed return arrow from
MLE.4 back to SUP.11 labeled "data quality feedback".
On the far left, a small input node labeled "ML-related Software Requirements"
feeds an arrow into MLE.1. On the far right, an output node labeled
"Verified deployed ML model" receives an arrow from MLE.4.
Fill the four main-chain nodes with a royal-blue-to-indigo gradient (#081DB3 to
#5360CF); render the SUP.11 data layer as a light blue-tint panel (#E7E9F8) with
royal-blue text to read as a supporting layer. All connector arrows in indigo (#5360CF).

Visual style: clean modern corporate tech infographic, flat vector illustration,
flat 2D diagram (no 3D, no isometric). Color palette — royal blue primary (#081DB3),
deep blue (#05158A), indigo accent (#5360CF), very light blue-tint fills (#E7E9F8),
near-black blue-ink text (#161A33), pure white background (#FFFFFF). Gradients run
ONLY within the blue family (royal blue to indigo), never into cyan/teal/green.
Thin rounded-rectangle nodes, 2px rounded indigo connector arrows, subtle soft drop
shadows, generous white space, balanced grid alignment, clean sans-serif typography.
No photorealism, no 3D render, no neon, no cyan, no clutter, no watermark, no people.
16:9 landscape, high resolution.
```

**负向提示（如模型支持 negative prompt）**：
```
cyan, teal, green, neon, photo, photorealistic, 3d render, isometric, people, faces,
hands, busy background, heavy texture, glow overload, watermark, signature,
distorted text, low-res, jpeg artifacts
```

**出图后接入步骤**：
1. 将生成图保存为 `data/work-products/ppt/media/aspice-mle-flow.png`
2. 重新渲染：
   `python main.py ppt --deck data/work-products/ppt/ASPICE-MLE-DEMO.deck.yaml --style vivid_gradient --brand iq_light --out-name ASPICE-MLE-DEMO_vivid-iqlight.pptx`
3. 占位框会自动被该图替换，图注沿用 deck 中 `caption`。
