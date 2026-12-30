# 任务分级、三元调度、纯线性 Git 与精益协审工作流

## 1. 单人 / 小团队精益迭代与反过度设计准则

治理框架服务于高效交付，而不是制造官僚阻力。所有角色（`00` 三元主控、`01..0N` 模块槽位与临时 Worker）均须遵守：

- **聚焦四项核心工程标准**：**功能正确性、运行稳定性、代码简洁易维护、严禁将真实密钥明文提交进仓库**。
- **拒绝过度设计与假想安全卡审**：在单人或小团队快速迭代阶段，严禁为假想威胁强行堆砌密封签名、重型防御性框架或多层仪式性门禁；协审只拦截真实 **P0/P1** 缺陷（功能正确性、稳定性、契约回归、越界修改、测试作假与密钥泄漏），**P2 级风格或非阻塞微调一律记录并顺延至下个里程碑工单，绝不陷入 P2 吹毛求疵拉锯**。
- **按风险分级投入审查成本**：`T0/T1` 低风险任务走单槽位快路径，不强制多轮双签等待；仅对真实爆炸半径较大的 `T2–T4` 变更启用跨模型只读协审与严格门禁。
- **提问 vs. 执行边界与自治梯度**：
  - **提问/假设仅触发只读调查**：任何“为什么 / 是不是 / 如果……会怎样”的提问或假设探索，**只做只读调查并输出结论、实证、权衡与推荐方案**，**绝不把提问当作执行授权**，不得擅自改码、推送或修改远端状态。
  - **清晰内部闭环高自治 vs. 单次拍板硬门禁**：明确的内部 Bug 修复、远端算力调度、无冲突预置准备与线性预检由 AI 团队**高自治闭环推进**；仅在涉及**产品方向权衡、接管外部协作者分支或正式对外发布**时，向人类负责人发起单次收敛决策门禁。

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

### 4.1 跨模块冲刺弹性借调（Elastic Surge Borrowing）

当某单一模块积压严重而其他模块空闲时，避免“一核有难、三核围观”：
- `00-Exec-Mgr` 或 `00-Lead` 可借调空闲同域或跨模块执行者到**新建隔离临时工作树（`ephemeral-*` / `tmp-*`）**并行推进；
- 必须同时满足两条硬前提：① 分配**文件级严格不相交的 `scope_allow` / `scope_deny` 写锁**；② **先从原执行者待办队列中显式移出被重分配任务**，确保任何时刻依然保持 1-slot-1-owner。

### 4.2 僵死会话识别与无损 WIP 槽位接管（`[Stall-Rescue]`）

AI 会话偶发无报错卡死（如空终端句柄残留、子进程已退出但会话不回报），切忌盲目重启清仓：
1. **只读僵死指纹**：会话长期无新输出 + 工作树文件 `mtime` 停滞 + 无活跃构建/测试子进程持续 `> 15–30m`。
2. **先冻后接，原地保 WIP**：先撤销/冻结原会话在该槽位上的写权（防止原会话延迟苏醒引发双写竞争），**原地完整保留全部未提交 WIP（严禁盲目 `stash` / `reset` / `clean`）**，通过 `[<id>][Stall-Rescue]`（附实测 `git status --short` 与 diff 摘要）将 `write_lock=exclusive:<slot>` 移交给空闲接管者续跑交付。

### 4.3 多协作者治理、动态“1 活跃 + 1 热备”流水线与外部分支红线

当项目同时包含人类外部协作者与 AI 槽位时，统一执行以下防撞与礼仪边界：

1. **原子化派单（`1 Task = 1 Independent Issue = 1 Assignee`）**：
   - 每个独立交付单元拆分为独立工单并绑定唯一负责人，工单内明确写出允许修改文件范围（`scope_allow`）、确定性验证命令与 PR 自动关单指令（`Closes #N`）；**严禁创建多人混改的巨无霸工单（Mega-Issue）**。
2. **动态“1 活跃编码 + 1 零冲突热备”流水线（Hot-Standby Pipeline）**：
   - 当上一项代码已提交待真机 QA 验收时，不必空等 QA 结果再启动下一项：通过**薄契约先行（Thin-Contract-First）+ 严格单文件级写锁隔离**，为每位执行者维持“**1 个活跃编码任务 + 1 个零文件冲突热备任务**”流水线，无缝吞吐且零合并冲突。
3. **“提单者自修”默认规则（Reporter Self-Fixes）**：
   - 外部协作者主动上报的缺陷或特性工单，默认优先由提单者自行修复/实现并提 PR，避免内部槽位无故抢单造成重复劳动。
4. **外部协作者分支零触碰红线与无损接管模式**：
   - **硬红线**：未经人类负责人明确书面批准，AI **严禁对外部协作者创建的分支或 Draft PR 执行 `push`、`rebase`、`force-push`、原地修改或直接合并**。
   - **无损接管模式（Lossless Takeover Pattern）**：仅当获负责人明确批准接管时，执行四步无损重建：① 以**只读方式 `git fetch`** 拉取原分支；② 基于最新 `origin/main` 切出**全新内部任务分支**线性重建提交；③ **100% 保留原作者 Git 署名（`Author` 与 `Co-authored-by`）**；④ 新 PR 合入 `main` 后，礼貌致谢并关闭旧 Draft PR。

---

## 5. `MERGE_READY` 交接、全员并行协审、P0/P1 门禁、振荡熔断与批量授权合入

