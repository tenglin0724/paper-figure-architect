# paper-figure-architect

**从 0 到出版级 AI/ML 论文配图** —— 面向 **ICML / NeurIPS / ICLR / ACL / CVPR** 的 AI Agent Skill 与开源矢量绘图工具包。

一套 Python 代码即可同时输出 **Editorial 出版矢量风** 与 **Sketch 手绘学术风**，生成 **300 DPI PNG + 嵌入 TrueType 字体的可编辑矢量 PDF**（无 Type 3 位图字体、离线可用、零付费软件依赖），并内置 **15 点自动化 + 高清放大视觉自检流程**。

---

## 样例效果展示

仓库内置 3 个经典 AI/ML 方法示例脚本，全部由 `scripts/figure_primitives.py` 统一 API 渲染并通过 `check_figure_health.py` 自动质检：

### 1. LoRA（ICLR 2022）— 双风格同构对比（`prussian_terra`）

**Editorial 出版矢量风**（Roboto + 3 层柔光高亮，适合理论/系统/数学密集型论文）：

![LoRA Editorial](assets/lora_editorial.png)

**Sketch 手绘学术风**（Comic Neue + 双笔触有机线条 + 45° 低透明斜线影线，适合 Concept Teaser / 多模态论文）：

![LoRA Sketch](assets/lora_sketch.png)

### 2. Transformer Decoder Block（NeurIPS 2017）— `editorial` + `indigo_ochre`

![Transformer Editorial](assets/transformer_editorial_indigo.png)

### 3. DPO（NeurIPS 2023）— `sketch` + `teal_violet`（双流 + 顶部零交叉梯度总线）

![DPO Sketch](assets/dpo_sketch_teal.png)

---

## 核心特性

- **一套代码，两种旗舰风格**：使用统一的模式自适应接口 `fp.box` / `fp.highlight_box` / `fp.arrow` / `fp.ortho_arrow`，仅切换 `mode="editorial" | "sketch"` 即可保持构图、箭头曲率方向（`rad > 0` 统一向左弯）完全一致。
- **反“AI 味” / 反 SaaS 仪表盘设计准则**：
  - 开放式分栏画布（无伪网页顶部标题栏、无编号卡片、无胶囊标签堆砌）；
  - 严格三档字号规范 `fp.TYPO`（`12.2 / 10.8 / 9.2 pt`，矩阵边角小标注 `8.8 pt`）；
  - 禁止未定义的内部希腊字母简写，短公式统一配 `draw_equation_spec_card` 双栏信息条避免左右空旷。
- **丰富的语义化 ML 结构图元**（告别空框和重复色块）：
  - `draw_matrix_heatmap`（连续权重/特征热图 + 可选活跃行高亮）
  - `draw_index_table`（整数查表矩阵 + 列高亮）
  - `draw_signed_bar_table`（带零基线的正负权重条矩阵）
  - `draw_gram_matrix` / `draw_cholesky_triangle`（对称 Gram / 下三角因果掩码与 Cholesky 求解）
  - `draw_equation_spec_card`（通栏双栏公式 + 指标/复杂度卡）
  - `draw_segmented_token_bar`（支持按权重比例分段的连续序列条）
  - `draw_color_legend`、`draw_vit_glyph`、`draw_vertical_bottleneck`、`draw_horizontal_bottleneck`、`draw_bar_spectrum`、`draw_energy_gauge`
- **4 套低饱和印刷级配色**（每套最多 2 个主题色 + 暖中性灰基底）。
- **跨平台自动健康检查**（`scripts/check_figure_health.py`）：
  - 捕获所有缺字告警（豆腐块 `□`）、字体回退、mathtext `ParseFatalException`；
  - 无需安装 poppler/`pdffonts`，内置**纯 Python PDF 字体扫描器**（Windows / macOS / Linux 均可检测 Type 3 字体与嵌入字体列表）；
  - 自动切分 2×2 重叠高清四象限放大图（`zoom_tl/tr/bl/br.png`）供视觉自检。
- **离线内置字体**：打包 `Roboto`（Apache 2.0）和 `Comic Neue`（SIL OFL 1.1），跨平台渲染完全一致。

---

## 六阶段强制工作流

