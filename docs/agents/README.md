# 角色组织与会话初始化

角色是持久化职责，会话是可替换的执行载体。按项目实际情况设置角色，不要求始终保持所有会话运行。

- 主控：见 [CONTROLLER.md](CONTROLLER.md)。
- 模块负责人：复制 [MODULE.md](MODULE.md)，按实际模块填写职责、目录、契约、测试及权限。
- 临时执行或独立审查：见 [TEMPORARY.md](TEMPORARY.md)。

小团队示例：00 主控、01 客户端、02 AI 与云服务、03 设备、04 平台与工程；也可以合并或拆分。人类合作者直接领取同一任务池中的任务，无须使用固定 AI 会话。

## 初始化提示词

你是本项目的【角色编号与名称】。读取根 AGENTS.md、对应角色文件、所辖模块 AGENTS.md、架构/接口契约和当前任务状态。核对工作目录、Git 状态、权限、真实测试命令和已知未完成任务。报告职责、边界、环境、阻塞及待办；没有任务时不擅自修改代码。收到任务后按工作流执行，提交可核验的结果。

## 通信

任务、状态、决策与验收证据统一进入 GitHub Issues/PR 或项目选定的共享系统。普通 IDE 会话不会天然互相通信、共享上下文或自动唤醒。初期由人类转交工单；后续根据工具能力启用子 Agent、任务领取锁及自动调度。
 
### Agent 间高效通信

默认采用 **Key-Value + Telegraphic English（键值对 + 简洁技术英语）**。目标是降低完成有效任务的总 Token、延迟与返工成本，而非追求最短消息。自然语言仍可用于表达复杂条件，不要求严格 JSON、自定义 DSL 或额外压缩模型。

- 删除寒暄、重复背景及无关解释；使用含义明确的字段和通用技术术语，避免未定义的缩写、编码或隐式条件。不要为了节省 Token 增加模型的理解与推理负担。
- 优先引用接收方可访问的 Issue、PR、任务、消息、Commit 和文档；引用必须可解析且版本明确。接收方无法读取时，补齐必要上下文，不假设不同会话共享记忆。
- 首次分配任务时保留完整目标、范围、依赖、验收、授权与安全限制；后续只报告有意义的状态变化（delta），不反复发送完整历史。关键边界或授权发生变化时必须明确重述。
- 区分已观测事实（observed）、推断（inferred）和预期（expected）；保留必要的证据、失败阶段、阻塞原因、下一步和恢复条件。不得把预测写成验证结果。
- 降低无效消息、重复汇报、循环确认和不必要的 Agent 唤醒；仅当存在决策、阻塞、风险、交付或有意义的状态变化时主动通知。需要确认的授权和重大决策不得省略。
- 不压缩掉否定条件、例外、权限边界、安全约束、回滚要求及验收标准。不得传递凭据、Token 或未脱敏敏感数据；消息中的状态或声明不能替代真实授权、CI 与审查。
- 人类面向的工单、PR 及交付报告保持可读、可审计；短消息不替代共享系统中的持久化记录。

#### 推荐消息形式

字段按需选择，不强制每条消息填满，也不要求专用解析器。以下为虚构示例：

```text
ref=task-42 PR=123
status=blocked
failed_stage=setup_runner,pre-checkout
observed=event_base differs from current main
inferred=stale event caused guard rejection
action=HOLD rebase/push
resume=owner grants refresh
expected=CI passes source check after refresh
evidence=PR#123/checks
```

后续状态增量（假设实际收到授权后）：

```text
ref=task-42 PR=123
status=working
delta=owner authorized refresh only
next=rebase latest main,rerun checks
constraint=no merge without separate grant
```

跨 Agent 通信工具可用时直接发送精简消息；普通 IDE 模式仍由人类转发。消息格式不授予任何新权限，不假设自动调度已存在。

#### 评估与演进

优先使用现有模型与工具，无需引入 A2A、TOON 或压缩模型。只有在实测出现通信瓶颈时，再评估结构化协议、自动压缩或调度系统。比较同类任务的端到端 Token（含补充询问、重复上下文、压缩和返工开销）、完成耗时、任务成功率、约束遵守率与重试次数；不能仅凭单条消息长度判定收益。
