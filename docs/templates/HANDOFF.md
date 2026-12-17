# 任务交付摘要（非 GitHub 场景纯文本版）

> **单一真源说明**：
> - **GitHub PR（Human Track 规范主源）**：直接使用 [`.github/pull_request_template.md`](../../.github/pull_request_template.md)。
> - **跨模型回执（Wire Track 规范主源）**：模块完工回传 `[<id>][Receipt]`（含可选 `remote_hygiene:`）、执行经理交付 `[<id>][MERGE_READY]`，均以 [docs/standards/WIRE_PROTOCOL.md](../standards/WIRE_PROTOCOL.md) 为唯一真源（本文不再重复粘贴 Wire 报文以防漂移）。

仅在非 GitHub PR 场景（如本地验收记录、工单结项汇报）时，复制以下可读摘要清单：

- **结论与当前状态**：`[一句话说明已完成内容、是否就绪待审或待合入]`
- **关联任务 / 唯一派单人 / 负责槽位**：
- **分支与本地工作树直验基线**：`[branch | base -> head | tree | merges=0 | git status --short 干净]`
- **变更范围与契约影响**：`[触及模块目录、是否有跨模块接口/Schema 变更]`
- **实测证据（`skipped` 不计入通过）**：
  - 实际运行命令与环境：
  - 计数结果：`passed=X, failed=0, skipped=Y`
  - 未覆盖 / 跳过边界及原因（如有远端卸荷构建或 CI Flake 重跑，附产物校验/Job ID 证明）：
- **只读协审结论（`T2–T4` 适用）**：`[PASS_BOUNDED | BLOCKING | INSUFFICIENT_EVIDENCE 及关键定位]`
- **兼容性、回滚方案、合并顺序与待拍板事项**：
