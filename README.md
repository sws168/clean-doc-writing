# Clean Doc Writing · 中文安装助手

把散落在项目里的 AI 工作规则整理清楚。为 **Claude Code** 和 **Codex** 安装 Gary Chen 的原版 `clean-doc-writing`，帮助 Agent 规划、编写和检查 `SKILL.md`、`CLAUDE.md`、`AGENTS.md`。

**[复制安装提示词](PROMPT.md)**　·　[下载本仓库 ZIP](https://github.com/sws168/clean-doc-writing/archive/refs/heads/main.zip)　·　[查看安装器](skills/install-clean-doc-writing/scripts/install.py)

## 最快用法

1. 打开 [安装提示词](PROMPT.md)，复制代码框里的整段内容，发给 Claude Code 或 Codex。
2. 选择一个工具或两个都装，再选全局或当前项目。第一次可以只装在测试项目。
3. 核对完整路径后确认。已有同名技能时，单独决定是否备份替换。安装完成后应看到三个文件的校验结果。

| 工具 | 全局安装位置 | 项目根目录下的位置 | 调用 |
| --- | --- | --- | --- |
| Claude Code | `~/.claude/skills/clean-doc-writing/` | `.claude/skills/clean-doc-writing/` | `/clean-doc-writing` |
| Codex | `~/.agents/skills/clean-doc-writing/` | `.agents/skills/clean-doc-writing/` | 输入 `$` 后选择 `clean-doc-writing` |

安装后可以直接描述文档任务，工具会根据描述判断是否加载技能。要明确指定，请使用表中的调用方法。没有看到入口时，新开会话，确认当前项目及工具使用的用户目录。

## 第一次用，从只读检查开始

```text
帮我检查这个项目的 AGENTS.md 和常用 Skill。先不要写文件。
找出重复规则、互相矛盾的步骤，以及只在某个任务里才需要的说明。
每条列出文件位置、影响、建议放在哪里，并给我看修改前后的差异。
等我选定要改的条目后再动手。
```

例如，项目规定所有提交都要通过测试，只有发版时才需要生成更新日志。前者适合留在项目规则里，后者可以放进发版 Skill。请 Agent 保留原有测试命令和批准条件，再检查新增文档的引用能否打开。

## 也可以在终端安装

需要 Python 3.9 或更新版本，无第三方依赖。下载本仓库并解压，在解压后的仓库根目录运行下面的命令。Windows 可把 `python3` 换成 `py -3` 或 `python`。

```sh
python3 skills/install-clean-doc-writing/scripts/install.py
```

项目模式默认使用**当前工作目录**。若安装器和目标项目不在同一目录，请显式指定目标，随后选择 `project`。

```sh
python3 skills/install-clean-doc-writing/scripts/install.py --project-root "/path/to/your-project"
```

选择 `claude`、`codex` 或 `both`，再选 `global` 或 `project`。逐项确认已有目录的替换请求，最后输入 `YES` 才会开始。取消时不会下载或写入。原包由安装器在内存中读取，无需删除下载文件。

已有[原站 ZIP](https://playbook.garychen.org/kits/Clean_Doc_Writing_Skill.zip) 时，可以离线检查。去掉 `--check` 即可用该文件交互安装，原有 ZIP 会保留。

```sh
python3 skills/install-clean-doc-writing/scripts/install.py --check --zip "Clean_Doc_Writing_Skill.zip"
```

## 校验和恢复

安装器锁定了本次核对的原包。若原站更新或返回网页，校验会停止。请先核实新版本来源和差异，不要跳过校验。

| 核对项 | 本次记录 |
| --- | --- |
| ZIP SHA-256 | `b25b5fa14678d9a2f72d9b47011a16fe1e81e7f9cb7a519f9b1958e39e9baaab` |
| `SKILL.md` | 9,203 字节，名称为 `clean-doc-writing` |
| `references/skill-mechanics.md` | 2,172 字节 |
| `references/claude-md-mechanics.md` | 1,934 字节 |

安装器会逐文件比对写入结果。经批准替换的旧目录会移到对应工具目录下的 `clean-doc-writing-backup-…`，在 `skills/` 外。双工具安装中途失败时，会尝试还原先前目标并报告未完成目录。项目内的备份可能包含私人规则，提交 Git 前请先检查。

如需还原，先将当前版本移出 `skills/`，再将备份放回原位置并改名为 `clean-doc-writing`。自行编辑 `SKILL.md` 后，记得保留副本以免重装时丢失修改。

## 给维护者

- [安装助手 Skill](skills/install-clean-doc-writing/SKILL.md) 适合反复处理安装请求，名称为 `install-clean-doc-writing`。使用上面的提示词或脚本即可安装写作技能，无需提前安装助手。
- 在仓库根目录运行 `python3 -m unittest discover -s tests -v`。默认用模拟数据，设置环境变量 `CDW_TEST_ZIP` 指向原站 ZIP 后可额外验证真实文件。所有测试使用临时目录。
- [Claude Code 技能文档](https://code.claude.com/docs/en/skills) · [Codex 技能文档](https://developers.openai.com/codex/skills/)

原版写作技能来自 [Gary Chen](https://playbook.garychen.org/)，来源站注明工具仅供学习和个人使用。本仓库由**沈one叁**整理中文安装流程并提供安装脚本、测试，不包含原版技能正文。下载本仓库 ZIP 获得的是安装助手，原版文件从作者站点独立获取。
