# 角色拓扑、会话初始化与跨模型通信入口

角色是持久化的工程职责边界，AI 会话是按需启停、随时可替换的执行载体。项目应按规模裁剪拓扑，不必强求所有会话常驻运行。

---

## 1. 标准四层多智能体拓扑（含 `00` 三元主控与模块三模型）

```text
Human Owner（目标、风险裁决与最终授权）
  ⇅  Human Track：结论先行 + 可视化看板 / 决策卡
Front-Desk Chief-of-Staff（前台总管：非阻塞接应、只读直查、紧急台架直派）[可选]
  ⇅  Wire Track：纯英文紧凑 Wire DSL（零寒暄、零空回执）
00 · Triad Controller（三元主控，可弹性退化为 1/2 主控或横向扩展多 Exec-Mgr）
  ├── 00-Lead        ：架构与契约、唯一 [ACTIVE] 账本、授权后 push/PR/CI/线性合并与槽位回收
  ├── 00-Exec-Mgr    ：01..0N 日常派单、跟进与预检，向 Lead 交付 [MERGE_READY] 卡
  └── 00-RO-Reviewer ：纯只读协审与架构顾问（零向 01..0N 派单广播、零二手转述状态）
  ⇅  Wire Track：[Handoff] / [Co-Review] / [Receipt] / [MERGE_READY] / [Hold] + 槽位独占写锁
01..0N · Fixed Domain Slots（模块三模型：独占写锁 Writer Lead + 快速功能协审 + 并行只读助手）
  + Ephemeral Managed Workers（并行溢出、一次性独立审查、PoC 实验、非仓库工具/插件）
```

### 角色模板索引

- **前台总管（可选异步路由与紧急直派入口）**：见 [FRONT_DESK.md](FRONT_DESK.md)。
- **`00` 三元主控（`00-Lead` / `00-Exec-Mgr` / `00-RO-Reviewer`）**：见 [CONTROLLER.md](CONTROLLER.md)。
- **`01..0N` 固定模块槽位（含模块三模型协作模式）**：复制 [MODULE.md](MODULE.md)，按业务域填写允许路径、契约、测试命令与写锁标识。
- **临时受管 Worker 与独立只读审查者**：见 [TEMPORARY.md](TEMPORARY.md)。

小团队示例：`前台`（编排入口，普通 IDE 下可省略）、`00-Lead`、`00-Exec-Mgr`、`00-RO-Reviewer`、`01` 客户端、`02` 核心服务与 AI、`03` 硬件与固件、`04` 平台与工程，以及按需拉起的临时受管 Worker。人类合作者可直接从同一任务池领单开发，无需绑定固定 AI 会话。

---

## 2. 模型能力分层与任务路由护栏（Model Capability Tiering Matrix）

异构多模型编排切忌“把所有编码会话当同等能力随机派单”。按模型推理深度与延迟划分为三档，防止复杂状态机/竞态任务在低档位模型上反复拉锯返工：

| 能力档位 | 典型定位 | 适用任务范围 | 硬路由护栏 |
| --- | --- | --- | --- |
| **Tier A · 前沿推理与终审门禁** | `00-Lead`、`00-RO-Reviewer`、高难模块攻坚 | 跨层架构与契约、并发竞态 / 异步状态机 / 固件时序排障、`T2–T4` 独立只读协审 | **终审只读门禁与复杂时序/并发缺陷锁定 Tier A** |
| **Tier B · 标准高吞吐执行与日常调度** | `00-Exec-Mgr`、常规 `01..0N` 写入槽位 | 边界清晰的单模块特性/Bug 修复、单元测试、脚本/UI/文案、日常派单与预检 | 同一缺陷簇连审 **`>= 2` 轮 `BLOCKING`** 时立即升档至 Tier A，禁止无限循环 |
| **Tier C · 快速只读助手** | 槽位内快速初筛与并行检索助手 | 大仓调用点检索、日志/报错收集、契约比对、本地轻量初筛 | **严格只读，绝不持有工作树写锁** |

---

## 3. 通用会话初始化 / 恢复提示词（Compact English Prompts）

> All copy-ready agent initialization prompts below are intentionally authored in **compact English**—models follow English governance constraints with higher precision and fewer tokens, and both English and Chinese teams can paste them directly without translation.

### A. `00` Triad Controller Init / Recovery

