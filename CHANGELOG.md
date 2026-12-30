# Changelog

All notable changes to **AI Engineering Template** are documented in this file.

## [v0.5.0] - 2026-12-30

### Added
- **Multi-Collaborator Governance & External Branch Redlines**: Added atomic dispatch (`1 Task = 1 Independent Issue = 1 Assignee` with explicit file scope, verification command, and `Closes #N`; banning multi-person mega-issues), dynamic **"1 active coding + 1 zero-conflict hot-standby"** pipeline via thin-contract-first + strict single-file write-lock isolation, default **"reporter self-fixes"** rule for external collaborator issues, and strict **external branch zero-touch redline + lossless takeover pattern** (read-only `fetch` → linear rebuild on new internal branch preserving original `Author` & `Co-authored-by` → close old draft with thanks after merge) in `docs/standards/WORKFLOW.md`, `CONTRIBUTING.md`, and `docs/agents/CONTROLLER.md`.
- **Remote-Only Heavy Compute & Dual-Node / Cloud CI Offload Discipline**: Codified hard compute boundary (`placement=remote_only local_fallback=deny`) classifying native/mobile/web builds, batch tests, emulators, stress runs, retries, WSL, and local containers as prohibited locally (reserving local hosts for lightweight coordination, signing, and USB hardware flashing/testing), plus hardware/NUMA affinity, lock-free offline-cache reuse, dual-node offload, and seamless fallback to remote GitHub Actions / cloud CI when direct LAN SSH is unavailable (never silent local fallback) in `docs/standards/HARNESS.md` and `docs/standards/WIRE_PROTOCOL.md`.
- **Question vs. Execution & Authorization Boundaries**: Explicitly separated read-only question/hypothesis investigation (conclusions, evidence, tradeoffs, recommendation ONLY—never treating a question as execution authorization) and defined the autonomy gradient between high-autonomy closed-loop execution (clear internal bugfixes, compute scheduling, conflict-free pre-staging) vs. explicit single-decision owner gates (ONLY product direction tradeoffs, external branch takeover, or formal external releases) across `AGENTS.md`, `docs/agents/FRONT_DESK.md`, `docs/agents/CONTROLLER.md`, and `docs/standards/WORKFLOW.md`.
- **4-Stage Release Gating & Mandatory Independent Post-Release Readback**: Separated formal releases into 4 independent gates in `docs/standards/WORKFLOW.md` §6—(1) Mainline Code Merge, (2) Verified Signed Candidate Package (commit/tree/SHA-256/signing cert consistency), (3) Per-Device Real-Hardware Structured Receipts (`version`/`main_sha40`/`artifact_sha256`/`device`/`verdict`/`T1..T4`, forbidding CI/synthetic substitution for real-device QA), and (4) Formal Release + mandatory independent post-release readback from actual public download and in-app update endpoints.
- **100% Tool-Neutral & Privacy-Sanitized External Collaboration**: Expanded `docs/standards/WIRE_PROTOCOL.md` §5.2, `CONTRIBUTING.md`, and GitHub templates to prohibit internal AI model names, agent slot IDs, orchestration commands, intranet IPs/hosts, local filesystem paths, and private user content in public issues, PRs, comments, release notes, and team boards; added the **Standardized QA Acceptance Issue Contract** ("What to test", "What to return", direct artifact URL, SHA-256, plus explicit disclaimer that sanitized synthetic summaries do not replace real-device QA).
- **Full-Mobilization Parallel Review, P0/P1-Only Merge Gating & Zero-Privacy ANR Diagnostics**: Upgraded review fan-out to 1-to-1 parallel independent reviewers across idle capacity, restricted merge blocking strictly to **P0/P1 correctness/stability/contract/secret defects** (cleanly deferring P2 nits to next-milestone issues), added parallel pre-staging of dependent tasks and local signing/verification scripts in `docs/standards/WORKFLOW.md` and `docs/agents/CONTROLLER.md`, and documented structured zero-privacy segmented timing logs + stripped binary/stack cross-checking for hard real-device ANR/latency triage in `docs/standards/HARNESS.md`.

