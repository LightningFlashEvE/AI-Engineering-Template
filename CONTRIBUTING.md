# 人类与 AI 统一协作规范

所有执行者（人类合作者与各槽位 AI 智能体）共享同一任务池、任务分支规则、接口契约、诚实测试要求与 PR 门禁。人类合作者可使用各自独立的电脑、任意 IDE 或自有 AI 辅助工具，无需加入固定 AI 编排会话。

1. 阅读项目根 `AGENTS.md` 及目标模块规范，确认工单归属与槽位写锁，避免并发覆盖同一模块。
2. 从已确认基准创建短生命周期任务分支；并行开发采用独立工作树或独立本地克隆，保持功能分支纯线性单父历史（零内部 `git merge` 提交）。
3. 在允许范围内实现与测试；如实记录 `passed / failed / skipped` 计数（`skipped` 不计入通过）及未验证边界。
4. 按实际权限创建 PR，关联工单，附上可读交付摘要、实测证据、契约影响与回滚方案（跨模型协作同步回传 `[Receipt]`）。
5. 响应分层 CI 检查与对抗协审（`00-CoReview` 或人类审查者）意见；由主控协调跨模块依赖与合并顺序。
6. 在仓库分支保护、正式审批及负责人授权全部满足后合入主线；同步更新契约/文档并安全回收临时分支。

严禁泄漏密钥或生产隐私、硬编码个人本地路径/内网 IP、绕过主线保护、擅自部署或丢弃他人未提交代码。安全漏洞请走项目指定的私密报告渠道。

详细规则见 [docs/standards/WORKFLOW.md](docs/standards/WORKFLOW.md)、[docs/standards/HARNESS.md](docs/standards/HARNESS.md) 与 [docs/standards/WIRE_PROTOCOL.md](docs/standards/WIRE_PROTOCOL.md)。
