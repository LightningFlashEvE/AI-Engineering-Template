## 关联任务与负责槽位

- 任务 / Issue：
- 唯一派单人 / 执行槽位 / 分支基线（`base` -> `head`）：

## 目标与变更范围

## 契约 / 跨模块影响

## 实测证据（`skipped` 不计入通过）

- 实际执行命令：
- 计数结果（`passed / failed / skipped`）：
- 未执行或跳过边界及原因：

## 只读协审与门禁自检

- 只读协审结论（`T2–T4` 适用：`00-RO-Reviewer` 或模块快速功能协审 `PASS_BOUNDED / BLOCKING / INSUFFICIENT_EVIDENCE`）：
- [ ] 变更严格限于任务允许范围（`scope_allow`），实现简洁可维护、无过度设计
- [ ] 本地工作树直验通过（`git rev-parse HEAD`、`git status --short` 干净），纯线性单父历史（`merges == 0`）且 `git diff --check` 通过
- [ ] 契约与必要文档已同步更新
- [ ] 零明文密钥、零生产隐私、零真实主机 IP / 本地个人路径泄漏
- [ ] 已如实声明未测边界、回滚方案及待人工审批事项

## 风险、兼容性、生产影响及回滚方案