### Changed
- Updated `AGENTS.md`, `BOOTSTRAP.md`, `README.md`, `README.en.md`, compact English init prompts in `docs/agents/README.md`, and Human Track templates (`.github/ISSUE_TEMPLATE/task.yml`, `.github/pull_request_template.md`, `docs/templates/TASK.md`, `docs/templates/HANDOFF.md`, `docs/templates/PROJECT_PROFILE.md`) to reflect `v0.5.0` while preserving single-source-of-truth leanness.

## [v0.4.0] - 2026-12-17

### Added
- **Open-Source Hygiene & Executable Tier-0 CI Dogfooding**: Added standard MIT `LICENSE`, `.gitattributes` (LF enforcement), structured GitHub Issue Form (`.github/ISSUE_TEMPLATE/task.yml`), zero-dependency `scripts/check_tier0.py`, and `.github/workflows/tier0-guard.yml` verifying linear history (`merges == 0`), `git diff --check`, UTF-8 no-BOM / LF, relative links & heading anchors, `.github/` YAML validity, and basic secret patterns.
- **Model Capability Tiering Matrix**: Added `Tier A` (frontier reasoning & final RO gates), `Tier B` (scoped execution & routine dispatch), and `Tier C` (fast read-only helper) routing boundaries in `docs/agents/README.md` and `docs/agents/CONTROLLER.md`.
- **Hung/Zombie Session Detection & Safe WIP Handoff (`[Stall-Rescue]`)**: Added read-only hang fingerprint checks and in-place WIP preservation + write-lock transfer protocol in `docs/standards/WORKFLOW.md` and `docs/standards/WIRE_PROTOCOL.md`.
- **Sprint Surge Parallelism**: Added **Independent RO Review Pool Fan-Out** (zero self-review invariant) and **Elastic Cross-Module Surge Borrowing** (file-disjoint isolated worktrees) in `docs/agents/CONTROLLER.md` and `docs/standards/WORKFLOW.md`.
- **Review-Loop Circuit Breaker & Release-Cutoff Time-Box Parking**: Added `>= 2` blocking-round escalation (Tier B -> Tier A) and clean isolated worktree parking rules in `docs/standards/WORKFLOW.md`.
- **Manifest-Scoped Batch Merge Grants vs. Release Hard Gate**: Separated internal `main` batch merge authorization (tolerating in-scope review-fix SHA bumps) from per-action manual approval for release tags, store/OTA publish, prod deploys, and firmware rollout.
- **Fail-Closed Build Identity Guard & Remote `wrap-job` Hygiene Contract**: Added pre-build non-production package/origin isolation checks, concrete remote heavy-build zero-residue offload rules (`flock` + `EXIT trap`, single root, `--rm --tmpfs`, `>= 30 GiB` disk gate, 24h TTL, optional `remote_hygiene:` in `[Receipt]`), plus CI flake rerun logging and warm-cache `TMPDIR` guardrails in `docs/standards/HARNESS.md`.
- **Operational Safety Packets & Live Session Rotation**: Added `[<id>][REVOKE]` emergency brake (`FORWARDED_NOT_EXECUTED`), non-replay guard on `outcome_unknown`, `[<id>][Takeover]` route-sync packet, and ordered live session rotation steps in `docs/standards/WIRE_PROTOCOL.md` and `docs/agents/CONTROLLER.md`.
- **6-Line `T0/T1` Fast-Path Wire Packets & Compact English Agent Init Prompts**: Added low-ceremony `T0/T1` `[Handoff]` / `[Receipt]` blocks, clarified CLI `--body-file` vs. Plain IDE direct paste, and upgraded `docs/agents/README.md` init prompts to compact universal English.

### Fixed
- Standardized all 4 linear-history guard examples to include `--count` (`git rev-list --count --merges base..HEAD == 0`).
- Normalized Wire DSL schemas across `[Receipt]`, `[MERGE_READY]`, `[Co-Review-Verdict]`, and `[Urgent-Bench]` (unified `ref`/`base`/`head`/`tree`/`rollback` keys, removed undocumented `wire_gate=PASS`, added `type=handoff` + `reply_to` to verdict, standardized the 3-value verdict enum, separated `slot=`/`head=`, defined `[BenchReceipt]`, and added `type=status` to 1-line `[FYI][Urgent-Bench]`).
- Aligned the Mermaid topology diagram `00-Exec-Mgr -> Ephemeral` arrow (`overflow / PoC`) with `CONTROLLER.md` off-repo worker routing.

