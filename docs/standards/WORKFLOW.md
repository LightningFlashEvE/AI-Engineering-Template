# 任务分级、三元调度、纯线性 Git 与精益协审工作流

## 1. 单人 / 小团队精益迭代与反过度设计准则

治理框架服务于高效交付，而不是制造官僚阻力。所有角色（`00` 三元主控、`01..0N` 模块槽位与临时 Worker）均须遵守：

- **聚焦四项核心工程标准**：**功能正确性、运行稳定性、代码简洁易维护、严禁将真实密钥明文提交进仓库**。
- **拒绝过度设计与假想安全卡审**：在单人或小团队快速迭代阶段，严禁为假想威胁强行堆砌密封签名、重型防御性框架或多层仪式性门禁；协审只拦截真实缺陷、契约回归、越界修改、测试作假与密钥泄漏。
- **按风险分级投入审查成本**：`T0/T1` 低风险任务走单槽位快路径，不强制多轮双签等待；仅对真实爆炸半径较大的 `T2–T4` 变更启用跨模型只读协审与严格门禁。

---

## 2. 任务风险分级（`T0–T4`）

| 级别 | 典型范围 | 最低治理要求 |
| --- | --- | --- |
| **T0** | 文案、样式微调、低风险局部小修 | 明确允许路径、针对性快速测试、遵守主线分支保护 |
| **T1** | 普通单模块特性或常规缺陷修复 | 任务契约卡、独立任务分支、模块单测实跑（`skipped` 不计通过）、PR（无需强制双签等待） |
| **T2** | 复杂模块特性、核心算法/状态机重构 | 需求规格、纯线性变基、槽位快速功能协审或 `00-RO-Reviewer` 只读协审 |
| **T3** | 跨模块协议变更、公共接口/Schema 演进 | `00-Lead` 契约先行、`00-Exec-Mgr` 协调实现与跨模块测试、`00-RO-Reviewer` 协审与显式合并顺序 |
| **T4** | 数据迁移、生产发布、固件刷写、鉴权核心 | 明确人工专项授权、只读协审、已验证回滚预案、真实/预发环境验收 |

任务分级依据**故障爆炸半径与不可逆程度**，不以代码改动行数衡量。任何级别均不得绕过仓库权限与主线保护。

---

## 3. 防撞车调度与零延迟单一真相源

1. **每项 / 每槽位唯一在岗派单人**：
   - 常规 `01..0N` 与临时开发任务由 `00-Exec-Mgr` 统一派单、跟进与验收（仅当 `00-Exec-Mgr` 离线或满载时由 `00-Lead` 显式接手；积压时可横向增加互不重叠的 `00-Exec-Mgr`）。
   - `00-RO-Reviewer` 严格保持纯只读，绝不向 `01..0N` 广播或派单。
2. **紧急台架 / 现场排障直派例外（Zero-Lag Bypass）**：
   - 真机刷写、实时日志排障等强时效动作，由前台（或负责人）向被指操作者单次直发 `[<id>][Urgent-Bench]`（锚定 `item + slot@HEAD`），同时抄送 `00-Exec-Mgr` 与 `00-Lead` 一行 `[FYI][Urgent-Bench]`。
   - **被指操作者立即执行，无需等待 `[ACTIVE]` 表先更新**；`00-Exec-Mgr` 暂停触碰该槽位，`00-Lead` 事后补记账本接管与释放。
3. **唯一可编辑 `[ACTIVE]` 账本 + 本地 Git 实时真源**：
   - 跨会话任务归属与派单权记录在**唯一一张可编辑 `[ACTIVE]` 表**中（列：`item | slot@HEAD | dispatcher/executor | state | next_actor/action | source`，由 `00-Lead` 仅在里程碑更新）。
   - 任何涉及精确提交或工作区干净度的判断，必须在目标工作树直接运行 `git worktree list`、`git rev-parse HEAD` 与 `git status --short` 核实，**禁止二手转述聊天记忆中的旧状态**。

---

## 4. 槽位写锁、模块三模型与纯线性单父历史

- **固定槽位与临时受管 Worker 结合**：
  - 固定领域槽位（`01..0N`）串行复用固定工作树，合并后清理分支并保留槽位目录。
  - 固定槽位忙碌、需独立只读审查、做沙箱 PoC 或开发**非仓库工具/脚本/插件**时，拉起隔离的临时受管 Worker（`ephemeral-<id>`），完工或放弃后安全销毁。
- **槽位独占写锁 + 模块三模型协作**：
  - 同一工作树任意时刻严格遵守 `write_lock=exclusive:<slot>`：固定槽位内部可按需组合 **Writer Lead（唯一写者）+ Fast Functional Co-Reviewer（只读快审）+ Parallel Read-Only Auditor/Helper（并行只读助手）**，后两者严禁写入文件或执行提交。
  - 切换分支前必跑 `git status --short`；**发现未知脏改动立即停手并上送 `[Hold]`，严禁自动 `stash` / `reset --hard` / `clean`**。
- **纯线性单父变基（Pure Linear Single-Parent History）**：
  - 从确认的 `origin/main`（或指定上游依赖 `base` SHA）切出：`git fetch origin && git switch -c <branch> <base_sha>`。
  - 同步主线只允许线性变基（`git fetch origin && git rebase origin/main`），**严禁在功能分支内 `git merge origin/main` 混入双父提交**。
  - 交付前强制自检：`git rev-list --count --merges <base_sha>..HEAD == 0` 且 `git diff --check` 通过。
- **安全回收**：仅在确认 PR 已合入 `main`（Squash merge 须用 `gh pr view --json state,mergedAt` 与树差异确认）且工作区干净后，才回收分支与临时工作树，固定槽位目录受保护不可误删。

---

## 5. `MERGE_READY` 交接、只读协审与主线合入

1. **模块交付与预检**：模块 Writer Lead 提交本地线性提交与实测证据，向 `00-Exec-Mgr` 回传 `[<id>][Receipt]`（并在 PR 中附对人可读交付摘要）。
2. **按风险触发只读协审**：对 `T2–T4` 或复杂变更，`00-Exec-Mgr` 或 `00-Lead` 发起限时 `[<id>][Co-Review]` 交由 `00-RO-Reviewer`（锁定冻结 `candidate` 与 `tree` SHA）输出三态裁决：`PASS_BOUNDED | BLOCKING | INSUFFICIENT_EVIDENCE`。
3. **提交 `[MERGE_READY]` 卡**：`00-Exec-Mgr` 验收通过后，向 `00-Lead` 提交单张 `[<id>][MERGE_READY]` 卡（含 `item, slot, branch, base_sha, head_sha, head_tree, targeted_tests, reviewer_verdict, rollback_ref`）。
4. **授权合入与更新账本**：`00-Lead` 核验一次 `head_tree` 与分层必选 CI 绿灯、确认阻塞项清零并获得人类负责人明确授权后，按既定依赖顺序线性合入 `main`，回收槽位并更新 `[ACTIVE]` 表。**AI 协审不替代托管平台独立人工审批身份。**

---

## 6. 受控发布

合入 `main` 不等于生产发布。正式打 Tag、发包、数据库迁移与硬件固件下发必须遵循独立发布检查单，记录版本号、构建产物摘要、兼容性基线与回滚方案，并取得单独人工授权。
