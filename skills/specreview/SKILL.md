---
name: specreview
description: Audit gdd/spec.md for internal quality — inconsistencies, duplicated constants, contradictions, verbose wording — and tighten it in place without losing information (approval-gated), then re-mirror gdd/state.md via /gdd:specstate; also checks spec ↔ C4 model consistency when gdd/architecture/ exists. Use when the spec feels inconsistent or bloated, after several /gdd:specadd rounds, or before a big /gdd:specplan. Optional scope, e.g. F-07.
---

# Spec Review Skill

> **Layout**: every GDD artifact lives under `gdd/` at the repo root. If `gdd/` is missing but
> `spec.md`, `state.md`, `practices.md`, `tasks/` or a C4 `architecture/` exist at the repo root
> (legacy layout), stop and tell the user to run `/gdd:specinit`, which moves them into `gdd/`.

Invoke this skill to audit `gdd/spec.md` for **internal quality** — inconsistencies, duplicated constants, and verbose formulation — and to tighten it **without removing any relevant information**. It is the only spec* skill that looks back at the whole spec and improves it in place.

The other skills trust `gdd/spec.md` to be correct: `/gdd:specadd` only ever appends one feature, `/gdd:specstate` mirrors the spec verbatim, `/gdd:specnext`/`/gdd:specplan`/`/gdd:specclose` consume the gap. None revisits what is already written. This skill closes that loop.

This skill **does not write code** and **does not touch `gdd/state.md` directly**. It edits `gdd/spec.md` only with approval, then re-mirrors `gdd/state.md` via `/gdd:specstate`.

---

## The one constraint that governs everything

`gdd/state.md` mirrors `gdd/spec.md` **character-for-character** for every implemented line — that is what makes `diff gdd/spec.md gdd/state.md` the authoritative backlog. **Any** edit to `gdd/spec.md` prose, even a pure simplification, silently breaks the mirror and shows up as a false gap.

Therefore this skill is **approval-gated and state-aware**:

1. Find and report first. Never edit `gdd/spec.md` before the user approves the specific changes.
2. After applying approved edits, **always** run `/gdd:specstate` (full, or scoped to the touched sections) so `gdd/state.md` re-mirrors and `diff gdd/spec.md gdd/state.md` stays meaningful.
3. The diff after a review-only pass (no real gaps opened) must again show **only genuine implementation gaps** — never the reformatted lines.

### Hard guardrails — never violate

- **Never remove information.** Every number, range, default, formula, edge case, alternative flow, invariant, and acceptance assertion that exists before the review must still be derivable after it. Simplify wording; never drop facts.
- **Never renumber IDs.** `F-NN`, `BR-NN`, `SC-NN`, `ERR-NN`, and section numbers (`§N.N`) are stable references used across the spec, `gdd/state.md`, and `gdd/tasks/`. Renumbering breaks every reference.
- **Never introduce `[ ]` into `gdd/spec.md`.** The spec describes desired final state; all acceptance boxes are `[x]`.
- **Never edit `gdd/state.md` by hand.** Only `/gdd:specstate` and `/gdd:specclose` write it.
- **Never invent constraints or change behavior.** This is a documentation-quality pass, not a design change. If a fix would alter what the system must do, stop and raise it as a question instead of applying it.

---

## Scope

Accepts an optional scope argument:

- `/gdd:specreview` — review the whole `gdd/spec.md`
- `/gdd:specreview constants` — only the single-source-of-truth pass (§ "Check 2")
- `/gdd:specreview F-07` — review one feature block and the sections it references
- `/gdd:specreview §3` — review one section

When no argument is given, run all checks below across the whole file.

---

## Step 1 — Read the spec as a whole

1. Read `gdd/spec_template.md` to recall the canonical section schema.
2. Read all of `gdd/spec.md` in one pass. Build a mental index of:
   - every `F-/BR-/SC-/ERR-NN` ID and where each is **defined** vs **referenced**;
   - every literal constant / default value and **every** place it appears (numeric defaults, ranges, step sizes, thresholds, named constants);
   - every cross-reference (`see §N`, `(BR-NN)`, `(F-NN)`).

If `gdd/architecture/` exists, also run `npm run check` there and read `model.c4` / `views.c4` — Check 4 uses both.

Do not start editing. The checks below all run against this index.

---

## Step 2 — Run the checks

### Check 1 — Inconsistencies (highest priority)

Flag, with file locations and the conflicting text quoted verbatim:

- **Value conflicts** — the same constant stated with different values in two places (e.g. a default that reads `12` in one acceptance criterion and `14` in the data model).
- **Dangling references** — `(BR-NN)`, `§N.N`, `(F-NN)` cited but not defined anywhere.
- **Orphans** — an ID defined but never referenced where the template implies it should be (e.g. a business rule no feature invokes).
- **Contradictions** — an acceptance criterion that asserts behavior a business rule or edge case forbids; an "Alternative flow" that disagrees with the happy-path "Behavior".
- **Box violations** — any `[ ]` in `gdd/spec.md` (must be `[x]`), or an acceptance line missing a box.
- **Template drift** — a section whose shape no longer matches `gdd/spec_template.md`.

### Check 2 — Single source of truth for constants (the core motivation)

