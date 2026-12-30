# 模型间通信规范：双轨协议与紧凑 Wire DSL

本规范定义人类与多智能体协作体系中的信息传递标准，解决跨模型（如 Claude、Codex、Gemini、Qwen 及各类子代理）并行协作时的上下文膨胀、语义歧义、循环唤醒风暴、Shell 转义污染与敏感信息泄漏问题。

---

## 1. 双轨沟通原则（Dual-Track Communication）

人类负责人与 AI 智能体的认知带宽和阅读偏好截然不同，通信必须严格分轨：

| 轨道 | 适用对象与场景 | 表达规范 | 禁止事项 |
| --- | --- | --- | --- |
| **对人轨道（Human Track）** | 人类负责人汇报、审批请求、GitHub Issue / PR 描述、ADR、交付摘要 | **结论先行** + 直观自然语言 + 结构化表格 / 状态看板 / Mermaid 图 + 清晰的决策选项 | 禁止直接倾倒机器缩写、超长日志或未解释的原始键值流 |
| **对模型轨道（Wire Track）** | 前台、`00` 三元主控（`00-Lead` / `00-Exec-Mgr` / `00-RO-Reviewer`）、模块槽位、临时受管 Worker 及跨模型审查代理之间的机器通信 | **纯英文紧凑 `key=value` + 两空格缩进块工程 DSL（Wire Protocol）** | **废除一切寒暄客套、礼貌铺垫与自然语言长散文** |

设计目标不是追求“字符数最短”，而是优化**端到端完成有效任务的总 Token、异构模型一次解析准确率、响应延迟与安全约束遵守率**。无需引入外部压缩模型、私有二进制协议或复杂 AST 解析器。

---

## 2. 消息语义三态与防风暴纪律

所有跨智能体交互严格收敛为三种消息语义，从机制上阻断“礼貌回复死循环”：

| 语义类型 | 用途 | 唤醒行为 | 响应纪律 |
| --- | --- | --- | --- |
| **`handoff`** | 移交执行权：派发任务契约（`[Handoff]`）、紧急台架直派（`[Urgent-Bench]`）、提交完工回执（`[Receipt]`）、向 Lead 交付合入就绪卡（`[MERGE_READY]`）或门禁拦截（`[Hold]`） | **唤醒接收方**进入执行或裁决 | 接收方接单即静默执行，仅在完工、阻塞或需请求授权时回传结果报文 |
| **`question`** | 阻塞询问：请求缺失的边界裁决、接口契约确认，或发起限时只读协审（`[Co-Review]`） | **唤醒接收方**作答 | 接收方仅针对该问题 ID 回复结论、约束与证据，不附加寒暄 |
| **`status`** | 单向知会：向共享工单、任务卡或状态面板写入阶段性进度增量，或广播一行非阻塞 FYI | **绝不唤醒任何智能体** | **不索要、也不允许产生任何回复** |

### 零空回执铁律（Zero-Empty-Ack Rule）

- **严禁发送 `"Got it"`、`"Thanks"`、`"Acknowledged"`、`"Received"`、`"Starting now"` 等无实质状态增量的空确认消息。**
- 在异步编排中，“未报错且未上送 `Hold` / `question`”即代表已正常接单执行。
- 仅当出现**决策请求、门禁阻塞、风险升级、正式交付（`Receipt` / `MERGE_READY`）或紧急槽位接管**等实质状态跃迁时，才允许触发跨智能体唤醒消息。

---

## 3. Wire DSL 语法与保真约束

1. **报文头**：首行固定为 `[<task_or_msg_id>][<PacketType>]`，便于日志检索与幂等去重（例如 `[T-104][Handoff]`、`[T-104][MERGE_READY]`）。
2. **键值与缩进块**：
   - 单值元数据写作单行 `key=value`（键名采用小写下划线 `snake_case`）；强相关短字段可同行空格分隔（如 `slot=12 window=10m`）。
   - 多步指令、护栏清单、检查结果写作 `key:` 加换行两空格缩进 `- item` 或 `sub_key=value`。