1. **模块交付与预检**：模块 Writer Lead 提交本地线性提交与实测证据，向 `00-Exec-Mgr` 回传 `[<id>][Receipt]`（并在 PR 中附对人可读交付摘要与 `Closes #N`）。
2. **全员动员 1 对 1 并行独立协审（Full-Mobilization 1-to-1 Parallel Review Fan-Out）**：
   - 对 `T2–T4` 或复杂变更发起限时 `[<id>][Co-Review]`（锁定冻结 `candidate` 与 `tree` SHA），输出 `PASS_BOUNDED | BLOCKING | INSUFFICIENT_EVIDENCE`。
   - 冲刺多 PR 并行到达时，不再让单点 `00-RO-Reviewer` 串行排队，由 `00-Lead` 将空闲具备审查能力的成员动员为**独立只读协审池**，按 **1 PR 对 1 独立审查者并行扇出**，坚守**零自写自审不变量（`reviewer != author`，冻结 SHA 严格只读）**。
   - **P0/P1 唯一合入门禁（P0/P1-Only Merge Gating）**：合入门禁仅拦截 **P0/P1 级功能正确性、稳定性、契约回归或明文密钥缺陷**；**严禁因 P2 级风格/命名/微调意见反复拉锯阻塞合入**——所有 P2 建议统一记为 `non_blocking` 并清晰顺延至下个里程碑工单。
   - **依赖任务与发版脚本并行预置（Parallel Pre-Staging）**：在等待 CI 或前序 PR 合入的窗口期内，并行预置无冲突下游依赖任务（热备分支/薄契约）以及本地签名、校验与发布核对脚本，压缩发版关键路径。
3. **评审振荡熔断与发版截止线限时泊车（Review-Loop Circuit Breaker）**：
   - 同一缺陷簇连续触发 **`>= 2` 轮 `BLOCKING` 返工**，或临近发版截止线触及**硬时间盒（如 15 分钟）**时，立即熔断二选一：
     - **升档破局**：将执行权从 Tier-B 模型升级至 Tier-A 推理模型定向收口；
     - **洁净泊车（Clean Parking）**：将分支整理为干净已提交状态（`worktree_clean=true`）停泊在独立工作树并记录后续跟进项，避免非关键路径 PR 振荡拖垮发版主链路。
4. **提交 `[MERGE_READY]` 卡**：`00-Exec-Mgr` 验收通过后，向 `00-Lead` 提交单张 `[<id>][MERGE_READY]` 卡（含 `ref, slot, branch, base, head, tree, targeted_tests, reviewer_verdict, rollback`）。
5. **单 PR 授权 vs. 清单范围批量合入授权（Manifest-Scoped Batch Merge Grant）**：
   - **单 PR 授权**：适用于高风险或单发 PR，`00-Lead` 在 `tree` 一致、CI 绿灯且获明确批准后线性合入。
   - **清单范围批量合入授权**：冲刺期有多条已批准 PR 需集中落入 `main` 时，负责人可对**明确清单内的命名事项/PR**签发一次批量合入授权——满足“`00-Exec-Mgr` 预检 + 独立只读协审 `PASS_BOUNDED` + 必选 CI 100% 绿灯”且改动仍在 `scope_allow` 内时，自动容忍评审修复导致的合法 SHA 推进，由 `00-Lead` 依序推进并更新 `[ACTIVE]` 表与回收槽位。**AI 协审不替代托管平台独立人工审批身份。**

---

## 6. 四阶段发布门禁与发版后强制独立回读（4-Stage Release Gating）

合入 `main` **绝不等于**对外发布。**正式打 Tag、应用商店 / OTA 发布、数据库迁移、生产部署、特性开关全量放量与硬件固件下发一律属于外部不可逆动作，永不纳入批量合入授权**，必须严格分离以下 **4 道独立门禁**：

| 阶段 | 门禁名称 | 硬性验收证据（不可跳过或相互替代） |
| --- | --- | --- |
| **Stage 1** | **主线代码合入（Mainline Code Merge）** | 线性历史（`merges == 0`）、P0/P1 独立只读协审 `PASS_BOUNDED`、分层 CI 全绿、分支保护与审批满足 |
| **Stage 2** | **已签名候选包校验（Verified Signed Candidate Package）** | 校验候选产物的**精确 `commit`、`tree`、`artifact_sha256` 与正式签名证书指纹**四重一致，确认 Fail-Closed 生产包名/源站身份无误 |
| **Stage 3** | **逐设备真机结构化验收回执（Per-Device Real-Hardware Structured Receipts）** | 针对目标测试矩阵每台真机收回结构化回执，必填字段：`version`、`main_sha40`、`artifact_sha256`、`device`、`verdict` 及分级测试项 `T1..T4` 实测结果；**严禁以 CI 或合成/模拟器测试替代真机 QA** |
| **Stage 4** | **正式对外发布 + 强制独立发版后回读（Formal Release + Mandatory Independent Post-Release Readback）** | 取得人类负责人**逐次人工硬审批**后执行发布；发布完成后**强制从真实公开下载入口与应用内更新清单（In-App Update Endpoint）执行独立回读校验**（核对版本号、URL 可达性、内容哈希与签名一致），回读全绿方才宣告发版闭环 |

### 标准化 QA 验收工单契约（Standardized QA Acceptance Issue Contract）

向外部或独立 QA 派发 Stage 3 验收工单时，内容必须 **100% 工具中立且脱敏**（详见 [WIRE_PROTOCOL.md](WIRE_PROTOCOL.md) §5.2），并固定包含四项要素：
1. **测什么（What to test）**：按 `T1..T4` 列明具体操作路径与回归边界；
2. **回什么（What to return）**：要求返回 `version / main_sha40 / artifact_sha256 / device / verdict / T1..T4` 结构化回执；
3. **直达产物链接（Direct Artifact URL）**与完整 **`artifact_sha256`** 校验值；
4. **合成检查边界声明**：内部自动化/组件级验证结果可作为脱敏摘要同步到工单中辅助排障，但必须**显式标注“不替代真机 QA 验收”**。
