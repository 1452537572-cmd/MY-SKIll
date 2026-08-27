---
name: zhaiweiwei-png-skill
description: "批量把文件夹中的商品图、人物图、插画或其他栅格图片去除白色/近白色背景：逐张调用 Codex 内置 GPT image_gen 生成真实透明结果或独立 Alpha 蒙版，再把蒙版应用到原图；最终 RGB 始终取自原图，只改变透明度，保持原始像素宽高并输出透明 PNG。用户说‘批量抠白底’‘用 GPT 抠图’‘把文件夹图片变透明 PNG’‘去白底并保持原尺寸’时使用。不要用于普通换背景、矢量/SVG 编辑或外部 API 流水线。"
metadata:
  author: zhaiweiwei
  version: "1.2.0"
---

# 批量抠白底透明 PNG

把文件夹中的图片逐张交给 Codex 内置 GPT `image_gen` 判断主体范围。优先让模型直接输出真实透明 PNG；若模型不能产生有效 Alpha，则只生成一张独立的黑白/灰度 Alpha 蒙版。最终文件的 RGB 像素全部从原图复制，只应用模型的透明度判断，因此不得给源图换玫红、青色、绿色或其他键控背景，也不得把模型重绘后的颜色带入成品。

## 输入与默认值

- 输入：用户指定的文件夹；“这个文件夹”指当前工作区中语义明确的目标文件夹。
- 输出：用户未指定时，写入输入文件夹同级的 `<原文件夹名>-transparent-png/`。
- 范围：默认递归处理常见栅格图片，并保留相对目录结构。
- 格式：输出统一为 `.png`；不得覆盖源文件。
- 冲突：同目录同名但不同扩展名时，在输出名追加原扩展名，例如 `shoe-jpg.png`。

若输入路径不明确且存在多个合理候选，先询问；否则直接执行并在开始时报告解析后的绝对输入、输出路径和图片数。

## Compact Workflow

1. 只读扫描输入目录。纳入 `.jpg`、`.jpeg`、`.png`、`.webp`、`.bmp`、`.tif`、`.tiff`；排除输出目录、隐藏缓存、已有 `-transparent-png` 目录和临时目录。先固定清单，避免运行中把新输出再次纳入。
2. 为每个输入计算不冲突的输出路径并创建所需目录。已存在输出默认跳过并记录；只有用户明确要求才覆盖。
3. 对每张图片读取原始像素宽高。若内置查看工具不能直接读取某格式，可用 Pillow 转成临时 PNG 作为编辑输入；这一步不得改变原始文件。
4. 对每个本地编辑目标先用 `view_image` 检查，再对该图片单独调用内置 GPT `image_gen`。本批任务不得改用外部服务、API key 或自建 SDK 调用。
5. 第一次调用要求直接输出真实透明 PNG。重点点名必须保留的细小结构（例如麦芒、发丝、绒毛、枝叶、玻璃边缘）、主体内部孔洞、白字、高光和浅色细节：

```text
Use case: semantic foreground isolation to true PNG alpha
Primary request: Remove only the external white or near-white canvas background and output a real transparent PNG with a genuine alpha channel.
Input image: the sole edit target.
Constraints: preserve the exact subject silhouette and opacity, including every thin stalk, awn, hair, fiber, leaf tip, translucent edge, hole, white/light detail, text, pose, framing, placement and scale. Preserve enclosed regions unless they are genuinely background. Keep the original canvas and aspect ratio. Do not crop, enlarge, move, simplify, redraw, restyle, recolor, relight or add content. Do not paint a checkerboard, white fill, colored fill or any transparency simulation; the removed background must be actual alpha.
```

6. 若模型结果没有有效 Alpha、仍是白底或画了棋盘格，拒绝该结果；重试一次并要求只输出独立 Alpha 蒙版。蒙版不是换底图：它不参与最终 RGB，只表达透明度。使用以下约束：

```text
Create an alpha matte only for the exact input image. White (#FFFFFF) means fully visible subject; black (#000000) means transparent external background; gray is allowed only for genuine anti-aliased or translucent boundaries. Preserve every thin stalk, awn, hair, fiber, leaf tip, hole and enclosed negative space at the original position and scale. Keep the exact original canvas and aspect ratio. Output no subject colors, texture, checkerboard, labels, shadows or extra objects.
```

7. 将模型的透明结果或独立蒙版保存到工作区临时位置，再运行：

```powershell
python scripts/apply_alpha_mask.py --source "<原图>" --mask "<GPT 透明图或蒙版>" --output "<最终 PNG>"
```

脚本只读取模型输出的 Alpha；若没有有效 Alpha，才把黑白/灰度图解释为蒙版。输出 RGB 必须逐字节取自原图，脚本只替换 Alpha，并恢复原始像素尺寸。模型的重绘颜色绝不能进入最终文件。蒙版是内部中间产物，不在最终回复中作为成品展示。
8. 验收每张图：最终格式为 PNG、模式为 RGBA、宽高与原图完全一致、至少存在透明像素且主体不是全透明；机器检查还必须确认 `rgb_source_preserved=true`。再用 `view_image` 重点抽检麦芒、发丝、绒毛、浅色边缘、玻璃、孔洞和主体完整性。
9. 单张失败时，最多两次针对性重试。若细节蒙版缺失，明确点名缺失结构并重做蒙版；仍失败则保留源图、删除不合格临时结果、标记人工复核并继续其余图片。
10. 完成后报告总数、成功、跳过、失败、输出目录和失败文件列表。不要把“已提交给模型”或“生成了棋盘格”计作成功。

## Output Contract

每个成功输出必须同时满足：

- 文件名稳定且扩展名为 `.png`。
- 像素宽高与对应源图完全一致。
- 存在真实 alpha 通道和至少一个透明像素。
- 所有 RGB 像素来自原图，不含模型生成的键控色、色偏或重绘颜色。
- 主体不是全透明，主体位置、比例和内容没有明显漂移。
- 白色主体细节没有因“白底”指令被误删；麦穗、毛发等细边缘无键控色污染。
- 源文件未被修改；失败不会覆盖已有合格输出。

批次结束时给出简洁结果表；详细规则见 [批处理合同](references/batch-contract.md)。

## 边界与降级

- 语义抠图默认只用 Codex 内置 GPT `image_gen`，不要求 `OPENAI_API_KEY`；本地脚本只应用 GPT 生成的 Alpha，RGB 始终使用原图。
- 内置模型不可用时，停止并说明；不要自动切换 CLI、第三方抠图 API 或其他模型。
- GPT 没有生成真实 Alpha 时改用独立黑白/灰度蒙版；不得使用彩色键控背景，也不得把棋盘格当透明。
- 透明度或主体边缘仍包含视觉判断；没有 provider-backed 实跑或人工检查时，明确标记 `missing evidence`。
- 对透明玻璃、白色主体贴白底、毛发、麦芒、烟雾和半透明材质等困难样本，必须放大抽检；缺失细节时标为需人工复核，不虚报完成。
- 用户要求可编辑蒙版、确定性逐像素复现、SVG/路径输出或换成其他背景时，不使用本 skill。