3. **事实、推断与预期分离**：
   - `observed`：已实际运行并观测到的客观输出、退出码、本地 `git rev-parse HEAD` / `git status --short` 或报错原文摘要。
   - `inferred`：基于观测事实得出的根因判断或假设。
   - `expected`：契约或门禁要求的预期状态。
   - **严禁将预测、静态阅读结论或聊天记忆中的旧槽位快照冒充为 `observed` 实测证据。**
4. **不可压缩的安全边界**：
   - 否定约束（`scope_deny`、`no_force_push`、`no_merge`）、独占写锁（`write_lock`）、回滚引用（`rollback`）与未验证边界（`unverified`）必须显式写出，不得为节省 Token 省略。
   - **测试诚实性**：测试统计必须拆分 `passed`、`failed`、`skipped`；**`skipped` 严禁计入通过数**。
5. **增量通信（Delta-Only Follow-ups）**：
   - 首次 `Handoff` 给出完整目标、范围、护栏与验收命令；后续同任务追单仅发送 `[<id>][Delta]` 状态增量，但**凡涉及权限或修改边界变更，必须完整重述新边界**。

---

## 4. 标准 Wire DSL 报文模板全集

以下模板全部采用通用工程占位符（示例 SHA 如 `11111111...`、示例槽位 `slot=12`），各项目可直接复制裁剪，无需任何专用解析器。

### 4.1 `[<id>][Handoff]` — 任务派发与硬护栏

用于唯一在岗派单人（常规为 `00-Exec-Mgr`，显式兜底时为 `00-Lead`）向固定模块槽位（`01..0N`）或临时受管 Worker 派发可执行任务契约。

#### (a) `T0/T1` 轻量快路径（6 行极简包，零仪式）

低风险单模块小改无需完整 25 行仪式，直接使用 6 行紧凑包：

```text
[T-019][Handoff]
type=handoff risk=T1 dispatcher=00-Exec-Mgr slot=01
branch=fix/empty-state-copy base=1111111111111111111111111111111111111111
scope_allow=apps/web/src/components/EmptyState.tsx,apps/web/test/**
steps=fix empty-state copy; add unit test; enforce linear merges=0 and zero secrets
accept=npm --prefix apps/web test -- EmptyState -> failed=0 | output=Receipt|Hold
```

对应的 6 行快路径回执：

```text
[T-019][Receipt]
type=handoff slot=01 ref=issue-19 status=ready_for_review
branch=fix/empty-state-copy base=11111111 head=33333333 tree=44444444 merges=0 worktree_clean=true
checks=npm --prefix apps/web test -- EmptyState -> passed=6 failed=0 skipped=0
unverified=none
rollback=git revert 33333333
```

#### (b) `T2–T4` 完整任务派发契约：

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
  - rebase onto base SHA linearly; enforce git rev-list --count --merges base..HEAD == 0
  - skipped tests do NOT count as passed; report exact pass/fail/skip counts
  - keep implementation lean and maintainable; zero speculative hardening or plaintext secrets
  - enforce placement=remote_only local_fallback=deny for heavy builds/tests/emulators (fallback to remote CI if LAN SSH is down)
  - do NOT push to main, merge PR, or touch external collaborator branches/real credentials/production endpoints
steps:
  - update refresh-token replay guard per contracts/auth-v2.yaml#L45-L82
  - add deterministic replay and clock-skew unit tests in tests/auth/
  - run fast-path lint, contract check, and unit suite
accept:
  - cmd: npm --prefix services/auth run lint -> exit 0
  - cmd: npm --prefix services/auth test -- --runInBand -> failed=0, replay tests executed (not skipped)
  - cmd: git diff --check 1111111111111111111111111111111111111111..HEAD -> exit 0
