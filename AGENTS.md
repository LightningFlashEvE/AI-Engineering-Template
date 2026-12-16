# AI 工程治理总纲

本文件为上游通用模板，不是目标项目已配置的规则。进入目标项目时，优先遵守目标仓库现有规范、人类负责人授权及环境权限。

## 核心原则

- **权责分层**：人类负责人确定目标、风险与最终授权；前台（可选异步入口）负责非阻塞接应与只读直查；`00` 双主控（主调度 + 异构只读对抗协审）负责拆解协调与交叉挑战；`01..0N` 模块槽位与临时工作树负责隔离实现；CI 提供自动化客观证据。
- **持久化事实**：架构决策、接口契约、工单状态与验收证据统一存入版本库、Issue 和 PR；聊天上下文不能作为唯一事实来源。
- **双轨沟通与零空回执**：对人类坚持“结论先行 + 直观自然语言 + 可视化看板”；跨模型（Claude / Codex / Gemini / 子代理）一律采用**纯英文紧凑 `key=value` + 缩进块 Wire DSL**，严格区分 `handoff` / `question` / `status` 三态语义，`status` 不唤醒，**严禁发送 `"Got it / Thanks / Ack"` 空确认**；多行报文走无 BOM UTF-8 临时文件（`--body-file`）投递并阅后即删。详见 [docs/standards/WIRE_PROTOCOL.md](docs/standards/WIRE_PROTOCOL.md)。
- **槽位独占写锁与纯线性历史**：同一工作树同一时刻最多一个写入主体（`write_lock=exclusive:<slot>`）；任务分支采用单父纯线性变基（`git rev-list --merges <base>..HEAD == 0`），不在功能分支内混入合并提交，不擅自 `stash` / `reset` / `clean` 未知脏文件。
- **按风险分级治理**：每项任务明确目标、范围、依赖、验收命令与风险等级（`T0–T4`）；高风险变更（`T2–T4`）须经异构只读协审锁定冻结 SHA 给出 `PASS_BOUNDED | BLOCKING | INSUFFICIENT_EVIDENCE` 裁决。
- **权限与安全红线**：不绕过现有权限、分支保护或门禁；未获明确授权不得 push、合并主线、部署生产、操作数据库、刷写设备或执行破坏性命令；全链路零密钥、零生产隐私、零真实主机指纹。
- **测试诚实性**：未实际执行的检查严禁宣称通过；`skipped` 测试绝不计入 `passed` 通过计数；失败、阻塞和未测边界必须如实上报。

## 规范导航

- 项目初始化与存量改造：[BOOTSTRAP.md](BOOTSTRAP.md)
- 模型间双轨通信与 Wire DSL 规范：[docs/standards/WIRE_PROTOCOL.md](docs/standards/WIRE_PROTOCOL.md)
- 任务分级、线性 Git 与 PR 工作流：[docs/standards/WORKFLOW.md](docs/standards/WORKFLOW.md)
- 分层门禁 CI、隔离环境与可执行约束：[docs/standards/HARNESS.md](docs/standards/HARNESS.md)
- 四层角色拓扑与初始化：[docs/agents/README.md](docs/agents/README.md)
- 人类与 AI 统一协作：[CONTRIBUTING.md](CONTRIBUTING.md)

进入目标项目时，先读取目标根 `AGENTS.md`，再读取所辖模块的 `AGENTS.md`、角色定义、接口契约与当前任务契约。规则冲突或不明确时，立即上报并以更严格的安全限制为准。
