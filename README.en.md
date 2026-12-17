[简体中文](./README.md) | English

# AI Engineering Template

> A vendor-neutral software engineering governance and multi-agent communication framework for solo developers, small teams, and human + multi-model AI engineering teams.

**Version: v0.3.0 (Triad 3-Controller Architecture, Module 3-Model Pattern, Lean Iteration & Bilingual Docs)**

This repository is not about making a single AI generate more lines of code per prompt. It solves how a **human owner and multiple heterogeneous AI agents (Claude, Codex, Gemini, Qwen, and managed subagents) co-maintain a real engineering codebase over time**: non-blocking main chat, zero dispatch collisions across slots, zero-lag truth grounded in live Git state, exclusive write locks with a 3-model module pattern, lean anti-overengineering discipline, compact English Wire DSL without polite chatter, and explicit human control over merges and releases.

It works with Codex, Claude Code, Cursor, Antigravity, and multi-agent orchestrators, while remaining 100% compatible with plain local IDEs and traditional human collaboration.

**One-line summary: Humans set goals and hold final merge/release authority; Front-Desk handles non-blocking intake, direct read-only inspection, and urgent bench dispatch; the `00` Triad Controller (`00-Lead` / `00-Exec-Mgr` / `00-RO-Reviewer`) eliminates split-brain dispatching and bureaucracy; `01..0N` slots run single-writer pure-linear Git with an optional 3-model internal pattern; Ephemeral Managed Workers isolate overflow, reviews, PoCs, and off-repo tools; all agent-to-agent traffic uses compact English Wire DSL with zero empty ACKs.**

---

## Table of Contents

