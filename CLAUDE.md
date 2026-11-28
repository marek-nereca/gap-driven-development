# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repository is

A **documentation repository** for a spec-driven methodology called "gap-driven development." There is no code to build, test, or lint. The workflow is defined in `DEVELOPMENT.md`; skills in `skills/` implement it as slash commands, and `agents/gdd-implementer.md` is the subagent `/gdd:specimplement` delegates tasks to. The only code is `skills/specimplement/assertion_guard.py` (check: `python3 skills/specimplement/assertion_guard.py --self-test`) and the C4 scaffold scripts.

The repo is a Claude Code **plugin** named `gdd` and its own single-plugin marketplace (`.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`): installed, the skills are `/gdd:<name>` and the agent is `gdd:gdd-implementer`. Skills find bundled files through `${CLAUDE_SKILL_DIR}` (siblings as `${CLAUDE_SKILL_DIR}/../<skill>/`) — never a hardcoded path. To try changes from the working tree, start Claude Code with `claude --plugin-dir .`. A repo's own `.claude/agents/gdd-implementer.md` overrides the plugin's agent.

In an adopting repo every artifact lives under `gdd/`; this repo holds none of them — only the skills, and the template source `skills/specinit/spec_template.md` (the root `spec_template.md` is a symlink to it, for browsing).

Core idea: `gdd/spec.md` is the desired final state, `gdd/state.md` mirrors it with real implementation status, and `diff gdd/spec.md gdd/state.md` is the authoritative backlog.

## Slash commands

| Command | When to invoke | Notes |
|---------|---------------|-------|
| `/gdd:specinit` | Adopting GDD in a repo, or re-syncing its guidance | Injects the workflow block into `CLAUDE.md`, proposes the user-approved `## GDD policies` section (outside the block, `skills/specinit/policies.md`), copies `gdd/spec_template.md`, scaffolds `gdd/spec.md`/`gdd/state.md`, optionally `gdd/architecture/`; moves a legacy root-level layout into `gdd/` (approval-gated) |
| `/gdd:specadd` | **Every new feature request** — before any code | Updates `gdd/spec.md` (and `gdd/architecture/model.c4` when structure changes) — **never implements**; small/cosmetic changes may skip with user permission |
| `/gdd:specreview` | To audit `gdd/spec.md` for internal quality | Finds inconsistencies, duplicated constants, verbose wording; tightens in place (approval-gated), then re-mirrors `gdd/state.md`; scope: `/gdd:specreview F-07` |
| `/gdd:specplan` | After updating `gdd/spec.md`, to generate `gdd/tasks/` | Drift by severity, then count; defects routed to `/gdd:specadd`; refactor tasks carry *Behaviour evidence*, all tasks *Cross-component touchpoints*; scope: `/gdd:specplan F-07` |
| `/gdd:specnext` | To pick the next task | Returns ranked list of unblocked items with rationale |
| `/gdd:specimplement` | To implement a task | Orchestrates agents (disjoint lanes, report files), runs the whole-repo test + lint and `assertion_guard.py`, updates `gdd/state.md`; scope: `/gdd:specimplement F-09` |
| `/gdd:specstate` | To regenerate `gdd/state.md` (and `gdd/architecture/status.c4`) from the codebase | Accepts optional scope: `/gdd:specstate F-07` |
| `/gdd:specclose` | At PR time | Updates `gdd/state.md`, removes completed task files, runs `assertion_guard.py` on the PR diff (report-only) |
| `/gdd:practicesinit` | Adopting the engineering-practices track | Detects languages and tools, drafts `gdd/practices.md` (approval-gated) and a `gdd/conformance.md` stub; works without `gdd/spec.md` |
| `/gdd:practiceadd` | New or changed architecture / coding rule | Updates `gdd/practices.md` (optional engineering track), asks for the rule's severity — never refactors |
| `/gdd:practicestate` | To measure engineering drift | Regenerates `gdd/conformance.md` from linters / arch tests / review, triages findings `defect` / `drift` / `noise`; report-only |

## The artifacts