A constant must be **defined once** and **referenced** everywhere else. A named constant defined in one place (e.g. in the Data Model) and cited by every business rule and feature that depends on it is the target pattern; the same value re-typed into three acceptance criteria is the anti-pattern.

The **canonical home** for tunable defaults is the **Data Model** (§3 of `gdd/spec_template.md`): every default value, preset, and per-entity field default lives in its data-model table, and features, business rules, and quality attributes reference it rather than re-stating it.

For every constant that appears in more than one place:
1. Confirm the values are identical (if not, that is a Check-1 inconsistency — fix that first).
2. Pick the canonical definition (normally the Data Model entry).
3. Propose replacing each **other** occurrence with a reference that **keeps the assertion but cites the source**, not a bare deletion. Preserve the testable intent — replace the echoed literal with a citation of its canonical home (e.g. "with the default values (§3)") while leaving the asserted outcome intact.
4. **Never** drop a number that is the *subject* of a test (e.g. a control's own "range 1–10, step 0.5, default 1" defining criterion stays — that line *is* the canonical definition). Only collapse **echoes** of a value that is authoritatively defined elsewhere.

To find duplication, take each literal value from the Step 1 index and check whether it is re-stated outside its canonical home — acceptance criteria that repeat a data-model default are the most common offenders. Verify values match before proposing any change; line numbers drift, so locate by content.

### Check 3 — Simplify formulation (lossless)

Tighten wording **only where no fact is lost**:
- collapse redundant restatements of the same rule within one block;
- remove filler ("in order to", "it should be noted that") and adjective padding;
- merge two sentences that say the same thing;
- prefer the spec's existing terms from §11 Glossary over ad-hoc synonyms.

Do **not** simplify away: numbers, ranges, formulas, edge-case rows, alternative flows, invariants, or the `Enforced In` / `How Measured` columns. When in doubt, leave it.

### Check 4 — Spec ↔ architecture model (only if `gdd/architecture/` exists)

Flag as `MODEL` findings:
- every problem `check_spec_refs.py` reports (element without spec ids, unknown id, F-NN not modelled, missing / duplicate status tag);
- actors and external systems in §1.2 / §9 with no `person` / `externalSystem` element, and vice versa;
- services, stores and components implied by §1.3 / §6 / §8 with no model element, and model elements no spec section supports;
- relation labels that name an endpoint or call absent from §4, or §4 endpoints between services with no relation;
- copied detail — field tables, rules or constants duplicated in model descriptions instead of linked (Check 2 applies to the model too);
- status tags or `#extra` elements in `model.c4` (they belong in `status.c4`);
- `tasks.c4` entries that tag elements absent from `model.c4`, or stale task tags (no matching task file);
- `#extra` elements in `status.c4` that `gdd/spec.md` now covers (they should become model elements via `/gdd:specadd`).

Proposed fixes edit `model.c4` / `views.c4` (and, for brand-new elements only, add `#planned` to `status.c4`). Never change an existing status tag here — that is `/gdd:specstate`'s job.

---

## Step 3 — Present the findings report (no edits yet)

Output a single report, grouped by check, each finding in this shape:

```
[INCONSISTENCY | DUPLICATION | SIMPLIFY | MODEL]  <id or §section>  gdd/spec.md:<line> | gdd/architecture/<file>:<line>
  Issue:    <one line>
  Evidence: <verbatim quote(s), with the second location for duplications/conflicts>
  Proposed: <the exact replacement text, or "designate §X as canonical, reference elsewhere">
```

Order by severity: inconsistencies first, then duplications, then simplifications. End with a one-line tally: `N inconsistencies, M duplications, K simplifications, L model findings`.

Then ask: *"Apply all, a subset (give the line refs), or none? Inconsistencies that change a value need you to tell me which value is correct."*

**Do not edit `gdd/spec.md` until the user chooses.** For any value conflict, do not guess the correct value — ask.

---

## Step 4 — Apply approved edits

1. Edit `gdd/spec.md` in place, making **only** the approved changes. Preserve formatting exactly — table alignment, heading levels, `---` separators, box markers.
2. Re-read each edited block once to confirm no number, range, or ID was lost and no `[ ]` was introduced.
   If `model.c4` / `views.c4` changed, run `npm run check` in `gdd/architecture/` until it passes.
3. Note every section that changed (for the re-mirror scope).

---

## Step 5 — Re-mirror gdd/state.md (mandatory)

Spec edits have desynced the `gdd/state.md` mirror. Restore it:

1. Run `/gdd:specstate` scoped to the changed sections (e.g. `/gdd:specstate F-07 F-08 §3`), or full `/gdd:specstate` if changes were broad.
2. Run `diff gdd/spec.md gdd/state.md` and read it. It must show **only genuine implementation gaps** — if any reformatted-but-implemented line appears in the diff, the mirror is stale: re-run `/gdd:specstate` for that section.

Never skip this step. A review that leaves `gdd/state.md` unmirrored corrupts the backlog.

---

## Step 6 — Report

- Counts applied vs deferred, per category.
- Sections edited in `gdd/spec.md` and re-mirrored in `gdd/state.md`.
- Any inconsistency left unresolved because it needs a design decision (with the question).
- Final gap line: `diff gdd/spec.md gdd/state.md | grep -c '^[<>]'` — confirm it matches the pre-review count (review-only passes must not change the real gap).