output=Receipt(base,head,tree,checks,unverified,rollback) | Hold(failed_stage,observed,inferred,resume)
```

### 4.2 `[<id>][Co-Review]` — 高风险限时脱敏只读协审

用于 `00-Lead` 或 `00-Exec-Mgr` 在 `T2–T4`、跨模块契约变更或复杂重构合入前，唤醒**只读协审主控（`00-RO-Reviewer`）**（或槽位内部快速协审模型）针对冻结提交（`candidate` 与 `tree` SHA）进行限时独立核查。

#### 发起协审请求（`question`）：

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
  - services/auth unit: passed=24 failed=0 skipped=1 (hardware_hsm_optional)
closure:
  - fixed race condition on concurrent refresh flagged in prev=22222222
  - added atomic compare-and-swap token rotation check
review=CAS atomicity, backward compatibility with v1 clients, lean error handling, zero plaintext secrets
diff=git diff 1111111111111111111111111111111111111111..3333333333333333333333333333333333333333
integrity=worktree_clean,linear_history(merges=0),scope_within_allowlist,desensitized=true
output=PASS_BOUNDED|BLOCKING|INSUFFICIENT_EVIDENCE + findings + evidence
```

#### 协审裁决回包（`Co-Review-Verdict`）：

协审模型严禁修改被审分支、严禁向 `01..0N` 广播派单，必须在 `window` 时限内核验冻结 `candidate` / `tree` SHA 一致性并给出三态裁决之一（全局统一规范枚举，不再混用简写）：
- `PASS_BOUNDED`：在已声明验证边界内通过，无 P0/P1 阻塞缺陷（P2 风格或非阻塞微调一律写入 `non_blocking` 并顺延至下个里程碑工单，绝不卡审）。
- `BLOCKING`：仅用于 **P0/P1 级**功能正确性、稳定性、契约破坏、越界修改或明文密钥缺陷，必须退回修复。
- `INSUFFICIENT_EVIDENCE`：关键路径未实测、`skipped` 掩盖核心验收或 SHA 与工作区不一致。

```text
[T-104][Co-Review-Verdict]
type=handoff
reply_to=T-104/Co-Review
role=ro_reviewer
ref=issue-104 PR#48
candidate=3333333333333333333333333333333333333333
tree=4444444444444444444444444444444444444444
verdict=PASS_BOUNDED
findings:
  - non_blocking: clock-skew tolerance constant (30s) in token_guard.ts#L64 should be documented in contracts/auth-v2.yaml
bounded_risks:
  - optional HSM hardware path (skipped=1) not exercised in local software test; covered by staging gate
evidence:
  - verified git rev-parse candidate^{tree} == 4444444444444444444444444444444444444444
  - verified diff touches only services/auth/**, contracts/auth-v2.yaml, tests/auth/**
  - inspected CAS rotation boundary and zero plaintext secrets in diff
```

### 4.3 `[<id>][Receipt]` — 模块完工交付回执

执行槽位完成开发与实测后回传唯一派单人（`00-Exec-Mgr` 或 `00-Lead`）的标准回执，所有 SHA 与测试计数必须由本地目标工作树直接实测得出：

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
  - git diff --check 1111111111111111111111111111111111111111..3333333333333333333333333333333333333333 -> exit 0
remote_hygiene:  # required whenever remote wrap-job / cloud CI heavy offload is used
  - placement=remote_only local_fallback=deny node=remote-build-01 src_sha256=aaaa... artifact_sha256=bbbb... cleanup=CLEANUP_OK free_gib=68
unverified:
  - HSM PKCS#11 hardware signing test skipped locally (no physical dongle attached); requires hardware CI runner
deps_and_order:
  - merge contracts/auth-v2.yaml (included here) before client PR#49 consumes refresh_v2 endpoint
rollback:
  - stateless guard; git revert 3333333333333333333333333333333333333333 restores v1 refresh acceptance without DB migration
