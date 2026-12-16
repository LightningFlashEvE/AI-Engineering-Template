# Changelog

All notable changes to **AI Engineering Template** are documented in this file.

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
