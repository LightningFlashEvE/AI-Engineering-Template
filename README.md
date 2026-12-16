# AI Engineering Template

> 面向个人开发者、小团队以及人类与多模型 AI 混合研发团队的通用软件工程治理与通信框架。

**版本：v0.2.0（多智能体四层拓扑与紧凑 Wire DSL 通信规范版）**

本仓库解决的不是“如何让单个 AI 一次多生成几百行代码”，而是如何让**人类负责人与多个异构 AI 智能体（Claude、Codex、Gemini、子代理等）长期共同维护同一工程项目**：主会话不阻塞、代码不互踩、跨模型沟通零寒暄零歧义、异构对抗审查有实证、门禁高速可靠、合并与发布权始终受控。

适用于 Codex、Claude Code、Cursor、Antigravity 等具备代码与 Git 能力的 AI 工具及多智能体编排器，也完全兼容普通单机 IDE 与传统人工协作。

**一句话总结：人类定目标与终审授权，前台非阻塞接应与只读直查，`00` 双主控调度与异构只读对抗协审，`01..0N` 槽位独占写锁与纯线性开发，分层快速 CI 实证，跨模型纯英文紧凑 Wire DSL 零空回执通信。**

---

## 目录

- [1. 设计目标与四大核心工程支柱](#1-设计目标与四大核心工程支柱)
- [2. 整体拓扑架构](#2-整体拓扑架构)
- [3. AI 与人类的操作边界](#3-ai-与人类的操作边界)
- [4. 角色拓扑与会话职责](#4-角色拓扑与会话职责)
- [5. 槽位写锁、Worktree 与纯线性分支](#5-槽位写锁worktree-与纯线性分支)
- [6. 模型之间怎么沟通：双轨协议与紧凑 Wire DSL](#6-模型之间怎么沟通双轨协议与紧凑-wire-dsl)
- [7. 日常工作流与任务分级](#7-日常工作流与任务分级)
- [8. 文件结构与知识单一事实源](#8-文件结构与知识单一事实源)
- [9. 分层门禁 CI、工程质量与权限](#9-分层门禁-ci工程质量与权限)
- [10. 快速开始（Quick Start）](#10-快速开始quick-start)
- [11. 端到端完整协作示例](#11-端到端完整协作示例)
- [12. 仓库文档与模板索引](#12-仓库文档与模板索引)
- [13. 演进路线与项目状态](#13-演进路线与项目状态)

---

## 1. 设计目标与四大核心工程支柱

| 多智能体常见痛点 | 本体系的工程化解决方式 |
| --- | --- |
| 主聊天窗口跑构建/改代码导致长时间卡死失联 | **主会话非阻塞异步委派 + 轻量状态只读直查** |
| 多个 AI 会话并发改同一目录或混入脏合并提交 | **槽位独占写锁（`write_lock`）+ 纯线性单父变基（`merges == 0`）** |
| 单一模型自写自审、同源盲区放过隐蔽缺陷 | **`00` 异构双模型对抗协审（冻结 SHA + 限时三态裁决）** |
| 模型间客套寒暄、长散文丢约束或循环礼貌回复 | **双轨沟通协议：对人结论先行看板，对模型纯英文紧凑 Wire DSL + 零空回执** |
| AI 宣称“测试全绿”，实则关键用例全被 `skipped` | **测试诚实性铁律（`skipped` 绝不计入 `passed`）+ 分层快速门禁 CI** |
| Shell 命令行拼接多行消息导致转义注入或中文乱码 | **无 BOM UTF-8 临时文件投递（`--body-file`）+ 阅后即删** |
| 更换 AI 工具或会话上下文爆炸后丢失项目记忆 | **厂商无关的版本库文档、接口契约与工单持久化单一事实源** |

### 四大核心工程支柱

1. **主会话非阻塞与只读直查（Main-Chat Non-Blocking & Direct Read-Only Inspection）**
   人类对话入口（前台或主会话）绝不直接克隆代码库或阻塞执行重型编译；PR 状态、CI 结果、事项进度等轻量查询通过只读命令秒级直查回复，代码修改与深度排障一律异步派发至独立工作树。
2. **槽位独占写锁与纯线性历史（Slot Write-Locks & Pure Linear History）**
   同一工作树同一时刻最多一个写入主体；任务分支严禁混入 `git merge` 双父提交，统一基于目标 `base` SHA 纯线性变基（`git rev-list --merges <base>..HEAD == 0`），确保每一次差异审计干净可复现。
3. **异构对抗式双模型交叉审查（Adversarial Co-Review）**
   中高风险变更（`T2–T4`）由独立于执行者的异构只读协审模型（`00-CoReview`），在限时窗口（如 `window=10m`）内锁定冻结 `candidate` 与 `tree` SHA 进行挑刺挑战，输出确定性三态裁决：`PASS_BOUNDED | BLOCKING | INSUFFICIENT_EVIDENCE`。
4. **分层按需快速门禁 CI（Tiered Module Fast-Path CI）**
   通过“全局 30 秒卫士 + 受影响模块快速路径 + 永不悬挂的统一汇总门禁”兼顾高并发迭代速度与主线确定性，严格拒绝将 `skipped` 测试冒充通过。

---

## 2. 整体拓扑架构

标准四层多智能体软件工程拓扑：**Human Owner ⇄ Front-Desk Chief-of-Staff（`前台` / Async Router）⇄ `00` Dual-Controller（Active Dispatcher + Read-Only Adversarial Co-Reviewer）⇄ `01..0N` Scoped Domain Slots & Ephemeral Task Worktrees**。

```mermaid
flowchart TD
    H["Human Owner（人类负责人）<br/>目标设定 · 风险裁决 · 最终合并与发布授权"]
    F["Front-Desk Chief-of-Staff（前台总管 / Async Router）<br/>非阻塞接应 · 只读直查 · 事项看板 · 双轨协议转换"]

    subgraph C00["00 · Dual-Controller（异构双主控层）"]
        CP["00-Primary · 主调度主控<br/>架构拆解 · 契约协调 · 签发 Handoff · 合并顺序"]
        CR["00-CoReview · 只读对抗协审<br/>异构模型 · 冻结 SHA · 限时挑战<br/>PASS_BOUNDED | BLOCKING | INSUFFICIENT_EVIDENCE"]
    end

    subgraph EXEC["执行层：独立工作树与人类协作者"]
        S1["01..0N · 固定领域模块槽位<br/>独占写锁 · 串行复用 Worktree"]
        ET["Ephemeral Worktrees · 临时任务工作树<br/>并行特性 · 专项排障 · 沙箱实验"]
        HD["人类开发者<br/>自有 IDE · 同一工单与 PR 规范"]
    end

    CI["分层快速门禁 CI<br/>Tier 0 线性/脱敏卫士 · Tier 1 模块快检 · Tier 2 汇总门禁"]
    GATE["GitHub 分支保护 + 必要人工审批授权"]
    MAIN["main 稳定主线（纯线性历史）"]

    H <-->|"Human Track：结论先行 / 决策卡"| F
    F <-->|"Wire DSL：handoff / question / status"| CP
    CP -->|"Wire DSL：[Handoff] + write_lock"| S1
    CP -->|"Wire DSL：[Handoff] + write_lock"| ET
    H -.->|"普通 IDE 模式可直连"| CP
    S1 -->|"Wire DSL：[Receipt] / [Hold]"| CP
    ET -->|"Wire DSL：[Receipt] / [Hold]"| CP
    CP <-->|"Wire DSL：[Co-Review] (window=10m)"| CR
    S1 --> CI
    ET --> CI
    HD --> CI
    CI --> GATE
    CR -->|"裁决证据"| GATE
    CP -->|"汇总请求授权"| F
    GATE --> MAIN
```

> **按规模弹性伸缩**：这套四层拓扑不是强制起步负担。个人脚本可用单会话；小型 MVP 可省略“前台”由人类直连单主控；当多模块高并发协作出现沟通与审查瓶颈时，再无缝开启前台异步路由与 `00` 异构双主控对抗协审。

---

## 3. AI 与人类的操作边界

区分 **AI 自主执行、CI/自动化系统执行、必须人类操作或明确授权** 三类边界，是保障工程安全的前提。

### 3.1 初始化与存量项目改造

| 操作事项 | AI 职责 | 人类负责人职责 |
| --- | --- | --- |
| 产品目标与架构边界 | 只读审计目录、依赖、Git 与现有测试，提出裁剪方案 | 确定业务优先级，批准目录与模块边界 |
| 生成治理规范与角色模板 | 按批准方案生成 `AGENTS.md`、角色定义、契约目录与工单模板 | 审阅权限红线、受保护路径与脱敏要求 |
| 配置工作树与本地环境 | 在授权目录创建模块槽位工作树，验证确定性测试命令 | 提供硬件设备、凭据配置与沙箱环境权限 |
| 仓库保护与正式审批策略 | 输出分支保护、汇总 CI 门禁与 CODEOWNERS 建议配置 | 在托管平台拍板权限策略并完成高权限设置 |

### 3.2 日常研发交付

| 阶段动作 | 默认执行主体 | 关键约束说明 |
| --- | --- | --- |
| 提出目标、拍板高风险决策 | 人类负责人 | 聚焦“做什么”与风险取舍，无需手敲常规 Git 命令 |
| 状态查询与事项跟踪 | 前台总管（或主控） | 只读直查秒回，不在前台会话克隆仓库或跑构建 |
| 需求拆解、契约设计与派单 | `00-Primary` 主调度 | 签发紧凑英文 `[Handoff]`，明确 `base` SHA、写锁与验收命令 |
| 分支创建、编码、测试与提交 | `01..0N` 槽位 / 临时工作树 | 纯线性单父历史（`merges == 0`），如实报告 `passed/failed/skipped` |
| 异构交叉挑战审计 | `00-CoReview` 只读协审 | 锁定冻结 `candidate` / `tree` SHA，限时输出三态裁决，严禁改代码 |
| 自动化构建与回归验证 | 分层门禁 CI | 按变更模块触发快检，由统一汇总门禁上报必选状态 |
| 正式 PR 审批与合并 `main` | 符合规则的审批身份 / 获授权主控 | **同账号多 AI 会话不构成 GitHub 独立人工审批**；合并须获明确授权 |
| 生产发布、数据迁移、固件刷写 | 获单独专项授权的执行者 | `T4` 级高危动作，必须具备回滚验证与人工逐次批准 |

### 3.3 普通 IDE 模式 vs. 多智能体编排模式

- **普通单机 IDE 模式**：本模板本身是纯文档与协议规范，安装后不会自动在后台产生守护进程。人类只需在 IDE 中按角色打开几个固定工作树会话，复制粘贴主控生成的 `[Handoff]` 与模块输出的 `[Receipt]` 即可高效运转。
- **多智能体编排模式**：在支持子代理调度、工作树管理与消息路由的编排平台中，前台与 `00` 双主控可自动通过 `--body-file` 异步收发 Wire DSL 报文，人类只需在主对话看看板、批决策卡。

---

## 4. 角色拓扑与会话职责

| 层级 / 编号 | 角色名称 | 读写属性 | 核心职责示例 |
| --- | --- | --- | --- |
| **入口层** | `前台` · Front-Desk | 只读直查 + 事项管理 | 人类非阻塞对话入口、秒查 PR/CI/工单、双轨协议翻译、收集人工授权 |
| **`00-Primary`** | 项目 · 主调度主控 | 协调 / 授权下集成 | 架构规划、风险定级（`T0–T4`）、跨模块契约、签发 `[Handoff]`、统筹合并顺序 |
| **`00-CoReview`** | 项目 · 只读对抗协审 | **严格只读** | 异构模型交叉挑战冻结 SHA，核查越界、契约回归、并发漏洞与测试诚实性 |
| **`01`** | 项目 · 客户端槽位 | 槽位独占写锁 | 移动端 / 桌面端 / Web 前端交互与状态管理 |
| **`02`** | 项目 · 核心服务与 AI | 槽位独占写锁 | 后端 API、模型推理管线、存储与异步任务 |
| **`03`** | 项目 · 硬件与边缘端 | 槽位独占写锁 | 固件、通信协议栈、设备侧集成（纯软件项目可裁剪） |
| **`04`** | 项目 · 平台与工程效能 | 槽位独占写锁 | CI/CD 分层门禁、构建脚本、可观测性与运维工具 |
| **`Ephemeral`** | 临时任务 `#ID` | 独立临时写锁或只读 | 槽位正忙时的并行特性、紧急 Bug 修复、沙箱实验或专项安全审计 |

**固定角色不等于绑定聊天记录。** 任何会话上下文膨胀或重启后，新会话只需读取根 `AGENTS.md`、对应角色文件、接口契约与最新工单/PR 状态即可无损接续。

角色模板详见：[前台总管](docs/agents/FRONT_DESK.md)、[双主控与协审](docs/agents/CONTROLLER.md)、[固定模块槽位](docs/agents/MODULE.md)、[临时工作树与审查](docs/agents/TEMPORARY.md)、[初始化提示词指南](docs/agents/README.md)。

---

## 5. 槽位写锁、Worktree 与纯线性分支

多智能体并行开发依赖 **Git Worktree 物理目录隔离 + 槽位独占写锁 + 纯线性单父变基**：

```text
<WORKTREE_ROOT>/
├── project-main/              # 只读参考主树或受控集成区：main
├── project-slot-01-client/    # 固定槽位 01（write_lock=exclusive:slot-01）：feat/offline-queue
├── project-slot-02-service/   # 固定槽位 02（write_lock=exclusive:slot-02）：fix/token-replay
├── project-coreview-ro/       # 只读协审沙箱（mode=read_only）：detached HEAD @ candidate SHA
└── project-ephemeral-t108/    # 临时并行工作树（合入后即销毁）：chore/fast-ci-filter
```

### 关键 Git 铁律

1. **先验干净再动手**：切换或新建分支前必跑 `git status --short` 与 `git worktree list`。若发现来源不明的未提交脏改动，**立即停手并上送 `[Hold]`**，严禁擅自执行 `git stash`、`git reset --hard` 或 `git clean -fd` 销毁现场。
2. **纯线性单父历史（Zero Merge Commits in Feature Branches）**：
   ```bash
   git fetch origin
   git switch -c feat/token-replay origin/main
   # 同步主线推进时只允许线性变基，禁止在任务分支 git merge origin/main：
   git fetch origin && git rebase origin/main
   # 交付前硬校验（输出必须为 0）：
   git rev-list --count --merges origin/main..HEAD
   git diff --check origin/main..HEAD
   ```
3. **安全回收机制**：仅当确认 PR 已合入 `main`（Squash merge 须通过 `gh pr view` 与树差异确认，不可仅凭祖先关系判断）且无未保存产物时，才回收任务分支和临时工作树；固定槽位目录受保护不可误删。

---

## 6. 模型之间怎么沟通：双轨协议与紧凑 Wire DSL

这是多智能体工程化落地最关键的分水岭。完整规范与全套可复制模板见 **[docs/standards/WIRE_PROTOCOL.md](docs/standards/WIRE_PROTOCOL.md)**。

### 6.1 双轨沟通原则（Dual-Track Communication）

- **对人类负责人（Human Track）**：采用**结论先行 + 直观自然语言 + 结构化表格/可视化状态看板 + 清晰决策选项**。严禁把成屏的机器键值缩写直接丢给人类阅读。
- **对跨模型智能体（Wire Track：Claude / Codex / Gemini / 子代理）**：**彻底废除一切客套寒暄（"Sure!", "Thanks for the update!"）与自然语言长散文**，统一采用**纯英文紧凑 `key=value` + 两空格缩进块工程 DSL（Wire Protocol）**。不依赖脆弱的深层 JSON 转义或黑盒压缩器，任何主流大模型均可原生零歧义读写，同时完整保留否定边界、SHA 证据与回滚约束。

### 6.2 消息语义三态与零空回执纪律

| 消息类型 | 核心语义 | 是否唤醒对方 | 防风暴铁律 |
| --- | --- | --- | --- |
| **`handoff`** | 移交执行权（派单契约、写锁授予、交付 `Receipt`、阻塞上报 `Hold`） | **唤醒** | 接单即静默开干，未完工且无阻塞前不回消息 |
| **`question`** | 阻塞询问（缺失契约裁决、限时对抗协审 `Co-Review`） | **唤醒** | 仅回复裁决结论与实证，不寒暄不发散 |
| **`status`** | 单向状态增量记录（写入共享事项/工单面板） | **绝不唤醒** | **单向知会，严禁索要或产生任何回复** |

> **零空回执铁律（Zero-Empty-Ack）**：跨智能体通道中**严禁发送 `"Got it"`、`"Thanks"`、`"Acknowledged"`、`"Received"` 等空确认消息**，彻底消灭多 Agent 循环礼貌唤醒风暴。

### 6.3 标准 Wire DSL 四大核心报文速览

以下示例均使用通用占位 SHA（如 `11111111...`）与示例槽位 `slot=12`：

#### (1) `[<id>][Handoff]` — 任务派发与硬护栏

```text
[T-104][Handoff]
type=handoff
slot=12
ref=issue-104
risk=T2
branch=feat/token-refresh-guard
base=1111111111111111111111111111111111111111
write_lock=exclusive:slot-12
scope_allow=services/auth/**,contracts/auth-v2.yaml,tests/auth/**
scope_deny=services/billing/**,infra/prod/**,.github/workflows/**
guards:
  - clean worktree required; never stash/reset/clean unknown dirty files
  - pure linear history: git rev-list --merges base..HEAD == 0
  - skipped tests do NOT count as passed; zero secrets/PII/host-IPs
steps:
  - implement replay guard per contracts/auth-v2.yaml#L45-L82
  - add concurrent replay and clock-skew unit tests
accept:
  - cmd: npm --prefix services/auth run lint -> exit 0
  - cmd: npm --prefix services/auth test -- --runInBand -> failed=0
  - cmd: git diff --check 1111111111111111111111111111111111111111..HEAD -> exit 0
output=Receipt | Hold
```

#### (2) `[<id>][Co-Review]` — 高风险限时脱敏对抗协审

```text
[T-104][Co-Review]
type=question
role=adversarial_co_reviewer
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
review=CAS atomicity, v1 client backward compatibility, error log token redaction
diff=git diff 1111111111111111111111111111111111111111..3333333333333333333333333333333333333333
integrity=worktree_clean,merges=0,scope_within_allowlist,desensitized=true
output=PASS|BLOCKED (PASS_BOUNDED|BLOCKING|INSUFFICIENT_EVIDENCE) + findings + evidence
```

#### (3) `[<id>][Receipt]` — 完工交付压缩回执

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
files_changed=4
checks:
  - npm --prefix services/auth run lint -> exit 0
  - npm --prefix services/auth test -- --runInBand -> passed=24 failed=0 skipped=1 (skipped_not_counted_as_pass)
unverified:
  - physical HSM PKCS#11 signing skipped locally; requires staging hardware runner
deps_and_order:
  - merge before client PR#49 consumes refresh_v2 contract
rollback:
  - stateless check; git revert 3333333333333333333333333333333333333333 restores v1 flow
next=await_00_co_review_and_owner_merge_grant
```

#### (4) `[<id>][Hold]` — 实测门禁拦截与根因上报

```text
[T-104][Hold]
type=handoff
slot=12
ref=issue-104 PR#48
status=blocked
failed_stage=pre_rebase_integrity_gate
observed=origin/main moved to 5555555555555555555555555555555555555555 changing contracts/auth-v2.yaml
inferred=upstream renamed rotation_window_sec to grace_period_ms, conflicting with current spec
expected=reconciled field name before rebasing slot-12
action=HOLD_REBASE_AND_PUSH
resume=controller confirms adopting grace_period_ms on base=55555555
evidence=git log --oneline 11111111..55555555 -- contracts/auth-v2.yaml
```

### 6.4 传输安全与脱敏铁律

1. **多行报文强制走无 BOM UTF-8 临时文件（`--body-file`）**：凡通过 CLI 发送跨模型消息、派发规格或写入 Issue/PR 评论，多行文本一律写入系统临时目录下的 **UTF-8 without BOM** 文件，通过 `--body-file` / `--text-file` 传参并在发送后**立即删除（阅后即删）**；严禁在 Shell 双引号或反引号中直接内联拼接报文，根绝 `$(...)` 命令求值污染与跨平台乱码。
2. **零密钥与零隐私红线**：跨模型载荷与仓库文档严禁出现任何真实密钥、Token、生产用户隐私（PII）、真实设备号、内网 IP 或个人本地绝对路径。

---

## 7. 日常工作流与任务分级

### 角色协同闭环

- **前台总管**：接应人类目标 → 建立跟踪事项 → 秒回轻量只读查询 / 将研发任务转交 `00-Primary` → 将最终待拍板决策卡呈报人类。
- **`00-Primary` 主调度**：核查主线 SHA 与契约 → 风险定级（`T0–T4`）→ 签发 `[Handoff]` → 收集 `[Receipt]` → 对 `T2–T4` 发起异构 `[Co-Review]` → 汇总绿灯证据申请人工授权合入。
- **`01..0N` 槽位 / 临时工作树**：静默接单 → 校验干净工作区与独占写锁 → 纯线性建分支开发实测 → 回传 `[Receipt]`（遇阻立停报 `[Hold]`）→ 合入后安全清理。
- **`00-CoReview` 只读协审**：锁定冻结 `candidate` / `tree` SHA → 10 分钟窗口内独立挑刺 → 输出 `PASS_BOUNDED | BLOCKING | INSUFFICIENT_EVIDENCE`。

### 任务风险分级（`T0–T4`）

| 级别 | 典型场景 | 最低治理与审查要求 |
| --- | --- | --- |
| **T0** | 文案、样式微调、极低风险局部小修 | 明确路径范围、针对性快检、遵守主线分支保护 |
| **T1** | 普通单模块功能或常规 Bug 修复 | 任务卡、独立分支、模块实跑测试（`skipped` 不计通过）、PR |
| **T2** | 复杂模块特性、核心状态机重构 | 规格说明、纯线性历史、**`00-CoReview` 异构只读对抗协审** |
| **T3** | 跨模块协议变化、公共契约演进 | `00-Primary` 统筹、契约先行、跨模块集成测试、异构协审与合并顺序控制 |
| **T4** | 生产部署、数据库迁移、固件发布、鉴权核心 | 人工专项授权、异构对抗协审、已验证回滚预案、真实/预发环境验收 |

详见 [WORKFLOW.md](docs/standards/WORKFLOW.md)、[TASK.md](docs/templates/TASK.md)、[HANDOFF.md](docs/templates/HANDOFF.md)。

---

## 8. 文件结构与知识单一事实源

以下是目标业务项目接入本规范后的推荐结构示例（按需裁剪，非强制搬迁模板）：

```text
Project/
├── README.md
├── AGENTS.md                   # 全局红线与导航入口（保持精简）
├── CONTRIBUTING.md             # 人类与 AI 统一贡献规则
├── apps/                       # 客户端或前端应用
├── services/                   # 后端或 AI 服务模块
├── contracts/                  # 跨模块共享 API / Schema / 协议契约
├── docs/
│   ├── agents/                 # 前台、00 双主控、01..0N 模块槽位角色定义
│   ├── architecture/           # 架构拓扑、模块依赖方向、核心数据流
│   ├── standards/              # 工作流、分层门禁 CI、跨模型 Wire DSL 协议
│   ├── adr/                    # 架构决策记录（ADR）
│   └── runbooks/               # 环境自检、迁移、发布与一键回滚手册
├── scripts/                    # 确定性门禁检查与并行工作树辅助脚本
└── .github/                    # Issue/PR 双轨模板与分层快速门禁 Workflows
```

**单一事实源原则**：全局规则放根 `AGENTS.md`（仅导航与硬红线），模块局部构建与测试放模块 `AGENTS.md`，跨模块接口放 `contracts/`，实时进展放 Issue/PR/事项面板，绝不在多处复制粘贴同一份事实。

---

## 9. 分层门禁 CI、工程质量与权限

Harness Engineering 要求把“提示词约定”落实为**自动化门禁与权限边界**：

| 维度 | 可执行工程约束 |
| --- | --- |
| **Tier 0 全局卫士（< 30s）** | 校验 `merges == 0` 纯线性历史、`git diff --check`、密钥/隐私词扫描、修改路径越界拦截 |
| **Tier 1 模块快速路径** | 基于变更图谱仅跑受影响模块及其契约下游的 lint / typecheck / unit 测试，极速反馈 |
| **Tier 2 统一汇总门禁** | 常驻 `ci-gate` 汇总所有受影响 Tier 1 结果作为唯一必选分支保护检查，杜绝路径过滤导致 PR 永久悬挂 |
| **测试诚实性** | 强制拆分 `passed / failed / skipped`，严禁把 `skipped` 计入通过；核心用例跳过直接判定证据不足 |
| **并行资源隔离** | 多槽位并发测试隔离端口、数据库文件与硬件句柄，严禁争抢固定本地端口 |
| **真实权限隔离** | `AGENTS.md` 与 Wire DSL 不是安全沙箱；主线保护、密钥隔离与独立审批必须由托管平台与系统权限强制执行 |

详见 [HARNESS.md](docs/standards/HARNESS.md) 与 [CONTRIBUTING.md](CONTRIBUTING.md)。

---

## 10. 快速开始（Quick Start）

### A. 新项目初始化或存量项目接入

打开目标项目的 AI 会话，发送以下指令（先只读审计出方案，获批后再动手）：

```text
请读取 AI 工程治理与多智能体通信模板：
https://github.com/LightningFlashEvE/AI-Engineering-Template

依次阅读 README.md、AGENTS.md、BOOTSTRAP.md 及 docs/standards/WIRE_PROTOCOL.md。
先以严格只读方式审计当前项目的目录结构、技术栈、模块耦合、Git 状态、
现有测试命令与 CI 配置，输出适合本项目规模的裁剪接入方案：
1. 推荐采用的角色拓扑（是否需要前台、00 双主控及具体模块槽位划分）；
2. 各槽位的允许修改路径（scope_allow）、受保护路径与工作树隔离约定；
3. 分层快速门禁 CI 与纯线性历史落地方案；
4. 明确列出哪些文件将由 AI 生成、哪些权限设置需我手动批准或配置。
保留项目已有有效设施，不擅自做破坏性迁移。待我批准方案后再实施。
```

### B. 初始化模块槽位与异构只读协审会话

项目规范生成后，按 [docs/agents/README.md](docs/agents/README.md) 中的标准提示词初始化 `00-Primary`、`00-CoReview`（选用异构模型）及 `01..0N` 槽位会话。

### C. 作为上游规范库持续跟进

业务仓库应维护裁剪后的自身规范，并在文档中记录所参考的本模板版本或 Commit SHA；升级规范时通过差异审阅与 PR 按需引入，避免上游模板直接覆盖业务专属红线。

---

## 11. 端到端完整协作示例

假设一个多模块产品需要“升级鉴权刷新令牌防重放契约，并同步更新服务端与客户端”（`T3` 跨模块任务）：

| 步骤 | 执行角色 | 通信轨道与实际动作 |
| --- | --- | --- |
| 1 | **人类负责人** | 在主会话告知前台：“升级刷新令牌防重放机制，保持旧版客户端 7 天兼容期。” |
| 2 | **前台总管** | 秒建跟踪事项，不阻塞主对话；通过 `--body-file` 向 `00-Primary` 发送 `handoff` 请求架构拆解。 |
| 3 | **`00-Primary` 主控** | 制定 `contracts/auth-v2.yaml` 变更方案，签发两个紧凑 `[Handoff]` 报文：先派槽位 `02`（服务端+契约），再排槽位 `01`（客户端适配）。 |
| 4 | **`02` 服务端槽位** | 静默接单（不发 `"Got it"`），校验工作区干净与 `write_lock=exclusive:slot-02`，基于 `base` SHA 纯线性开发并实跑单测，提交 PR#48 并回传 `[Receipt]`（`passed=24 failed=0 skipped=1`）。 |
| 5 | **`00-CoReview` 协审** | 收到 `[Co-Review]`（`window=10m`），只读核验冻结 `candidate` 与 `tree` SHA，确认 CAS 原子性与旧版兼容逻辑完备，返回 `PASS_BOUNDED`。 |
| 6 | **分层门禁 CI** | Tier 0 确认 `merges == 0` 且零隐私词泄漏；Tier 1 跑通鉴权与契约快检；Tier 2 `ci-gate` 汇总绿灯。 |
| 7 | **前台 ⇄ 人类负责人** | 前台向人类呈报三行结论摘要、PR#48 链接、未测边界（物理 HSM 留待预发）与合并确认选项；人类批准合入。 |
| 8 | **合入与续接** | PR#48 线性合入 `main`；`00-Primary` 基于最新 `main` SHA 解锁派发槽位 `01` 客户端任务，槽位 `02` 清理已合并分支回到干净待命态。 |

---

## 12. 仓库文档与模板索引

| 文件 | 用途 |
| --- | --- |
| [AGENTS.md](AGENTS.md) | 根治理总纲、核心红线与全局导航 |
| [BOOTSTRAP.md](BOOTSTRAP.md) | 新项目初始化与存量项目渐进改造指南 |
| [CONTRIBUTING.md](CONTRIBUTING.md) | 人类合作者与 AI 统一协作规范 |
| [docs/standards/WIRE_PROTOCOL.md](docs/standards/WIRE_PROTOCOL.md) | **模型间双轨通信协议、三态防风暴纪律与紧凑 Wire DSL 报文模板全集** |
| [docs/standards/WORKFLOW.md](docs/standards/WORKFLOW.md) | 任务分级（`T0–T4`）、槽位写锁、纯线性 Git 与对抗协审流程 |
| [docs/standards/HARNESS.md](docs/standards/HARNESS.md) | 分层按需快速门禁 CI、多工作树资源隔离与可执行工程约束 |
| [docs/agents/README.md](docs/agents/README.md) | 四层角色拓扑总览与标准会话初始化提示词 |
| [docs/agents/FRONT_DESK.md](docs/agents/FRONT_DESK.md) | 前台总管（主会话非阻塞路由与只读直查）角色模板 |
| [docs/agents/CONTROLLER.md](docs/agents/CONTROLLER.md) | `00` 异构双主控（主调度 + 只读对抗协审）角色定义 |
| [docs/agents/MODULE.md](docs/agents/MODULE.md) | `01..0N` 固定领域模块槽位角色模板 |
| [docs/agents/TEMPORARY.md](docs/agents/TEMPORARY.md) | 临时任务工作树与临时独立只读审查者模板 |
| [docs/templates/PROJECT_PROFILE.md](docs/templates/PROJECT_PROFILE.md) | 目标项目配置画像模板 |
| [docs/templates/TASK.md](docs/templates/TASK.md) | 双轨任务契约卡模板（Human Track + `[Handoff]`） |
| [docs/templates/HANDOFF.md](docs/templates/HANDOFF.md) | 双轨交付报告模板（Human Track + `[Receipt]`） |
| [docs/templates/ADR.md](docs/templates/ADR.md) | 架构决策记录（ADR）模板 |
| [.github/ISSUE_TEMPLATE/task.md](.github/ISSUE_TEMPLATE/task.md) | GitHub 工单模板 |
| [.github/pull_request_template.md](.github/pull_request_template.md) | GitHub PR 审查与诚实测试证据模板 |

---

## 13. 演进路线与项目状态

推荐分四阶段按需采用：

1. **阶段一（规范同轨）**：统一文档单一事实源、纯线性任务分支、诚实测试计数与 PR 交付模板，人类在 IDE 中按需转发紧凑任务卡。
2. **阶段二（门禁与对抗协审）**：落地 Tier 0/1/2 分层快速门禁 CI，并在 `T2–T4` 变更引入异构只读模型（`00-CoReview`）锁定冻结 SHA 交叉挑战。
3. **阶段三（异步编排提速）**：接入前台非阻塞路由、槽位独占写锁与 `--body-file` 自动 Wire DSL 报文投递，将人类精力聚焦于目标设定与关键风险拍板。
4. **阶段四（数据驱动治理）**：持续度量交付周期、协审拦截率、端到端总 Token 成本与合入后回归率，动态优化槽位粒度与门禁阈值。

当前 `v0.2.0` 提供与具体编排厂商解耦的工程治理规范、四层角色模板与跨模型 Wire DSL 通信标准；具体的 CI 执行脚本、分支保护配置与编排器绑定由各业务仓库按自身技术栈落地。

### 参考资料

- [OpenAI Harness Engineering](https://openai.com/index/harness-engineering/)
- [Git Worktree 官方文档](https://git-scm.com/docs/git-worktree)
- [GitHub Flow](https://docs.github.com/en/get-started/using-github/github-flow)
- [GitHub Spec Kit](https://github.com/github/spec-kit)
- [Claude Code Agent Teams](https://code.claude.com/docs/en/agent-teams)

本仓库融合上述工程思想与多模型并行实战经验沉淀为通用开源治理模板，并非上述厂商的官方产品。

---

**主会话非阻塞，跨模型零寒暄；槽位独占写锁，历史单父线性；异构对抗协审，合并发布受控。**