next=exec_mgr_precheck_and_submit_merge_ready
```

### 4.4 `[<id>][MERGE_READY]` — 执行经理向 Lead 提交合入就绪卡（`00-Exec-Mgr` → `00-Lead`）

`00-Exec-Mgr` 在目标工作树亲测 `git rev-parse HEAD`、`git status --short`、定向回归与必要只读复核均通过后，向 `00-Lead` 发送单张紧凑 `MERGE_READY` 交付卡（与 `[Receipt]` 统一使用 `ref` / `base` / `head` / `tree` / `rollback` 键名）；`00-Lead` 核验一次 `tree` 一致性后，按负责人书面授权推进 `git push`、开 PR、盯 CI、线性合入与槽位回收：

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
  - npm --prefix services/auth test -- --runInBand -> passed=24 failed=0 skipped=1 (optional_hsm)
reviewer_verdict=PASS_BOUNDED (00-RO-Reviewer @ 33333333)
rollback=git revert 3333333333333333333333333333333333333333 (base=11111111)
next=verify_tree_then_authorized_push_pr_ci_linear_merge_and_update_active_ledger
```

### 4.5 `[<id>][Urgent-Bench]`、`[BenchReceipt]` 与一行 FYI — 紧急台架 / 现场排障直派例外

用于强时效真机台架或现场排障（如 USB 刷写、ADB/串口抓包、应急诊断）。前台（或负责人）**直接向被指操作者下发单次直派（操作者立即执行，无需等 `[ACTIVE]` 账本先改表）**，并同步向 `00-Exec-Mgr` 与 `00-Lead` 抄送 `type=status` 的一行 FYI：

#### (a) 前台 → 指定操作者（`handoff`，立即执行）：

```text
[T-209][Urgent-Bench]
type=handoff
mode=urgent_bench_direct_dispatch
ref=issue-209
slot=03
head=6666666666666666666666666666666666666666
operator=03-device
action=flash_and_capture_uart_boot_log_on_connected_bench_unit
guards:
  - execute immediately without waiting for [ACTIVE] ledger update
  - do NOT rebase, push, or alter unrelated branches on slot=03
  - report raw observed log snippet and exit code directly to Front-Desk
output=BenchReceipt(ref,slot,head,observed_result,device_state)
```

#### (b) 指定操作者 → 前台（`[BenchReceipt]`，实测回执）：

```text
[T-209][BenchReceipt]
type=handoff
mode=urgent_bench_direct_dispatch
ref=issue-209
slot=03
head=6666666666666666666666666666666666666666
observed_result=flash_ok(exit=0); uart_boot_ready_ms=840
device_state=idle_bench_ready
```

#### (c) 前台 → `00-Exec-Mgr` & `00-Lead`（单行 `type=status` FYI，绝不唤醒回执）：

```text
[FYI][Urgent-Bench] type=status ref=issue-209 slot=03 head=66666666 operator=03-device action=usb_flash_and_boot_log exec_mgr=PAUSE_SLOT_03 lead=BACKFILL_ACTIVE_LEDGER_TAKEOVER_AND_RELEASE
```

> 说明：`00-Exec-Mgr` 收到一行 FYI 后立即暂停触碰 `slot=03`（无需回复空确认）；`00-Lead` 在共享 `[ACTIVE]` 表补记临时接管与动作结束后的槽位释放。

### 4.6 `[<id>][Hold]` — 实测门禁拦截与根因上报

当遇到脏工作树、基线漂移、契约冲突、环境缺失或权限不足时，执行者立即停止盲目重试并上报 `Hold`：

```text
[T-104][Hold]
type=handoff
slot=12
ref=issue-104 PR#48
status=blocked
failed_stage=pre_rebase_integrity_gate
observed=origin/main advanced to 5555555555555555555555555555555555555555 modifying contracts/auth-v2.yaml#L50-L71
inferred=upstream contract change renamed rotation_window_sec to grace_period_ms, conflicting with task spec
expected=clean contract alignment before rebasing slot-12 branch
action=HOLD_REBASE_AND_PUSH
options:
  - A(recommended): adopt upstream grace_period_ms field name and rebase onto 55555555
  - B: freeze on base=11111111 until 00-Lead reconciles contract version
resume=dispatcher confirms option A or B with updated base SHA
evidence=git log --oneline 11111111..55555555 -- contracts/auth-v2.yaml
```

