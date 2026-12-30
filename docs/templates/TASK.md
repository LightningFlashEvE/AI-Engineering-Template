# 任务契约卡（非 GitHub 场景纯文本版）

> **单一真源说明**：
> - **GitHub Issue（Human Track 规范主源）**：直接使用结构化表单 [`.github/ISSUE_TEMPLATE/task.yml`](../../.github/ISSUE_TEMPLATE/task.yml)。
> - **跨模型派单（Wire Track 规范主源）**：直接复制 [docs/standards/WIRE_PROTOCOL.md](../standards/WIRE_PROTOCOL.md) 中的 `T0/T1` 6 行快路径或 `T2–T4` `[<id>][Handoff]` 模板（本文不再重复粘贴 Wire 报文以防漂移）。

仅在无 GitHub Issue（如本地看板、Linear 或纯文本协作）时，复制以下极简任务检查表（坚守 `1 Task = 1 Issue = 1 Assignee`，禁止多人巨无霸工单；对外公开协作保持 100% 工具中立与隐私脱敏）：

- **任务 ID / 目标与背景 / 唯一 Assignee（PR 自动关单 `Closes #N`）**：
- **风险等级（`T0–T4`）/ 写锁边界与流水线状态**（活跃编码或零冲突热备；公开协作面板不填内部槽位 ID 或编排会话句柄）：`[例如：T2 / active-coding | hot-standby (disjoint files: services/auth/**)]`
- **基准分支与 Base SHA**：`[origin/main @ <40-char-sha>]`
- **允许范围（`scope_allow`）/ 禁止范围（`scope_deny`）**：
- **前置依赖、薄契约与算力约束**（重构建/批量测试/模拟器/WSL/容器强制 `placement=remote_only local_fallback=deny`）：
- **验收标准与确定性实测命令**（`skipped` 不计入 `passed`；交付前验证 `git rev-list --count --merges base..HEAD == 0`；QA 验收单另附 `What to test / What to return / Direct URL / SHA-256`）：
- **权限边界（外部分支零触碰）、零明文密钥脱敏与回滚方案**：
