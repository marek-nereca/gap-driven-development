---
name: specclose
description: At PR/MR time, verify the branch's changes really close the spec gap they claim, update gdd/state.md for the affected items and delete task files whose gap is closed. Writes no code. Use when a PR is ready for review or about to be merged in a gap-driven repo.
---

# Spec Close Skill

> **Layout**: every GDD artifact lives under `gdd/` at the repo root. If `gdd/` is missing but
> `spec.md`, `state.md`, `practices.md`, `tasks/` or a C4 `architecture/` exist at the repo root
> (legacy layout), stop and tell the user to run `/gdd:specinit`, which moves them into `gdd/`.

Invoke this skill when a pull request or merge request is ready. It verifies that the code changes actually close the spec gap they claim to close, updates `gdd/state.md` for the affected items, and removes task files whose gap is now gone.

This skill does not write code. It reads code and cleans up documentation.

---

## When to use

- Before or after opening a PR / MR, to confirm the gap is actually closed
- After merging a branch, to update `gdd/state.md` and clean up `gdd/tasks/`
- Any time you want to verify a specific gap is closed without re-running the full `/gdd:specstate`

---

## Scope

The skill accepts an optional scope argument:

- `/gdd:specclose` — infer scope from the current branch diff against the base branch
- `/gdd:specclose F-07` — focus on a specific feature
- `/gdd:specclose F-07 F-08` — focus on a set of features

---

## Step 1 — Determine Scope

**If a scope argument was given**: use it directly.

**If no argument**: run `git diff <base-branch>...HEAD --name-only` to list changed files. From the file list, infer which spec IDs are affected:
- Backend model files → which §3 entities
- API route files → which §4 endpoints
- Service files → which §6 services and §5 business rules
- Frontend page/component files → which §7 UI sections
- Migration files → which §3 schema changes

State the inferred scope and ask the user to confirm or adjust before proceeding.

---

## Step 2 — Focused Assessment

For each spec ID in scope, run the same checks as `/gdd:specstate` but restricted to that ID and its related code. Do not re-assess the entire codebase.

Use the focused assessment steps from `/gdd:specstate`:

- **Acceptance criteria**: for each criterion in the F-NN block, confirm it is met by the current code
- **Data model**: verify every field named in the spec is present and populated (not always null)
- **API endpoints**: confirm route exists, is registered, handler has real logic
- **Service / business logic**: confirm the algorithm matches spec values (thresholds, flags, formulas)
- **Tests**: confirm at least one test covers the acceptance criteria
- **Frontend**: confirm no placeholders remain for affected UI sections

For `[PARTIAL]` items in `gdd/state.md`: check whether the missing part noted in the PARTIAL tag is now present.

---

## Step 3 — Report Findings

Report per spec ID:

```
F-07 Chat — CLOSED
  All 5 acceptance criteria verified in code and tests.

F-08 Weekly Summary — PARTIAL
  summary_markdown generated ✓
  Re-generating creates a new row ✗ — POST /weekly-summary/generate overwrites existing row (BR violation)
  Missing: unique-per-week constraint or insert-not-update logic

BR-05 Overtraining gate — CLOSED
  TSB < −30 threshold confirmed in recommendation_builder.py:142
```

Be specific: name the file and line number for any failure.

---

## Step 3b — Assertion guard on the PR diff (report-only)

Run the guard bundled with the sibling `specimplement` skill (`${CLAUDE_SKILL_DIR}/../specimplement/assertion_guard.py`; if that variable was not replaced by a real path, resolve it relative to the directory this `SKILL.md` was loaded from) against the PR base:

```bash
python3 ${CLAUDE_SKILL_DIR}/../specimplement/assertion_guard.py --base <base-branch>   # default: merge-base with the default branch
```

Report every `changed` / `removed` assertion with its old and new line. For practice-drift tasks closed by this branch there must be none (only `rename-only` / `moved`); for feature work each must belong to behaviour the closed spec items change — name the item, or flag it as unexplained. The guard never blocks the close by itself; unexplained changes go into the Step 6 summary for the reviewer.

---

## Step 4 — Update gdd/state.md for Closed Items

For each spec ID confirmed as fully closed:

1. Open `gdd/state.md` and find the corresponding section.
2. Replace any `[ ]`, `[NOT IMPLEMENTED]`, or `[PARTIAL]` markers with the verbatim spec text (which carries `[x]`).
3. Do not touch sections outside the confirmed scope.
4. Run `diff gdd/spec.md gdd/state.md` on the affected sections to confirm the gap is gone for those IDs.
5. If `gdd/architecture/` exists: update `status.c4` for the elements whose `metadata.spec` references the closed (or still partial) IDs, using `/gdd:specstate`'s status rules (implemented / partial with `metadata { status … }` / planned; parents roll up). Then check for drift — every element now tagged `#implemented` must be realised in code, and any new service, store or major component the branch added without a model element is reported as `[EXTRA] (not in architecture model)`. Run `npm run check` in `gdd/architecture/`.

For items that are still `[PARTIAL]` or not closed: update the PARTIAL note to reflect what was fixed and what remains.

---

## Step 5 — Clean Up gdd/tasks/

For each spec ID now fully closed in `gdd/state.md`:

1. Check `gdd/tasks/` for a corresponding task file (e.g. `F07-chat.md`).
2. If found: confirm with the user, then delete it.
3. After deleting, check whether `gdd/tasks/` is now empty or contains only `PLAN.md`.
4. If `gdd/tasks/PLAN.md` references the closed item, remove that entry **without renumbering** the others (milestone ranges refer to those numbers); drop a milestone line once all its tasks are gone. If `gdd/architecture/` exists, run `npm run tasks` there (regenerates `tasks.c4`), then `npm run check`.
5. If `gdd/tasks/` is empty after cleanup, delete `gdd/tasks/PLAN.md` too and report.

Never delete a task file for an item that is still `[PARTIAL]` or has remaining acceptance criteria gaps.

---

## Step 5b — Practice drift (only if `gdd/practices.md` exists; report-only)

1. Run `/gdd:practicestate` scoped to the rules of any closed practice task, and to the changed files'
   components.
2. Report, without blocking: rules whose count went **up** on this branch (new violations in
   changed files, with file:line), rules a practice task claimed to fix that are still drifting,
   and `[CONFIG]` mismatches introduced by changed tool configs.
3. Delete practice task files (`gdd/tasks/<AR|CQ|EC|TC|SE|LP>NN-*.md`) whose target count is reached,
   with the same PLAN.md / tasks.c4 cleanup as Step 5.

## Step 6 — Summary

Report the final state:

- Spec IDs closed and cleaned up
- Spec IDs partially closed (with remaining gaps listed)
- Spec IDs in scope but not yet started
- Whether `gdd/tasks/PLAN.md` was updated or removed
- Assertion guard: clean, or the changed / removed assertions (explained / unexplained)
- Remaining gap count: `diff gdd/spec.md gdd/state.md | grep -c '^[<>]'`
