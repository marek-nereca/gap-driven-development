---
name: specplan
description: Turn the gap between gdd/spec.md and gdd/state.md into ordered implementation tasks — one gdd/tasks/<ID>-<slug>.md per gap group plus gdd/tasks/PLAN.md with priority order and dependencies, naming real files found in the codebase. Writes no code. Use after /gdd:specadd, or when the gap needs (re)planning. Optional scope, e.g. F-07 F-08.
---

# Spec Plan Skill

> **Layout**: every GDD artifact lives under `gdd/` at the repo root. If `gdd/` is missing but
> `spec.md`, `state.md`, `practices.md`, `tasks/` or a C4 `architecture/` exist at the repo root
> (legacy layout), stop and tell the user to run `/gdd:specinit`, which moves them into `gdd/`.

Invoke this skill to convert the current gap between `gdd/spec.md` and `gdd/state.md` into a concrete, ordered implementation plan stored in the `gdd/tasks/` folder.

When the repo has `gdd/practices.md`, the engineering drift (`diff gdd/practices.md gdd/conformance.md`) is a second gap source: it becomes refactoring tasks in the same plan (see *Practice drift* below).

This skill produces task files only. It does not write code.

---

## When to use

- After adding a new feature with `/gdd:specadd` and wanting to break it into implementation work
- When starting a development session and needing to know what to tackle next
- When the gap has grown and needs to be re-planned

## Scope

The skill accepts an optional scope argument:

- `/gdd:specplan` — plan the entire current gap
- `/gdd:specplan F-07` — plan only the gap for feature F-07
- `/gdd:specplan F-07 F-08` — plan a specific set of features
- `/gdd:specplan CQ-02 AR-03` — plan specific practice drift (ids from `gdd/practices.md`)

---

## Step 0 — Confirm Scope

**If a scope argument was given** (e.g. `/gdd:specplan F-07` or `/gdd:specplan F-07 F-08`): use it directly and proceed to Step 1 without asking.

