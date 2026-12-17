简体中文 | [English](./README.en.md)

# AI Engineering Template

> 面向个人开发者、小团队以及人类与多模型 AI 混合研发团队的通用软件工程治理与通信框架。

**版本：v0.3.0（三元主控架构、模块三模型、精益迭代与双语文档版）**

本仓库解决的不是“如何让单个 AI 一次多生成几百行代码”，而是如何让**人类负责人与多个异构 AI 智能体（Claude、Codex、Gemini、Qwen、子代理等）长期高效共维同一工程项目**：主会话永不阻塞、单槽单派单零撞车、跨模型沟通零寒暄零歧义、单表账本与本地 Git 真源零延迟对齐、模块三模型协同不抢写锁、精益迭代反对过度设计、合并与发布权始终受控。

适用于 Codex、Claude Code、Cursor、Antigravity 等具备代码与 Git 能力的 AI 工具及多智能体编排器，也完全兼容普通单机 IDE 与传统人工协作。

**一句话总结：人类定目标与终审授权，前台非阻塞接应、只读直查与紧急台架直派，`00` 三元主控（Lead / Exec-Mgr / RO-Reviewer）防双头零官僚，`01..0N` 独占写锁与模块三模型纯线性开发，临时受管 Worker 隔离并行与非仓库工具，跨模型纯英文紧凑 Wire DSL 零空回执通信。**

---

## 目录