- [1. Design Goals, Core Pillars & Lean Iteration Principle](#1-design-goals-core-pillars--lean-iteration-principle)
- [2. Overall Topology Architecture](#2-overall-topology-architecture)
- [3. Human vs. AI Operating Boundaries](#3-human-vs-ai-operating-boundaries)
- [4. Role Topology: Triad Controller, Module 3-Model & Ephemeral Workers](#4-role-topology-triad-controller-module-3-model--ephemeral-workers)
- [5. Anti-Collision, Zero-Lag Single Truth, Slot Write-Locks & Pure Linear Git](#5-anti-collision-zero-lag-single-truth-slot-write-locks--pure-linear-git)
- [6. Inter-Model Communication: Dual-Track Protocol & Compact Wire DSL](#6-inter-model-communication-dual-track-protocol--compact-wire-dsl)
- [7. Daily Workflow & Task Risk Tiers](#7-daily-workflow--task-risk-tiers)
- [8. Repository Layout & Single Source of Truth](#8-repository-layout--single-source-of-truth)
- [9. Tiered Fast-Path CI, Engineering Quality & Real Permissions](#9-tiered-fast-path-ci-engineering-quality--real-permissions)
- [10. Quick Start](#10-quick-start)
- [11. End-to-End Collaboration Walkthrough](#11-end-to-end-collaboration-walkthrough)
- [12. Documentation & Templates Index](#12-documentation--templates-index)
- [13. Adoption Roadmap & Project Status](#13-adoption-roadmap--project-status)

---

## 1. Design Goals, Core Pillars & Lean Iteration Principle

| Common Multi-Agent Failure Mode | Engineering Solution in This Framework |
| --- | --- |
| Main chat blocks for minutes running builds or deep troubleshooting | **Non-blocking async delegation + fast read-only direct inspection** |
| Two controllers double-dispatch the same slot, or chat memory relays stale branch state | **Triad single dispatcher per item/slot + single editable `[ACTIVE]` ledger + live `git rev-parse HEAD` & `git status --short` verification** |
| Urgent live-bench flashing or ops triage stalls waiting for ledger edits | **Urgent live-bench direct dispatch (`item + slot@HEAD`) + 1-line FYI; operator acts immediately** |
| Concurrent agents collide on the same directory or pollute branches with merge commits | **Exclusive slot write-lock (`write_lock=exclusive:<slot>`) + Module 3-Model read/write split + pure linear rebase (`merges == 0`)** |
| Solo/small-team velocity dies under bureaucratic gates or speculative hardening theater | **Lean Iteration Principle: focus on correctness, stability, maintainability, and zero plaintext secrets—reject ceremony & overengineering** |
| Agents waste tokens on polite chatter (`"Got it!"`, `"Thanks!"`) and trigger ping-pong wake loops | **Dual-Track Protocol: concise dashboards for humans, pure-English Wire DSL + Zero-Empty-ACK for models** |
| Agent claims "tests passed" while critical test suites were silently `skipped` | **Test Honesty Rule (`skipped` never counts as `passed`) + Tiered Module Fast-Path CI** |
| Multiline shell strings corrupt payloads via `$()` interpolation or encoding issues | **UTF-8 without BOM `--body-file` delivery + immediate delete-after-send** |

### Five Core Engineering Pillars

1. **Triad 3-Controller & Anti-Collision**
   Splits the `00` control plane cleanly into **`00-Lead`** (architecture/contracts, single editable `[ACTIVE]` ledger, authorized `git push`/PR/CI/linear merge/reclamation), **`00-Exec-Mgr`** (routine `01..0N` task decomposition, single-dispatcher execution tracking, local pre-check & `[MERGE_READY]` handoff), and **`00-RO-Reviewer`** (strictly read-only co-reviewer & architecture advisor with zero direct dispatch to `01..0N` and zero secondhand status relaying). Gracefully collapses to 1 or 2 controllers for smaller repos and scales horizontally to multiple `00-Exec-Mgr` instances over disjoint scopes.
2. **Zero-Lag Single Truth & Urgent Live-Bench Bypass**
   Cross-session ownership lives in ONE editable `[ACTIVE]` ledger table updated only at milestones. Local worktree truth is always verified directly inside the target worktree via `git worktree list`, `git rev-parse HEAD`, and `git status --short`. Time-critical hardware bench or live-ops actions use a direct single-shot dispatch (`item + slot@HEAD`) plus a 1-line FYI so the operator acts immediately while `00-Exec-Mgr` pauses that slot and `00-Lead` backfills the ledger.
3. **Module 3-Model Pattern & Ephemeral Managed Workers**
   Inside any fixed domain slot (`01..0N`), `write_lock=exclusive:<slot>` stays strictly with the sole **Writer Lead**, optionally assisted by a read-only **Fast Functional Co-Reviewer** and a **Parallel Read-Only Auditor/Helper**. Parallel overflow, one-off reviews, PoCs, and **off-repo tools or plugins** run inside isolated, disposable **Ephemeral Managed Workers**.
4. **Lean Solo / Small-Team Iteration & Anti-Overengineering**
   Implementation and code review focus strictly on four things: **functional correctness, runtime stability, clean maintainability, and zero plaintext secrets committed to the repository**. Heavy bureaucracy, speculative security-hardening theater (such as premature envelope signing or heavy defensive frameworks), and blocking reviews on hypothetical threat models are explicitly rejected.
5. **Dual-Track Wire DSL, Pure Linear Git & Tiered Fast-Path CI**
   Humans receive conclusion-first summaries and decision cards; models exchange pure-English compact `key=value` Wire DSL packets over UTF-8 no-BOM `--body-file` with zero empty ACKs. Feature branches stay strictly linear (`merges == 0`), validated by Tier 0/1/2 fast-path CI and honest `passed / failed / skipped` counts.

---

## 2. Overall Topology Architecture

Standard four-tier multi-agent topology: **Human Owner ⇄ Front-Desk (Async Router) ⇄ `00` Triad Controller (`00-Lead` / `00-Exec-Mgr` / `00-RO-Reviewer`) ⇄ `01..0N` Fixed Domain Slots (3-Model Pattern) & Ephemeral Managed Workers**.

```mermaid
flowchart TD
    H["Human Owner<br/>Goals · Risk Tradeoffs · Final Merge & Release Approval"]
    F["Front-Desk (Chief-of-Staff / Async Router)<br/>Non-Blocking Intake · Direct RO Inspection · Urgent Bench Dispatch"]

    subgraph C00["00 · Triad Controller (1/2-Controller Fallback & Multi-Exec-Mgr Scaling)"]
        CL["00-Lead · Architecture & GitHub Gatekeeper<br/>Contracts/Docs · Single [ACTIVE] Ledger<br/>Authorized push / PR / CI / Linear Merge / Cleanup"]
        CE["00-Exec-Mgr · Routine Execution Manager<br/>01..0N Single Dispatcher · Pre-Check<br/>Submits [MERGE_READY] Card to Lead"]
        CR["00-RO-Reviewer · Strict Read-Only Co-Reviewer<br/>Frozen-SHA Review · Architecture Advisor<br/>Zero Dispatch to 01..0N · Zero Writes"]
    end

    subgraph EXEC["Execution Layer: Isolated Worktrees & Human Contributors"]
        S1["01..0N · Fixed Domain Slots (3-Model Pattern)<br/>Writer Lead (Exclusive Lock) + Fast RO Co-Reviewer + Parallel RO Helper"]
        ET["Ephemeral Managed Workers<br/>Parallel Overflow · One-Off Review · PoC · Off-Repo Tools/Plugins"]
        HD["Human Contributors<br/>Own IDE · Same Task & PR Standards"]
    end

    CI["Tiered Fast-Path CI<br/>Tier 0 Linear/Secret Guard · Tier 1 Module Checks · Tier 2 Unified Gate"]
    GATE["GitHub Branch Protection + Required Human Approval"]
    MAIN["main Stable Branch (Pure Linear History)"]

    H <-->|"Human Track: Summaries & Decision Cards"| F
    F <-->|"Wire DSL: Architecture / Grants"| CL
    F -.->|"Urgent Direct Dispatch [Urgent-Bench]<br/>+ 1-line FYI to Exec-Mgr & Lead"| S1
    CL <-->|"Wire DSL: [MERGE_READY]"| CE
    CE -->|"Wire DSL: [Handoff] (Sole Dispatcher)"| S1
    CE -->|"Wire DSL: [Handoff] + Isolated Lock"| ET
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

> **Elastic Scaling**: Never pay for layers you do not need. A single script needs one session; a small MVP can drop Front-Desk and run with 1 controller (`00-Lead`) or 2 controllers (`00-Lead` + `00-RO-Reviewer`); as parallel workload grows, activate `00-Exec-Mgr` (or multiple disjoint `00-Exec-Mgr` instances) and the Module 3-Model pattern without rewriting workflows or Wire DSL.

---

## 3. Human vs. AI Operating Boundaries

Separating **AI autonomous actions, automated CI gates, and explicit human-authorized operations** keeps velocity high without losing safety.

### 3.1 Project Onboarding & Retrofit

| Activity | AI Responsibility | Human Owner Responsibility |
| --- | --- | --- |
| Scope & architecture audit | Read-only audit of layout, dependencies, Git state, and test commands; propose lean tailored plan | Set product priorities and approve module boundaries |
| Governance & role templates | Generate tailored `AGENTS.md`, Triad/module roles, contracts layout, and templates | Review hard redlines, protected paths, and desensitization rules |
| Worktrees & local verification | Provision authorized worktrees and verify deterministic check commands | Supply hardware access, credentials, and sandbox permissions |
| Platform protection & policy | Recommend branch protection, unified CI gate, and CODEOWNERS settings | Approve policy and apply privileged hosting-platform changes |

### 3.2 Daily Delivery Lifecycle

| Stage | Default Actor | Key Guardrails |
| --- | --- | --- |
| Set goals & risk tradeoffs | Human Owner | Focus on *what* matters and final decisions, not manual Git plumbing |
| Status queries & tracking | Front-Desk (or RO subagent) | Direct read-only lookup in seconds; **never ping `00`–`0N` for status**; never run builds in main chat |
| Architecture, contracts, ledger & GitHub writes | `00-Lead` | Owns single `[ACTIVE]` ledger; runs authorized push/PR/CI tracking/linear merge/slot cleanup |
| Routine decomposition, dispatch & pre-check | `00-Exec-Mgr` | Sole routine dispatcher for `01..0N`; hands compact `[MERGE_READY]` card to `00-Lead` |
| Urgent live-bench / ops intervention | Front-Desk direct to operator | Single-shot `item + slot@HEAD` dispatch + 1-line FYI; operator acts immediately before ledger backfill |
| Branching, coding, testing & local commits | `01..0N` (Writer Lead) / Ephemeral Worker | Exclusive write lock + pure linear history (`merges == 0`); honest `passed/failed/skipped` counts |
| High-risk read-only review & design advice | `00-RO-Reviewer` (or Slot Fast Reviewer) | Strictly read-only on frozen SHA; 3-state verdict; **zero dispatch broadcasts, no speculative hardening blocks** |
| Automated validation | Tiered Fast-Path CI | Runs affected module fast paths and reports through one always-on aggregate check |
| Formal PR approval & merge to `main` | Authorized reviewer / `00-Lead` under grant | **Multiple AI sessions under one account do NOT constitute independent GitHub human approval** |
| Release tags, production deploys, firmware flashing | Explicitly authorized operator | `T4` irreversible operations requiring tested rollback and per-action human approval |

### 3.3 Plain IDE Mode vs. Orchestrated Multi-Agent Mode

- **Plain Local IDE Mode**: This template is pure Markdown and protocol—zero background daemons required. Open a few worktree windows in your IDE and paste `[Handoff]`, `[Receipt]`, and `[MERGE_READY]` blocks between sessions.
- **Orchestrated Multi-Agent Mode**: On platforms supporting subagents, worktrees, and async messaging, Front-Desk and the `00` Triad exchange Wire DSL automatically via UTF-8 no-BOM `--body-file` while the owner sees clean summaries and decision cards.

---

## 4. Role Topology: Triad Controller, Module 3-Model & Ephemeral Workers

### 4.1 Four-Tier Role Overview

| Tier / ID | Role | Access Mode | Core Responsibilities & Hard Boundaries |
| --- | --- | --- | --- |
| **Intake** | `Front-Desk` | Direct RO Lookup + Urgent Dispatch | Non-blocking human chat, direct Git/PR/CI lookups without interrupting workers, dual-track translation, urgent live-bench dispatch |
| **`00-Lead`** | Lead / Architecture & Gatekeeper | Coordinate / Authorized GitHub Writes | Architecture & `contracts/`/`docs/`, single editable `[ACTIVE]` ledger, authorized push/PR/CI/linear merge & slot reclamation |
| **`00-Exec-Mgr`** | Routine Execution Manager | Dispatch & Local RO Pre-Check | Sole routine dispatcher for `01..0N`, dependency alignment, local acceptance, `[MERGE_READY]` handoff; **no off-repo tools, never touches urgent-locked slots** |
| **`00-RO-Reviewer`** | Strict Read-Only Co-Reviewer | **Strictly Read-Only** | On-demand frozen-SHA diff/design review & counterexample checks; **zero direct dispatch to `01..0N`, zero secondhand slot status** |
| **`01..0N`** | Fixed Domain Module Slots | Exclusive Slot Write-Lock (3-Model) | e.g., `01` Client, `02` Services & AI, `03` Hardware & Firmware, `04` Platform & Infra (tailored per repo) |
| **`Ephemeral`** | Ephemeral Managed Workers | Isolated Temp Lock or Read-Only | Parallel overflow, one-off independent reviews, sandboxed PoCs, **off-repo tools/scripts/plugins** |

### 4.2 Module 3-Model Pattern (Inside `01..0N`)

Every fixed domain slot enforces **`write_lock=exclusive:<slot>`** at all times, while optionally combining up to three complementary model roles for non-trivial tasks:

1. **Writer Lead (Sole Writer)**: Exclusive holder of `write_lock=exclusive:<slot>`. Performs all edits, linear rebases, test runs, and `git commit` operations.
2. **Fast Functional Co-Reviewer (Strictly Read-Only)**: A low-latency model that quickly checks local diffs/commits for functional bugs, edge cases, and regressions without touching the write lock.
3. **Parallel Read-Only Auditor / Helper (Strictly Read-Only)**: Runs concurrent codebase search, log/trace triage, and contract cross-checks to keep the Writer Lead's context focused and clean.

> Simple `T0/T1` tasks run directly with the Writer Lead alone—never spawn extra models out of habit.

### 4.3 Elastic Scaling & Zero-Ceremony Restart Recovery

- **1/2-Controller Fallback**: Small projects collapse to `00-Lead` alone (with on-demand ephemeral reviews) or `00-Lead` + `00-RO-Reviewer`.
- **Horizontal Multi-`00-Exec-Mgr` Scaling**: When parallel backlog spikes, `00-Lead` spawns additional `00-Exec-Mgr` instances owning strictly disjoint item sets or module slots.
- **Zero-Ceremony Recovery**: Bloated shift-handover rituals are eliminated. Any new or restarted controller session recovers cleanly in three steps: confirm Triad role → run `git fetch origin` & `git worktree list`, read the single `[ACTIVE]` ledger (and run `git rev-parse HEAD` + `git status --short` inside target worktrees for exact commits) → verify active owner grants have not drifted.

See role templates (currently authored in Chinese): [FRONT_DESK.md](docs/agents/FRONT_DESK.md), [CONTROLLER.md](docs/agents/CONTROLLER.md), [MODULE.md](docs/agents/MODULE.md), [TEMPORARY.md](docs/agents/TEMPORARY.md), [docs/agents/README.md](docs/agents/README.md).

---

## 5. Anti-Collision, Zero-Lag Single Truth, Slot Write-Locks & Pure Linear Git

### 5.1 Anti-Collision & Single Editable `[ACTIVE]` Ledger

1. **One Named Dispatcher per Item / Slot**: Routine `01..0N` execution belongs to `00-Exec-Mgr` (with `00-Lead` stepping in explicitly only if `00-Exec-Mgr` is offline or saturated). Never double-dispatch the same slot.
2. **Single Editable `[ACTIVE]` Ledger Table**: `00-Lead` maintains ONE editable table in the central tracking issue/board, updated only at milestones (takeover/release, PR opened, merged, slot reclaimed):
   ```text
   item | slot@HEAD | dispatcher/executor | state | next_actor/action | source
   ```
3. **Direct Local Git Worktree Truth**: Locate worktrees with `git worktree list`, and verify exact commit SHA and cleanliness directly inside the target directory via `git rev-parse HEAD` and `git status --short` before any `MERGE_READY`, handover, or merge. Never relay secondhand slot snapshots from chat memory.
4. **Urgent Live-Bench / Ops Direct Dispatch Exception**: For live USB flashing, serial/logcat capture, or emergency bench diagnostics, Front-Desk sends a single direct `[<id>][Urgent-Bench]` (`item + slot@HEAD`) to the designated operator and copies `00-Exec-Mgr` and `00-Lead` with a 1-line `[FYI][Urgent-Bench]`. **The operator acts immediately without waiting for `[ACTIVE]` ledger edits**; `00-Exec-Mgr` pauses that slot and `00-Lead` backfills takeover/release afterward.

### 5.2 Physical Worktree Isolation & Pure Linear History

```text
<WORKTREE_ROOT>/
├── project-main/              # Read-only reference main tree / observation root: main
├── project-slot-01-client/    # Fixed slot 01 (write_lock=exclusive:slot-01): feat/offline-queue
├── project-slot-02-service/   # Fixed slot 02 (write_lock=exclusive:slot-02): fix/token-replay
├── project-ro-review/         # Read-only review sandbox (mode=read_only): detached HEAD @ candidate SHA
└── project-ephemeral-t108/    # Ephemeral Managed Worker (overflow / PoC / off-repo tool; deleted after use)
```

**Non-Negotiable Git Rules**:
1. **Verify Cleanliness Before Touching Branches**: Run `git rev-parse HEAD`, `git status --short`, and `git worktree list`. If unknown dirty changes exist, **stop immediately and send `[Hold]`**—never run `git stash`, `git reset --hard`, or `git clean -fd` on unexplained work.
2. **Pure Linear Single-Parent History (`merges == 0`)**:
   ```bash
   git fetch origin
   git switch -c feat/token-replay origin/main
   # Sync with main strictly via rebase—never git merge origin/main inside a task branch:
   git fetch origin && git rebase origin/main
   # Pre-delivery hard verification (must print 0):
   git rev-list --count --merges origin/main..HEAD
   git diff --check origin/main..HEAD
   ```
3. **Safe Cleanup**: Reclaim task branches and ephemeral worktrees only after verifying the PR is merged into `main` (for squash merges, verify with `gh pr view` and tree diff—not commit ancestry alone). Fixed slot directories are protected from deletion.

---

## 6. Inter-Model Communication: Dual-Track Protocol & Compact Wire DSL

Full specification and copy-ready templates live in **[docs/standards/WIRE_PROTOCOL.md](docs/standards/WIRE_PROTOCOL.md)** (Wire DSL packets themselves are strictly pure English).

### 6.1 Dual-Track Communication

- **Human Track**: Conclusion-first natural language, structured status tables/visual dashboards, and clear decision options. Never dump raw key-value machine logs onto humans.
- **Wire Track (Claude / Codex / Gemini / Qwen / Subagents)**: **Zero polite chatter or prose essays.** Use pure-English compact `key=value` + 2-space indented block DSL—natively parsed by every modern LLM with high precision and low token overhead.

### 6.2 Three-State Messaging Semantics & Zero-Empty-ACK Rule

| Message Type | Semantics | Wakes Recipient? | Anti-Storm Rule |
| --- | --- | --- | --- |
| **`handoff`** | Transfer execution (`[Handoff]`, `[Urgent-Bench]`, `[Receipt]`, `[MERGE_READY]`, `[Hold]`) | **Yes** | Accept silently and execute; reply only on completion, block, or grant request |
| **`question`** | Blocking decision or time-boxed `[Co-Review]` | **Yes** | Reply strictly with verdict, constraints, and evidence—zero filler |
| **`status`** | One-way state delta or non-blocking 1-line FYI | **Never** | **Fire-and-forget; never request or emit a reply** |

> **Zero-Empty-ACK Rule**: Never send `"Got it"`, `"Thanks"`, `"Acknowledged"`, or `"Received"` across agent channels. Eliminates endless polite wake-up storms.

### 6.3 Core Wire DSL Packet Overview

Examples below use placeholder 40-char SHAs (`11111111...`) and sample slot `slot=12`:

#### (1) `[<id>][Handoff]` — Task Dispatch & Guardrails (`00-Exec-Mgr` → Module Slot)

```text
[T-104][Handoff]
type=handoff
dispatcher=00-Exec-Mgr
slot=12
ref=issue-104
risk=T2
branch=feat/token-refresh-guard
base=1111111111111111111111111111111111111111
write_lock=exclusive:slot-12
scope_allow=services/auth/**,contracts/auth-v2.yaml,tests/auth/**
scope_deny=services/billing/**,infra/prod/**,.github/workflows/**
guards:
  - verify clean worktree via git rev-parse HEAD && git status --short; never stash/reset/clean unknown dirty files
  - pure linear history: git rev-list --count --merges base..HEAD == 0
  - skipped tests do NOT count as passed; keep implementation lean; zero plaintext secrets/PII/host-IPs
steps:
  - implement replay guard per contracts/auth-v2.yaml#L45-L82
  - add concurrent replay and clock-skew unit tests
accept:
  - cmd: npm --prefix services/auth run lint -> exit 0
  - cmd: npm --prefix services/auth test -- --runInBand -> failed=0
  - cmd: git diff --check 1111111111111111111111111111111111111111..HEAD -> exit 0
output=Receipt | Hold
```

#### (2) `[<id>][Co-Review]` — Time-Boxed Read-Only Review (→ `00-RO-Reviewer`)

```text
[T-104][Co-Review]
type=question
role=ro_reviewer
mode=read_only
slot=12
window=10m
ref=issue-104 PR#48
base=1111111111111111111111111111111111111111
prev=2222222222222222222222222222222222222222
candidate=3333333333333333333333333333333333333333
tree=4444444444444444444444444444444444444444
local_checks:
  - services/auth lint: exit 0
  - services/auth unit: passed=24 failed=0 skipped=1 (optional_hsm)
closure:
  - resolved concurrent refresh race flagged on prev=22222222 via atomic CAS rotation
review=CAS atomicity, v1 client backward compatibility, lean maintainability, zero plaintext secrets
diff=git diff 1111111111111111111111111111111111111111..3333333333333333333333333333333333333333
integrity=worktree_clean,merges=0,scope_within_allowlist,desensitized=true
output=PASS_BOUNDED|BLOCKING|INSUFFICIENT_EVIDENCE + findings + evidence
```

#### (3) `[<id>][Receipt]` — Module Completion Receipt (Slot → `00-Exec-Mgr`)

```text
[T-104][Receipt]
type=handoff
slot=12
ref=issue-104 PR#48
status=ready_for_review
branch=feat/token-refresh-guard
base=1111111111111111111111111111111111111111
head=3333333333333333333333333333333333333333
tree=4444444444444444444444444444444444444444
merges=0
worktree_clean=true
files_changed=4
checks:
  - npm --prefix services/auth run lint -> exit 0
  - npm --prefix services/auth test -- --runInBand -> passed=24 failed=0 skipped=1 (skipped_not_counted_as_pass)
unverified:
  - physical HSM PKCS#11 signing skipped locally; requires staging hardware runner
rollback:
  - stateless check; git revert 3333333333333333333333333333333333333333 restores v1 flow
next=exec_mgr_precheck_and_submit_merge_ready
```

#### (4) `[<id>][MERGE_READY]` — Pre-Checked Handoff Card (`00-Exec-Mgr` → `00-Lead`)

```text
[T-104][MERGE_READY]
type=handoff
from=00-Exec-Mgr
to=00-Lead
ref=issue-104 PR#48
slot=12
branch=feat/token-refresh-guard
base=1111111111111111111111111111111111111111
head=3333333333333333333333333333333333333333
tree=4444444444444444444444444444444444444444
merges=0
worktree_clean=true
targeted_tests:
  - npm --prefix services/auth run lint -> exit 0
  - npm --prefix services/auth test -- --runInBand -> passed=24 failed=0 skipped=1
reviewer_verdict=PASS_BOUNDED (00-RO-Reviewer @ 33333333)
rollback=git revert 3333333333333333333333333333333333333333 (base=11111111)
next=verify_tree_then_authorized_push_pr_ci_linear_merge_and_update_active_ledger
```

#### (5) `[<id>][Urgent-Bench]` 1-Line FYI — Urgent Bypass Notice (Front-Desk → `00-Exec-Mgr` & `00-Lead`)

```text
[FYI][Urgent-Bench] type=status ref=issue-209 slot=03 head=66666666 operator=03-device action=usb_flash_and_boot_log exec_mgr=PAUSE_SLOT_03 lead=BACKFILL_ACTIVE_LEDGER_TAKEOVER_AND_RELEASE
```

> Full `[<id>][Urgent-Bench]` dispatch, `[<id>][Hold]`, and `[<id>][Delta]` templates are documented in [docs/standards/WIRE_PROTOCOL.md](docs/standards/WIRE_PROTOCOL.md).

### 6.4 Transport Safety & Strict Desensitization

1. **UTF-8 Without BOM `--body-file` Delivery**: Write all multiline agent messages, dispatch specs, and PR/Issue comments to a unique system temp file encoded as **UTF-8 without BOM**, pass it via `--body-file` / `--text-file`, and **delete immediately after send**. Never interpolate multiline packets inside double-quoted shell strings or backticks.
2. **Zero Plaintext Secrets & Zero Host Fingerprints**: Never include API keys, tokens, production PII, real device serials, private LAN IPs, full internal orchestrator session UUIDs, or personal local absolute paths in any Wire payload, `[ACTIVE]` ledger, or repo document.

---

## 7. Daily Workflow & Task Risk Tiers

### Lean Collaboration Loop

- **Lean Engineering Standard**: Every role optimizes for **functional correctness, runtime stability, clean maintainability, and zero plaintext secrets in the repo**—never speculative security ceremony or heavy defensive abstractions.
- **Front-Desk**: Intake owner intent → answer status lookups directly via read-only commands (without pinging `00`–`0N`) → route architecture/grant work to `00-Lead`, routine delivery to `00-Exec-Mgr`, or urgent live-bench actions straight to the operator with a 1-line FYI → present concise decision cards to the owner.
- **`00` Triad**: `00-Lead` owns architecture/contracts, single `[ACTIVE]` ledger, and authorized push/PR/linear merges; `00-Exec-Mgr` is sole routine dispatcher and submits `[MERGE_READY]`; `00-RO-Reviewer` conducts strictly read-only frozen-SHA reviews on demand.
- **`01..0N` Slots & Ephemeral Workers**: Accept silently → verify live `git rev-parse HEAD` & `git status --short` → build & test linearly (using optional internal Fast Co-Reviewer / RO Helper while keeping `write_lock=exclusive:<slot>` on Writer Lead) → return `[Receipt]` (or `[Hold]` immediately on block) → clean up post-merge.

### Task Risk Tiers (`T0–T4`)

| Tier | Typical Scope | Minimum Governance & Review |
| --- | --- | --- |
| **T0** | Copy edits, minor styling, trivial local fixes | Explicit path scope, targeted fast check, branch protection |
| **T1** | Standard single-module feature or routine bug fix | Task card, dedicated branch, real module tests (`skipped` excluded), PR (no forced multi-sign wait) |
| **T2** | Complex module logic, state-machine refactor | Brief spec, pure linear history, Slot Fast Co-Reviewer or `00-RO-Reviewer` read-only review |
| **T3** | Cross-module protocol or shared contract evolution | `00-Lead` contract-first, `00-Exec-Mgr` cross-module coordination, `00-RO-Reviewer` review & explicit merge order |
| **T4** | Production deploy, DB migration, firmware release, auth core | Explicit per-action owner authorization, read-only review, verified rollback plan, staging/real-env acceptance |

See [WORKFLOW.md](docs/standards/WORKFLOW.md), [TASK.md](docs/templates/TASK.md), and [HANDOFF.md](docs/templates/HANDOFF.md).

---

## 8. Repository Layout & Single Source of Truth

Recommended layout when adopting this framework in a target repository (tailor as needed; never force artificial migrations):

```text
Project/
├── README.md
├── AGENTS.md                   # Global redlines & navigation hub (keep concise)
├── CONTRIBUTING.md             # Unified rules for human & AI contributors
├── apps/                       # Client / frontend apps
├── services/                   # Backend / AI services
├── contracts/                  # Shared cross-module API / Schema / protocol contracts
├── docs/
│   ├── agents/                 # Front-Desk, 00 Triad, 01..0N module slots, Ephemeral Workers
│   ├── architecture/           # System topology, dependency boundaries, core data flows
│   ├── standards/              # Workflow, tiered CI harness, inter-model Wire DSL
│   ├── adr/                    # Architecture Decision Records (ADRs)
│   └── runbooks/               # Doctor checks, migrations, release & rollback runbooks
├── scripts/                    # Deterministic check scripts & worktree helpers
└── .github/                    # Issue/PR templates & tiered fast-path CI workflows
```

**Single Source of Truth**: Keep global rules in root `AGENTS.md`, module build/test commands in module `AGENTS.md`, cross-module interfaces in `contracts/`, live task ownership in ONE editable `[ACTIVE]` ledger, and exact commit/dirty state in direct local Git commands. Never duplicate the same state across multiple documents.

---

## 9. Tiered Fast-Path CI, Engineering Quality & Real Permissions

Harness Engineering converts key engineering discipline into **fast, deterministic, machine-enforced gates** without adding heavy bureaucracy:

| Dimension | Executable Engineering Constraint |
| --- | --- |
| **Tier 0 Global Guard (< 30s)** | Runs on every PR: linear history (`merges == 0`), `git diff --check`, plaintext secret/PII scan, link & path-boundary validation |
| **Tier 1 Module Fast-Path** | Change-graph detection runs lint/typecheck/unit suites only for touched modules and direct contract consumers; unaffected modules explicitly report `skipped (unaffected)` |
| **Tier 2 Unified Gate** | An always-on `ci-gate` aggregator verifies all affected Tier 1 jobs passed cleanly (no silent full-suite skip) and serves as the sole required branch-protection check—preventing path-filter deadlocks |
| **Test Honesty** | Always separate `passed / failed / skipped`; `skipped` never counts as pass; skipping core acceptance paths triggers `INSUFFICIENT_EVIDENCE` |
| **Parallel Resource & Build Isolation** | Isolate ports, test DBs, and hardware handles per slot; offload heavy builds to isolated remote build jobs with exit-trap cleanup when available |
| **Real Permission Enforcement** | Markdown rules and Wire DSL are not a security sandbox; enforce branch protection, credential isolation, and real approvals at the hosting/OS layer |

See [HARNESS.md](docs/standards/HARNESS.md) and [CONTRIBUTING.md](CONTRIBUTING.md).

---

## 10. Quick Start

### A. Onboard a New or Existing Repository

Open an AI session in your target repository and send this prompt (read-only audit first; implement only after you approve the tailored plan):

```text
Please read the AI Engineering Governance & Multi-Agent Communication Template:
https://github.com/LightningFlashEvE/AI-Engineering-Template

Read README.en.md (or README.md), AGENTS.md, BOOTSTRAP.md, and docs/standards/WIRE_PROTOCOL.md.
First perform a strictly READ-ONLY audit of this repository's directory structure, tech stack,
module coupling, Git status, existing test commands, and CI setup. Then propose a lean,
anti-overengineering adoption plan sized to this project:
1. Recommended topology (whether Front-Desk is needed, 1/2/3-controller setup, module slots & 3-model usage);
2. Single editable [ACTIVE] ledger location, per-slot scope_allow/scope_deny, and worktree isolation;
3. Tiered fast-path CI and pure linear Git history plan;
4. Exact list of files AI will generate vs. platform permissions requiring my manual approval.
Preserve existing working tooling and make no destructive migrations. Wait for my approval before editing.
```

### B. Initialize Triad & Module Sessions

Once tailored docs are in place, initialize `00-Lead`, `00-Exec-Mgr`, `00-RO-Reviewer` (or 1/2-controller fallback), and `01..0N` slots using the prompts in [docs/agents/README.md](docs/agents/README.md).

### C. Track Upstream Updates

Pin the template version (`v0.3.0`) or commit SHA referenced by your project and adopt upstream refinements selectively via PRs so project-specific rules are never overwritten. See [CHANGELOG.md](CHANGELOG.md).

---

## 11. End-to-End Collaboration Walkthrough

Scenario: Upgrade a refresh-token replay-guard contract and update both backend service and client (`T3` cross-module change):

| Step | Role | Track & Concrete Action |
| --- | --- | --- |
| 1 | **Human Owner** | Tells Front-Desk: "Add refresh-token replay protection while keeping 7-day backward compatibility for existing clients." |
| 2 | **Front-Desk** | Creates a tracked item immediately without blocking chat; sends a UTF-8 no-BOM `--body-file` `handoff` to `00-Lead` for contract planning. |
| 3 | **`00-Lead` & `00-Exec-Mgr`** | `00-Lead` finalizes `contracts/auth-v2.yaml` and updates the single `[ACTIVE]` ledger; `00-Exec-Mgr` (sole dispatcher) sends `[Handoff]` to slot `02` (service). |
| 4 | **`02` Service Slot (3-Model)** | Writer Lead accepts silently (no `"Got it"`), runs `git rev-parse HEAD` & `git status --short`, implements linearly and runs tests; internal Fast Co-Reviewer checks edge cases read-only; Writer Lead sends `[Receipt]` (`passed=24 failed=0 skipped=1`) to `00-Exec-Mgr`. |
| 5 | **`00-RO-Reviewer`** | `00-Exec-Mgr` sends `[Co-Review]` (`window=10m`); `00-RO-Reviewer` inspects frozen `candidate` & `tree` SHAs read-only, verifying correctness, v1 compatibility, and zero plaintext secrets, returning `PASS_BOUNDED`. |
| 6 | **`00-Exec-Mgr` → `00-Lead`** | After verifying live slot state, `00-Exec-Mgr` submits a single compact `[MERGE_READY]` card to `00-Lead`. |
| 7 | **`00-Lead` + Tiered CI + Owner** | `00-Lead` verifies `tree` once, pushes and opens PR#48 under owner grant; Tiered CI turns green; Front-Desk presents a 3-line summary + approval options; Owner approves merge. |
| 8 | **Merge, Cleanup & Next Slot** | `00-Lead` linearly merges PR#48 and updates `[ACTIVE]`; slot `02` cleans up its branch; `00-Exec-Mgr` dispatches slot `01` (client) on the new `main` SHA. *(If an urgent live-bench hardware debug arises meanwhile, Front-Desk dispatches the operator directly with a 1-line FYI without colliding with this pipeline.)* |

---

## 12. Documentation & Templates Index

> Note: Deeper reference standards and role templates under `docs/` are currently authored in Chinese, while all inter-model Wire DSL packets and templates are pure English.

| File | Purpose |
| --- | --- |
| [README.md](README.md) | Complete Simplified Chinese documentation (full structural parity) |
| [CHANGELOG.md](CHANGELOG.md) | Release history (`v0.1.0` → `v0.3.0`) |
| [AGENTS.md](AGENTS.md) | Root governance charter, Triad controller, lean anti-overengineering rules & navigation |
| [BOOTSTRAP.md](BOOTSTRAP.md) | New project onboarding & existing repo incremental adoption guide |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Unified collaboration rules for human & AI contributors |
| [docs/standards/WIRE_PROTOCOL.md](docs/standards/WIRE_PROTOCOL.md) | **Dual-track protocol, 3-state anti-storm rules & complete English Wire DSL packet suite (incl. `MERGE_READY` & Urgent-Bench FYI)** |
| [docs/standards/WORKFLOW.md](docs/standards/WORKFLOW.md) | Lean iteration rules, risk tiers (`T0–T4`), Triad anti-collision dispatch & pure linear Git |
| [docs/standards/HARNESS.md](docs/standards/HARNESS.md) | Tiered fast-path CI, multi-worktree isolation & executable guardrails |
| [docs/agents/README.md](docs/agents/README.md) | Four-tier topology overview & initialization/recovery prompts |
| [docs/agents/FRONT_DESK.md](docs/agents/FRONT_DESK.md) | Front-Desk (non-blocking router, direct RO inspection & urgent bench dispatch) |
| [docs/agents/CONTROLLER.md](docs/agents/CONTROLLER.md) | `00` Triad Controller (`00-Lead` / `00-Exec-Mgr` / `00-RO-Reviewer`) & elastic scaling |
| [docs/agents/MODULE.md](docs/agents/MODULE.md) | `01..0N` Fixed domain slots & Module 3-Model pattern |
| [docs/agents/TEMPORARY.md](docs/agents/TEMPORARY.md) | Ephemeral Managed Workers (overflow, one-off review, PoC, off-repo tools/plugins) |
| [docs/templates/PROJECT_PROFILE.md](docs/templates/PROJECT_PROFILE.md) | Target project profile template |
| [docs/templates/TASK.md](docs/templates/TASK.md) | Dual-track task contract template (Human Track + `[Handoff]`) |
| [docs/templates/HANDOFF.md](docs/templates/HANDOFF.md) | Delivery report template (Human Track + `[Receipt]` + `[MERGE_READY]`) |
| [docs/templates/ADR.md](docs/templates/ADR.md) | Architecture Decision Record (ADR) template |
| [.github/ISSUE_TEMPLATE/task.yml](.github/ISSUE_TEMPLATE/task.yml) | Structured GitHub Issue Form for engineering tasks |
| [.github/pull_request_template.md](.github/pull_request_template.md) | GitHub PR review & honest test-evidence template |
| [.github/workflows/tier0-guard.yml](.github/workflows/tier0-guard.yml) | Executable Tier-0 CI workflow (linear history, whitespace, links/anchors, YAML & secret guard) |
| [scripts/check_tier0.py](scripts/check_tier0.py) | Zero-dependency Tier-0 repository hygiene script (local & CI) |
| [LICENSE](LICENSE) | MIT License |

---

## 13. Adoption Roadmap & Project Status

Adopt incrementally—keep it lean and add layers only when real bottlenecks appear:

1. **Phase 1 (Lean Single-Controller Baseline)**: Establish single-source-of-truth docs, one editable `[ACTIVE]` ledger, pure linear task branches, and honest test reporting with a single controller.
2. **Phase 2 (Tiered CI & On-Demand RO Review)**: Roll out Tier 0/1/2 fast-path CI and invoke `00-RO-Reviewer` on frozen SHAs for `T2–T4` changes.
3. **Phase 3 (Triad Controller & Module 3-Model Velocity)**: Separate `00-Exec-Mgr` for routine dispatch + `[MERGE_READY]`, enable Front-Desk non-blocking routing, Module 3-Model helpers, Ephemeral Managed Workers, and zero-lag urgent bench dispatch.
4. **Phase 4 (Horizontal Scaling & Ruthless Subtraction)**: Scale horizontally with disjoint `00-Exec-Mgr` instances as concurrency grows; measure cycle time, total token burn, and post-merge regression rate to prune low-value ceremony.

`v0.3.0` ships vendor-neutral governance standards, Triad Controller and Module 3-Model templates, the updated pure-English Wire DSL, and bilingual (`zh-CN` / `en`) README documentation. Concrete CI scripts, branch-protection settings, and orchestrator bindings are tailored inside each target repository.

### References

- [OpenAI Harness Engineering](https://openai.com/index/harness-engineering/)
- [Git Worktree Documentation](https://git-scm.com/docs/git-worktree)
- [GitHub Flow](https://docs.github.com/en/get-started/using-github/github-flow)
- [GitHub Spec Kit](https://github.com/github/spec-kit)
- [Claude Code Agent Teams](https://code.claude.com/docs/en/agent-teams)

This repository synthesizes the above engineering ideas with real-world multi-model collaboration practice as an open-source template and is not an official product of any listed vendor.

---

**Non-blocking main chat, Triad zero-collision dispatch; live Git truth, exclusive slot locks with 3-model modules; lean anti-overengineering discipline, zero-chatter Wire DSL.**
