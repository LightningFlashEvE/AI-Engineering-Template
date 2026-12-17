# AI 工程治理总纲

本文件为上游通用模板，不是目标项目已配置的规则。进入目标项目时，优先遵守目标仓库现有规范、人类负责人授权及环境权限。

## 核心原则

- **三元主控、能力分层与权责分层**：人类负责人确定目标、风险与最终授权；前台（可选异步入口）负责非阻塞接应、只读直查与紧急台架直派；`00` 三元主控（`00-Lead` / `00-Exec-Mgr` / `00-RO-Reviewer`，可退化为 1–2 主控、横向扩展多执行经理，并按能力分层路由：Tier-A 承接复杂并发/状态机与终审门禁，Tier-B 承接标准范围执行与常规调度，Tier-C 只读检索）负责协调与把关；`01..0N` 固定模块槽位与临时受管 Worker 负责隔离实现；CI 提供客观自动化证据。
- **防撞车、无损接管与零延迟单一真源**：每项/每槽位同一时刻仅允许**一个在岗派单人**（常规归 `00-Exec-Mgr`，紧急真机台架/现场排障允许前台直派并抄送 `type=status` 一行 FYI）；冲刺期支持独立只读协审池扇出（零自写自审）与文件级不相交的跨模块隔离借调；僵死会话先冻写锁再原地保留 WIP 移交（`[Stall-Rescue]`）；跨会话归属以唯一可编辑 `[ACTIVE]` 账本为准，本地状态直跑 `git worktree list`、`git rev-parse HEAD` 与 `git status --short` 核实。
- **模块三模型、独占写锁与振荡熔断**：同一工作树同一时刻最多一个写入主体（`write_lock=exclusive:<slot>`）；固定槽位可按需组合 **Writer Lead + Fast Functional Co-Reviewer + Parallel Read-Only Helper**；任务分支保持纯线性单父变基（`git rev-list --count --merges <base>..HEAD == 0`），不擅自 `stash` / `reset` / `clean` 未知脏文件；同一缺陷簇连审 `>= 2` 轮阻塞或触及发版时间盒时立即升档至 Tier-A 或洁净泊车。
- **精益迭代与反过度设计**：单人及小团队迭代期聚焦**功能正确性、运行稳定性、简洁可维护性与零明文密钥入库**；明确拒绝沉重官僚仪式、脱离需求的假想安全加固（如过度密封签名或重型防御框架）以及无意义的强制双签卡审。
- **双轨沟通、零空回执与非盲重放**：对人类坚持“结论先行 + 直观自然语言 + 可视化看板”；跨模型一律采用**纯英文紧凑 Wire DSL**（`T0/T1` 用 6 行快路径），严格区分 `handoff` / `question` / `status`，**严禁发送 `"Got it / Thanks / Ack"` 空确认**；CLI 自动化多行报文走无 BOM UTF-8 `--body-file` 阅后即删（普通 IDE 直接粘贴），投递状态未知（`outcome_unknown`）时先只读核验、严禁盲目重放写操作。详见 [docs/standards/WIRE_PROTOCOL.md](docs/standards/WIRE_PROTOCOL.md)。
- **权限、构建隔离与批量授权边界**：不绕过分支保护或环境权限；内部 `main` 集成支持单 PR 或**清单范围批量合入授权**，而正式打 Tag、应用商店/OTA 发布、生产部署与硬件刷写始终保持**逐次人工硬门禁**，随时支持 `[REVOKE]` 紧急制动；非生产 API 源站构建必须在编译前失效关闭（严禁产出生产包名/标签）；全链路零明文密钥、零生产隐私、零真实主机指纹。
- **测试诚实性**：未实际执行的检查严禁宣称通过；`skipped` 测试绝不计入 `passed` 计数；失败、阻塞与未测边界必须如实上报。

## 规范导航

- 项目初始化与存量改造：[BOOTSTRAP.md](BOOTSTRAP.md)
- 模型间双轨通信与 Wire DSL 规范：[docs/standards/WIRE_PROTOCOL.md](docs/standards/WIRE_PROTOCOL.md)
- 任务分级、三元调度与线性 Git 工作流：[docs/standards/WORKFLOW.md](docs/standards/WORKFLOW.md)
- 分层门禁 CI、精益护栏与隔离约束：[docs/standards/HARNESS.md](docs/standards/HARNESS.md)
- 四层角色拓扑与初始化提示词：[docs/agents/README.md](docs/agents/README.md)
- 人类与 AI 统一协作：[CONTRIBUTING.md](CONTRIBUTING.md)

进入目标项目时，先读取目标根 `AGENTS.md`、共享 `[ACTIVE]` 账本与当前工作树 Git 实况，再读取所辖模块 `AGENTS.md`、角色定义、接口契约与任务卡。规则冲突或不明确时，立即上报并以更严格的安全限制为准。
