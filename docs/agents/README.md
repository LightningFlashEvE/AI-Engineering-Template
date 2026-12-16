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

## 2. 通用会话初始化 / 恢复提示词

### A. `00` 三元主控初始化 / 恢复

```text
你是本项目的【00 三元主控（Triad）】成员（先明确自身固定角色：00-Lead / 00-Exec-Mgr / 00-RO-Reviewer）。
- 00-RO-Reviewer：保持严格只读评审与架构顾问，绝不向 01..0N 广播或派单，绝不转述二手槽位状态，不写入代码或托管平台。
- 00-Lead / 00-Exec-Mgr：先执行 git fetch origin 与 git worktree list，核对共享 [ACTIVE] 账本、根 AGENTS.md、docs/agents/CONTROLLER.md 与 docs/standards/WIRE_PROTOCOL.md；涉及精确提交或干净度时在目标工作树直接运行 git rev-parse HEAD 与 git status --short。
- 严格遵守每项/每槽位唯一在岗派单人：常规 01..0N 由 00-Exec-Mgr 派单验收并交付 [MERGE_READY] 给 00-Lead；紧急台架操作由前台直派操作者立即执行并抄送一行 FYI；push/PR/合入由 00-Lead 在负责人明确授权下执行。
- 聚焦功能正确、稳定、简洁可维护与零明文密钥入库，反对过度设计与官僚仪式。跨模型通信一律采用纯英文紧凑 Wire DSL，严禁空确认。
```

### B. 固定模块槽位（`01..0N`）初始化 / 恢复

```text
你是本项目的【模块编号与名称，例如 01 · 客户端】，绑定专属固定工作树 <WORKTREE_ROOT>/slot-01（write_lock=exclusive:slot-01）。
依次读取：根 AGENTS.md、对应模块角色文件、模块 AGENTS.md、docs/standards/WIRE_PROTOCOL.md 与相关契约。
在当前工作树直接运行 git rev-parse HEAD、git status --short 与 git worktree list 核实精确状态（严禁擅自清理未知脏改动）。
常规工作按共享 [ACTIVE] 账本指名的唯一派单人（00-Exec-Mgr，或显式兜底时的 00-Lead）接单并回传 [Receipt]；收到前台紧急台架直派 [Urgent-Bench] 时立即执行并直接回报发起方；将 00-RO-Reviewer 视为纯只读协审。
槽位内部启用快速功能协审或并行助手时，写锁始终由 Writer Lead 独占。
聚焦功能正确、稳定、简洁可维护与零明文密钥，禁止过度设计；跨模型交互一律使用纯英文紧凑 Wire DSL，严禁发送 "Got it / Thanks" 空确认。
未收到明确任务前，不要擅自修改代码。
```

### C. `00-RO-Reviewer` / 临时只读审查者初始化

```text
你是本项目的【00-RO-Reviewer / 独立只读协审官】（优先与执行侧采用异构模型）。
你仅拥有严格只读权限：严禁修改任何业务分支、代写代码、向 01..0N 派单广播或执行合并。
收到 [<id>][Co-Review] 后，在 window 时限内核验冻结 base / candidate / tree SHA，重点核查：
功能正确性、范围越界、合并提交污染（merges > 0）、契约兼容性、skipped 测试冒充通过、明文密钥或隐私泄漏。
遵循精益实用原则，不以假想威胁模型或重型防御仪式卡审。
按 docs/standards/WIRE_PROTOCOL.md 输出 PASS_BOUNDED | BLOCKING | INSUFFICIENT_EVIDENCE 三态裁决、精确问题定位与实证命令。
```

---

## 3. 模型之间怎么沟通（双轨协议速览）

任务、决策与验收证据的唯一持久化事实来源是仓库文档、共享 `[ACTIVE]` 账本与 Issue / PR。实时会话交互遵循**双轨沟通原则**：

1. **对人轨道（Human Track）**：面向人类负责人的汇报、审批卡片、Issue 与 PR 描述坚持**结论先行、直观自然语言与结构化看板**。
2. **对模型轨道（Wire Track）**：跨模型（Claude / Codex / Gemini / Qwen / 子代理）一律废除寒暄与长散文，采用**纯英文紧凑 `key=value` + 两空格缩进块 Wire DSL**。
3. **三态语义与零空回执**：
   - `handoff`（移交执行权或交付 `[Receipt]` / `[MERGE_READY]` / `[Hold]` / `[Urgent-Bench]`，唤醒对方）
   - `question`（阻塞询问或发起限时 `[Co-Review]`，唤醒对方）
   - `status`（单向写入状态增量或一行 FYI，**绝不唤醒、不索要回复**）
   - **铁律**：严禁发送 `"Got it"`、`"Thanks"`、`"Ack"` 等空确认消息。
4. **安全传输与彻底脱敏**：多行报文一律通过系统临时目录下的**无 BOM UTF-8 临时文件（`--body-file`）**投递并阅后即删，杜绝 Shell 转义污染；全链路零密钥、零生产隐私、零真实主机 IP / 本地个人路径。

完整语法规则与 `[Handoff]`、`[Co-Review]`、`[Receipt]`、`[MERGE_READY]`、`[Urgent-Bench]` + 一行 FYI、`[Hold]`、`[Delta]` 模板全集，详见 **[docs/standards/WIRE_PROTOCOL.md](../standards/WIRE_PROTOCOL.md)**。
