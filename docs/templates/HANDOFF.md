# 任务交付报告（双轨模板）

> **使用说明**：面向人类审阅者（如 PR 描述、工单结项）填写第 1 部分可读摘要；模块槽位向派单人（`00-Exec-Mgr` / `00-Lead`）回传使用第 2 部分紧凑英文 `[Receipt]`；`00-Exec-Mgr` 验收完毕交由 `00-Lead` 推进授权推送与线性合入时使用第 3 部分 `[MERGE_READY]` 卡（完整规范见 [../standards/WIRE_PROTOCOL.md](../standards/WIRE_PROTOCOL.md)）。

## 1. 对人轨道：可读交付摘要（Human Track）

- **结论与当前状态**：`[一句话说明已完成什么、是否就绪待审或待授权合入]`
- **关联任务 / 派单人 / 负责槽位**：`[Issue 编号 / 00-Exec-Mgr 或 00-Lead / slot 标识]`
- **分支与本地直验基线**：`[branch | base SHA -> head SHA | merges=0 | git status --short 干净]`
- **修改范围与契约影响**：`[涉及模块目录、是否有跨模块接口/Schema 变化]`
- **实测证据（`skipped` 不计入通过）**：
  - 执行命令与环境：
  - 计数结果：`passed=X, failed=0, skipped=Y`
  - 未覆盖 / 跳过边界及原因：
- **只读协审结论（`T2–T4` 适用）**：`[PASS_BOUNDED / BLOCKING / INSUFFICIENT_EVIDENCE 及关键发现]`
- **兼容性、回滚方案与建议合并顺序**：
- **待负责人拍板事项**：

---

## 2. 对模型轨道：模块完工回执（Wire Track `[Receipt]`）

```text
[<task-id>][Receipt]
type=handoff
slot=<slot-id>
ref=<issue-or-pr>
status=ready_for_review
branch=<task-branch>
base=<40-char-base-sha>
head=<40-char-head-sha>
tree=<40-char-tree-sha>
merges=0
worktree_clean=true
files_changed=<count>
checks:
  - <exact-command-1> -> exit 0
  - <exact-command-2> -> passed=<n> failed=0 skipped=<m> (skipped_not_counted_as_pass)
unverified:
  - <explicit-untested-boundary-and-reason>
deps_and_order:
  - <upstream-or-downstream-merge-order>
rollback:
  - <exact-revert-or-fallback-step>
next=exec_mgr_precheck_and_submit_merge_ready
```

---

## 3. 执行经理交付卡（`00-Exec-Mgr` → `00-Lead` `[MERGE_READY]`）

```text
[<task-id>][MERGE_READY]
type=handoff
from=00-Exec-Mgr
to=00-Lead
item=<task-id>
slot=<slot-id>
branch=<task-branch>
base_sha=<40-char-base-sha>
head_sha=<40-char-head-sha>
head_tree=<40-char-tree-sha>
merges=0
worktree_clean=true
targeted_tests:
  - <exact-command> -> passed=<n> failed=0 skipped=<m>
reviewer_verdict=<PASS_BOUNDED|N/A(T0-T1)>
rollback_ref=<git revert head_sha / base_sha>
next=verify_head_tree_then_authorized_push_pr_ci_linear_merge_and_update_active_ledger
```
