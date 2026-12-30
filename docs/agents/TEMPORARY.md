# 临时受管 Worker 与独立审查者（Ephemeral Managed Workers）

定位：按单次任务契约动态拉起、用完即毁的短生命周期隔离执行体（如编排器 `new-child` 子工作树 Worker 或临时独立工作树会话）。严格限定生命周期与权限边界，**不长期常驻，不自动继承更高权限**。

---

## 1. 四大核心适用场景

1. **并行溢出开发（Parallel Overflow）**
   - 当某个固定模块槽位（`01..0N`）已有在途任务占用写锁时，另开临时工作树并行推进第二个互不冲突的任务，严禁在固定槽位内混写两个特性。
2. **一次性独立只读审查（One-Off Independent Read-Only Review）**
   - 针对高风险 PR、大范围重构或测试覆盖存疑的交付，拉起零历史上下文污染的独立只读审查 Worker，锁定冻结 `candidate` 与 `tree` SHA 独立跑验证并给出裁决。
3. **沙箱 PoC 与技术实验（Sandboxed PoC / Spike）**
   - 探索高不确定性的方案选型、性能基准或原型验证；结论落盘至 ADR / Issue 后，实验分支与临时工作树直接销毁，不污染主线或固定槽位。
4. **非仓库工具、插件与辅助脚本（Off-Repo Tools & Plugins）**
   - 开发或调试不属于目标业务主仓库的周边工具、运维辅助脚本、IDE/编排器插件或一次性数据清洗脚本时，**一律使用独立临时受管 Worker 与系统临时目录**，避免污染 `00-Exec-Mgr` 的纯调度上下文或业务固定槽位。

---

## 2. 执行模式规范

### A. 临时写入 Worker（Ephemeral Task Worker）
- **物理隔离**：基于明确 `base` SHA 创建独立临时工作树（如 `<WORKTREE_ROOT>/ephemeral-<task-id>`）与短生命周期分支，绑定专属独占写锁（`write_lock=exclusive:ephemeral-<id>`），隔离监听端口、临时数据库与缓存目录，**严禁触碰任何固定槽位工作树或主工作树**。
- **线性交付与实真源校验**：保持纯线性单父历史（`merges == 0`），交付前直接在本工作树运行 `git rev-parse HEAD`、`git status --short` 与实测命令（`skipped` 不计通过），向派单人（`00-Exec-Mgr` 或 `00-Lead`）回传 `[<id>][Receipt]`。
- **安全销毁**：确认 PR 已合入 `main`（Squash merge 场景须通过 `gh pr view` 与树差异确认，不可仅凭祖先关系盲删）或实验明确放弃并已归档结论后，安全回收临时工作树与本地分支；严禁对未合并脏工作树盲用 `--force`。

### B. 临时只读审查者（Ephemeral Read-Only Reviewer）
- **严格只读**：不获取任何业务分支写锁，禁止改写被审分支、提交代码或自审自写；如需运行本地测试，使用独立只读检出或隔离沙箱目录。
- **聚焦 P0/P1 核心质量（反过度设计）**：按 [../standards/WIRE_PROTOCOL.md](../standards/WIRE_PROTOCOL.md) 输出 `PASS_BOUNDED | BLOCKING | INSUFFICIENT_EVIDENCE` 裁决、精确文件行号与复核命令证据；**仅拦截 P0/P1 级正确性、稳定性、契约破坏、越界或明文密钥缺陷**，P2 级风格/微调一律标为 `non_blocking` 顺延下个里程碑工单，不以假想威胁或 P2 吹毛求疵循环卡审；同步到外部工单/PR 的摘要保持 **100% 工具中立与隐私脱敏**。