- [1. 设计目标、核心工程支柱与精益迭代准则](#1-设计目标核心工程支柱与精益迭代准则)
- [2. 整体拓扑架构](#2-整体拓扑架构)
- [3. AI 与人类的操作边界](#3-ai-与人类的操作边界)
- [4. 角色拓扑：三元主控、模块三模型与临时受管 Worker](#4-角色拓扑三元主控模块三模型与临时受管-worker)
- [5. 防撞车、零延迟单一真源、槽位写锁与纯线性分支](#5-防撞车零延迟单一真源槽位写锁与纯线性分支)
- [6. 模型之间怎么沟通：双轨协议与紧凑 Wire DSL](#6-模型之间怎么沟通双轨协议与紧凑-wire-dsl)
- [7. 日常工作流与任务风险分级](#7-日常工作流与任务风险分级)
- [8. 文件结构与知识单一事实源](#8-文件结构与知识单一事实源)
- [9. 分层门禁 CI、工程质量与权限](#9-分层门禁-ci工程质量与权限)
- [10. 快速开始（Quick Start）](#10-快速开始quick-start)
- [11. 端到端完整协作示例](#11-端到端完整协作示例)
- [12. 仓库文档与模板索引](#12-仓库文档与模板索引)
- [13. 演进路线与项目状态](#13-演进路线与项目状态)

---

## 1. 设计目标、核心工程支柱与精益迭代准则

| 多智能体常见痛点 | 本体系的工程化解决方式 |
| --- | --- |
| 主聊天窗口跑构建或排障导致长时间卡死失联 | **主会话非阻塞异步委派 + 轻量状态只读直查** |
| 多个主控同时向同一模块派单、或聊天记忆二手转述过期状态 | **三元主控单槽单派单 + 唯一可编辑 `[ACTIVE]` 表 + 目标工作树直验 `git rev-parse HEAD` / `git status --short`** |
| 真机台架/应急排障卡在文档审批与账本改表流程上 | **紧急台架直派例外（`item + slot@HEAD`）+ 一行 FYI，操作者立即可执行** |
| 多个 AI 会话并发改同一目录或混入脏合并提交 | **槽位独占写锁（`write_lock=exclusive:<slot>`）+ 模块三模型读写分离 + 纯线性单父变基（`merges == 0`）** |
| 单人/小团队迭代期被重型安全加固仪式或过度设计拖垮 | **精益迭代准则：聚焦功能正确、稳定、简洁可维护与零明文密钥入库，明确拒绝官僚卡审与假想防御框架** |
| 模型间客套寒暄、长散文丢约束或循环礼貌回复风暴 | **双轨沟通协议：对人结论先行看板，对模型纯英文紧凑 Wire DSL + 零空回执** |
| AI 宣称“测试全绿”，实则关键用例全被 `skipped` | **测试诚实性铁律（`skipped` 绝不计入 `passed`）+ 分层按需快速门禁 CI** |
| Shell 命令行拼接多行消息导致转义注入或乱码 | **无 BOM UTF-8 临时文件投递（`--body-file`）+ 阅后即删** |

### 五大核心工程支柱

1. **三元主控与单槽防撞车（Triad 3-Controller & Anti-Collision）**
   将 `00` 层清晰拆分为 **`00-Lead`**（架构契约、唯一 `[ACTIVE]` 账本、授权后 push/PR/CI/线性合并）、**`00-Exec-Mgr`**（`01..0N` 日常拆单、验收与 `[MERGE_READY]` 交付）与 **`00-RO-Reviewer`**（纯只读协审与架构顾问，零派单广播、零二手状态转述）。小项目可退化为 1–2 主控，任务积压时可按互不重叠范围横向扩展多个 `00-Exec-Mgr`。
2. **零延迟单一真源与紧急台架直派（Zero-Lag Single Truth & Urgent Bypass）**
   跨会话归属看唯一可编辑 `[ACTIVE]` 表（仅里程碑更新），本地代码实况必须直跑 `git worktree list`、`git rev-parse HEAD` 与 `git status --short`；强时效真机台架/现场排障支持前台直派操作者立即执行并抄送一行 FYI，事后由 `00-Lead` 补记账本。
3. **模块三模型协同与临时受管 Worker（Module 3-Model & Ephemeral Workers）**
   固定模块槽位内严格保持单一独占写锁（`Writer Lead`），按需搭配只读的 `Fast Functional Co-Reviewer` 与 `Parallel Read-Only Helper`；并行溢出、独立只读审查、PoC 实验以及**非仓库工具/插件**一律交由隔离的临时受管 Worker。
4. **单人 / 小团队精益迭代与反过度设计（Lean Iteration & Anti-Overengineering）**
   一切实现与审查聚焦**功能正确性、运行稳定性、简洁可维护性与零明文密钥入库**；明确拒绝为假想威胁堆砌密封签名、重型防御框架或无意义的强制多轮卡审。
5. **双轨沟通、纯线性历史与分层快检 CI（Dual-Track Wire DSL, Linear Git & Tiered CI）**
   对人用清晰自然语言与决策卡，跨模型用纯英文紧凑 Wire DSL + 零空回执 + 无 BOM UTF-8 `--body-file`；所有任务分支保持纯线性单父历史（`merges == 0`），并配合“Tier 0 全局卫士 + Tier 1 模块快检 + Tier 2 汇总门禁”与诚实测试计数。

---

## 2. 整体拓扑架构

标准四层多智能体软件工程拓扑：**Human Owner ⇄ Front-Desk（`前台` / Async Router）⇄ `00` Triad Controller（`00-Lead` / `00-Exec-Mgr` / `00-RO-Reviewer`）⇄ `01..0N` Fixed Module Slots（3-Model Pattern）& Ephemeral Managed Workers**。

```mermaid
flowchart TD
    H["Human Owner（人类负责人）<br/>目标设定 · 风险裁决 · 最终合并与发布授权"]
    F["Front-Desk（前台总管 / Async Router）<br/>非阻塞接应 · 只读直查 · 事项看板 · 紧急台架直派"]

    subgraph C00["00 · Triad Controller（三元主控层 · 支持 1/2 退化与多 Exec-Mgr 横向扩容）"]
        CL["00-Lead · 架构与门禁主控<br/>契约/文档统筹 · 唯一 [ACTIVE] 账本<br/>授权后 push / PR / CI / 线性合入 / 回收"]
        CE["00-Exec-Mgr · 日常执行经理<br/>01..0N 常规派单 · 跟进验收<br/>提交 [MERGE_READY] 交付卡"]
        CR["00-RO-Reviewer · 纯只读协审<br/>冻结 SHA 限时评审 · 架构顾问<br/>零向 01..0N 派单 · 零写操作"]
    end

    subgraph EXEC["执行层：独立工作树与人类协作者"]
        S1["01..0N · 固定模块槽位（模块三模型）<br/>Writer Lead（独占写锁）+ 只读快审 + 并行只读助手"]
        ET["Ephemeral Managed Workers（临时受管 Worker）<br/>并行溢出 · 独立审查 · PoC · 非仓库工具/插件"]
        HD["人类开发者<br/>自有 IDE · 同一工单与 PR 规范"]
    end

    CI["分层快速门禁 CI<br/>Tier 0 线性/脱敏卫士 · Tier 1 模块快检 · Tier 2 汇总门禁"]
    GATE["GitHub 分支保护 + 必要人工审批授权"]
    MAIN["main 稳定主线（纯线性历史）"]

    H <-->|"Human Track：结论先行 / 决策卡"| F
    F <-->|"Wire DSL：架构 / 授权"| CL
    F -.->|"紧急台架直派 [Urgent-Bench]<br/>+ 一行 FYI 给 Exec-Mgr & Lead"| S1
    CL <-->|"Wire DSL：[MERGE_READY]"| CE
    CE -->|"Wire DSL：[Handoff] + 唯一派单人"| S1
    CE -->|"Wire DSL：[Handoff] + 隔离写锁"| ET
    S1 -->|"Wire DSL：[Receipt] / [Hold]"| CE
    ET -->|"Wire DSL：[Receipt] / [Hold]"| CE
    CL <-->|"Wire DSL：[Co-Review] (RO)"| CR
    CE <-->|"Wire DSL：[Co-Review] (RO)"| CR
    H -.->|"普通 IDE 模式可直连"| CL
    CL -->|"授权后 push / PR"| CI
    HD --> CI
    CI --> GATE
    CR -->|"裁决证据"| GATE
    CL -->|"汇总绿灯请求授权"| F
    GATE --> MAIN
```

> **按规模弹性伸缩**：本拓扑不是起步负担。单脚本只需单会话；小型 MVP 可省略前台并退化为单主控（`00-Lead`）或双主控（`00-Lead` + `00-RO-Reviewer`）；当并行任务增长时无缝启用 `00-Exec-Mgr`（乃至多个互不重叠范围的 `00-Exec-Mgr`）与模块三模型。

---

## 3. AI 与人类的操作边界

区分 **AI 自主执行、CI 自动化门禁、必须人类操作或明确授权** 三类边界，是保障工程安全与高流速的前提。

### 3.1 初始化与存量项目改造

| 操作事项 | AI 职责 | 人类负责人职责 |
| --- | --- | --- |
| 产品目标与架构边界 | 只读审计目录、依赖、Git 与现有测试，提出精益裁剪方案 | 确定业务优先级，批准目录与模块边界 |
| 生成治理规范与角色模板 | 按批准方案生成 `AGENTS.md`、三元主控与模块角色、契约目录与模板 | 审阅权限红线、受保护路径与脱敏要求 |
| 配置工作树与本地环境 | 在授权目录创建模块槽位工作树，验证确定性测试命令 | 提供硬件设备、凭据配置与沙箱环境权限 |
| 仓库保护与正式审批策略 | 输出分支保护、汇总 CI 门禁与 CODEOWNERS 建议配置 | 在托管平台拍板权限策略并完成高权限设置 |

### 3.2 日常研发交付

| 阶段动作 | 默认执行主体 | 关键约束说明 |
| --- | --- | --- |
| 提出目标、拍板高风险决策 | 人类负责人 | 聚焦“做什么”与风险取舍，无需手敲常规 Git 命令 |
| 状态查询与事项看板 | 前台总管（或直查子代理） | 只读直查秒回，**不发消息打扰 `00`–`0N`**，不在主会话跑构建 |
| 架构、契约、账本与 GitHub 门禁 | `00-Lead` | 维护唯一 `[ACTIVE]` 表；在负责人明确授权下执行 push/PR/线性合并与槽位回收 |
| 常规拆单、跟进与预检 | `00-Exec-Mgr` | 作为 `01..0N` 唯一常规派单人；验收通过后向 `00-Lead` 提交 `[MERGE_READY]` |
| 紧急真机台架 / 现场排障 | 前台直派指定操作者 | 单次直发 `item + slot@HEAD` + 抄送一行 FYI，操作者立即可执行无需等账本先改表 |
| 分支创建、编码、实测与提交 | `01..0N`（Writer Lead） / 临时 Worker | 独占写锁 + 纯线性单父历史（`merges == 0`），如实报告 `passed/failed/skipped` |
| 高风险只读协审与架构咨询 | `00-RO-Reviewer`（或槽位快审） | 严格只读、冻结 SHA、三态裁决；**零派单广播、不以假想安全威胁卡审** |
| 自动化构建与回归验证 | 分层快速门禁 CI | 按受影响模块触发快检，由统一汇总门禁上报必选状态 |
| 正式 PR 审批与合并 `main` | 符合规则的审批身份 / 获授权 `00-Lead` | **同账号多 AI 会话不构成 GitHub 独立人工审批**；合并须获明确授权 |
| 打正式 Tag、生产发布、固件刷写 | 获单独专项授权的执行者 | `T4` 级不可逆动作，必须具备回滚路径与人工逐次批准 |

### 3.3 普通 IDE 模式 vs. 多智能体编排模式

- **普通单机 IDE 模式**：本模板本身是纯文档与协议规范，无任何后台常驻依赖。人类在 IDE 中按角色打开少量工作树会话，复制粘贴紧凑 `[Handoff]`、`[Receipt]` 与 `[MERGE_READY]` 块即可丝滑运转。
- **多智能体编排模式**：在支持子代理、工作树与异步消息的编排平台中，前台与 `00` 三元主控通过无 BOM UTF-8 `--body-file` 自动投递 Wire DSL 报文，人类只需在主会话查看中文看板与拍板决策卡。

---

## 4. 角色拓扑：三元主控、模块三模型与临时受管 Worker

### 4.1 四层角色总览

| 层级 / 编号 | 角色名称 | 读写属性 | 核心职责与边界 |
| --- | --- | --- | --- |
| **入口层** | `前台` · Front-Desk | 只读直查 + 紧急直派 | 人类非阻塞对话入口、直查 Git/PR/CI 不打扰执行层、双轨翻译、紧急台架直派 |
| **`00-Lead`** | Lead / 架构与门禁主控 | 协调 / 授权下写 GitHub | 全局架构与 `contracts/` / `docs/`、唯一 `[ACTIVE]` 账本、授权后 push/PR/CI/线性合入与槽位回收 |
| **`00-Exec-Mgr`** | `01..0N` 日常执行经理 | 调度与本地只读验收 | 常规拆单与唯一派单人、跟进对齐、本地实测预检、向 `00-Lead` 交 `[MERGE_READY]`；**不碰非仓库工具与紧急锁槽** |
| **`00-RO-Reviewer`** | 纯只读协审与顾问 | **严格只读** | 应请核查冻结 SHA 与设计反例，输出三态裁决；**零向 `01..0N` 派单广播、零二手状态转述** |
| **`01..0N`** | 固定领域模块槽位 | 槽位独占写锁（三模型） | 例如 `01` 客户端、`02` 核心服务与 AI、`03` 硬件与固件、`04` 平台与工程（按项目裁剪） |
| **`Ephemeral`** | 临时受管 Worker | 隔离临时写锁或只读 | 并行溢出、一次性独立审查、沙箱 PoC、**非仓库工具/脚本/插件** |

### 4.2 模块三模型协作模式（Module 3-Model Pattern）

在单个固定模块槽位（`01..0N`）内部，始终坚守 **`write_lock=exclusive:<slot>`**，同时可按任务复杂度弹性组合最多 3 个互补角色：

1. **Writer Lead（唯一写者）**：独占槽位写锁，负责全部代码编辑、线性变基、测试执行与 `git commit`。
2. **Fast Functional Co-Reviewer（快速功能协审，严格只读）**：采用高响应速度模型对本地 diff/commit 做快速功能正确性、边界条件与回归核查，绝不写文件。
3. **Parallel Read-Only Auditor / Helper（并行只读审计/助手，严格只读）**：并行承担大仓检索、日志/调用链分析与契约比对，不抢写锁、不污染主写者上下文。

> 低风险 `T0/T1` 任务只用单一 Writer Lead 即可直出，绝不为了“凑齐三模型”徒增延迟与 Token。

### 4.3 弹性缩放与零臃肿重启恢复

- **向下退化**：小型项目可直接用 `1 个主控`（`00-Lead` 兼派单）或 `2 个主控`（`00-Lead` + `00-RO-Reviewer`）。
- **横向扩容**：多条业务线并行积压时，`00-Lead` 可增设多个 `00-Exec-Mgr`，分配**严格互不相交的 `item` 或模块集合**。
- **零官僚重启恢复**：废除冗长换班交接仪式。任何会话重启后只需 3 步：确认自身角色 → 直读 `git fetch origin` + `git worktree list` + 唯一 `[ACTIVE]` 表（精确提交与干净度在目标工作树跑 `git rev-parse HEAD` 与 `git status --short`）→ 核对在途授权是否漂移。

详见：[前台总管](docs/agents/FRONT_DESK.md)、[三元主控](docs/agents/CONTROLLER.md)、[固定模块槽位与三模型](docs/agents/MODULE.md)、[临时受管 Worker](docs/agents/TEMPORARY.md)、[初始化提示词指南](docs/agents/README.md)。

---

## 5. 防撞车、零延迟单一真源、槽位写锁与纯线性分支

### 5.1 防撞车与唯一可编辑 `[ACTIVE]` 账本

1. **每项 / 每槽位唯一在岗派单人**：常规 `01..0N` 任务由 `00-Exec-Mgr` 统一派单收口（离线或满载时由 `00-Lead` 显式接手）；同一槽位绝不双头派单。
2. **唯一可编辑 `[ACTIVE]` 账本**：在共享跟踪工单/看板顶部维护唯一一张可编辑表格（由 `00-Lead` 仅在里程碑更新，避免流水评论刷屏）：
   ```text
   item | slot@HEAD | dispatcher/executor | state | next_actor/action | source
   ```
3. **本地工作树零延迟真源**：定位槽位跑 `git worktree list`；凡涉及 `MERGE_READY`、交接或合并前的精确 `HEAD` 与干净度核验，必须在目标工作树内**直接执行 `git rev-parse HEAD` 与 `git status --short`**，严禁转述聊天历史中的二手状态。
4. **紧急台架直派例外**：真机 USB 刷写、实时日志抓包或应急现场排障时，前台向指定操作者单次直发 `[<id>][Urgent-Bench]`（锁定 `item + slot@HEAD`）并抄送 `00-Exec-Mgr` 与 `00-Lead` 一行 `[FYI][Urgent-Bench]`。**操作者立即执行，无需等待 `[ACTIVE]` 账本先改表**；`00-Exec-Mgr` 暂停触碰该槽位，`00-Lead` 事后补记接管与释放。

### 5.2 Worktree 物理隔离与纯线性分支

```text
<WORKTREE_ROOT>/
├── project-main/              # 只读参考主树或受控观测区：main
├── project-slot-01-client/    # 固定槽位 01（write_lock=exclusive:slot-01）：feat/offline-queue
├── project-slot-02-service/   # 固定槽位 02（write_lock=exclusive:slot-02）：fix/token-replay
├── project-ro-review/         # 只读协审沙箱（mode=read_only）：detached HEAD @ candidate SHA
└── project-ephemeral-t108/    # 临时受管 Worker（并行溢出 / PoC / 非仓库工具，用完销毁）
```

**关键 Git 铁律**：
1. **先验干净再动手**：切换或新建分支前必跑 `git rev-parse HEAD`、`git status --short` 与 `git worktree list`。发现未知未提交脏改动时**立即停手并上送 `[Hold]`**，严禁擅自 `git stash`、`git reset --hard` 或 `git clean -fd`。
2. **纯线性单父历史（Zero Merge Commits in Feature Branches）**：
   ```bash
   git fetch origin
   git switch -c feat/token-replay origin/main
   # 同步主线推进只允许线性变基，禁止在任务分支 git merge origin/main：
   git fetch origin && git rebase origin/main
   # 交付前硬校验（输出必须为 0）：
   git rev-list --count --merges origin/main..HEAD
   git diff --check origin/main..HEAD
   ```
3. **安全回收机制**：仅当确认 PR 已合入 `main`（Squash merge 须用 `gh pr view` 与树差异确认）且无未保存产物时，才回收任务分支与临时工作树；固定槽位目录受保护不可误删。

---

## 6. 模型之间怎么沟通：双轨协议与紧凑 Wire DSL

完整规范与全套可复制模板见 **[docs/standards/WIRE_PROTOCOL.md](docs/standards/WIRE_PROTOCOL.md)**。

### 6.1 双轨沟通原则（Dual-Track Communication）

- **对人类负责人（Human Track）**：**结论先行 + 直观自然语言 + 结构化表格/状态看板 + 明确待决策选项**。严禁把原始机器键值缩写直接丢给人类阅读。
- **对跨模型智能体（Wire Track：Claude / Codex / Gemini / Qwen / 子代理）**：**彻底废除寒暄客套与长散文**，统一采用**纯英文紧凑 `key=value` + 两空格缩进块工程 DSL（Wire Protocol）**，任何主流模型均可零歧义原生读写。

### 6.2 消息语义三态与零空回执纪律

| 消息类型 | 核心语义 | 是否唤醒对方 | 防风暴铁律 |
| --- | --- | --- | --- |
| **`handoff`** | 移交执行权（`[Handoff]`、`[Urgent-Bench]`、`[Receipt]`、`[MERGE_READY]`、`[Hold]`） | **唤醒** | 接单即静默开干，未完工且无阻塞前不回消息 |
| **`question`** | 阻塞询问（缺失契约裁决、限时只读 `[Co-Review]`） | **唤醒** | 仅回复裁决结论与实证，不寒暄不发散 |
| **`status`** | 单向状态增量记录或一行非阻塞 FYI | **绝不唤醒** | **单向知会，严禁索要或产生任何回复** |

> **零空回执铁律（Zero-Empty-Ack）**：跨智能体通道**严禁发送 `"Got it"`、`"Thanks"`、`"Acknowledged"`、`"Received"` 等空确认消息**，彻底消灭多 Agent 循环唤醒风暴。

### 6.3 核心 Wire DSL 报文速览

以下示例使用通用占位 SHA（如 `11111111...`）与示例槽位 `slot=12`：

#### (1) `[<id>][Handoff]` — 任务派发与硬护栏（`00-Exec-Mgr` → 模块槽位）

```text
[T-104][Handoff]
type=handoff
dispatcher=00-Exec-Mgr
slot=12
ref=issue-104
risk=T2
branch=feat/token-refresh-guard
base=1111111111111111111111111111111111111111
write_lock=exclusive:slot-12
scope_allow=services/auth/**,contracts/auth-v2.yaml,tests/auth/**
scope_deny=services/billing/**,infra/prod/**,.github/workflows/**
guards:
  - verify clean worktree via git rev-parse HEAD && git status --short; never stash/reset/clean unknown dirty files
  - pure linear history: git rev-list --count --merges base..HEAD == 0
  - skipped tests do NOT count as passed; keep implementation lean; zero plaintext secrets/PII/host-IPs
steps:
  - implement replay guard per contracts/auth-v2.yaml#L45-L82
  - add concurrent replay and clock-skew unit tests
accept:
  - cmd: npm --prefix services/auth run lint -> exit 0
  - cmd: npm --prefix services/auth test -- --runInBand -> failed=0
  - cmd: git diff --check 1111111111111111111111111111111111111111..HEAD -> exit 0
output=Receipt | Hold
```

#### (2) `[<id>][Co-Review]` — 高风险限时只读协审（→ `00-RO-Reviewer`）

```text
[T-104][Co-Review]
type=question
role=ro_reviewer
mode=read_only
slot=12
window=10m
ref=issue-104 PR#48
base=1111111111111111111111111111111111111111
prev=2222222222222222222222222222222222222222
candidate=3333333333333333333333333333333333333333
tree=4444444444444444444444444444444444444444
local_checks:
  - services/auth lint: exit 0
  - services/auth unit: passed=24 failed=0 skipped=1 (optional_hsm)
closure:
  - resolved concurrent refresh race flagged on prev=22222222 via atomic CAS rotation
review=CAS atomicity, v1 client backward compatibility, lean maintainability, zero plaintext secrets
diff=git diff 1111111111111111111111111111111111111111..3333333333333333333333333333333333333333
integrity=worktree_clean,merges=0,scope_within_allowlist,desensitized=true
output=PASS_BOUNDED|BLOCKING|INSUFFICIENT_EVIDENCE + findings + evidence
```

#### (3) `[<id>][Receipt]` — 模块完工回执（模块槽位 → `00-Exec-Mgr`）

```text
[T-104][Receipt]
type=handoff
slot=12
ref=issue-104 PR#48
status=ready_for_review
branch=feat/token-refresh-guard
base=1111111111111111111111111111111111111111
head=3333333333333333333333333333333333333333
tree=4444444444444444444444444444444444444444
merges=0
worktree_clean=true
files_changed=4
checks:
  - npm --prefix services/auth run lint -> exit 0
  - npm --prefix services/auth test -- --runInBand -> passed=24 failed=0 skipped=1 (skipped_not_counted_as_pass)
unverified:
  - physical HSM PKCS#11 signing skipped locally; requires staging hardware runner
rollback:
  - stateless check; git revert 3333333333333333333333333333333333333333 restores v1 flow
next=exec_mgr_precheck_and_submit_merge_ready
```

#### (4) `[<id>][MERGE_READY]` — 合入就绪交付卡（`00-Exec-Mgr` → `00-Lead`）

```text
[T-104][MERGE_READY]
type=handoff
from=00-Exec-Mgr
to=00-Lead
ref=issue-104 PR#48
slot=12
branch=feat/token-refresh-guard
base=1111111111111111111111111111111111111111
head=3333333333333333333333333333333333333333
tree=4444444444444444444444444444444444444444
merges=0
worktree_clean=true
targeted_tests:
  - npm --prefix services/auth run lint -> exit 0
  - npm --prefix services/auth test -- --runInBand -> passed=24 failed=0 skipped=1
reviewer_verdict=PASS_BOUNDED (00-RO-Reviewer @ 33333333)
rollback=git revert 3333333333333333333333333333333333333333 (base=11111111)
next=verify_tree_then_authorized_push_pr_ci_linear_merge_and_update_active_ledger
```

#### (5) `[<id>][Urgent-Bench]` 一行 FYI — 紧急台架直派抄送（前台 → `00-Exec-Mgr` & `00-Lead`）

```text
[FYI][Urgent-Bench] type=status ref=issue-209 slot=03 head=66666666 operator=03-device action=usb_flash_and_boot_log exec_mgr=PAUSE_SLOT_03 lead=BACKFILL_ACTIVE_LEDGER_TAKEOVER_AND_RELEASE
```

> 完整 `[<id>][Urgent-Bench]` 直派报文、`[<id>][Hold]` 与 `[<id>][Delta]` 模板见 [docs/standards/WIRE_PROTOCOL.md](docs/standards/WIRE_PROTOCOL.md)。

### 6.4 传输安全与脱敏铁律

1. **多行报文强制走无 BOM UTF-8 临时文件（`--body-file`）**：所有跨模型多行报文一律写入系统临时目录下的 **UTF-8 without BOM** 文件，通过 `--body-file` / `--text-file` 传入并在投递后**立即删除（阅后即删）**；严禁在 Shell 双引号或反引号中内联拼接，杜绝 `$(...)` 命令求值注入与乱码。
2. **零明文密钥与零隐私红线**：跨模型载荷、共享 `[ACTIVE]` 账本与仓库文档严禁包含任何真实密钥、Token、生产用户隐私（PII）、真实设备号、内网 IP、完整内部会话 UUID 或个人本地绝对路径。

---

## 7. 日常工作流与任务风险分级

### 精益迭代与角色协同闭环

- **精益工程铁律**：所有角色聚焦**功能正确性、运行稳定性、简洁可维护性与零明文密钥入库**；单人/小团队迭代期拒绝沉重官僚仪式、假想安全加固与过度设计。
- **前台总管**：接应人类目标 → 秒回轻量只读查询（直查 Git/PR/CI 不打扰执行层）→ 将架构/授权事项转交 `00-Lead`、常规执行事项交 `00-Exec-Mgr`、紧急真机台架直派操作者并抄送一行 FYI → 将待拍板决策卡呈报人类。
- **`00` 三元主控**：`00-Lead` 管架构契约、唯一 `[ACTIVE]` 表与授权后的 push/PR/线性合并；`00-Exec-Mgr` 负责 `01..0N` 唯一派单与预检并提交 `[MERGE_READY]`；`00-RO-Reviewer` 应请只读审查高风险冻结 SHA（零派单、零写操作）。
- **`01..0N` 槽位 / 临时受管 Worker**：静默接单 → 直验 `git rev-parse HEAD` & `git status --short` → 纯线性开发实测（按需启用槽位内快审/只读助手，写锁始终由 Writer Lead 独占）→ 回传 `[Receipt]`（遇阻立停报 `[Hold]`）→ 合入后安全清理。

### 任务风险分级（`T0–T4`）

| 级别 | 典型场景 | 最低治理与审查要求 |
| --- | --- | --- |
| **T0** | 文案、样式微调、极低风险局部小修 | 明确路径范围、针对性快检、遵守主线分支保护 |
| **T1** | 普通单模块功能或常规 Bug 修复 | 任务卡、独立分支、模块实跑测试（`skipped` 不计通过）、PR（无需强制双签等待） |
| **T2** | 复杂模块特性、核心状态机重构 | 规格说明、纯线性历史、槽位快速功能协审或 `00-RO-Reviewer` 只读协审 |
| **T3** | 跨模块协议变化、公共契约演进 | `00-Lead` 契约先行、`00-Exec-Mgr` 统筹实现与跨模块测试、`00-RO-Reviewer` 协审与合并顺序控制 |
| **T4** | 生产部署、数据库迁移、固件发布、鉴权核心 | 人工专项授权、只读协审、已验证回滚预案、真实/预发环境验收 |

详见 [WORKFLOW.md](docs/standards/WORKFLOW.md)、[TASK.md](docs/templates/TASK.md)、[HANDOFF.md](docs/templates/HANDOFF.md)。

---

## 8. 文件结构与知识单一事实源

目标业务项目接入本规范后的推荐结构示例（按需裁剪，非强制搬迁模板）：

```text
Project/
├── README.md
├── AGENTS.md                   # 全局红线与导航入口（保持精简）
├── CONTRIBUTING.md             # 人类与 AI 统一贡献规则
├── apps/                       # 客户端或前端应用
├── services/                   # 后端或 AI 服务模块
├── contracts/                  # 跨模块共享 API / Schema / 协议契约
├── docs/
│   ├── agents/                 # 前台、00 三元主控、01..0N 模块槽位、临时受管 Worker
│   ├── architecture/           # 架构拓扑、模块依赖方向、核心数据流
│   ├── standards/              # 工作流、分层门禁 CI、跨模型 Wire DSL 协议
│   ├── adr/                    # 架构决策记录（ADR）
│   └── runbooks/               # 环境自检、迁移、发布与回滚手册
├── scripts/                    # 确定性门禁检查与并行工作树辅助脚本
└── .github/                    # Issue/PR 模板与分层快速门禁 Workflows
```

**单一事实源原则**：全局规则放根 `AGENTS.md`（仅导航与硬红线），模块构建与测试放模块 `AGENTS.md`，跨模块接口放 `contracts/`，跨会话任务归属放唯一 `[ACTIVE]` 表，本地分支实况直跑 `git rev-parse HEAD` / `git status --short`，绝不在多处复制同一份事实。

---

## 9. 分层门禁 CI、工程质量与权限

Harness Engineering 要求把关键工程纪律落实为**轻量、高速、确定性的自动化门禁与权限边界**（而非厚重的官僚仪式）：

| 维度 | 可执行工程约束 |
| --- | --- |
| **Tier 0 全局卫士（< 30s）** | 校验 `merges == 0` 纯线性历史、`git diff --check`、明文密钥/隐私词扫描、相对链接与路径越界拦截 |
| **Tier 1 模块快速路径** | 基于变更图谱仅跑受影响模块及其契约下游的 lint / typecheck / unit 测试，极速反馈 |
| **Tier 2 统一汇总门禁** | 常驻 `ci-gate` 汇总所有受影响 Tier 1 结果作为唯一必选分支保护检查，杜绝路径过滤导致 PR 永久悬挂 |
| **测试诚实性** | 强制拆分 `passed / failed / skipped`，严禁把 `skipped` 计入通过；核心用例跳过判定 `INSUFFICIENT_EVIDENCE` |
| **并行资源与构建隔离** | 多槽位并发测试隔离端口、数据库文件与硬件句柄；重型构建可卸荷到隔离远端构建机并自动清理 |
| **真实权限隔离** | 文档与 Wire DSL 不是安全沙箱；主线保护、密钥隔离与独立审批必须由托管平台与系统权限强制执行 |

详见 [HARNESS.md](docs/standards/HARNESS.md) 与 [CONTRIBUTING.md](CONTRIBUTING.md)。

---

## 10. 快速开始（Quick Start）

### A. 新项目初始化或存量项目接入

打开目标项目的 AI 会话，发送以下指令（先只读审计出精益裁剪方案，获批后再动手）：

```text
请读取 AI 工程治理与多智能体通信模板：
https://github.com/LightningFlashEvE/AI-Engineering-Template

依次阅读 README.md、AGENTS.md、BOOTSTRAP.md 及 docs/standards/WIRE_PROTOCOL.md。
先以严格只读方式审计当前项目的目录结构、技术栈、模块耦合、Git 状态、
现有测试命令与 CI 配置，输出适合本项目规模的精益裁剪方案（反对过度设计）：
1. 推荐采用的角色拓扑（是否需要前台、1/2/3 元主控配置、模块槽位与模块三模型策略）；
2. 唯一可编辑 [ACTIVE] 账本位置、各槽位 scope_allow/scope_deny 与工作树隔离约定；
3. 分层快速门禁 CI 与纯线性历史落地方案；
4. 明确列出哪些文件将由 AI 生成、哪些权限设置需我手动批准或配置。
保留项目已有有效设施，不擅自做破坏性迁移。待我批准方案后再实施。
```

### B. 初始化三元主控与模块槽位会话

项目规范生成后，按 [docs/agents/README.md](docs/agents/README.md) 中的标准提示词初始化 `00-Lead`、`00-Exec-Mgr`、`00-RO-Reviewer` 及 `01..0N` 槽位会话（小项目按需缩减为 1–2 主控）。

### C. 作为上游规范库持续跟进

业务仓库应维护裁剪后的自身规范，并在文档中记录所参考的本模板版本（如 `v0.3.0`）或 Commit SHA；升级规范时通过差异审阅与 PR 按需引入，变更历史见 [CHANGELOG.md](CHANGELOG.md)。

---

## 11. 端到端完整协作示例

假设一个多模块产品需要“升级鉴权刷新令牌防重放契约，并同步更新服务端与客户端”（`T3` 跨模块任务）：

| 步骤 | 执行角色 | 通信轨道与实际动作 |
| --- | --- | --- |
| 1 | **人类负责人** | 在主会话告知前台：“升级刷新令牌防重放机制，保持旧版客户端 7 天兼容期。” |
| 2 | **前台总管** | 秒建跟踪事项、不阻塞主对话；通过无 BOM UTF-8 `--body-file` 向 `00-Lead` 发送 `handoff` 协调契约与任务排期。 |
| 3 | **`00-Lead` & `00-Exec-Mgr`** | `00-Lead` 定稿 `contracts/auth-v2.yaml` 并更新唯一 `[ACTIVE]` 表；`00-Exec-Mgr` 作为唯一派单人向槽位 `02`（服务端）签发 `[Handoff]`。 |
| 4 | **`02` 服务端槽位（三模型）** | Writer Lead 静默接单（不发 `"Got it"`），直验 `git rev-parse HEAD` & `git status --short`，纯线性开发实测；槽位内 Fast Co-Reviewer 快速复核边界条件，提交本地提交并向 `00-Exec-Mgr` 回传 `[Receipt]`（`passed=24 failed=0 skipped=1`）。 |
| 5 | **`00-RO-Reviewer` 只读协审** | `00-Exec-Mgr` 发起 `[Co-Review]`（`window=10m`）；`00-RO-Reviewer` 只读核验冻结 `candidate` 与 `tree` SHA，聚焦正确性、兼容性与零明文密钥，返回 `PASS_BOUNDED`。 |
| 6 | **`00-Exec-Mgr` → `00-Lead`** | `00-Exec-Mgr` 亲验槽位状态无误后提交单张紧凑 `[MERGE_READY]` 卡给 `00-Lead`。 |
| 7 | **`00-Lead` + 分层 CI + 人类批准** | `00-Lead` 核验一次 `tree`，在授权下 push 并开 PR#48；分层 CI 绿灯后，前台向人类呈报三行结论摘要与决策选项；人类批准合入。 |
| 8 | **合入、回收与续接** | `00-Lead` 线性合入 PR#48、更新 `[ACTIVE]` 表；槽位 `02` 清理分支待命，`00-Exec-Mgr` 基于最新 `main` 解锁派发槽位 `01` 客户端适配。（期间若硬件台架出现紧急刷机排障，前台可直派操作者立即执行并抄送一行 FYI，与本主线零互踩。） |

---

## 12. 仓库文档与模板索引

| 文件 | 用途 |
| --- | --- |
| [README.en.md](README.en.md) | 完整英文版文档（Idiomatic English README，与本文件完全对齐） |
| [CHANGELOG.md](CHANGELOG.md) | 版本演进与变更日志（`v0.1.0` → `v0.3.0`） |
| [AGENTS.md](AGENTS.md) | 根治理总纲、三元主控、精益反过度设计红线与全局导航 |
| [BOOTSTRAP.md](BOOTSTRAP.md) | 新项目初始化与存量项目渐进裁剪指南 |
| [CONTRIBUTING.md](CONTRIBUTING.md) | 人类合作者与 AI 统一协作规范 |
| [docs/standards/WIRE_PROTOCOL.md](docs/standards/WIRE_PROTOCOL.md) | **模型间双轨通信协议、三态防风暴纪律与 Wire DSL 报文模板全集（含 `MERGE_READY` 与紧急台架 FYI）** |
| [docs/standards/WORKFLOW.md](docs/standards/WORKFLOW.md) | 精益迭代准则、任务分级（`T0–T4`）、三元防撞车调度与纯线性 Git 工作流 |
| [docs/standards/HARNESS.md](docs/standards/HARNESS.md) | 分层按需快速门禁 CI、多工作树资源隔离与可执行工程约束 |
| [docs/agents/README.md](docs/agents/README.md) | 四层角色拓扑总览与三元主控/模块槽位初始化提示词 |
| [docs/agents/FRONT_DESK.md](docs/agents/FRONT_DESK.md) | 前台总管（非阻塞路由、只读直查与紧急台架直派）角色模板 |
| [docs/agents/CONTROLLER.md](docs/agents/CONTROLLER.md) | `00` 三元主控（`00-Lead` / `00-Exec-Mgr` / `00-RO-Reviewer`）架构与弹性伸缩 |
| [docs/agents/MODULE.md](docs/agents/MODULE.md) | `01..0N` 固定领域模块槽位与模块三模型协作模板 |
| [docs/agents/TEMPORARY.md](docs/agents/TEMPORARY.md) | 临时受管 Worker（并行溢出、独立审查、PoC、非仓库工具/插件）模板 |
| [docs/templates/PROJECT_PROFILE.md](docs/templates/PROJECT_PROFILE.md) | 目标项目配置画像模板 |
| [docs/templates/TASK.md](docs/templates/TASK.md) | 双轨任务契约卡模板（Human Track + `[Handoff]`） |
| [docs/templates/HANDOFF.md](docs/templates/HANDOFF.md) | 交付报告模板（Human Track + `[Receipt]` + `[MERGE_READY]`） |
| [docs/templates/ADR.md](docs/templates/ADR.md) | 架构决策记录（ADR）模板 |
| [.github/ISSUE_TEMPLATE/task.yml](.github/ISSUE_TEMPLATE/task.yml) | GitHub 结构化任务工单表单（Issue Form） |
| [.github/pull_request_template.md](.github/pull_request_template.md) | GitHub PR 审查与诚实测试证据模板 |
| [.github/workflows/tier0-guard.yml](.github/workflows/tier0-guard.yml) | Tier-0 自动化卫士 CI 工作流（线性历史、空白检查、链接/锚点、YAML 与密钥守卫） |
| [scripts/check_tier0.py](scripts/check_tier0.py) | 零依赖 Tier-0 仓库体检脚本（本地与 CI 通用） |
| [LICENSE](LICENSE) | MIT 开源许可证 |

---

## 13. 演进路线与项目状态

推荐分四阶段按需采用，始终坚持精益务实、先跑通再加码：

1. **阶段一（单主控精益起步）**：统一文档单一事实源、唯一 `[ACTIVE]` 账本、纯线性任务分支与诚实测试计数，单主控即可低摩擦跑通日常交付。
2. **阶段二（门禁与只读协审）**：落地 Tier 0/1/2 分层快速门禁 CI，并在 `T2–T4` 变更按需引入 `00-RO-Reviewer` 锁定冻结 SHA 独立核查。
3. **阶段三（三元主控与模块三模型提速）**：拆出 `00-Exec-Mgr` 专职日常派单与 `[MERGE_READY]` 预检，按需启用前台非阻塞路由、模块三模型协同、临时受管 Worker 与紧急台架零延迟直派。
4. **阶段四（横向扩容与数据做减法）**：多线并进时按互不重叠范围扩展多个 `00-Exec-Mgr`，持续度量交付周期、端到端总 Token 与回归率，淘汰一切低价值仪式。

当前 `v0.3.0` 提供与具体编排厂商解耦的工程治理规范、三元主控与模块三模型角色模板、跨模型 Wire DSL 协议及中英双语文档；具体的 CI 脚本、分支保护配置与编排器绑定由各业务仓库按技术栈落地。

### 参考资料

- [OpenAI Harness Engineering](https://openai.com/index/harness-engineering/)
- [Git Worktree 官方文档](https://git-scm.com/docs/git-worktree)
- [GitHub Flow](https://docs.github.com/en/get-started/using-github/github-flow)
- [GitHub Spec Kit](https://github.com/github/spec-kit)
- [Claude Code Agent Teams](https://code.claude.com/docs/en/agent-teams)

本仓库融合上述工程思想与多模型并行实战经验沉淀为通用开源治理模板，并非上述厂商的官方产品。

---

**主会话非阻塞，三元控防撞车；账本真源零延迟，模块三模锁独占；精益务实反冗余，跨模通信零寒暄。**
