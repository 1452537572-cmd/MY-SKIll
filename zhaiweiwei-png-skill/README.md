# zhaiweiwei-png-skill

批量移除文件夹图片的白色/近白色背景：Codex 自带 GPT 图像模型生成真实透明结果或独立 Alpha 蒙版，本地脚本只把蒙版应用到原图。最终 RGB 始终来自原图，不再使用玫红、青色或绿色键控底，并保持原图像素宽高。

## 你可以直接这样说

- “把这个文件夹里的图片全部抠白底，输出透明 PNG，保持原尺寸。”
- “递归处理 `product-images`，不要覆盖已有结果。”
- “整批去白底，失败的列出来，其他继续。”

不用于换背景、SVG 编辑、单张普通修图，或要求完全确定性的像素蒙版。

## 安装

将整个 `zhaiweiwei-png-skill` 文件夹复制到 Codex skills 目录，保持根目录只有一个 `SKILL.md`。重启或刷新 Codex 后，用上面的自然语言触发。

若已安装 Agent Skills CLI，也可以从包的父目录执行：

```powershell
npx skills add .\zhaiweiwei-png-skill
```

## 默认行为

- 递归扫描常见栅格图片。
- 输出到输入目录同级的 `<文件夹名>-transparent-png/`。
- 每张图片先要求 Codex 内置 GPT `image_gen` 输出真实透明 PNG；无有效 Alpha 时改为生成独立黑白/灰度蒙版。
- 不给原图替换任何彩色底。`apply_alpha_mask.py` 只使用模型的透明度判断，所有 RGB 像素从原图复制，避免麦穗、毛发和半透明边缘产生键控色偏。
- 不覆盖源图或已有输出。
- 用本地脚本验证 RGBA、透明像素和原始像素尺寸。
- 单张失败不会中断整批。

## 依赖与权限

- 图像编辑：Codex 内置 `image_gen`，不需要 API key。
- 本地处理与检查：Python 3、Pillow、NumPy。
- 文件权限：读取输入目录；在输出目录与临时工作目录写入。
- 网络与外部账号：不需要，也不会自动启用第三方服务。

如果 Pillow 不可用，先使用 Codex 工作区依赖运行时；仍不可用时安装 Pillow 后再运行。不要跳过透明通道与尺寸验收。

## 验证

在元技能目录执行包校验和触发评测：

```powershell
python scripts/validate_skill.py <path-to-zhaiweiwei-png-skill>
python scripts/trigger_eval.py <path-to-zhaiweiwei-png-skill> --cases <path-to-zhaiweiwei-png-skill>/evals/trigger_cases.json --output <path-to-zhaiweiwei-png-skill>/reports/trigger-eval.json
```

辅助脚本测试：

```powershell
python -m unittest discover -s tests -v
```

## 输出示例

```text
输入：C:\assets\products
输出：C:\assets\products-transparent-png
总数 24｜成功 22｜跳过 1｜失败 1
失败：glass\bottle-white.jpg（透明玻璃边缘需人工复核）
```

## Troubleshooting

- 输出仍是白底或棋盘格：拒绝该结果，要求 GPT 生成独立黑白/灰度 Alpha 蒙版，再由 `apply_alpha_mask.py` 应用到原图；不把模型绘制的棋盘格计为透明。
- 尺寸不一致：辅助脚本会在宽高比一致时规范到原尺寸；宽高比明显变化则失败并要求重新编辑。
- 麦穗、毛发或白色主体被误删：在蒙版提示中点名这些细节并重试；最终 RGB 仍取自原图，放大抽检困难样本。
- 同名冲突：输出名追加源扩展名，避免覆盖。
- 内置模型不可用：停止并报告，不自动切换外部 API。

Copyright (c) zhaiweiwei
