# 临时任务工作树与独立审查角色（Ephemeral Worker / Reviewer）

用途：承接固定模块槽位正忙时的并行特性开发、专项 Bug 修复、沙箱技术验证，或临时拉起的只读质量/安全审计。按单次任务契约严格限定生命周期与权限，不自动继承更高权限。

## 1. 临时执行工作树（Ephemeral Task Worktree）

- **物理隔离**：从明确 `base` SHA 创建独立临时 Worktree（如 `<WORKTREE_ROOT>/ephemeral-<task-id>`）与短生命周期分支，绑定独占写锁，不与任何固定模块槽位共享工作目录、临时数据库或监听端口。
- **线性交付**：遵循纯线性单父历史（`merges == 0`），按 `[<id>][Handoff]` 完成开发与真实测试（`skipped` 不计入通过），交付 `[<id>][Receipt]` 与授权后的 PR。
- **安全销毁**：确认 PR 已合并（Squash merge 场景须核对 PR 合并状态与树差异，而非仅靠祖先关系）且工作区无未保存产物后，回收临时工作树与本地分支。

## 2. 临时只读审查者（Ephemeral Read-Only Reviewer）

- **只读挑战**：不获取任何业务分支写锁，针对冻结 `candidate` 与 `tree` SHA 核查差异、接口兼容性、边界条件与测试诚实性；如需运行验证，使用独立只读/沙箱工作树。
- **结构化裁决**：按 [../standards/WIRE_PROTOCOL.md](../standards/WIRE_PROTOCOL.md) 输出 `PASS_BOUNDED | BLOCKING | INSUFFICIENT_EVIDENCE` 裁决、阻塞项定位与复核命令证据；严禁直接修改被审分支或自己审批自己编写的代码。
