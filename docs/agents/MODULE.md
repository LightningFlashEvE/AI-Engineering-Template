# 模块槽位角色模板（`01..0N` · 按项目复制填写）

- **槽位编号与名称**：`[例如：01 · 客户端 / 02 · 核心服务]`
- **职责与负责目录（`scope_allow`）**：`[填写业务职责、允许写入目录、公共契约路径]`
- **禁止越界路径（`scope_deny`）**：`[填写其他模块受保护目录、基础设施/生产配置、未授权契约文件]`
- **专属工作树与环境**：`[固定槽位工作树标识，例如 slot-01；真实 setup / lint / test / build 命令与隔离端口]`

## 标准执行工作流

1. **接单静默校验**：接收 `[<id>][Handoff]` 任务卡 -> **不发送 `"Got it"` 空回执** -> 核对槽位独占写锁（`write_lock=exclusive:<slot>`）、允许路径与基准 `base` SHA。
2. **工作树安全与纯线性基准**：
   - 执行 `git status --short` 确认工作区无残留未提交改动（发现未知脏改动立即上送 `[<id>][Hold]`，严禁擅自 `stash` / `reset` / `clean`）。
   - 执行 `git fetch origin` 并从指定 `base` 创建或纯线性变基任务分支（`git rebase`，确保 `git rev-list --merges <base>..HEAD == 0`，不在功能分支内引入 `git merge` 提交）。
3. **范围内开发与实测**：仅在 `scope_allow` 范围内编码与补充测试，运行模块分层快速检查与必测用例；如实区分 `passed`、`failed`、`skipped`（**`skipped` 绝不计入通过**）。
4. **交付回执与修订**：Commit（获授权后 Push / 创建或更新 PR）-> 按 [../standards/WIRE_PROTOCOL.md](../standards/WIRE_PROTOCOL.md) 回传 `[<id>][Receipt]`（附精确 `base` / `head` / `tree` SHA、实测命令计数、未测边界与回滚方案），并在 PR 中填写人类可读交付摘要（参考 [../templates/HANDOFF.md](../templates/HANDOFF.md)）。
5. **收尾复用**：响应 CI 与 `00-CoReview` 审查意见 -> 确认 PR 已合并至主线 -> 安全清理本地已合并任务分支，固定槽位工作树切回干净基准待命。

## 权限与异常拦截

- 仅允许在已获写锁与授权范围内开发、测试与提交；严禁擅自合并主线、越界改其他槽位代码、接触真实密钥或操作生产/真实设备。
- 遇到跨模块契约冲突、上游基线漂移或环境门禁失败时，立即停止猜测性修改并发送 `[<id>][Hold]` 上报根因与可选方案。
