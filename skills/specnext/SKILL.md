---
name: specnext
description: Read-only recommendation of the single best next task from the gdd/spec.md / gdd/state.md gap and gdd/tasks/PLAN.md, with a ranked shortlist and rationale. Use when asking what to work on next in a gap-driven repo.
---

# Spec Next Skill

> **Layout**: every GDD artifact lives under `gdd/` at the repo root. If `gdd/` is missing but
> `spec.md`, `state.md`, `practices.md`, `tasks/` or a C4 `architecture/` exist at the repo root
> (legacy layout), stop and tell the user to run `/gdd:specinit`, which moves them into `gdd/`.

Invoke this skill to analyze the current gap between `gdd/spec.md` and `gdd/state.md` and recommend the single best next task to implement.

This skill is read-only. It does not write code, task files, or update `gdd/state.md`. Its output is a prioritized recommendation with rationale.

---

## When to use

- At the start of a development session when unsure what to tackle next
- After completing a task and wanting a prompt for the next logical unit of work
- When the gap is large and priority is unclear

---

## Step 1 — Read the Gap

Run `diff gdd/spec.md gdd/state.md` and collect every gap line: lines marked `[ ]`, `[NOT IMPLEMENTED]`, or `[PARTIAL]` in `gdd/state.md`. Group them by spec ID (F-NN, BR-NN, SC-NN, ERR-*).

Build a gap inventory:

```
F-01  [ ] token encryption at rest
F-02  [NOT IMPLEMENTED] ChatSession creation on sync
F-05  [PARTIAL] weekly summary — generation exists, scheduling missing
BR-03 [ ] backoff logic on Garmin 429
…
```

---

## Step 2 — Score Each Gap Item

Score every gap item on three dimensions. Do not expose raw scores to the user — use them only to rank.

### 2a. Unblocked?

A gap item is **blocked** if it depends on another gap item that is not yet implemented. Check for these dependency types:

- An endpoint gap is blocked if its backing data model is also a gap
- A service gap is blocked if it depends on a model or migration that doesn't exist
- A frontend gap is blocked if the API endpoint it calls is a gap
- A business rule gap is blocked if the feature that enforces it is not yet started

Mark each item: **unblocked** or **blocked by <ID>**.

Skip blocked items. Only unblocked items are candidates.

### 2b. Effort vs. value

Prefer:
1. `[PARTIAL]` items — the foundation exists; closing them is faster than starting fresh
2. Items whose closure unblocks multiple other items (multiplier effect)
3. Items that are user-observable (a user can see or feel the result: a page, an endpoint, a working feature)
4. Items that are purely internal or infrastructural (migrations, logging, config) — lower priority unless blocking something high-value

### 2c. Risk

Prefer items with a clear, bounded scope — avoid recommending something that requires touching many subsystems simultaneously unless nothing simpler exists.

---

## Step 3 — Pick and Explain

Select the single highest-scoring unblocked item. Present the recommendation in this format:

```
## Recommended next: <ID> — <Name>

**Why now**: <one or two sentences — why this item, why before others>

**Gap summary**:
<quote the exact [ ] / [NOT IMPLEMENTED] / [PARTIAL] lines from gdd/state.md for this item>

**What's needed** (from gdd/spec.md):
<quote the relevant acceptance criteria from gdd/spec.md>

**Suggested starting point**: <the first concrete action — a file to open, a model to add, a test to write>

**After this, unlocks**: <list any items that become unblocked once this one is closed, or "nothing directly">
```

---

## Step 4 — Show the Full Ranked List

After the recommendation, show all unblocked gap items ranked:

```
## All unblocked gaps (ranked)

1. F-NN — <Name> (recommended above)
2. F-NN — <Name> — <one-line reason for this rank>
3. BR-NN — <Name> — …
…

## Blocked gaps (not yet actionable)

- F-NN — blocked by <ID>
- …
```

Keep each line to one sentence. The goal is a quick scanning list, not a full analysis.

---

## Notes

- If `gdd/state.md` appears stale (dates are old, entries seem inconsistent with recent code changes), say so and recommend running `/gdd:specstate` first.
- If the entire gap is blocked (circular dependencies or everything depends on one unstarted item), surface that clearly and recommend the root blocker as the only option.
- Do not recommend tasks that are already tracked in `gdd/tasks/` unless they are still the highest-priority unblocked item — flag the existing task file instead of duplicating.
