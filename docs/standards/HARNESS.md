# Harness Engineering：分层门禁、精益护栏与可执行约束

核心理念：**把关键工程纪律落实为轻量、高速、确定性的脚本、写锁、分层 CI 与平台权限约束**，同时严守精益原则——只建真正防止回归与泄密的护栏，不堆砌拖慢迭代的官僚仪式或过度防御框架。

---

## 1. 核心工程约束矩阵

| 领域 | 最小可执行实践 |
| --- | --- |
| **知识与状态单一真源** | 根 `AGENTS.md` 仅留红线与导航；深层规范归口 `docs/standards/` 与 `contracts/`；跨会话任务状态用唯一可编辑 `[ACTIVE]` 表，本地状态直跑 `git worktree list` / `git rev-parse HEAD` / `git status --short` |
| **独占写锁与边界** | 明确模块 `scope_allow` / `scope_deny`；单槽位严格 `write_lock=exclusive:<slot>`（槽位内快审与助手保持只读）；并行或非仓库工具使用隔离临时 Worker |
| **精益反过度设计** | 聚焦功能正确、运行稳定、简洁可维护与零明文密钥入库；P0/P1 唯一合入门禁（P2 顺延下个里程碑），拒绝为假想安全威胁强加密封签名或重型框架 |
| **远端重算力硬边界** | 强制 `placement=remote_only local_fallback=deny`：原生/移动/Web 构建、批量测试、模拟器、压测、重试、WSL 与本机容器均属本地禁跑，一律交远端构建/CI 节点；本机仅留轻量协调、签名与 USB 真机台架 |
| **环境可复现与资源隔离** | 锁定工具链与依赖版本；提供确定性 `setup / lint / test / build / doctor` 命令；多工作树按槽位隔离端口、测试库与设备句柄 |
| **纯线性与空白门禁** | 自动校验 `git rev-list --count --merges origin/main..HEAD == 0` 与 `git diff --check`，拒绝双父合并污染与冲突残留（参考本仓库自狗食 [`.github/workflows/tier0-guard.yml`](../../.github/workflows/tier0-guard.yml) 与 [`scripts/check_tier0.py`](../../scripts/check_tier0.py)） |
| **构建产物身份隔离（Fail-Closed）** | 指向非生产 API/后端源站的构建必须在编译前失效关闭，严禁产出生产包名（Application/Bundle ID）或正式发布容器标签 |
| **测试诚实性** | 强制拆分 `passed / failed / skipped` 计数；**`skipped` 绝不计入通过**，核心验收被跳过视为 `INSUFFICIENT_EVIDENCE` |
| **分层快速门禁 CI** | 按受影响模块触发快检 + 始终回报的统一汇总门禁，兼顾高吞吐与主线确定性 |
| **轻量强效脱敏与权限** | 凭据与生产环境物理隔离、跨模型多行报文走无 BOM UTF-8 `--body-file` 阅后即删、入库零明文密钥与主机隐私指纹 |

---

## 2. 分层按需快速门禁 CI（Tiered Module Fast-Path CI）

多智能体高频并行提 PR 时，全量单体 CI 往往成为最大吞吐瓶颈；而粗糙的 `paths` 过滤又会导致 GitHub Required Status Checks 因未触发而无限期 `Expected — Waiting for status to be reported`。推荐三层门禁架构：

1. **Tier 0 · 全局轻量必跑卫士（< 30s）**：每次 PR 更新必跑——纯线性历史检查（`merges == 0`）、`git diff --check`、明文密钥/隐私词正则扫描、文档相对链接与越界路径校验。
2. **Tier 1 · 按模块变更触发的快速路径（Fast-Path Module Checks）**：通过变更图谱仅构建和测试本次 diff 命中模块及其直接下游契约消费方；未受影响模块显式输出 `skipped (unaffected)` 说明，而非静默消失。
3. **Tier 2 · 统一汇总门禁（Unified Gate Aggregator）+ 全量集成/夜间回归**：设置始终执行的 `ci-gate` 汇总任务检查所有受影响 Tier 1 任务是否真实 `success`（且关键套件未发生意外全量 `skipped`），作为分支保护唯一必选状态检查；跨模块 `T3/T4` 变更或发版前再跑全量集成套件。

极简 `ci-gate` 汇总门禁参考片段（防路径过滤导致分支保护永久悬挂）：

```yaml
ci-gate:
  if: always()
  needs: [tier0-guard, tier1-service, tier1-client]
  runs-on: ubuntu-latest
  steps:
    - name: Verify no upstream failure or cancellation
      run: |
        for r in "${{ needs.tier0-guard.result }}" "${{ needs.tier1-service.result }}" "${{ needs.tier1-client.result }}"; do
          if [ "$r" != "success" ] && [ "$r" != "skipped" ]; then exit 1; fi
        done
```

### 自托管 CI Flake 留痕纪律与热缓存卫生