### 4.7 `[<id>][Delta]` — 增量追单与边界重述

解除阻塞或追加指令时，只传增量并显式重述变化后的授权边界：

```text
[T-104][Delta]
type=handoff
dispatcher=00-Exec-Mgr
slot=12
ref=issue-104 PR#48
delta=adopt option A (grace_period_ms); authorized rebase onto new base
new_base=5555555555555555555555555555555555555555
constraint=keep scope_allow unchanged; rerun full auth unit suite; no merge without separate owner grant
output=Receipt
```

### 4.8 `[<id>][Stall-Rescue]` — 僵死会话识别与无损 WIP 槽位接管

当目标执行会话出现只读僵死指纹（无输出 + 文件 `mtime` 停滞 + 无活跃构建/测试子进程持续 `> 15–30m`）时，先冻结原会话对该槽位的写权，再原地保留未提交 WIP 将写锁安全转交接管者：

```text
[T-104][Stall-Rescue]
type=handoff
dispatcher=00-Exec-Mgr
slot=12
ref=issue-104
previous_owner=slot-12-coder-b (frozen_revoked=true)
new_owner=slot-12-coder-a
write_lock=exclusive:slot-12
observed_hang=idle_35m; zero active build/test child processes; 3 dirty WIP files unchanged since 10:12Z
wip_state=preserve_in_place (git status --short: M services/auth/guard.ts, A tests/auth/replay.spec.ts)
guards:
  - do NOT stash, reset --hard, or clean existing WIP files; inspect diff first and finish cleanly
  - enforce pure linear history: git rev-list --count --merges base..HEAD == 0
output=Receipt | Hold
```

### 4.9 `[<id>][REVOKE]` 与 `[<id>][Takeover]` — 紧急制动与在线会话轮换

#### (a) `[<id>][REVOKE]` — 紧急撤销授权 / 冻结写动作

负责人叫停在途操作或发现阻断缺陷时立即下发；任何中转方必须显式标注 `exec_state=FORWARDED_NOT_EXECUTED` 防止二次误执行：

```text
[T-104][REVOKE]
type=handoff
issuer=Front-Desk
exec_state=FORWARDED_NOT_EXECUTED
scope=PR#48,slot=12
action=FREEZE_PUSH_MERGE_AND_BUILD_IMMEDIATELY
reason=owner_spotted_contract_regression_hold_until_delta
resume=wait_for_explicit_owner_regrant
```

#### (b) `[<id>][Takeover]` — 在线会话轮换与旧会话黑名单同步

切换模型账号/套餐或替换活跃会话后，广播路由同步报文，确保零双派单官与最新 `origin/main` 基线一致：

```text
[ROTATE-01][Takeover]
type=handoff
role=00-Exec-Mgr
status=TAKEOVER_ACK
verified_main=7777777777777777777777777777777777777777
blacklisted_old_sessions=session-old-exec,session-old-slot02
active_route=all_01_to_0N_receipts_to_new_00_exec_mgr
```

---

## 5. 传输安全、非盲重放与脱敏铁律

### 5.1 无 BOM UTF-8 临时文件传输（CLI 自动化 vs. 普通 IDE 直贴）

- **CLI / 编排器自动化投递**：当跨模型消息、GitHub Issue/PR 评论或派单包含多行文本、反引号、美元符号 `$`、引号或路径时：
  1. **强制走文件参数**：先将报文以 **UTF-8 without BOM（无 BOM UTF-8）** 写入系统临时目录（如 `$TMPDIR` / `$env:TEMP` 下带随机 UUID 的独立文件），再通过 `--body-file` / `--text-file` / `--spec-file` 传入（在 Windows PowerShell 5.1 中切勿用默认 `Set-Content` 写 UTF-16/BOM，统一使用 `[System.IO.UTF8Encoding]::new($false)`）。
  2. **严禁 Shell 内联拼接**：禁止在 Bash/PowerShell 双引号字符串中直接内联多行报文（防止 `$(cmd)` 或 `` `cmd` `` 被 Shell 提前求值注入），也避免在低管道缓冲环境下使用超大 Heredoc 引发挂起；单行简单标志值一律使用单引号包裹。
  3. **阅后即删**：投递命令返回成功后立即删除临时报文文件，不在工作树或主目录残留草稿。