1. **内容压缩与叙事锁定**：选定 5 类原型之一，提炼 4–6 个原子模块，删除长句与未定义简写。
2. **风格与配色选择**：选 `editorial` 或 `sketch`，搭配 4 套印刷级配色之一。
3. **反 AI 空间蓝图**：开放式分栏、流向一致的梯形/瓶颈、不同数据结构使用不同视觉编码、零交叉外围总线。
4. **可执行矢量渲染**：调用 `figure_primitives.py` 导出 300 DPI PNG 与 TrueType 嵌入 PDF。
5. **自动化 + 高清放大视觉自检**：运行 `check_figure_health.py`，对照 [15 点审查清单](references/visual-audit-checklist.md) 逐项检查全图与四象限放大图。
6. **批量修复并复验**：全部通过 15/15 后再交付或嵌入 LaTeX。

---

## 安装与使用

### 作为 AI Agent Skill 安装

```bash
# Antigravity
git clone https://github.com/xiaRunZe/paper-figure-architect.git ~/.gemini/config/skills/paper-figure-architect

# Claude Code
git clone https://github.com/xiaRunZe/paper-figure-architect.git ~/.claude/skills/paper-figure-architect
```

### 独立运行 Python 示例

```bash
git clone https://github.com/xiaRunZe/paper-figure-architect.git
cd paper-figure-architect
pip install -r requirements.txt

# 1. LoRA 双风格对比
python examples/classic_lora.py --mode both --palette prussian_terra

# 2. Transformer Decoder Block
python examples/classic_transformer.py --mode editorial --palette indigo_ochre

# 3. DPO 双流偏好优化
python examples/classic_dpo.py --mode sketch --palette teal_violet

# 运行自动化健康检查 + 生成 2×2 高清放大图
python scripts/check_figure_health.py \
  --script examples/classic_lora.py \
  --script-args --mode editorial \
  --png assets/lora_editorial.png \
  --pdf examples/out/lora_editorial.pdf \
  --zoom-dir examples/out/zoom_lora
```

---

## 内置 4 套低饱和印刷配色

| 配色名称 | 适用方向 | 主色 (`a1`) | 高亮创新色 (`a2`) | 中性基底 (`stone`) |
|---|---|---|---|---|
| `prussian_terra` *(默认)* | 系统、VLM、ICML/NeurIPS 通用 | 普鲁士蓝 `#26547C` | 暖陶土橙 `#BF531E` | `#F3F2ED` |
| `indigo_ochre` | LLM、推理、NLP、ACL/ICLR | 深靛蓝 `#374785` | 赭石黄 `#C27803` | `#F3F4F6` |
| `teal_violet` | Diffusion、DiT、CVPR | 深青绿 `#1F6F68` | 梅子紫 `#6B4C8C` | `#F4F5F7` |
| `slate_crimson` | 安全对齐、诊断与消融 | 石板蓝 `#335C67` | 砖红 `#A63A3A` | `#F2F3F5` |

---

## 目录结构

```text
paper-figure-architect/
├── SKILL.md                           # Agent Skill 主指令（六阶段工作流）
├── README.md                          # 中文说明与样例展示
├── LICENSE                            # MIT 开源协议
├── requirements.txt                   # matplotlib, numpy, Pillow
├── assets/                            # 样例预览图（LoRA / Transformer / DPO）
├── examples/
│   ├── classic_lora.py                # LoRA 双风格示例
│   ├── classic_transformer.py         # Transformer Block 示例
│   └── classic_dpo.py                 # DPO 双流偏好优化示例
├── references/
│   ├── design-system.md               # 黄金八原则、配色表、五类原型与红线
│   ├── visual-audit-checklist.md      # 15 点强制视觉自检清单
│   └── happy-figure-prompts.md        # 可选：AI 生图双阶段提示词模板
├── resources/fonts/
│   ├── Roboto-{Regular,Medium,Bold}.ttf
│   ├── ComicNeue-{Regular,Bold}.ttf
│   └── FONTS_LICENSE.txt              # Roboto (Apache 2.0) / Comic Neue (SIL OFL 1.1)
└── scripts/
    ├── figure_primitives.py           # 统一双风格矢量绘图原语库
    └── check_figure_health.py         # 跨平台字体/缺字/分辨率自动检查与放大切片
```

---

## 开源协议

- 代码与文档：[MIT License](./LICENSE)
- 内置字体：详见 [`resources/fonts/FONTS_LICENSE.txt`](./resources/fonts/FONTS_LICENSE.txt)（`Roboto` 为 Apache 2.0，`Comic Neue` 为 SIL OFL 1.1）