- **Flake 重跑留痕（严禁静默遮掩）**：仅当确认失败发生在本次 diff 未触及的已知偶发波动路径时才允许重跑，且必须在 PR/工单中记录**精确失败 Job ID + 与本次 diff 无关的证明**；同时收紧 Tier-1 变更图谱，避免纯脚本或文档改动触发无关重型套件。
- **长尾拆分与 `TMPDIR` 隔离**：将超长尾测试文件按域拆片并行；把每个 Job 的 `TMPDIR` 固定到 Job 专属隔离目录或内存 `tmpfs`，避免慢盘抖动与跨任务临时文件碰撞。
- **热机本地缓存优先**：在已预热的自托管构建机上关闭慢速云端大缓存上传/覆盖，改用本地受控只读缓存底座 + 定期 TTL 清理，显著缩短排队与总耗时。

---

## 3. 并行资源锁、构建隔离与远端唯一重算力卸荷

- **端口与测试库隔离**：多槽位或临时 Worker 在同一宿主机并发跑测试时，禁止硬编码固定端口（如 `localhost:3000`）或共用可写测试库文件；按槽位号偏移端口或分配随机空闲端口与独立临时目录。
- **构建产物身份隔离（Fail-Closed）**：在移动端/客户端/容器构建脚本最前面植入失效关闭校验——只要目标 `API_BASE` 或后端环境不是生产源站，**坚决拒绝产出生产包名（Application/Bundle ID）或正式生产标签**，强制切换为隔离的 staging/QA 包名与标签，防止测试包静默覆盖开发机或污染生产登录态。
- **硬算力边界（`placement=remote_only local_fallback=deny`）与双节点 / 云 CI 卸荷纪律**：
  - **严格界定本地 vs. 远端**：本机仅保留**轻量协调、文本编辑、本地签名与 USB 真机硬件刷写/测试**；所有重型算力负载——包括**原生/移动端/Web 构建、批量回归测试、模拟器、压测、失败重试、WSL 子系统与本机 Docker/OCI 容器**——**全部计为本机消耗（禁止本地运行）**，一律强制运行于指定远端构建节点或远端 CI。
  - **严禁静默回退本机（`local_fallback=deny`）**：当局域网直连 SSH 或首选远端构建节点不可用时，**无缝切换至备选远端节点或远端 GitHub Actions / 云端 CI 执行**，**绝不允许静默降级回本机跑重构建或批量测试**。
  - **硬件/NUMA 亲和性、无锁离线缓存复用与双节点卸荷**：多核/多路远端构建机按任务类型绑定合理的 CPU/NUMA 亲和性与并发上限（避免跨节点内存争抢拖慢编解码/编译）；多任务间复用只读离线依赖/工具链缓存底座（无锁读取，写入走原子版本目录）；重构建与批量测试可按双节点分工并行卸荷。
  - **零残留 `wrap-job` 执行契约**：远端任务统一封装为 `wrap-job`——所有工具链、缓存与任务目录收口在单一根目录（`$HOME/.<project>-build/{toolchains,cache,jobs}`，零 `/tmp/*` 散落）；入口加 `flock` 并发保护与预检磁盘余量门槛（如 `>= 30 GiB`）；依赖服务容器严格 `--rm --tmpfs`；通过 `EXIT trap` 保证无论成功失败均自动清场，并配合 24h 过期目录 TTL 巡检；完工后在 `[Receipt]` 填报 `remote_hygiene:`（`placement=remote_only`、`node`、`src_sha256`、`artifact_sha256`、`cleanup=CLEANUP_OK`、`free_gib`）。
  - **口径澄清**：暂停自动 CI 推单或禁止在构建机上临时手工改配置，**绝不等价于禁止合规的隔离 `wrap-job` 远端卸荷构建**。
- **工作树安全回收**：固定槽位工作树登记在受保护名单中，清理脚本必须满足“非受保护槽位 + 工作区干净 + 对应 PR 已合入主线”三重条件后方可移除临时工作树。

---

## 4. 真机高难缺陷的零隐私诊断观测（ANR / 延迟排障）

面对真机复现困难的 ANR、主线程卡顿或端到端延迟尖峰，严禁盲猜或采集用户隐私原文：
- **结构化零隐私分段计时日志**：在关键链路节点（如首屏启动、同步解密、音频/网络管线、硬件握手）输出纯数值/枚举分段耗时日志（阶段标识 + 毫秒耗时 + 错误码），**绝不记录任何用户正文、凭据或个人设备指纹**。
- **剥离态二进制 / 堆栈交叉核验（Stripped Binary & Stack Cross-Checking）**：结合对应精确 `main_sha40` 的剥离符号表（dSYM / ProGuard / debuginfo）与真机崩溃/ANR 堆栈帧交叉定位精确源码行与锁竞争路径，确认根因后再定向上修并补充防回归测试。

---

## 5. 度量与持续演进

不迷信“Agent 越多越快、规则越厚越安全”。建议持续跟踪：需求到合并端到端周期、有效缺陷拦截率、端到端总 Token 开销（含返工与无效寒暄）、CI 排队与执行时长、合入后回归率，用真实数据做减法。
