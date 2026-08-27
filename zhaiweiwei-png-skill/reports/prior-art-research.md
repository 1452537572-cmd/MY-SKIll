# Prior-Art Research

- Researched at: 2026-08-26
- Queries: `batch remove white background transparent png skill`; `Codex image background extraction preserve dimensions`; local search for `background removal / 抠图 / 透明 PNG`
- Catalogs: local installed Codex skill catalog only
- Rating evidence: unavailable
- External skills.sh / SkillsMP comparison: **missing evidence**（当前任务未启用网络检索）

| Candidate | Relevance | Trust evidence | Adopt | Reject | License |
|---|---|---|---|---|---|
| `imagegen`（Codex 内置系统 skill） | 高：明确覆盖 `background-extraction`、透明输出和批量逐张调用 | 本机 Codex 系统 skill；2026-08-26 只读检查 | 内置工具优先、每张单独调用、真实 alpha、编辑不变量、失败不静默切 CLI | 不采用 API/CLI fallback，因为用户只要 Codex 自带模型 | 未在所读入口中声明，missing evidence |
| `autoglm-generate-image`（本机已安装） | 低到中：同属图片生成，但只描述文生图 | 本机第三方 skill；2026-08-26 只读检查 | 仅借鉴“结果路径需要明确交付”这一接口意识 | 外部网络、token、本地 token 服务、文生图而非图片编辑，均不符合本任务 | 未在所读入口中声明，missing evidence |

## Contribution ledger

- `keep`：采用 Codex `imagegen` 的内置模式、透明背景语义、每资产一次调用、编辑不变量和失败时不静默换模型。
- `adapt`：把单图编辑流程扩展成可续跑的目录批处理，增加稳定命名、冲突处理和逐图终态。
- `reject`：拒绝 AutoGLM 的外部服务/token 路径；拒绝将普通“batch”误解释为 API/CLI batch。
- `invent`：增加“模型抠图 + 本地只验收/规范化”的职责分离；透明度与原尺寸双门禁；宽高比漂移拒绝静默拉伸；困难白色主体样本显式人工复核。

## Created skill advantages

- **Design advantage**：相较所检查的通用 `imagegen`，本包显式定义目录扫描、相对路径保持、同名冲突、失败续跑和批次汇总。
- **Validated advantage**：辅助脚本单元测试与触发评测通过后才能成立；结果见对应报告。
- **Hypothesis**：保留白色主体细节的重复不变量和两次针对性重试预计能降低误删，但 provider-backed 批次对比为 **missing evidence**。

## v1.1 redesign note

直接要求 Codex 内置 `imagegen` 输出透明背景的三次 provider 尝试均返回把棋盘格绘制进 RGB 的假透明 PNG。v1.1 保留 GPT 作为语义前景判断引擎，但要求其生成主体中不存在的纯色键控背景，再由本地脚本转换真实 alpha。此机制已在一个包含中文白字、白色高光、蓝色球体和封闭环线区域的真实样本上通过回归；完整文件夹证据仍为 **missing evidence**。

