# 任务交付摘要（非 GitHub 场景纯文本版）

> **单一真源说明**：
> - **GitHub PR（Human Track 规范主源）**：直接使用 [`.github/pull_request_template.md`](../../.github/pull_request_template.md)。
> - **跨模型回执（Wire Track 规范主源）**：模块完工回传 `[<id>][Receipt]`（含可选 `remote_hygiene:`）、执行经理交付 `[<id>][MERGE_READY]`，均以 [docs/standards/WIRE_PROTOCOL.md](../standards/WIRE_PROTOCOL.md) 为唯一真源（本文不再重复粘贴 Wire 报文以防漂移）。

仅在非 GitHub PR 场景（如本地验收记录、工单结项汇报）时，复制以下可读摘要清单（公开渠道保持 100% 工具中立与隐私脱敏）：

- **结论与当前状态**：`[一句话说明已完成内容、是否就绪待审或待合入]`
- **关联任务（`Closes #N`）/ 唯一负责人 / 变更基线**：`[branch | base -> head | tree | merges=0 | git status --short 干净]`
- **变更范围与契约影响**：`[触及模块目录、是否有跨模块接口/Schema 变更]`
- **实测证据（`skipped` 不计入通过）**：
  - 实际运行命令与执行节点（重构建/批量测试标注 `placement=remote_only` 远端节点或云 CI）：
  - 计数结果：`passed=X, failed=0, skipped=Y`
  - 未覆盖 / 跳过边界及原因（如有远端卸荷构建或 CI Flake 重跑，附产物 SHA-256 / Job ID 证明；合成检查摘要须声明不替代真机 QA）：
- **独立协审结论（`T2–T4` 适用，P0/P1 唯一门禁）**：`[PASS_BOUNDED | BLOCKING | INSUFFICIENT_EVIDENCE；P2 建议已顺延至下个里程碑工单]`
- **四阶段发布核对（如涉及发版）**：`[Stage 1 主线合入 | Stage 2 签名候选包 commit/tree/SHA-256/证书一致 | Stage 3 逐设备真机回执 version/main_sha40/artifact_sha256/device/verdict/T1..T4 | Stage 4 逐次人工批准 + 公开下载/更新端点独立回读]`
- **兼容性、回滚方案、合并顺序与待拍板事项**：
