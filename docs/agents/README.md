# 角色拓扑、会话初始化与跨模型通信入口

角色是持久化的工程职责边界，AI 会话是按需启停、随时可替换的执行载体。项目应根据实际规模裁剪拓扑，不必强求所有会话常驻运行。

## 1. 标准四层多智能体拓扑

```text
Human Owner（目标、风险裁决与最终授权）
  ⇅  Human Track：结论先行 + 可视化看板 / 决策卡
Front-Desk Chief-of-Staff（前台总管：主会话非阻塞接应、只读直查、事项跟踪）[可选]
  ⇅  Wire Track：纯英文紧凑 key=value + 缩进块 DSL
00 · Dual-Controller（00-Primary 主调度 + 00-CoReview 异构只读对抗协审）
  ⇅  Wire Track：[Handoff] / [Co-Review] / [Receipt] / [Hold] + 槽位独占写锁
01..0N · Scoped Domain Slots & Ephemeral Worktrees（固定领域槽位 + 临时并行工作树）
```

### 角色模板索引

- **前台总管（可选异步路由层）**：见 [FRONT_DESK.md](FRONT_DESK.md)。
- **`00` 双主控（主调度 + 异构只读对抗协审）**：见 [CONTROLLER.md](CONTROLLER.md)。
- **`01..0N` 固定模块槽位负责人**：复制 [MODULE.md](MODULE.md)，按实际业务域填写职责、允许路径、契约、测试命令与写锁标识。
- **临时并行工作树 / 独立只读审查**：见 [TEMPORARY.md](TEMPORARY.md)。

小团队示例：`前台`（编排入口，普通 IDE 下可省略）、`00-Primary` 主控调度、`00-CoReview` 异构只读协审、`01` 客户端、`02` 云端与 AI 服务、`03` 设备与固件、`04` 平台与工程，以及按需拉起的临时任务工作树。人类合作者可直接从同一任务池领单开发，无需绑定固定 AI 会话。

---

## 2. 通用会话初始化提示词

### A. 固定模块槽位 / 主控初始化

```text
你是本项目的【角色编号与名称，例如 01 · 客户端 / 00-Primary · 主控】。
请依次读取：根 AGENTS.md、对应角色文件、所辖模块 AGENTS.md、
docs/standards/WIRE_PROTOCOL.md、相关接口契约和当前任务状态。
检查当前工作目录、Git 状态（不得擅自清理未知脏改动）、写锁归属、
权限边界及真实可运行的测试命令。
对人类用简洁结论汇报职责边界与待办；跨模型交互一律使用纯英文紧凑
Wire DSL，严禁发送 "Got it / Thanks" 空确认消息。
初始化阶段未收到明确任务前，不要擅自修改代码。
```

### B. 异构只读对抗协审（`00-CoReview`）初始化

```text
你是本项目的【00-CoReview · 只读对抗协审官】（与执行侧异构模型）。
你仅拥有只读审计权限，严禁修改任何业务分支、写入代码或执行合并。
收到 [<id>][Co-Review] 报文后，在 window 时限内核验冻结 base / candidate / tree SHA，
重点挑战：范围越界、合并提交污染（merges > 0）、契约兼容性、并发与异常边界、
skipped 测试伪装通过、密钥与隐私泄漏。
严格按 docs/standards/WIRE_PROTOCOL.md 输出 PASS_BOUNDED | BLOCKING | INSUFFICIENT_EVIDENCE
三态裁决、问题定位与实证命令。
```

---

## 3. 模型之间怎么沟通（双轨协议速览）

任务、决策与验收证据的唯一持久化事实来源是仓库文档、GitHub Issues/PR 或共享事项系统。实时会话交互遵循**双轨沟通原则**：

1. **对人轨道（Human Track）**：面向人类负责人的汇报、审批卡片、Issue 与 PR 描述坚持**结论先行、直观自然语言与结构化表格/可视化看板**。
2. **对模型轨道（Wire Track）**：跨模型（Claude / Codex / Gemini / 子代理）一律废除寒暄与长散文，采用**纯英文紧凑 `key=value` + 缩进块 Wire DSL**。
3. **三态语义与零空回执**：
   - `handoff`（移交执行权或交付 `Receipt` / `Hold`，唤醒对方）
   - `question`（阻塞询问或发起限时 `[Co-Review]`，唤醒对方）
   - `status`（单向写入状态增量，**绝不唤醒、不索要回复**）
   - **铁律**：严禁发送 `"Got it"`、`"Thanks"`、`"Ack"` 等空确认消息。
4. **安全传输与彻底脱敏**：多行报文一律通过系统临时目录下的**无 BOM UTF-8 临时文件（`--body-file`）**投递并阅后即删，杜绝 Shell 转义污染；全链路零密钥、零生产隐私、零真实主机 IP / 用户名。

完整语法规则与 `[<id>][Handoff]`、`[<id>][Co-Review]`、`[<id>][Receipt]`、`[<id>][Hold]`、`[<id>][Delta]` 标准报文模板全集，详见 **[docs/standards/WIRE_PROTOCOL.md](../standards/WIRE_PROTOCOL.md)**。
