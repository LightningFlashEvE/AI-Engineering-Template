[简体中文](./README.md) | English

# AI Engineering Template

> A vendor-neutral multi-agent engineering governance and inter-model communication framework for solo developers, small teams, and human + AI engineering teams.

**Version: v0.5.0 (Multi-Collaborator Governance, Remote-Only Compute Boundary, 4-Stage Release Gating & P0/P1 Parallel Review)** · **License: [MIT](./LICENSE)**

This repository is not about making one AI emit more lines per prompt. It solves how a **human owner and multiple heterogeneous AI agents (Claude, Codex, Gemini, Qwen, and managed subagents) co-maintain a real codebase at high velocity without dispatch collisions, zombie hangs, or bureaucracy**. Works with Codex, Claude Code, Cursor, Antigravity, and multi-agent orchestrators—and stays 100% usable in plain local IDEs.

**One-line summary: Humans set goals and hold merge/release authority; Front-Desk runs non-blocking RO lookups and urgent bench dispatch; the `00` Triad routes by model capability tier; `01..0N` slots deliver pure-linear Git under exclusive write locks; Ephemeral Workers isolate overflow and off-repo tools; models communicate via pure-English Wire DSL with zero empty ACKs.**

---

## Table of Contents

- [1. Why This Framework](#1-why-this-framework)
- [2. Overall Topology Architecture](#2-overall-topology-architecture)
- [3. Core Governance & Battle-Tested Sprint Patterns](#3-core-governance--battle-tested-sprint-patterns)
- [4. Inter-Model Communication: Dual-Track & Compact Wire DSL](#4-inter-model-communication-dual-track--compact-wire-dsl)
- [5. Quick Start](#5-quick-start)
- [6. Recommended Target Repository Layout](#6-recommended-target-repository-layout)
- [7. Documentation, Templates & Executable Scripts Index](#7-documentation-templates--executable-scripts-index)
- [8. Incremental Adoption, License & References](#8-incremental-adoption-license--references)

---

## 1. Why This Framework

| Common Multi-Agent Failure Mode | Engineering Solution in This Framework |
| --- | --- |
| Main chat blocks or treats questions as write orders | **Non-blocking async delegation + direct RO lookup + Question != Execution boundary (read-only research & tradeoffs only)** |
| Split-brain controllers collide, or chat memory relays stale SHAs | **Triad 1-dispatcher-per-slot + single editable `[ACTIVE]` ledger + live `git rev-parse HEAD` / `git status --short`** |
| External collaborator collisions, mega-issues, or idle QA waits | **Atomic dispatch (`1 Task = 1 Issue = 1 Assignee` + `Closes #N`) + 1 active + 1 zero-conflict hot-standby + reporter self-fixes + external branch redline & lossless attribution takeover** |
| Model tier mismatch, single-reviewer queues, or P2 nit loops | **Tier A/B/C routing + 1-to-1 parallel independent reviewer fan-out + P0/P1-only merge gating (defer P2 to next milestone) + 2-round circuit breaker** |
| Internal AI jargon leaks publicly, or CI green fakes release readiness | **100% tool-neutral & privacy-sanitized external comms + standardized QA issue contract + 4-stage release gating (per-device receipts & mandatory independent post-release readback)** |
| Concurrent writes, staging overwriting prod, or local heavy builds | **Exclusive locks + pure linear rebase (`merges == 0`) + fail-closed build identity + `placement=remote_only local_fallback=deny` (dual-node/NUMA/cloud CI fallback)** |
| Polite chatter storms, shell-quoting corruption, or `skipped` faking green CI | **Compact English Wire DSL (`T0/T1` 6-line fast path) + Zero-Empty-ACK + `--body-file` + honest counts + Tier-0 CI guard** |

---

## 2. Overall Topology Architecture

Standard four-tier topology: **Human Owner ⇄ Front-Desk (Optional Async Router) ⇄ `00` Triad Controller (`00-Lead` / `00-Exec-Mgr` / `00-RO-Reviewer`) ⇄ `01..0N` Fixed Domain Slots (3-Model Pattern) & Ephemeral Managed Workers**.

```mermaid
flowchart TD
    H["Human Owner<br/>Goals · Risk Tradeoffs · Batch/Single Merge & Release Approval"]
    F["Front-Desk (Chief-of-Staff / Async Router)<br/>Non-Blocking Intake · Direct RO Lookup · Urgent Bench · [REVOKE] Brake"]

    subgraph C00["00 · Triad Controller (1/2-Controller Fallback & Multi-Exec-Mgr Scaling)"]
        CL["00-Lead · Architecture & GitHub Gatekeeper<br/>Contracts/Docs · Single [ACTIVE] Ledger<br/>Authorized push / PR / CI / Linear Merge"]
        CE["00-Exec-Mgr · Routine Execution Manager<br/>01..0N Sole Routine Dispatcher & Pre-Check<br/>Submits [MERGE_READY] to Lead"]
        CR["00-RO-Reviewer · Strict Read-Only Co-Reviewer<br/>Frozen-SHA Review (Sprint RO Pool Fan-Out)<br/>Zero Dispatch to 01..0N · Zero Writes"]
    end

    subgraph EXEC["Execution Layer: Isolated Worktrees & Human Contributors"]
        S1["01..0N · Fixed Domain Slots (3-Model Pattern)<br/>Writer Lead (Exclusive Lock) + Fast RO Co-Reviewer + Parallel RO Helper"]
        ET["Ephemeral Managed Workers<br/>Overflow · Surge Borrowing · One-Off Review · PoC · Off-Repo Tools"]
        HD["Human Contributors<br/>Own IDE · Same Task & PR Standards"]
    end

    CI["Tiered Fast-Path CI (Tier 0 Guard · Tier 1 Module Checks · Tier 2 Unified Gate)"]
    GATE["GitHub Branch Protection + Required Human Approval"]
    MAIN["main Stable Branch (Pure Linear History)"]

    H <-->|"Human Track: Summaries & Decision Cards"| F
    F <-->|"Wire DSL: Architecture / Grants"| CL
    F -.->|"Urgent Bench [Urgent-Bench] + 1-line FYI"| S1
    F -.->|"Off-Repo Tools / RO Inspection Subagents"| ET
    CL <-->|"Wire DSL: [MERGE_READY]"| CE
    CL -.->|"Independent Review / Off-Repo Tools"| ET
    CE -->|"Wire DSL: [Handoff] (Sole Routine Dispatcher)"| S1
    CE -->|"Wire DSL: [Handoff] (overflow / PoC)"| ET
    S1 -->|"Wire DSL: [Receipt] / [Hold]"| CE
    ET -->|"Wire DSL: [Receipt] / [Hold]"| CE
    CL <-->|"Wire DSL: [Co-Review] (RO)"| CR
    CE <-->|"Wire DSL: [Co-Review] (RO)"| CR
    H -.->|"Direct in Plain IDE Mode"| CL
    CL -->|"Authorized push / PR"| CI
    HD --> CI
    CI --> GATE
    CR -->|"Verdict Evidence"| GATE
    CL -->|"Green Evidence for Approval"| F
    GATE --> MAIN
```

> **Elastic Scaling**: A single script needs one session; small MVPs can drop Front-Desk and collapse to `1` controller (`00-Lead`) or `2` controllers (`00-Lead` + `00-RO-Reviewer`); add `00-Exec-Mgr` (or multiple disjoint instances) and the Module 3-Model pattern only when concurrency demands it. Off-repo tools/plugins spawn from Front-Desk or `00-Lead`, keeping `00-Exec-Mgr` uncluttered.

---

## 3. Core Governance & Battle-Tested Sprint Patterns

This README is a concise map—each rule's full canonical specification lives in a single authoritative document under `docs/` (zero multi-file copy-paste drift):

- **Triad Controller, Question-vs-Execution Boundary & Capability Tiering** ([CONTROLLER.md](docs/agents/CONTROLLER.md), [FRONT_DESK.md](docs/agents/FRONT_DESK.md), [docs/agents/README.md](docs/agents/README.md)):
  - `00-Lead` owns architecture/contracts, the single `[ACTIVE]` ledger, and authorized GitHub writes; `00-Exec-Mgr` is sole routine dispatcher delivering `[MERGE_READY]`; `00-RO-Reviewer` is strictly read-only (zero broadcasts, zero secondhand status).
  - **Question != Execution & Autonomy Gradient**: Questions/hypotheses trigger read-only investigation + conclusions/evidence/tradeoffs/recommendation ONLY—never execution. Clear internal bugfixes, remote compute scheduling, and conflict-free pre-staging run autonomously; explicit single-decision owner gates apply ONLY to **product direction tradeoffs, external branch takeover, or formal external releases**.
  - **Model Capability Tiering & Lean Discipline**: Lock **Tier A** to cross-layer architecture, async state machines/concurrency bugs, and `T2–T4` final RO gates; assign **Tier B** to scoped features, tests, scripts/UI, and routine dispatch; keep **Tier C** strictly read-only. Optimize strictly for **functional correctness, runtime stability, clean maintainability, and zero plaintext secrets**.
- **Multi-Collaborator Governance, 1+1 Hot-Standby Pipeline & External Branch Redlines** ([WORKFLOW.md](docs/standards/WORKFLOW.md), [CONTRIBUTING.md](CONTRIBUTING.md)):
  - **Atomic Dispatch & Hot-Standby Pipeline**: Enforce `1 Task = 1 Independent Issue = 1 Assignee` (explicit allowed file scope, verification command, and `Closes #N`; forbid multi-person mega-issues). Sustain a dynamic **"1 active coding + 1 zero-conflict hot-standby"** pipeline via thin-contract-first + strict single-file write-lock isolation so contributors never idle waiting on prior device QA.
  - **Reporter Self-Fixes & External Branch Redline**: External collaborator issues default to reporter self-fixes. Never push, rebase, force-push, modify, or merge external branches without explicit owner approval; approved takeovers follow the **lossless takeover pattern** (fetch read-only → rebuild linearly on a new internal branch preserving original `Author` & `Co-authored-by` → close old draft with thanks after merge).
- **Full-Mobilization 1-to-1 Parallel Review, P0/P1-Only Gating, Stall Rescue & Circuit Breakers** ([WORKFLOW.md](docs/standards/WORKFLOW.md), [MODULE.md](docs/agents/MODULE.md)):
  - Fixed slots enforce `write_lock=exclusive:<slot>`, pure linear rebases (`git rev-list --count --merges base..HEAD == 0`), and never blindly `stash`/`reset`/`clean` unknown dirty files; supports file-disjoint surge borrowing and in-place WIP `[Stall-Rescue]`.
  - **1-to-1 Parallel Reviewer Fan-Out & P0/P1-Only Gating**: Mobilize idle reviewers into an independent RO review pool (`reviewer != author`) for 1-to-1 parallel PR fan-out; merge gating blocks strictly **P0/P1 correctness/stability/contract/secret defects** (defer P2 nits cleanly to next-milestone issues—zero P2 nit loops) while parallel pre-staging dependent tasks and local signing/verification scripts. Escalate to Tier A or cleanly park after `>= 2` blocking rounds or hitting a release time-box.
- **4-Stage Release Gating, Tool-Neutral External Collaboration & Live Rotation** ([WORKFLOW.md](docs/standards/WORKFLOW.md), [WIRE_PROTOCOL.md](docs/standards/WIRE_PROTOCOL.md)):
  - **4-Stage Release Gating**: Strictly separate (1) Mainline Code Merge → (2) Verified Signed Candidate Package (exact commit/tree/SHA-256/signing cert consistency) → (3) Per-Device Real-Hardware Structured Receipts (`version`/`main_sha40`/`artifact_sha256`/`device`/`verdict`/`T1..T4`; CI/synthetic tests never substitute for real-device QA) → (4) Per-action owner-approved Formal Release + **mandatory independent post-release readback** from actual public download & in-app update endpoints. Internal `main` integration still supports manifest-scoped batch merge grants, `[REVOKE]` emergency brakes, and ordered live session rotation (`[Takeover]`).
  - **100% Tool-Neutral & Privacy-Sanitized External Comms**: Zero internal AI model names, agent slot IDs, orchestration commands, intranet IPs/hosts, local paths, or private user content in public GitHub issues, PRs, comments, release notes, or team boards. Standardized QA acceptance issues specify "What to test", "What to return", direct artifact URL, and SHA-256, with synthetic summaries explicitly marked as not replacing real-device QA.
- **Tiered CI, Remote-Only Compute Boundary & Zero-Privacy Diagnostics** ([HARNESS.md](docs/standards/HARNESS.md)):
  - **Executable Tier-0 Guard**: Ships with zero-dependency [scripts/check_tier0.py](scripts/check_tier0.py) and [.github/workflows/tier0-guard.yml](.github/workflows/tier0-guard.yml) verifying linear history, `git diff --check`, UTF-8 no-BOM / LF, relative links & heading anchors, `.github/` YAML validity, and basic secret patterns.
  - **Hard Remote-Only Compute Boundary (`placement=remote_only local_fallback=deny`)**: Native/mobile/web builds, batch tests, emulators, stress runs, retries, WSL, and local containers all count as local and must stay on designated remote build/CI nodes (with NUMA affinity, lock-free offline-cache reuse, dual-node `wrap-job` zero-residue offload, and seamless fallback to remote GitHub Actions / cloud CI when direct LAN SSH is unavailable—never silent local fallback). Local machines stay reserved for lightweight coordination, signing, and USB hardware flashing/testing. Paired with fail-closed build identity guards and zero-privacy segmented timing logs + stripped binary/stack cross-checking for hard real-device ANR/latency triage.

---

## 4. Inter-Model Communication: Dual-Track & Compact Wire DSL

Complete syntax and every packet template (`T0/T1` 6-line fast path, `[Handoff]`, `[Co-Review]`, `[Receipt]`, `[MERGE_READY]`, `[Urgent-Bench]` + `[BenchReceipt]` + 1-line FYI, `[Hold]`, `[Delta]`, `[Stall-Rescue]`, `[REVOKE]`, `[Takeover]`) live in ONE canonical source: **[docs/standards/WIRE_PROTOCOL.md](docs/standards/WIRE_PROTOCOL.md)**.

- **Human Track**: Conclusion-first natural language, structured dashboards, and clear decision options.
- **Wire Track**: Pure-English compact `key=value` + 2-space indented blocks with unified SHA keys (`ref`, `base`, `head`, `tree`, `rollback`) and a single 3-value verdict enum (`PASS_BOUNDED | BLOCKING | INSUFFICIENT_EVIDENCE`).

| Message Type | Semantics | Wakes Recipient? | Anti-Storm Rule |
| --- | --- | --- | --- |
| **`handoff`** | Transfer work, `[Receipt]`, `[MERGE_READY]`, `[Hold]`, `[Stall-Rescue]`, `[REVOKE]` | **Yes** | Accept silently; report only on real state transitions |
| **`question`** | Blocking decision or time-boxed read-only `[Co-Review]` | **Yes** | Return verdict, constraints, and evidence only |
| **`status`** | One-way progress delta or 1-line `[FYI][Urgent-Bench]` | **Never** | **Fire-and-forget; never request or emit a reply** |

> **Three Transport Rules**: (1) **Zero-Empty-ACK** (never send `"Got it / Thanks / Ack"`); (2) **UTF-8 without BOM `--body-file` + delete-after-send** for CLI/orchestrator automation (in Plain IDE Mode, paste blocks directly in chat); (3) **Never blindly replay write handoffs on `outcome_unknown`**—inspect inbox/worktree/remote SHA read-only first.

Compact teaser (`T0/T1` 6-line fast-path handoff; full `T2–T4` suite in [WIRE_PROTOCOL.md](docs/standards/WIRE_PROTOCOL.md)):

```text
[T-019][Handoff]
type=handoff risk=T1 dispatcher=00-Exec-Mgr slot=01
branch=fix/empty-state-copy base=1111111111111111111111111111111111111111
scope_allow=apps/web/src/components/EmptyState.tsx,apps/web/test/**
steps=fix empty-state copy; add unit test; enforce linear merges=0 and zero secrets
accept=npm --prefix apps/web test -- EmptyState -> failed=0 | output=Receipt|Hold
```

---

## 5. Quick Start

### A. Onboard a New or Existing Repository

Open an AI session in your target repository and send this prompt (strictly read-only audit first; edit only after approving the lean plan):

```text
Please read the AI Engineering Governance & Multi-Agent Communication Template:
https://github.com/LightningFlashEvE/AI-Engineering-Template

Read README.en.md, AGENTS.md, BOOTSTRAP.md, and docs/standards/WIRE_PROTOCOL.md.
First perform a strictly READ-ONLY audit of this repository's directory structure, tech stack,
module coupling, Git status, existing test commands, and CI setup. Then propose a lean,
anti-overengineering adoption plan sized to this project:
1. Recommended topology (Front-Desk if needed, 1/2/3-controller setup, model capability tiering & module slots);
2. Single editable [ACTIVE] ledger location, per-slot scope_allow/scope_deny, and worktree isolation;
3. Tiered fast-path CI, pure linear Git history, and fail-closed build identity guard plan;
4. Exact list of files AI will generate vs. hosting-platform permissions requiring my manual approval.
Generate all tailored target-repo governance docs in this repository's primary language (e.g., English or Chinese).
Preserve existing working tooling and make no destructive migrations. Wait for my approval before editing.
```

### B. Initialize Sessions & Run Local Tier-0 Verification

- Use the compact **English** copy-paste initialization prompts in [docs/agents/README.md](docs/agents/README.md) to boot `00` controllers, `01..0N` slots, and read-only reviewers.
- Run `python3 scripts/check_tier0.py` locally anytime (zero third-party dependencies) to verify UTF-8/LF, relative links, heading anchors, `.github/` YAML, and basic secret patterns.
- Pin the template version (`v0.5.0`) in your project docs and adopt future refinements selectively via [CHANGELOG.md](CHANGELOG.md).

---

## 6. Recommended Target Repository Layout

```text
Project/
├── AGENTS.md                   # Global redlines & navigation hub (keep lean)
├── CONTRIBUTING.md             # Unified rules for human & AI contributors
├── contracts/                  # Shared cross-module API / Schema / protocol contracts
├── docs/
│   ├── agents/                 # Front-Desk, 00 Triad, 01..0N module slots, Ephemeral Workers
│   ├── standards/              # Workflow, tiered CI harness, inter-model Wire DSL
│   ├── adr/                    # Architecture Decision Records (ADRs)
│   └── runbooks/               # Doctor checks, remote offload & release/rollback runbooks
├── scripts/                    # Tier-0 checks (e.g., check_tier0.py) & worktree helpers
└── .github/                    # Issue Form (task.yml), PR template & tiered CI workflows
```

---

## 7. Documentation, Templates & Executable Scripts Index

> **Single-Source Lean Note**: Deep reference guides under `docs/` remain single-source (authored in Chinese to avoid 2x maintenance drift), while **all Wire DSL packets and agent initialization prompts in `docs/agents/README.md` are pure English**, and Quick Start Prompt A instructs onboarding AIs to generate your target repo's docs in your repo's primary language.

| File | Purpose |
| --- | --- |
| [README.md](README.md) | Complete Simplified Chinese documentation (full structural parity) |
| [LICENSE](LICENSE) | MIT License |
| [CHANGELOG.md](CHANGELOG.md) | Release history (`v0.1.0` → `v0.5.0`) |
| [AGENTS.md](AGENTS.md) | Root governance charter & navigation hub |
| [BOOTSTRAP.md](BOOTSTRAP.md) | New-project onboarding & existing-repo incremental adoption guide |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Unified rules for human collaborators & AI (atomic dispatch, external branch redline & QA contract) |
| [docs/standards/WIRE_PROTOCOL.md](docs/standards/WIRE_PROTOCOL.md) | **Dual-track protocol, 3-state anti-storm rules, full English Wire DSL suite, 100% tool-neutral external sanitization & non-replay safety** |
| [docs/standards/WORKFLOW.md](docs/standards/WORKFLOW.md) | Risk tiers (`T0–T4`), question-vs-execution boundary, atomic collaborator dispatch, 1+1 hot-standby pipeline, lossless external takeover, 1-to-1 parallel review, P0/P1 gating, 4-stage release & post-release readback |
| [docs/standards/HARNESS.md](docs/standards/HARNESS.md) | Tiered CI, `placement=remote_only local_fallback=deny` dual-node/cloud CI offload, NUMA/lock-free cache reuse, fail-closed build identity & zero-privacy ANR diagnostics |
| [docs/agents/README.md](docs/agents/README.md) | Four-tier topology, **Model Capability Tiering Matrix** & compact **English** agent init prompts |
| [docs/agents/FRONT_DESK.md](docs/agents/FRONT_DESK.md) | Front-Desk (non-blocking RO lookup, urgent bench dispatch & `[REVOKE]` brake) |
| [docs/agents/CONTROLLER.md](docs/agents/CONTROLLER.md) | `00` Triad Controller, RO Review Pool fan-out, batch grants & live session rotation |
| [docs/agents/MODULE.md](docs/agents/MODULE.md) | `01..0N` Fixed domain slots & Module 3-Model pattern |
| [docs/agents/TEMPORARY.md](docs/agents/TEMPORARY.md) | Ephemeral Managed Workers (overflow, surge borrowing, one-off review, PoC, off-repo tools) |
| [.github/ISSUE_TEMPLATE/task.yml](.github/ISSUE_TEMPLATE/task.yml) | Structured GitHub Issue Form for tasks (canonical Human Track) |
| [.github/pull_request_template.md](.github/pull_request_template.md) | GitHub PR review & honest test-evidence template (canonical Human Track) |
| [.github/workflows/tier0-guard.yml](.github/workflows/tier0-guard.yml) | Executable Tier-0 CI workflow (linear history, whitespace, links/anchors, YAML & secret guard) |
| [scripts/check_tier0.py](scripts/check_tier0.py) | Zero-dependency Tier-0 hygiene script (local & CI) |
| [docs/templates/PROJECT_PROFILE.md](docs/templates/PROJECT_PROFILE.md) | Target project profile template |
| [docs/templates/ADR.md](docs/templates/ADR.md) | Architecture Decision Record template (with contract versioning & anti-overengineering tradeoffs) |
| [docs/templates/TASK.md](docs/templates/TASK.md) / [HANDOFF.md](docs/templates/HANDOFF.md) | Plain-text non-GitHub task card & delivery summary checklists |

---

## 8. Incremental Adoption, License & References

1. **Phase 1 (Lean Single-Controller Baseline)**: Adopt single-source docs, one `[ACTIVE]` ledger, pure linear branches, `check_tier0.py`, and honest test counts.
2. **Phase 2 (Tiered CI & On-Demand RO Review)**: Enable Tier 0/1/2 aggregate CI gating, frozen-SHA RO reviews for `T2–T4`, and fail-closed build identity guards.
3. **Phase 3 (Triad & High-Concurrency Sprint Velocity)**: Split out `00-Exec-Mgr`, add Front-Desk routing, Module 3-Model helpers, RO Review Pool fan-out, disjoint surge borrowing, and remote `wrap-job` offload.
4. **Phase 4 (Ruthless Subtraction)**: Measure cycle time, total token burn, and post-merge regression rate to prune low-value ceremony.

**References**: [OpenAI Harness Engineering](https://openai.com/index/harness-engineering/) · [Git Worktree](https://git-scm.com/docs/git-worktree) · [GitHub Flow](https://docs.github.com/en/get-started/using-github/github-flow) · [GitHub Spec Kit](https://github.com/github/spec-kit) · [Claude Code Agent Teams](https://code.claude.com/docs/en/agent-teams)

Released under the [MIT License](./LICENSE). Synthesized from multi-model engineering practice as a general open-source template; not an official product of any listed vendor.

---

**Non-blocking main chat, capability-tiered Triad dispatch; live Git truth, lossless stall rescue & review circuit breakers; lean anti-overengineering discipline, zero-chatter Wire DSL.**