**If no argument was given**: run `diff gdd/spec.md gdd/state.md`, collect every gap item marked `[ ]`, `[NOT IMPLEMENTED]`, or `[PARTIAL]`, group by spec ID. If `gdd/practices.md` exists, also run `diff gdd/practices.md gdd/conformance.md` and collect every marked rule — `[DRIFT]`, `[CONFIG]`, `[NO TOOL]`, `[PARTIAL TOOL]` and their `+` combinations — and the EN-01 / EN-02 / EN-03 rows (with their counts and the rule's Severity); list them in a separate *Practice drift* group, and the findings triaged `defect` (from `gdd/conformance/<ID>.txt`) in a *Defects* group. Then ask the user:

```
Gap items found:
  F-07  [NOT IMPLEMENTED] Chat
  F-08  [PARTIAL] Weekly Summary — scheduling missing
  BR-03 [ ] Garmin backoff logic
  …
Practice drift:
  EN-01 [DRIFT] 2 rules without a linter
  EC-05 [DRIFT] blocker — 3 drift, 1 noise
  CQ-02 [DRIFT] minor — 15 drift
Defects (→ /gdd:specadd, not planned here):
  EC-04 svc/upload.py:88 — upload keeps writing after the request timed out

Plan all items, or a specific one? (all / <id> / <id> <id>)
```

If the user says "all", proceed with the full gap. If the user names one or more IDs, treat those as the scope. Do not write any files until scope is confirmed.

---

## Step 1 — Read the Gap

Run `diff gdd/spec.md gdd/state.md`. Identify all lines in `gdd/state.md` marked `[ ]`, `[NOT IMPLEMENTED]`, or `[PARTIAL]`, and note which spec IDs (F-NN, BR-NN, SC-NN, ERR-*) they belong to.

Filter to the confirmed scope from Step 0.

---

## Step 2 — Investigate the Codebase

For each gap item, search the codebase to understand the current state. Don't assume file paths — find them.

Relevant things to check per gap type:

**Feature gap (F-NN)**
- Does a skeleton exist (route registered but handler empty, component scaffolded but returning placeholder)?
- What data model exists? What's missing?
- What endpoints exist? What's missing?
- What services exist? What's missing?
- What tests exist for this area?

**Business rule gap (BR-NN)**
- Is the rule partially enforced somewhere but not wired correctly?
- Is there conflicting logic (e.g., old threshold still in code)?

**Partial implementation ([PARTIAL])**
- Read the gdd/state.md note on what's missing
- Verify that claim against the actual code — sometimes gdd/state.md is stale

If `gdd/architecture/` exists, use the model as a map: find the elements whose `metadata.spec` references each gap item (`npx likec4 export json -o dist/model.json .` in `gdd/architecture/`) and list them under **Model elements**. Their `#planned` / `#partial` tags in `status.c4` should agree with the gap; if they don't, note it — `status.c4` may be stale (`/gdd:specstate`).

The goal is to produce task steps that name real files and functions, not vague descriptions.

---

## Practice drift (only if `gdd/practices.md` exists)

Drift items come from `diff gdd/practices.md gdd/conformance.md`. A rule's ID cell carries one or more
markers joined with `+` (order `DRIFT+CONFIG+NO TOOL|PARTIAL TOOL`), each with its part of the
Limit cell: `DRIFT` (violations), `CONFIG` (tool looser than the limit — EN-02), `NO TOOL` (a
measurable rule without its linter — EN-01), `PARTIAL TOOL` (tool configured but some in-scope
paths uncovered — EN-01). Also: EN-03 (inline suppressions without a `practice-allow` reason)
and §8 rows marked `[MISSING TOOL]` (configured but not installed). `[UNCHECKED]` is mentioned,
not planned.

- **Tooling tasks come first.** Missing linters are planned as tasks of their own
  (`gdd/tasks/EN01-<tool>.md`): add the tool as a dev dependency, write its config with the limits
  from `gdd/practices.md`, wire it into the project's lint command / CI as report-only, and record
  the baseline. One task per tool, covering every rule it enforces. `PARTIAL TOOL` and `CONFIG`
  parts of the same tool belong in that task too (extend the tool to the uncovered paths,
  tighten the looser setting). They precede the refactoring tasks for those rules, because they
  make the drift measurable and repeatable. If the repo's CLAUDE.md says not to add tools
  unasked, list these tasks for explicit approval.
- **Defects are not refactors.** A finding triaged `defect` (the product behaves wrongly or unsafely
  for some input or state) is a missing requirement, not drift: do **not** plan it as a practice
  task. Draft it as a proposed `/gdd:specadd` item — the BR / ERR / constraint row it needs plus one
  acceptance criterion a test will prove (e.g. *"BR-NN: uploads above 20 MB are rejected with
  ERR-NN before reading the body"* — *"[x] a 21 MB upload returns 413 and allocates no buffer"*) —
  list it in `PLAN.md` under **Defects → /gdd:specadd** and in the report, and tell the user to run
  `/gdd:specadd` for them **first**; the next `/gdd:specplan` plans them as functional gaps. Leave the
  rule's drift tasks for the remaining (`drift`) findings only.
- **Noise** findings are not planned: list them under **Out of Scope** with the waiver or rule
  change `/gdd:practicestate` proposed (`/gdd:practiceadd`).
- **EN-03** (`gdd/conformance/EN-03.txt`): plan with the refactor of the rule each suppression hides
  — either fix the finding and drop the suppression, or keep it with a `practice-allow: <ID>
  <reason>` the user approves. Never add reasons wholesale to make the count 0.

- **Investigate**: read `gdd/conformance/<ID>.txt` for the violation list and the code around the
  worst entries. Group violations into tasks by the change that fixes them, not by rule —
  e.g. one "introduce a FaceStore service" task can close AR-03, CQ-02 and CQ-09 violations in
  one component. Keep tasks small enough for one agent: one component, one refactoring idea.
- **Task file** `gdd/tasks/<ID>-<slug>.md` (first rule id it closes), same format as feature tasks with:
  - **Spec reference**: `gdd/practices.md` §N / <ids>
  - **Gap type**: `Drift — <n> violations of <ID> in <scope>` (or `Config — <tool key>`)
  - **Acceptance criteria**: the violation count for the listed ids and paths reaches the target
    (normally 0); all existing tests pass **unchanged** (no assertion edits; only setup, fixtures,
    call sites, imports and moved / renamed symbols — `assertion_guard.py` clean); no change in
    observable behaviour (the *Behaviour evidence* before and after is identical).
  - **Implementation steps** name the real files and the target structure (new types, signatures,
    renamed symbols).
  - **Tests**: existing suites are the safety net; add tests only for newly extracted units.
  - **Behaviour evidence** (mandatory section, see the task format): what to capture before and
    compare after, chosen per component — API schema (OpenAPI / swagger export), a golden
    request scenario (recorded requests → responses, error paths included), CLI stdout / stderr /
    exit codes, generated files, public module signatures — with the commands to capture each.
- **Priority**: functional gaps and drift share one order. Tooling tasks (EN-01 / EN-02 / EN-03)
  come before the refactors they make measurable. Prefer drift fixes that make an upcoming
  feature task easier right before it; otherwise order drift by the rule's **Severity** first
  (`blocker` > `major` > `minor`; `major` when `gdd/practices.md` has no Severity column), then
  by count.
- **Model elements**: list the `model.c4` elements whose code the task touches (refactors never
  add elements; a needed new element is a spec / model change — `/gdd:specadd`).

---

## Step 3 — Write Task Files

Create one file per gap group in `gdd/tasks/`. Name files `<ID>-<slug>.md`:
- Feature gaps: `F07-chat.md`, `F08-weekly-summary.md`
- Business rule gaps (when standalone work): `BR05-overtraining-gate.md`
- Cross-cutting work: use a descriptive slug, e.g., `token-encryption.md`

**Task file format**:

```markdown
# <ID>: <Feature or Rule Name>

**Spec reference**: §2 / F-NN (or §5 / BR-NN, etc.)
**Gap type**: Full gap | Partial — <what exists>
**Model elements**: `<fqn>`, `<fqn>` (only if `gdd/architecture/` exists — the elements this task makes real or changes)
**Acceptance criteria** (from gdd/spec.md):
- [x] <criterion 1>
- [x] <criterion 2>

---

## Implementation Steps

Ordered steps. Each step names the file(s) to create or modify and what to do.
Steps are ordered by dependency — do not implement a step before its prerequisites.

1. **<Step title>** — `path/to/file.py`
   - What to add or change, concretely
   - Any invariant or business rule to enforce (reference BR-NN if applicable)

2. **<Step title>** — `path/to/file.py`, `path/to/other.py`
   - …

## Migration

If a schema change is needed: list the new tables, columns, or indexes, and the
repo's migration command(s) to run after implementing them (e.g. `alembic revision
--autogenerate -m "…" && alembic upgrade head`). Omit this section if the repo has no
schema or migration tool.

## Tests

For each step that contains logic, list the tests that must pass:
- `tests/path/test_file.py` — what scenario to cover
- Integration test or unit test?
- Any mock or fixture needed?

## Dependencies

List other task files that must be completed first, if any.
Example: "Requires F07 data model (step 1) before wiring the endpoint."

**Cross-component touchpoints** — found by searching the repo (grep for the touched modules'
paths and names), not assumed:
- files of this component loaded or imported by another component or its tests (e.g. a test
  that loads another service's module by file path),
- shared schemas / contracts (OpenAPI files, message formats, DB schema used by two components),
- shared configs (lint / type-checker configs, layer maps, CI workflows, root `package.json` /
  `pyproject.toml`).
For each: the path, who uses it, and who owns edits to it in this task (this task / another task
/ the orchestrator only). "None found" is stated explicitly.

## Behaviour evidence

*Practice (refactor) tasks only — mandatory there; omit for feature tasks.* What to capture
before the change and compare after, per affected component, with the command for each: API
schema (OpenAPI / swagger export), a golden request scenario (recorded requests → responses,
error paths included), CLI stdout / stderr / exit codes, generated files, public module
signatures. Snapshots go to a scratch directory, never into the repo.

## Notes

Anything non-obvious: known constraints, spec deviations to watch for, prior art in the codebase.
```

---

## Step 4 — Write gdd/tasks/PLAN.md

After writing all individual task files, create or overwrite `gdd/tasks/PLAN.md` as the entry point.

**Format**:

```markdown
# Implementation Plan

Generated: <date>
Gap basis: diff gdd/spec.md gdd/state.md as of <date>

## Priority Order

Ordered by: dependencies first, then highest user-observable value.

1. [F-NN: Name](F-NN-slug.md) — <one-line reason for this priority>
2. [F-NN: Name](F-NN-slug.md) — …

## Milestones

Transition states between today and the target — groups of consecutive tasks above that leave the system in a useful, deployable state.

- **M1 — <outcome>**: tasks 1–4 — <what is usable / deployable afterwards>
- **M2 — <outcome>**: tasks 5–7 — …

## Dependency Map

List any cross-task dependencies not obvious from the order above, and shared files several
tasks touch (with their owner).

## Defects → /gdd:specadd

Findings `/gdd:practicestate` triaged `defect` — run `/gdd:specadd` for these first; they are planned as
functional gaps afterwards, not as refactors.

- <rule> `path:line` — <evidence> → proposed: <BR/ERR/constraint row>; criterion: <test-provable>

## Out of Scope

Items visible in the diff that are intentionally deferred (with reason).
```

Confirm with the user before writing the files if the priority order involves judgment calls.

---

## Step 4b — Generate gdd/architecture/tasks.c4 (only if `gdd/architecture/` exists)

`tasks.c4` is the proposed architecture — the counterpart of `gdd/tasks/`. It is **generated**, never written by hand:

1. Every task file has a **Model elements** line listing existing `model.c4` fqns (Step 3). **Tasks never add elements** — if a task needs structure the model doesn't have, stop: that is a spec change, tell the user to run `/gdd:specadd` first.
2. `PLAN.md` has the **Milestones** section (Step 4): consecutive task ranges, each leaving the system in a useful state (e.g. "backend replaces legacy for search", "UI live", "released"). Prefer 2–5 milestones.
3. Run `npm run tasks` in `gdd/architecture/` (`gen_tasks.py`). It writes, from the task files, `PLAN.md` and the current status:
   - `#task_<stem>` tags + one `task_<stem>` view per task (the task's slice);
   - `milestone_m<k>` views — the whole system as it will look after milestone k (predicted with `/gdd:specstate`'s status rules: done = all touching tasks done, in progress = some, extras removed by their task);
   - `roadmap` — one view of the whole system coloured by the milestone that delivers each element (red = removed, grey = unchanged).
   It warns about elements no task delivers (a planning gap) and fails on task files missing from the Priority Order or unknown fqns.
4. Run `npm run check`. Mention `roadmap` and `milestone_*` in the Step 5 report as the big picture of the plan.

---

## Step 5 — Report

After writing the files, report:
- How many task files created / updated
- Total gap items covered
- The recommended starting point (first task in PLAN.md)
- Any items in the diff that were excluded and why
- Defects routed to `/gdd:specadd` (with the proposed rows) — ask the user to run `/gdd:specadd` for them
  before implementing the drift tasks of the same rules

---

## Maintenance Rules

- When a task is completed and `gdd/state.md` is updated, **delete the task file**.
- When the gap for a feature is fully closed, remove it from `gdd/tasks/PLAN.md`.
- When `gdd/tasks/` is empty, delete `gdd/tasks/PLAN.md` too.
- Never let task files describe work that is already `[x]` in `gdd/state.md` — stale tasks are noise.
