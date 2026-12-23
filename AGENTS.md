# Repository Agent Guide

## Git 提交与推送

- 用户说“提交代码”时，只创建本地提交，不推送。
- 用户明确说“提交并推送”时，使用并遵循 `$git-commit-push` Skill 完成校验、提交和推送。
- 提交信息使用 Conventional Commits 结构 `type(scope): 中文摘要`，摘要简洁、具体，句末不加句号。
- 只提交本次任务相关的明确路径，不混入无关改动、密钥、缓存或临时文件。
