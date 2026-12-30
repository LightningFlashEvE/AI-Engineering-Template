简体中文 | [English](./README.en.md)

# AI Engineering Template

> 面向个人开发者、小团队与人机混合研发团队的通用多智能体工程治理与通信框架。

**版本：v0.5.0（多协作者实战治理、远端唯一重算力、四阶段发布门禁与 P0/P1 并行协审版）** · **许可证：[MIT](./LICENSE)**

本仓库解决的不是“如何让单个 AI 多写几百行代码”，而是**人类负责人与多个异构 AI 智能体（Claude、Codex、Gemini、Qwen、子代理等）如何长期高效、零撞车、零官僚地共维同一工程项目**。适用于 Codex、Claude Code、Cursor、Antigravity 与各类多智能体编排器，也完全兼容普通单机 IDE 与传统人工协作。

**一句话总结：人类定目标与终审授权，前台非阻塞直查与紧急台架直派，`00` 三元主控按能力分层防撞车，`01..0N` 独占写锁与模块三模型纯线性交付，临时 Worker 隔离溢出与非仓库工具，跨模型纯英文紧凑 Wire DSL 零空回执通信。**

---

## 目录

- [1. 为什么需要这套框架](#1-为什么需要这套框架)
- [2. 整体拓扑架构](#2-整体拓扑架构)
- [3. 核心治理机制与高频冲刺实战模式](#3-核心治理机制与高频冲刺实战模式)
- [4. 模型间通信：双轨协议与紧凑 Wire DSL](#4-模型间通信双轨协议与紧凑-wire-dsl)
- [5. 快速开始（Quick Start）](#5-快速开始quick-start)
- [6. 目标项目推荐目录结构](#6-目标项目推荐目录结构)
- [7. 仓库文档、模板与可执行脚本索引](#7-仓库文档模板与可执行脚本索引)
- [8. 渐进采用、许可证与参考资料](#8-渐进采用许可证与参考资料)

---

## 1. 为什么需要这套框架

| 多智能体常见痛点 | 本框架的工程解法 |
| --- | --- |
| 主聊天窗口跑构建或排障导致卡死失联 | **主会话非阻塞异步委派 + 轻量只读直查 + 提问≠执行边界（疑问仅触发只读调查与权衡推荐）** |
| 多主控双头派单、或聊天记忆转述过期快照 | **三元主控单槽单派单 + 唯一可编辑 `[ACTIVE]` 表 + 目标工作树直验 `git rev-parse HEAD` / `git status --short`** |
| 外部协作者撞车、巨无霸工单、盲改外部分支或等 QA 干等 | **原子工单（`1 Task = 1 Issue = 1 Assignee` + `Closes #N`）+ “1 活跃 + 1 零冲突热备”流水线 + 提单者自修 + 外部分支零触碰与无损署名接管** |
| 能力错配、单点审队列堵塞或陷入 P2 吹毛求疵拉锯 | **模型能力三档路由 + 全员 1 对 1 并行独立协审 + P0/P1 唯一合入门禁（P2 顺延下个里程碑）+ 2 轮熔断升档/洁净泊车** |
| 内部工具词/路径泄漏至公网、或 CI 绿灯冒充发版可用 | **对外 100% 工具中立与隐私脱敏 + 标准化 QA 验收单 + 四阶段发布门禁（含逐设备真机回执与强制公开端点发版后回读）** |
| 多会话并发改同一目录、测试包覆盖正式 App、重构建拖垮本机 | **独占写锁 + 纯线性变基（`merges == 0`）+ Fail-Closed 非生产包名隔离 + `placement=remote_only local_fallback=deny`（双节点/NUMA/云 CI 回退）** |
| 寒暄客套触发唤醒风暴、Shell 拼接污染、`skipped` 冒充全绿 | **纯英文紧凑 Wire DSL（`T0/T1` 6 行快路径）+ 零空回执 + `--body-file` + 诚实测试计数 + Tier-0 CI 卫士** |

---

## 2. 整体拓扑架构

标准四层拓扑：**Human Owner ⇄ Front-Desk（可选异步入口）⇄ `00` Triad Controller（`00-Lead` / `00-Exec-Mgr` / `00-RO-Reviewer`）⇄ `01..0N` 固定模块槽位（模块三模型）& 临时受管 Worker**。

```mermaid
flowchart TD
    H["Human Owner（人类负责人）<br/>目标设定 · 风险裁决 · 批量/逐次合并与发布授权"]
    F["Front-Desk（前台总管 / Async Router）<br/>非阻塞接应 · 只读直查 · 紧急台架直派 · [REVOKE] 急停"]

    subgraph C00["00 · Triad Controller（支持 1/2 主控退化与多 Exec-Mgr 横向扩容）"]
        CL["00-Lead · 架构与托管门禁<br/>契约/文档 · 唯一 [ACTIVE] 表<br/>授权后 push / PR / CI / 线性合入"]
        CE["00-Exec-Mgr · 日常执行经理<br/>01..0N 唯一常规派单与预检<br/>向 Lead 提交 [MERGE_READY]"]
        CR["00-RO-Reviewer · 纯只读协审<br/>冻结 SHA 评审（冲刺可扇出协审池）<br/>零向 01..0N 派单 · 零写操作"]
    end

    subgraph EXEC["执行层：物理隔离工作树与人类协作者"]
        S1["01..0N · 固定模块槽位（模块三模型）<br/>Writer Lead（独占写锁）+ 只读快审 + 并行只读助手"]
        ET["Ephemeral Managed Workers（临时受管 Worker）<br/>并行溢出 · 跨模块借调 · 独立审查 · PoC · 非仓库工具/插件"]
        HD["人类开发者<br/>自有 IDE · 同一工单与 PR 门禁"]
    end

    CI["分层快速门禁 CI（Tier 0 卫士 · Tier 1 模块快检 · Tier 2 汇总门禁）"]
    GATE["GitHub 分支保护 + 必要人工审批"]
    MAIN["main 稳定主线（纯线性历史）"]

    H <-->|"Human Track：结论先行 / 决策卡"| F
    F <-->|"Wire DSL：架构 / 授权"| CL
    F -.->|"紧急台架 [Urgent-Bench] + 一行 FYI"| S1
    F -.->|"非仓库工具 / 只读巡检子代理"| ET
    CL <-->|"Wire DSL：[MERGE_READY]"| CE
    CL -.->|"独立审查 / 非仓库工具"| ET
    CE -->|"Wire DSL：[Handoff]（唯一常规派单人）"| S1
    CE -->|"Wire DSL：[Handoff]（overflow / PoC）"| ET
    S1 -->|"Wire DSL：[Receipt] / [Hold]"| CE
    ET -->|"Wire DSL：[Receipt] / [Hold]"| CE
    CL <-->|"Wire DSL：[Co-Review] (RO)"| CR
    CE <-->|"Wire DSL：[Co-Review] (RO)"| CR
    H -.->|"普通 IDE 模式可直连"| CL
    CL -->|"授权后 push / PR"| CI
    HD --> CI
    CI --> GATE
    CR -->|"裁决证据"| GATE
    CL -->|"绿灯汇总呈报"| F
    GATE --> MAIN
```

> **弹性伸缩**：单脚本只需单会话；小项目可省略前台并退化为 `1` 主控（`00-Lead`）或 `2` 主控（`00-Lead` + `00-RO-Reviewer`）；并发增长后平滑启用 `00-Exec-Mgr`（乃至多 `00-Exec-Mgr`）、模块三模型与临时受管 Worker。非仓库工具/插件由前台或 `00-Lead` 拉起独立临时 Worker，不进入 `00-Exec-Mgr` 上下文。

---

## 3. 核心治理机制与高频冲刺实战模式

本节为全局速览，各机制的完整规则与命令全部收口于对应权威规范文档（单一事实源，零多处重复抄录）：

- **三元主控、提问 vs. 执行边界与精益原则**（[CONTROLLER.md](docs/agents/CONTROLLER.md)、[FRONT_DESK.md](docs/agents/FRONT_DESK.md)、[docs/agents/README.md](docs/agents/README.md)）：
  - `00-Lead` 管架构/契约、唯一 `[ACTIVE]` 表与授权后的 GitHub 写操作；`00-Exec-Mgr` 作为 `01..0N` 唯一常规派单人交付 `[MERGE_READY]`；`00-RO-Reviewer` 保持严格只读（零派单、零二手转述）。
  - **提问 ≠ 执行授权 & 清晰自治梯度**：提问/假设仅触发只读调查并回报结论、证据、权衡与推荐；清晰内部修复、远端算力调度与无冲突预置高自治闭环，仅**产品方向权衡、外部协作者分支接管、正式对外发布**走人类负责人单次拍板门禁。
  - **模型能力三档路由与精益原则**：Tier A 锁定复杂并发/异步状态机、跨层架构与 `T2–T4` 终审只读门禁；Tier B 承担标准范围单模块实现与日常调度；Tier C 仅做只读检索与快筛；一切实现与协审只聚焦**功能正确、运行稳定、简洁可维护、零明文密钥入库**。
- **多协作者原子治理、1+1 热备流水线与外部分支红线**（[WORKFLOW.md](docs/standards/WORKFLOW.md)、[CONTRIBUTING.md](CONTRIBUTING.md)）：
  - **原子派单**：严格执行 `1 Task = 1 Independent Issue = 1 Assignee`（明确 `scope_allow`、验证命令与 `Closes #N`），严禁多人巨无霸工单；通过**薄契约先行 + 单文件级写锁隔离**维持“1 活跃编码 + 1 零冲突热备”流水线，无需空等前项真机 QA。
  - **外部分支红线与无损接管**：外部协作者提报问题默认“提单者自修”；未经负责人明确批准严禁对外部协作者分支执行 `push / rebase / force-push / 修改 / 合并`；获批接管走只读 `fetch` → 全新内部线性分支保留原作者 `Author` / `Co-authored-by` → 合入后礼貌致谢关旧 Draft。
- **全员 1 对 1 并行协审、P0/P1 门禁、僵死接管与振荡熔断**（[WORKFLOW.md](docs/standards/WORKFLOW.md)、[MODULE.md](docs/agents/MODULE.md)）：
  - 固定槽位严守 `write_lock=exclusive:<slot>` 与纯线性单父变基（`git rev-list --count --merges base..HEAD == 0`），严禁擅自 `stash/reset/clean` 未知脏文件；支持文件级不相交借调与原地保 WIP 僵死接管（`[Stall-Rescue]`）。
  - **全员 1 对 1 协审与 P0/P1 唯一门禁**：冲刺期由 `00-Lead` 将空闲审查能力动员为独立只读协审池按 **1 对 1 并行扇出**（`reviewer != author`）；合入门禁**仅拦截 P0/P1 级正确性与稳定性缺陷**（P2 建议顺延至下个里程碑工单，杜绝 P2 循环拉锯），并同步并行预置依赖任务与本地签名/校验脚本；连审 `>= 2` 轮阻塞或触及时间盒立即升档 Tier A 或洁净泊车。
- **四阶段发布门禁、100% 工具中立对外协作与在线轮换**（[WORKFLOW.md](docs/standards/WORKFLOW.md)、[WIRE_PROTOCOL.md](docs/standards/WIRE_PROTOCOL.md)）：
  - **四阶段发布门禁**：严格分离（1）主线代码合入 →（2）已签名候选包校验（commit/tree/SHA-256/证书四重一致）→（3）逐设备真机结构化回执（`version / main_sha40 / artifact_sha256 / device / verdict / T1..T4`，CI/合成测试绝不替代真机 QA）→（4）逐次人工硬审批正式发布 + **从公开下载与应用内更新端点强制独立回读**；内部 `main` 集成支持清单范围批量授权，随时可用 `[REVOKE]` 急停并支持有序在线会话轮换（`[Takeover]`）。
  - **100% 工具中立与标准化 QA 验收单**：公开 GitHub Issue、PR、评论、Release Notes 与团队看板严禁出现内部 AI 模型名、槽位 ID、编排命令、内网 IP/主机、本地路径或用户隐私；QA 验收单固化“测什么 / 回什么 / 直达产物 URL / SHA-256”，合成测试摘要显式标注不替代真机 QA。
- **分层门禁 CI、远端唯一重算力与零隐私诊断**（[HARNESS.md](docs/standards/HARNESS.md)）：
  - **可执行 Tier-0 自狗食**：自带零依赖 [scripts/check_tier0.py](scripts/check_tier0.py) 与 [.github/workflows/tier0-guard.yml](.github/workflows/tier0-guard.yml)，开箱校验线性历史、`git diff --check`、UTF-8 无 BOM / LF、相对链接与锚点、YAML 与密钥守卫。
  - **硬算力边界（`placement=remote_only local_fallback=deny`）**：原生/移动/Web 构建、批量测试、模拟器、压测、重试、WSL 与本机容器全部计为本机禁跑，一律交远端节点（NUMA 亲和性 + 无锁离线缓存复用 + 双节点零残留 `wrap-job`）；LAN SSH 不可用时无缝切远端 GitHub Actions / 云 CI（绝不静默回退本机）；本机仅留轻量协调、签名与 USB 真机台架。配合 Fail-Closed 非生产包名隔离与零隐私分段计时 + 剥离态二进制/堆栈交叉核验解决真机高难 ANR/延迟排障。

---

## 4. 模型间通信：双轨协议与紧凑 Wire DSL

完整语法与全套模板（`T0/T1` 6 行快路径、`[Handoff]`、`[Co-Review]`、`[Receipt]`、`[MERGE_READY]`、`[Urgent-Bench]` + `[BenchReceipt]` + 一行 FYI、`[Hold]`、`[Delta]`、`[Stall-Rescue]`、`[REVOKE]`、`[Takeover]`）均以 **[docs/standards/WIRE_PROTOCOL.md](docs/standards/WIRE_PROTOCOL.md)** 为唯一真源。

- **对人轨道（Human Track）**：结论先行 + 直观自然语言 + 看板与清晰决策选项。
- **对模型轨道（Wire Track）**：纯英文紧凑 `key=value` + 两空格缩进块，零寒暄零长散文；跨模型统一使用 `ref` / `base` / `head` / `tree` / `rollback` 键名与三态裁决 `PASS_BOUNDED | BLOCKING | INSUFFICIENT_EVIDENCE`。

| 消息类型 | 语义 | 是否唤醒对方 | 防风暴铁律 |
| --- | --- | --- | --- |
| **`handoff`** | 移交执行权、交付回执、`MERGE_READY`、`Hold`、`Stall-Rescue`、`REVOKE` | **唤醒** | 接单静默执行，仅状态跃迁时回报 |
| **`question`** | 阻塞询问或发起限时只读 `[Co-Review]` | **唤醒** | 仅回裁决、约束与实证 |
| **`status`** | 单向状态增量或 `[FYI][Urgent-Bench]` 一行抄送 | **绝不唤醒** | **单向知会，严禁索要或产生回复** |

> **三条传输铁律**：① **零空回执**（严禁发 `"Got it / Thanks / Ack"`）；② **CLI 自动化多行报文走无 BOM UTF-8 `--body-file` 阅后即删**（普通 IDE 模式直接粘贴即可）；③ **投递状态未知（`outcome_unknown`）先只读核验，严禁盲目重放写操作**。

精简示意（`T0/T1` 6 行快路径派单，完整 `T2–T4` 模板见 [WIRE_PROTOCOL.md](docs/standards/WIRE_PROTOCOL.md)）：

```text
[T-019][Handoff]
type=handoff risk=T1 dispatcher=00-Exec-Mgr slot=01
branch=fix/empty-state-copy base=1111111111111111111111111111111111111111
scope_allow=apps/web/src/components/EmptyState.tsx,apps/web/test/**
steps=fix empty-state copy; add unit test; enforce linear merges=0 and zero secrets
accept=npm --prefix apps/web test -- EmptyState -> failed=0 | output=Receipt|Hold
```

---

## 5. 快速开始（Quick Start）

### A. 新项目初始化或存量项目接入

在目标仓库打开 AI 会话，发送以下指令（先严格只读审计，获批精益裁剪方案后再实施）：

```text
请读取 AI 工程治理与多智能体通信模板：
https://github.com/LightningFlashEvE/AI-Engineering-Template

依次阅读 README.md、AGENTS.md、BOOTSTRAP.md 及 docs/standards/WIRE_PROTOCOL.md。
先以严格只读方式审计当前项目的目录结构、技术栈、模块耦合、Git 状态、现有测试命令与 CI 配置，
输出适合本项目规模的精益裁剪方案（反对过度设计）：
1. 推荐角色拓扑（是否需要前台、1/2/3 元主控配置、模型能力分层与模块槽位划分）；
2. 唯一可编辑 [ACTIVE] 账本位置、各槽位 scope_allow/scope_deny 与工作树隔离约定；
3. Tier 0/1/2 分层快速门禁 CI、纯线性历史与构建身份隔离落地方案；
4. 明确列出 AI 将生成的文件 vs. 需我手动批准的平台权限配置。
保留项目已有有效设施，不擅自做破坏性迁移。待我批准方案后再实施。
```

### B. 初始化会话与本地自检

- 规范落盘后，直接复制 [docs/agents/README.md](docs/agents/README.md) 中的紧凑英文初始化提示词启动 `00` 主控、`01..0N` 槽位与独立只读审查会话。
- 随时在本地运行 `python3 scripts/check_tier0.py`（零第三方依赖）秒级验证编码、LF、链接、锚点、YAML 与密钥守卫。
- 业务仓库建议在文档中注明参考的模板版本（如 `v0.5.0`），升级时对照 [CHANGELOG.md](CHANGELOG.md) 按需 cherry-pick。

---

## 6. 目标项目推荐目录结构

```text
Project/
├── AGENTS.md                   # 全局红线与导航入口（保持精简）
├── CONTRIBUTING.md             # 人类与 AI 统一协作规范
├── contracts/                  # 跨模块共享 API / Schema / 协议契约
├── docs/
│   ├── agents/                 # 前台、00 三元主控、01..0N 槽位、临时 Worker
│   ├── standards/              # 工作流、分层 CI 门禁、跨模型 Wire DSL
│   ├── adr/                    # 架构决策记录（ADR）
│   └── runbooks/               # 环境自检、远端构建卸荷与发布回滚手册
├── scripts/                    # Tier-0 校验脚本（如 check_tier0.py）与工作树助手
└── .github/                    # Issue Form (task.yml)、PR 模板与分层 CI 工作流
```

---

## 7. 仓库文档、模板与可执行脚本索引

| 文件 | 用途 |
| --- | --- |
| [README.en.md](README.en.md) | 完整英文版文档（Full-parity English README） |
| [LICENSE](LICENSE) | MIT 开源许可证 |
| [CHANGELOG.md](CHANGELOG.md) | 版本演进记录（`v0.1.0` → `v0.5.0`） |
| [AGENTS.md](AGENTS.md) | 根治理总纲与硬红线导航 |
| [BOOTSTRAP.md](BOOTSTRAP.md) | 新项目初始化与存量项目渐进裁剪指南 |
| [CONTRIBUTING.md](CONTRIBUTING.md) | 人类外部协作者与 AI 统一协作规范（含原子派单、外部分支红线与 QA 验收契约） |
| [docs/standards/WIRE_PROTOCOL.md](docs/standards/WIRE_PROTOCOL.md) | **双轨通信协议、三态防风暴、Wire DSL 报文全集、100% 工具中立对外脱敏与非盲重放规则** |
| [docs/standards/WORKFLOW.md](docs/standards/WORKFLOW.md) | 任务分级（`T0–T4`）、提问 vs. 执行边界、多协作者原子派单、1+1 热备流水线、外部分支无损接管、全员 1 对 1 协审、P0/P1 门禁、四阶段发布与独立回读 |
| [docs/standards/HARNESS.md](docs/standards/HARNESS.md) | 分层快速 CI、`placement=remote_only local_fallback=deny` 双节点/云 CI 卸荷、NUMA/无锁离线缓存、Fail-Closed 包名隔离与零隐私 ANR 诊断 |
| [docs/agents/README.md](docs/agents/README.md) | 四层拓扑总览、**模型能力三档路由矩阵**与紧凑英文会话初始化提示词 |
| [docs/agents/FRONT_DESK.md](docs/agents/FRONT_DESK.md) | 前台总管（非阻塞直查、紧急台架直派与 `[REVOKE]` 急停）模板 |
| [docs/agents/CONTROLLER.md](docs/agents/CONTROLLER.md) | `00` 三元主控、只读协审池扇出、批量授权边界与在线会话轮换 |
| [docs/agents/MODULE.md](docs/agents/MODULE.md) | `01..0N` 固定模块槽位与模块三模型协作模板 |
| [docs/agents/TEMPORARY.md](docs/agents/TEMPORARY.md) | 临时受管 Worker（溢出、借调、独立审查、PoC、非仓库工具）模板 |
| [.github/ISSUE_TEMPLATE/task.yml](.github/ISSUE_TEMPLATE/task.yml) | GitHub 结构化任务契约表单（Human Track 主源） |
| [.github/pull_request_template.md](.github/pull_request_template.md) | GitHub PR 审查与诚实测试证据模板（Human Track 主源） |
| [.github/workflows/tier0-guard.yml](.github/workflows/tier0-guard.yml) | 可执行 Tier-0 CI 工作流（线性历史、空白、链接/锚点、YAML 与密钥守卫） |
| [scripts/check_tier0.py](scripts/check_tier0.py) | 零第三方依赖 Tier-0 仓库体检脚本（本地与 CI 通用） |
| [docs/templates/PROJECT_PROFILE.md](docs/templates/PROJECT_PROFILE.md) | 目标项目配置画像模板 |
| [docs/templates/ADR.md](docs/templates/ADR.md) | 架构决策记录模板（含反过度设计权衡与契约兼容性） |
| [docs/templates/TASK.md](docs/templates/TASK.md) / [HANDOFF.md](docs/templates/HANDOFF.md) | 非 GitHub 场景纯文本任务卡与交付摘要清单 |

---

## 8. 渐进采用、许可证与参考资料

1. **阶段一（精益单主控起步）**：落盘单一事实源文档、`[ACTIVE]` 表、纯线性分支、`check_tier0.py` 与诚实测试计数。
2. **阶段二（分层 CI 与按需只读协审）**：接入 Tier 0/1/2 汇总门禁，对 `T2–T4` 启用冻结 SHA 只读协审与 Fail-Closed 构建身份校验。
3. **阶段三（三元主控与冲刺高并发）**：拆分 `00-Exec-Mgr`、按需启用前台路由、模块三模型、只读协审池扇出、跨模块借调与远端 `wrap-job` 卸荷。
4. **阶段四（数据做减法）**：持续跟踪端到端周期、Token 开销与合入后回归率，淘汰一切低价值仪式。

**参考资料**：[OpenAI Harness Engineering](https://openai.com/index/harness-engineering/) · [Git Worktree](https://git-scm.com/docs/git-worktree) · [GitHub Flow](https://docs.github.com/en/get-started/using-github/github-flow) · [GitHub Spec Kit](https://github.com/github/spec-kit) · [Claude Code Agent Teams](https://code.claude.com/docs/en/agent-teams)

本仓库采用 [MIT 许可证](./LICENSE) 开源，融合多模型并行工程实战经验沉淀为通用模板，并非上述厂商官方产品。

---

**主会话非阻塞，三元分层防撞车；账本真源零延迟，无损接管防振荡；精益务实反冗余，跨模通信零寒暄。**
