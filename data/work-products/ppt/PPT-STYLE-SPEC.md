# PPT 风格与配色统一规格（vivid_gradient × iq_light）

> 本文件是三标准合订 PPT（ASPICE / ISO·IEC 5259 / ISO·PAS 8800）及其全部配图 prompt 的**统一规格基准**。
> 所有 image-prompts 都引用此处的「统一风格基调段」，保证跨标准、跨出图模型，整套视觉一致。
> 配套产物：`STANDARDS-TRILOGY.deck.yaml`、`STANDARDS-TRILOGY.image-prompts.md`、`out/ppt/STANDARDS-TRILOGY_vivid-iqlight.pptx`。

---

## 1. 风格 / 品牌选择

- **风格 style = `vivid_gradient`**（流光渐变风）：戏剧化大标题、满铺渐变封面/分节、圆形光晕背景、卡片悬浮投影、幽灵数字水印、图标。
- **品牌 brand = `iq_light`**（先起 INITIATIVE-QI · 浅色）：白底 + 深宝蓝主色系。

## 2. 配色基准（IQ 深宝蓝体系）

| 语义 | HEX | 用途 |
|---|---|---|
| primary 主色·宝蓝 | `#081DB3` | 封面/卡片主填充、强调 |
| primary_dark 深蓝 | `#05158A` | 渐变深端、侧条 |
| primary_mid 靛蓝 | `#5360CF` | **渐变亮端（封面蓝→靛纵深）**、箭头、连接线 |
| primary_light 极浅蓝 | `#E7E9F8` | 浅底面板、表格隔行 |
| ink 近黑 | `#161A33` | 正文文字 |
| gray | `#5F6678` | 次要文字/图注 |
| surface/canvas 白 | `#FFFFFF` | 页面背景 |

> 🚫 **全程禁用 cyan / teal / 青色 / 绿色 / 霓虹**。渐变只在「宝蓝 #081DB3 → 靛蓝 #5360CF」蓝系内走，保证配图与 PPT 封面/卡片同源。

## 3. 关键引擎修复记录（2026-06）

- **封面渐变可见性**：`renderer` 满铺渐变（封面/分节/收尾）原写死 `primary→primary_dark`，对 iq_light 两色近乎同色 → 封面是纯色块。
- 修复：新增 `style.effects.gradient_to`（缺省 `primary_dark`，**不影响其他 style**）；`vivid_gradient.style.yaml` 设为 `primary_mid`，封面/分节出现可见 **蓝→靛** 对角渐变。

## 4. 版式密度准则（避免"空旷扁平"）

- 纯文字页优先升级为 `kpi_cards`（渐变卡+图标+幽灵数字）/ `two_column`（深蓝标题条分区）。
- `process` 步骤尽量带 `icon`（serach/network/model/shield_check/dataset/audit/metric/scale 等，见 `assets/ppt_themes/icons/`）。
- 应用示例**示例为主、流程为辅、尽量可视化**：能用一张具象图说清的（如带 3D 框标注的场景、BEV 鸟瞰栅格、安全监督器框图），就配图 + 简短文字，不堆条款。

---

## 5. 统一风格基调段（每个图片 prompt 末尾固定粘贴）

### 5a. 抽象示意图 / 流程图（白底信息图）

```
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

负向提示（如支持）：
```
cyan, teal, green, neon, photo, 3d render, isometric, busy background, heavy texture,
glow overload, watermark, signature, distorted text, low-res, jpeg artifacts
```

### 5b. 半写实示例图（带标注的驾驶场景 / BEV 鸟瞰，用于"清晰易懂"的实施演示）

```
Style: semi-realistic but clean technical illustration for an engineering slide, NOT a
photograph. Muted realistic base scene with a crisp annotation overlay drawn on top in
the brand blue system — royal blue (#081DB3) and indigo (#5360CF) bounding boxes / grid
lines / labels, white label text on small rounded blue tags, thin clean strokes. Pure
or light background outside the scene (#FFFFFF / #E7E9F8). Overall palette stays in the
blue family; NO cyan, teal, green or neon. Diagram-clean, uncluttered, high legibility,
16:9 landscape, high resolution. The blue annotation layer must clearly stand out as the
"machine-readable / labeled" layer over the scene.
```

> 半写实示例图的底景可以是写实街景，但**标注层（框/网格/标签）必须是品牌蓝**，使其与 PPT 同一视觉语言，并直观传达"这是被标注/被机器读取的数据层"。
