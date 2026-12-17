# 任务契约卡（双轨模板）

> **使用说明**：Issue 工单中使用第 1 部分便于人类阅读和讨论；唯一在岗派单人（常规 `00-Exec-Mgr`，显式兜底时 `00-Lead`）向执行槽位或临时受管 Worker 派发任务时，直接使用第 2 部分紧凑英文 `[Handoff]` 报文（详见 [../standards/WIRE_PROTOCOL.md](../standards/WIRE_PROTOCOL.md)）。

## 1. 对人轨道：工单说明（Human Track）

- **Issue / 任务 ID**：
- **目标与业务背景**：
- **风险等级（`T0–T4`）、唯一派单人与负责槽位**：
- **基准分支 / Base SHA**：
- **允许修改范围（`scope_allow`）/ 禁止触碰范围（`scope_deny`）**：
- **前置依赖与接口契约**：
- **验收标准与真实测试命令（`skipped` 不计通过）**：
- **权限、零明文密钥脱敏与回滚要求**：

---

## 2. 对模型轨道：派单报文（Wire Track `[Handoff]`）

```text
[<task-id>][Handoff]
type=handoff
dispatcher=<00-Exec-Mgr|00-Lead>
slot=<slot-id>
ref=<issue-id>
risk=<T0|T1|T2|T3|T4>
branch=<feat-or-fix-branch>
base=<40-char-base-sha>
write_lock=exclusive:<slot-id>
scope_allow=<glob-1>,<glob-2>
scope_deny=<protected-glob-1>,<protected-glob-2>
guards:
  - verify clean worktree via git rev-parse HEAD && git status --short; never stash/reset/clean unknown dirty files
  - pure linear history: git rev-list --count --merges base..HEAD == 0
  - skipped tests excluded from pass count; keep code lean and maintainable; zero plaintext secrets/PII/host-IPs
  - no push to main or merge without explicit owner grant
steps:
  - <step-1>
  - <step-2>
accept:
  - cmd: <exact-lint-or-build-cmd> -> exit 0
  - cmd: <exact-test-cmd> -> failed=0
output=Receipt(base,head,tree,checks,unverified,rollback) | Hold(failed_stage,observed,inferred,resume)
```
