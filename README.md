# AI Engineering Template

版本：v0.1.0（规范初版）

面向个人开发者、小团队及人类与 AI 混合研发团队的通用工程治理模板。与 IDE、模型、语言和业务无关，采用任务驱动、角色分工、Git 隔离、工程约束与人工授权的组合。

## 使用方式

- 新项目：将本仓库作为参考，先读取 [BOOTSTRAP.md](BOOTSTRAP.md)，根据业务和团队规模生成项目专属规范。
- 已有项目：先只读审计目录、Git 状态、测试、CI、部署及接口；制定最小改造计划，经批准后分步实施。不要覆盖已有规范或强制迁移目录。
- 日常维护：遵守项目自己的 AGENTS.md、角色定义、任务契约和 PR 规则；本模板只作为上游参考，不覆盖项目的既有安全限制。

## 核心模型

人类负责人 -> 主控角色 -> 统一任务池 -> 模块角色/临时执行者/人类开发者 -> 独立任务分支及工作树 -> 测试与 PR -> 独立审查及 CI -> 授权合并主线。

固定的是职责和项目知识，不是聊天记录或永久分支。常用角色可以复用固定工作树，也可以按任务创建临时工作树；不强制一个项目必须是 Monorepo。

## 阅读顺序

1. [AGENTS.md](AGENTS.md)：本模板的全局原则及阅读入口。
2. [BOOTSTRAP.md](BOOTSTRAP.md)：新项目初始化与存量项目改造。
3. [docs/standards/WORKFLOW.md](docs/standards/WORKFLOW.md)：分支、任务、审查与发布工作流。
4. [docs/standards/HARNESS.md](docs/standards/HARNESS.md)：架构契约、可执行约束、环境与验收。
5. [docs/agents/README.md](docs/agents/README.md)：角色组织和初始化。
6. [docs/templates/](docs/templates/)：任务、交付、项目配置与决策模板。
7. [CONTRIBUTING.md](CONTRIBUTING.md)：人类与 AI 共享协作规范。

## 给 AI 的启动指令

> 阅读 AI Engineering Template 的 README.md、AGENTS.md、BOOTSTRAP.md 及关联文档。先审计目标项目和现有约束，提出适合项目规模的模块划分、角色、Git 工作流、任务模板、测试及安全门禁。未经明确授权不得改变生产环境、覆盖文件、推送、合并或执行破坏性迁移。先输出计划、风险和待确认项，再按已授权范围实施。不要盲目照搬示例目录。

## 参考资料

- OpenAI Harness Engineering: https://openai.com/index/harness-engineering/
- Git Worktree: https://git-scm.com/docs/git-worktree
- GitHub Flow: https://docs.github.com/en/get-started/using-github/github-flow
- GitHub Spec Kit: https://github.com/github/spec-kit
- Claude Code Agent Teams: https://code.claude.com/docs/en/agent-teams

本仓库是规范与模板，不是自动调度平台。具体 IDE 能力、权限、CI、硬件及生产发布流程需要项目自行适配和验证。
