# zhaiweiwei-meta-skill

把提示词、SOP、旧 Skill、脚本或工作流整理成可研究、可评测、可复用、可安全发布的 Agent Skill。

本项目由 `qiaomu-meta-skill` 迁移而来，保留其研究、触发评测、质量门禁和 PR/Release 发布流程；品牌、默认命名和作者信息已改为 `zhaiweiwei`，原作者的主页、社交账号和二维码资产均未继承。

## 安装

```bash
npx skills add 1452537572-cmd/MY-SKIll --skill zhaiweiwei-meta-skill
```

本地目录安装时，将整个目录复制到 Codex 的 skills 目录，并确认根目录只有一个 `SKILL.md`。

## 你可以直接这样说

- “用 zhaiweiwei-meta-skill，把这套重复工作流做成可复用 Skill。”
- “先研究同类 Skill，再改进这个已有 Skill 的触发边界和输出质量。”
- “只审计这个 Skill，给出问题和建议，不要修改文件。”
- “把这个 Skill 通过功能分支、PR 和 Release 发布，并验证干净安装。”

## 核心能力

- 从 Prompt、SOP、对话、文档和脚本提炼可复用工作流。
- 检索 skills.sh、SkillsMP 和 GitHub，并记录 `keep / adapt / reject / invent`。
- 评测 should-trigger、should-not-trigger 和近邻触发场景。
- 校验结构、上下文预算、版本、秘密信息和公开声明。
- 仅在用户明确要求发布时，通过功能分支和 PR 创建 GitHub Release。
- 禁止直接推送 `main` 或 `master`，禁止覆盖已发布版本。

## 前置条件

- [ ] Python 3.9+
- [ ] Node.js 18+ 与 `npx`
- [ ] 发布时安装并登录 GitHub CLI `gh`
- [ ] 联网研究或发布前获得明确授权

## 本地验证

```bash
python3 scripts/validate_skill.py .
python3 scripts/trigger_eval.py . --cases evals/trigger_cases.json --output reports/trigger-eval.json
python3 scripts/release_check.py . --phase local --run-tests
```

## 权限与风险

研究流程可能访问 skills.sh、SkillsMP 和 GitHub。发布流程可能调用 `git`、`gh` 和 `npx`，创建仓库、功能分支、PR 和 Release。所有外部写入必须以用户明确的发布请求为前提。

默认作者配置：`zhaiweiwei`，GitHub <https://github.com/1452537572-cmd/MY-SKIll>，Skill 前缀 `zhaiweiwei-`。不会推测或生成个人网站、社交账号、履历、公众号或二维码。

## Troubleshooting

| 问题 | 处理方式 |
|---|---|
| `No valid skills found` | 检查根目录 `SKILL.md` 的 YAML frontmatter 和唯一入口约束。 |
| Python 命令不可用 | 安装 Python 3.9+，或在已有 Python 环境中执行校验。 |
| GitHub 发布失败 | 运行 `gh auth status`，检查 PR 冲突、review 和状态检查。 |
| 公开安装找不到 Skill | 确认远端默认分支、Release 版本和 `npx skills add --list` 输出。 |

## 上游与改造说明

- 主要上游：[joeseesun/qiaomu-meta-skill](https://github.com/joeseesun/qiaomu-meta-skill)
- 方法来源：[yaojingang/yao-meta-skill](https://github.com/yaojingang/yao-meta-skill)
- 采用方式：保留方法与安全门禁，重写身份默认值；不冒充原作者案例，不复制原作者个人资产。

Upstream inspiration: https://github.com/joeseesun/qiaomu-meta-skill; https://github.com/yaojingang/yao-meta-skill

## License

MIT

Copyright (c) 2026 zhaiweiwei
