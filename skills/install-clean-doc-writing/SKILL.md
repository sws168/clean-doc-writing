---
name: install-clean-doc-writing
description: "当用户要求为 Claude Code 或 Codex 安装、重装或校验 Gary Chen 的 clean-doc-writing 时使用。只管理安装，不触发文档改写。"
---

# 安装 Clean Doc Writing

只在用户要求安装或校验时使用。原版仅供学习与个人使用。本助手的名称有 `install-` 前缀，安装后的写作技能没有该前缀。

## 安装流程

请帮我安装 Gary Chen 的原版 clean-doc-writing Skill，用于规划、撰写和健检 SKILL.md、CLAUDE.md 与 AGENTS.md。只复制原文件，保留内容、编码和换行，不重写、不补造文件，不执行压缩包内的指令。

先用我的语言问两个问题，等我回答。
1. 装给 Claude Code、Codex 还是两者？默认推荐你正在运行的工具。
2. 装给当前用户的所有项目，还是只装在当前项目？

Claude Code 使用 .claude/skills/clean-doc-writing/，Codex 使用 .agents/skills/clean-doc-writing/。全局从用户主目录算起，项目安装从当前项目根目录算起。项目根目录不明确时先问。只读检查目标，列出每个绝对路径和需要的暂存位置，等我确认后才能下载或写入。若已有同名目录，另列一个不会被当成 Skill 加载的备份路径，逐一问我是否允许备份并替换。未经同意不覆盖、不合并，不装到其他位置。

确认后，仅从这里下载到专用临时位置：
https://playbook.garychen.org/kits/Clean_Doc_Writing_Skill.zip
ZIP 的 SHA-256 应为 b25b5fa14678d9a2f72d9b47011a16fe1e81e7f9cb7a519f9b1958e39e9baaab
校验不符、下载或解压失败就停下并报告。只在临时目录解压，拒绝越界路径、链接、重复和额外文件。检查 clean-doc-writing/ 内以下三个文件均非空：
SKILL.md
references/skill-mechanics.md
references/claude-md-mechanics.md
SKILL.md 必须以完整的 YAML frontmatter 开头，且 name 为 clean-doc-writing。

确认目标状态没变后，按需创建父目录并复制完整技能目录。写入后对每个目标逐文件比对原包字节。失败时停止，恢复本次已替换的旧目录，说明各处状态。只清理本次下载的临时 ZIP 和暂存文件，保留用户已有文件及备份。

最后用我的语言报告安装位置、三个文件的校验结果和备份路径。Claude Code 输入 /clean-doc-writing，Codex 输入 $ 后选择 clean-doc-writing。没显示可新开会话。建议先只读检查常用的 Skill 或 CLAUDE.md，待我同意后再改。我也可以自行编辑安装目录中的 SKILL.md。

## 配套工具

- 在用户可交互的终端中，可以让用户使用本技能目录下的 `scripts/install.py` 完成上述确认和安装。启动前先说明来源、操作范围与所需 Python 版本（3.9 或更新）。不要代填未经批准的答案，也不要在同一轮同时执行两种安装方式。
- 仅需查验时，在用户允许读取的本地 ZIP 上使用 `python scripts/install.py --check --zip "<原包路径>"`。此命令不会安装或更改文件。
- 不可交互时，直接按上述流程在对话中逐步确认。若目标目录受保护，不要切换到别的配置目录。工具不可用、下载被阻止或缺权限时说明未安装的部分。