### Changed
- Trimmed `README.md` and `README.en.md` by ~50% (lines and bytes) to eliminate verbatim Wire DSL and role-table duplication, restoring strict single-source-of-truth links and lower onboarding token cost.
- Consolidated overlapping templates: `.github/ISSUE_TEMPLATE/task.yml` and `.github/pull_request_template.md` are now canonical GitHub Human Track templates; `docs/templates/TASK.md` and `docs/templates/HANDOFF.md` slimmed to plain-text non-GitHub checklists without duplicate Wire blocks; enriched `docs/templates/ADR.md`.

## [v0.3.0] - 2026-12-16

### Added
- **Triad 3-Controller Architecture (`00-Lead` / `00-Exec-Mgr` / `00-RO-Reviewer`)**: Replaced the dual-controller-only topology with a lean three-role controller tier supporting seamless 1/2-controller fallback for small projects and horizontal multi-`00-Exec-Mgr` scaling across disjoint scopes.
- **Anti-Collision & Zero-Lag Single Truth**: Enforced 1 named dispatcher per item/slot, introduced the urgent live-bench / ops direct dispatch (`[<id>][Urgent-Bench]`) + 1-line `[FYI][Urgent-Bench]` zero-lag bypass, standardized a single editable `[ACTIVE]` ledger table, and required direct local git verification (`git worktree list`, `git rev-parse HEAD`, `git status --short`) instead of secondhand chat snapshots.
- **Module 3-Model Pattern**: Defined how fixed module slots (`01..0N`) can combine a sole Writer Lead (`write_lock=exclusive:<slot>`), a Fast Functional Co-Reviewer (read-only), and a Parallel Read-Only Auditor/Helper without write collisions.
- **Ephemeral Managed Workers**: Expanded temporary worker guidance to cover parallel overflow, one-off read-only reviews, sandboxed PoCs, and isolated off-repo tools/plugins (keeping `00-Exec-Mgr` and fixed slots clean).
- **Lean Solo / Small-Team Iteration & Anti-Overengineering Principle**: Explicitly anchored implementation and review standards on functional correctness, runtime stability, clean maintainability, and zero plaintext secrets committed to the repository—rejecting bureaucratic ceremony and speculative security-hardening theater.
- **Wire Protocol Extensions**: Added compact `[<id>][MERGE_READY]` (`00-Exec-Mgr` -> `00-Lead`) and `[<id>][Urgent-Bench]` + 1-line `[FYI][Urgent-Bench]` templates alongside existing Wire DSL packets.
- **Idiomatic English `README.en.md` & Bilingual Top Switchers**: Added full-parity English documentation (`README.en.md`) with top language switchers between `README.md` and `README.en.md`.

### Changed
- Removed residual dual-controller-exclusive wording and bloated shift-handover rituals across `AGENTS.md`, `BOOTSTRAP.md`, `CONTRIBUTING.md`, `docs/agents/*`, `docs/standards/*`, `docs/templates/*`, and `.github/pull_request_template.md`.

## [v0.2.0] - 2026-12-16

### Added
- Four-tier multi-agent topology (`Human Owner <-> Front-Desk <-> 00 Controller <-> 01..0N Slots & Ephemeral Worktrees`).
- Dual-track communication protocol and pure-English compact Wire DSL (`[Handoff]`, `[Co-Review]`, `[Receipt]`, `[Hold]`, `[Delta]`), three-state messaging semantics (`handoff`/`question`/`status`), zero-empty-ACK rule, and UTF-8 without BOM `--body-file` safe delivery.
- Tiered Module Fast-Path CI (`Tier 0 / Tier 1 / Tier 2`) and pure linear single-parent Git history (`merges == 0`).

## [v0.1.0] - 2026-12-08

### Added
- Initial vendor-neutral AI engineering governance template (`AGENTS.md`, `BOOTSTRAP.md`, `CONTRIBUTING.md`, agent role templates, task/handoff/ADR templates, and workflow/harness standards).