- **普通单机 IDE 模式**：人工在 IDE 对话框之间复制粘贴 Wire DSL 代码块时，**直接粘贴正文即可，无需创建任何临时文件**。

示例（PowerShell 安全投递模式）：

```powershell
$msgFile = Join-Path ([System.IO.Path]::GetTempPath()) ("wire-" + [guid]::NewGuid().ToString("N") + ".txt")
$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
[System.IO.File]::WriteAllText($msgFile, $wirePayload, $utf8NoBom)
try {
    gh pr comment 48 --body-file $msgFile
} finally {
    Remove-Item -LiteralPath $msgFile -Force -ErrorAction SilentlyContinue
}
```

示例（POSIX Shell 安全投递模式）：

```bash
msg_file="$(mktemp "${TMPDIR:-/tmp}/wire.XXXXXXXX.txt")"
trap 'rm -f "$msg_file"' EXIT
printf '%s\n' "$wire_payload" > "$msg_file"
gh pr comment 48 --body-file "$msg_file"
```

### 5.2 100% 工具中立、零密钥与零隐私对外协作红线

在任何跨模型报文（特别是发往外部或异构协审模型的 `[Co-Review]` 载荷）、公开 GitHub Issue、PR、评论、Release Notes、团队看板与仓库文档中，执行**零容忍脱敏与工具中立原则**：

- **100% 工具中立（对外协作面零内部编排痕迹）**：在公开 GitHub Issue、PR、评论、Release Notes 与外部协作看板中，**严禁出现内部 AI 模型名称、智能体槽位 ID、内部编排工具命令或内部调度术语**；统一使用面向问题与产物的工程语言（如复现步骤、允许路径、验证命令、`Closes #N`、产物 URL 与 SHA-256）。
- **零凭据**：严禁包含任何 API Key、Bearer Token、私钥、Cookie、数据库连接串或内网签名密钥。
- **零生产隐私**：严禁包含真实用户个人信息（PII）、真实用户内容/业务报文原文、生产账单或未脱敏线上日志。
- **零主机指纹与本地路径**：严禁暴露真实生产/内网 IP 地址与主机名、真实硬件设备序列号、完整内部编排会话 UUID、个人本地用户名或本地文件系统绝对路径（内部 Wire 报文统一使用仓库相对路径或 `<WORKTREE_ROOT>/slot-12` 等占位符）。

### 5.3 投递状态未知（`outcome_unknown`）禁止盲目重放

若编排投递命令超时或返回不确定结果（`outcome_unknown` / 网络断开），**严禁直接重放会触发代码修改、Push、合并或硬件刷写的 `handoff` 报文**。发送方必须先只读核验目标收件箱、目标工作树 `git rev-parse HEAD` / `git status --short` 或远端分支 SHA，确认未送达且未产生副作用后，方可带着明确新状态重发。

---

## 6. 普通 IDE 模式与自动编排模式的兼容落地

- **已配置编排器（如多 Agent CLI / 守护调度系统）**：前台与 `00` 三元主控直接通过编排命令 + 无 BOM UTF-8 `--body-file` 投递上述 Wire DSL 报文；对人类负责人的聊天窗口仅呈现“结论先行”的对人轨道摘要与待决策卡片。
- **普通单机 IDE 模式（无自动跨会话通道）**：派单人生成 `[<id>][Handoff]` 代码块，人类负责人复制粘贴至对应模块会话；模块完工后输出 `[<id>][Receipt]`（或由 `00-Exec-Mgr` 汇总 `[MERGE_READY]`），同时在 PR 中保留人类可读的交付摘要。协议语义与工程护栏在两种模式下完全一致。
