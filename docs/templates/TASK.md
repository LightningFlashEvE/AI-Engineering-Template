# 任务契约卡（非 GitHub 场景纯文本版）

> **单一真源说明**：
> - **GitHub Issue（Human Track 规范主源）**：直接使用结构化表单 [`.github/ISSUE_TEMPLATE/task.yml`](../../.github/ISSUE_TEMPLATE/task.yml)。
> - **跨模型派单（Wire Track 规范主源）**：直接复制 [docs/standards/WIRE_PROTOCOL.md](../standards/WIRE_PROTOCOL.md) 中的 `T0/T1` 6 行快路径或 `T2–T4` `[<id>][Handoff]` 模板（本文不再重复粘贴 Wire 报文以防漂移）。

仅在无 GitHub Issue（如本地看板、Linear 或纯文本协作）时，复制以下极简任务检查表：

- **任务 ID / 目标与背景**：
- **风险等级（`T0–T4`）/ 唯一派单人 / 负责槽位与写锁**：`[例如：T2 / 00-Exec-Mgr / slot-02 (write_lock=exclusive:slot-02)]`
- **基准分支与 Base SHA**：`[origin/main @ <40-char-sha>]`
- **允许范围（`scope_allow`）/ 禁止范围（`scope_deny`）**：
- **前置依赖与跨模块契约**：
- **验收标准与确定性实测命令**（`skipped` 不计入 `passed`；交付前验证 `git rev-list --count --merges base..HEAD == 0`）：
- **权限边界、零明文密钥脱敏与回滚方案**：