- **`gdd/spec_template.md`** — canonical schema all `gdd/spec.md` entries must follow. Consult before adding new sections or entities.
- **`gdd/spec.md`** — desired final state. All acceptance criteria are `[x]`; stable IDs: `F-NN`, `BR-NN`, `SC-NN`.
- **`gdd/state.md`** — mirrors `gdd/spec.md` exactly in structure; marks each item `[x]`, `[ ]`, `[PARTIAL]`, or `[NOT IMPLEMENTED]`. Has an `## EXTRA` section for things present in the codebase but absent from `gdd/spec.md`. Only update via `/gdd:specstate` or `/gdd:specclose` — never edit directly.
- **`gdd/architecture/`** *(optional)* — C4 model (LikeC4): `model.c4` is the structural counterpart of `gdd/spec.md` (reference architecture), `status.c4` of `gdd/state.md` (current: status tags + `#extra` code), `tasks.c4` of `gdd/tasks/` (proposed, per task); every element references spec ids. Scaffold bundled in `skills/specinit/architecture/`; rules in `DEVELOPMENT.md` → *Architecture Model*.
- **`gdd/practices.md` / `gdd/conformance.md`** *(optional)* — the engineering-practices track: desired architecture and code rules (set up by `/gdd:practicesinit`; technology-agnostic template `skills/practicesinit/practices_template.md`, per-language rules and tool maps — plus shell / Docker / CI — in `skills/practicesinit/practices_catalog/`) and their measured mirror. `diff gdd/practices.md gdd/conformance.md` is the refactoring backlog, planned by `/gdd:specplan`.
- **`gdd/tasks/`** — ephemeral files generated from the gap (e.g. `F07-chat.md`), plus a `gdd/tasks/PLAN.md` index. Delete each file when its gap closes; delete `PLAN.md` when `gdd/tasks/` is empty.

## Key rules

- **Adding to the spec never triggers implementation.** When asked to add something to the spec, use `/gdd:specadd` to update `gdd/spec.md`, then **stop** — no code, no `gdd/state.md` edits. Implementation is gated behind `/gdd:specplan` (gap → tasks) then `/gdd:specimplement`. Wait for an explicit go-ahead.
- `gdd/spec.md` is authoritative — if something isn't in the spec, it belongs in `gdd/state.md`'s `## EXTRA`.
- Tasks are derived from the gap, never the reverse.
- `gdd/spec.md` must never contain `[ ]` boxes — the spec describes what *must* be true, not what *is* true.
- Never commit stale task files for work already marked `[x]` in `gdd/state.md`.
- `diff gdd/spec.md gdd/state.md` must remain meaningful: never let the two files diverge in structure.
- With `gdd/architecture/`: structural spec changes change `model.c4` in the same step; `status.c4` is updated together with `gdd/state.md`.
- Practice rules carry a Severity (`blocker` / `major` / `minor`); findings a triage class. Defects go to `/gdd:specadd`, never into refactor tasks.
- Implementing agents obey the target repo's `## GDD policies` (user-approved, outside the `gdd` block), write full reports to a scratch file and return ≤ 15 lines; refactors keep assertions (`skills/specimplement/assertion_guard.py`, stdlib Python, `--self-test`) and prove unchanged behaviour with before/after evidence.

## The diff contract

`diff gdd/spec.md gdd/state.md` is the source of truth for remaining work. Because both files share identical structure, the diff shows exactly what is unbuilt: lines present in `gdd/spec.md` but absent or marked `[ ]`/`[NOT IMPLEMENTED]` in `gdd/state.md` are the backlog.

- Never let `gdd/state.md` diverge in structure from `gdd/spec.md`.
- Never add sections or IDs to `gdd/state.md` that don't exist in `gdd/spec.md` (except `## EXTRA`).

## Anti-patterns

| Anti-pattern | Why it breaks the workflow |
|---|---|
| Adding a feature to `gdd/state.md` without adding it to `gdd/spec.md` first | Creates undocumented behavior; `gdd/spec.md` stops being authoritative |
| Leaving unchecked `[ ]` boxes in `gdd/spec.md` | Makes the diff meaningless — spec items look like gaps when they aren't |
| Keeping stale tasks after the gap is closed | Accumulates history that the workflow explicitly avoids |
| Adding code not described in `gdd/spec.md` without adding it to `## EXTRA` | Hides scope creep; `## EXTRA` is the safety valve |
| Treating `gdd/state.md` as a changelog | It is a snapshot, not a history. Rewrite it to reflect current reality, not the journey |
| Putting status tags in `model.c4`, or editing `status.c4` by hand | Mixes desired and actual; the diagrams stop showing the real gap |
| Copying spec field tables or rules into the C4 model | Two sources of truth that drift — link to `gdd/spec.md` instead |