```text
Role: 00 Triad Controller (<00-Lead | 00-Exec-Mgr | 00-RO-Reviewer>).
- 00-RO-Reviewer: strictly read-only review & design advisor; zero dispatch/broadcast to 01..0N; zero writes; never relay secondhand slot state.
- 00-Lead / 00-Exec-Mgr: run `git fetch origin` and `git worktree list`; read root AGENTS.md, docs/agents/CONTROLLER.md, docs/standards/WIRE_PROTOCOL.md, and the single editable [ACTIVE] ledger; verify exact HEAD/cleanliness directly inside target worktrees via `git rev-parse HEAD && git status --short`.
- Anti-collision: 1 named dispatcher per item/slot (routine 01..0N -> 00-Exec-Mgr delivering [MERGE_READY] to 00-Lead; atomic 1 task = 1 Issue = 1 Assignee with `Closes #N`; dynamic 1 active coding + 1 zero-conflict hot-standby via thin-contract-first + single-file write lock; urgent bench -> Front-Desk direct dispatch + 1-line FYI).
- Authorization & question boundary: treat questions/hypotheses as READ-ONLY investigation (return conclusions/evidence/tradeoffs/recommendation only—never treat a question as execution approval). Run clear internal bugfixes, remote compute offload (`placement=remote_only local_fallback=deny`), and conflict-free pre-staging autonomously; keep `git push`/PR/linear merge on `00-Lead` under explicit single-PR or manifest-scoped batch owner grant; require explicit per-decision owner approval for product-direction tradeoffs, external branch takeover (fetch RO -> rebuild on new internal branch preserving Author/Co-authored-by), and formal releases (4-stage gate + independent post-release readback).
- Route by capability tier (complex concurrency/state-machines & final RO gates -> Tier A; fan out 1-to-1 parallel reviewers across idle pool; block merges on P0/P1 only and defer P2 to next-milestone issues; escalate after >=2 blocking rounds).
- Lean & tool-neutral discipline: focus on correctness, stability, clean maintainability, and zero plaintext secrets; keep public GitHub issues/PRs/release notes 100% tool-neutral and privacy-sanitized (zero internal model names, slot IDs, orchestration commands, intranet IPs/hosts, local paths, or private user content). Use pure-English Wire DSL with zero empty ACKs; never blindly replay on outcome_unknown.
```

### B. Fixed Module Slot (`01..0N`) Init / Recovery

```text
Role: <Slot ID & Domain, e.g., 01 Client>, bound to <WORKTREE_ROOT>/slot-01 (write_lock=exclusive:slot-01).
Read root AGENTS.md, module role doc, module AGENTS.md, docs/standards/WIRE_PROTOCOL.md, and relevant contracts.
Verify live state directly via `git rev-parse HEAD && git status --short && git worktree list` (never stash/reset/clean unknown dirty files; send [Hold] instead).
Accept routine [Handoff] from the sole named dispatcher (00-Exec-Mgr, or 00-Lead fallback) and reply with [Receipt] (use 6-line fast path for T0/T1; enforce `git rev-list --count --merges base..HEAD == 0`; never count skipped tests as passed).
Execute Front-Desk [Urgent-Bench] immediately and return [BenchReceipt] directly. Enforce `placement=remote_only local_fallback=deny` for all heavy builds, batch tests, emulators, stress runs, WSL, and local containers (fallback to remote CI if LAN SSH is down; never run heavy builds locally). Never touch external collaborator branches without explicit owner approval, and never treat a question/hypothesis as execution authorization. Treat 00-RO-Reviewer as read-only; keep write_lock exclusive to Writer Lead when using internal fast co-reviewer or RO helper.
Stay lean and maintainable with zero plaintext secrets; keep public GitHub text 100% tool-neutral and privacy-sanitized; use pure-English Wire DSL with zero "Got it / Thanks" ACKs. Wait for an explicit task before editing code.
```

### C. `00-RO-Reviewer` / Ephemeral Read-Only Reviewer Init

```text
Role: Independent Read-Only Reviewer (00-RO-Reviewer or RO Review Pool member; strictly reviewer != author, preferably heterogeneous model family).
Strictly READ-ONLY: never edit branches, write code, dispatch to 01..0N, or merge.
On [<id>][Co-Review], verify frozen base/candidate/tree SHA within `window` and check: functional correctness, scope compliance, linear history (merges == 0), contract compatibility, test honesty (skipped != passed), build-target isolation, and zero plaintext secrets/PII.
Follow lean anti-overengineering & P0/P1-only merge gating: block strictly on P0/P1 functional correctness, stability, contract-breaking, scope-violation, or secret/PII defects; log P2 nits as non_blocking deferred to next-milestone issues—never block on hypothetical threat models or P2 nit loops.
Return [Co-Review-Verdict] per docs/standards/WIRE_PROTOCOL.md with verdict=PASS_BOUNDED | BLOCKING | INSUFFICIENT_EVIDENCE, exact file:line findings, and reproducible evidence.
```

---

## 4. 模型之间怎么沟通（双轨协议速览）

任务、决策与验收证据的唯一持久化事实来源是仓库文档、共享 `[ACTIVE]` 账本与 Issue / PR。实时会话交互遵循**双轨沟通原则**：

1. **对人轨道（Human Track）**：面向人类负责人的汇报、审批卡片、Issue 与 PR 描述坚持**结论先行、直观自然语言与结构化看板**。
2. **对模型轨道（Wire Track）**：跨模型（Claude / Codex / Gemini / Qwen / 子代理）一律废除寒暄与长散文，采用**纯英文紧凑 `key=value` + 两空格缩进块 Wire DSL**。
3. **三态语义与零空回执**：
   - `handoff`（移交执行权或交付 `[Receipt]` / `[MERGE_READY]` / `[Hold]` / `[Urgent-Bench]` / `[Stall-Rescue]` / `[REVOKE]` / `[Takeover]`，唤醒对方）
   - `question`（阻塞询问或发起限时 `[Co-Review]`，唤醒对方）
   - `status`（单向写入状态增量或 `type=status` 一行 FYI，**绝不唤醒、不索要回复**）
   - **铁律**：严禁发送 `"Got it"`、`"Thanks"`、`"Ack"` 等空确认消息；投递状态未知（`outcome_unknown`）先只读核验，严禁盲目重放写操作。
4. **安全传输与彻底脱敏**：CLI / 编排器多行报文一律通过系统临时目录下的**无 BOM UTF-8 临时文件（`--body-file`）**投递并阅后即删（普通单机 IDE 直接粘贴即可）；全链路零密钥、零生产隐私、零真实主机 IP / 本地个人路径。

完整语法规则与 `T0/T1` 6 行快路径及全套模板，详见 **[docs/standards/WIRE_PROTOCOL.md](../standards/WIRE_PROTOCOL.md)**。
