---
name: specstate
description: Regenerate gdd/state.md by assessing the actual codebase against gdd/spec.md — same structure and ids, each acceptance criterion marked [x] / [ ] / [PARTIAL] / [NOT IMPLEMENTED], plus an EXTRA section for unspecified code; also regenerates gdd/architecture/status.c4 when a C4 model exists. Use after implementing, before a PR, or when gdd/state.md is stale or no longer mirrors gdd/spec.md. Optional scope, e.g. F-07.
---

# Spec/State Assessment Skill

> **Layout**: every GDD artifact lives under `gdd/` at the repo root. If `gdd/` is missing but
> `spec.md`, `state.md`, `practices.md`, `tasks/` or a C4 `architecture/` exist at the repo root
> (legacy layout), stop and tell the user to run `/gdd:specinit`, which moves them into `gdd/`.

Use this skill to regenerate `gdd/state.md` by assessing the actual codebase against `gdd/spec.md`.

## When to use

Run this after completing a feature, before a PR review, or whenever you want an accurate picture of what's built vs. what's planned. The output is a fresh `gdd/state.md` that can be diffed against `gdd/spec.md`.

For verifying a specific gap after a PR, use `/gdd:specclose` instead — it runs a focused assessment for the affected spec IDs only, which is faster and cheaper.

## Scope

The skill accepts an optional scope argument to limit assessment to specific spec IDs:

- `/gdd:specstate` — full assessment, rewrites all of `gdd/state.md`
- `/gdd:specstate F-07` — assess only F-07 and its related data model, API, and service sections; update only those sections in `gdd/state.md`
- `/gdd:specstate F-07 F-08` — assess a set of features

**When a scope is given**: assess only the spec sections that belong to the named IDs and their direct dependencies (e.g. F-07 Chat touches §3.7 ChatSession, §3.8 ChatMessage, §4.21 Chat Endpoints, §6.3 Context Builder). Do not touch the rest of `gdd/state.md`. After writing, run `diff gdd/spec.md gdd/state.md` on the affected sections only to verify.

## Spec structure

`gdd/spec.md` follows `gdd/spec_template.md`. Read `gdd/spec_template.md` first to understand the section schema (System Context, Functional Features, Data Model, API Specification, Business Rules, Service Behavior, Quality Attributes, Constraints, External Interfaces, Error Catalog, Glossary). Use those headings as a guide when identifying what to verify.

## Output contract

`gdd/state.md` has two parts:

### Part 1 — Spec coverage

Mirrors the structure and headings of `gdd/spec.md` exactly — same sections, same order, same bullet/row format. For each item:

- **Implemented as spec**: copy the spec line **character-for-character**. Do NOT add, remove, or change any characters — no `[x]` prefix, no marker of any kind. Headings, numbered steps, prose paragraphs, table rows, and bullet points must all be copied exactly as they appear in `gdd/spec.md`. The only output that should differ from `gdd/spec.md` is the header comment block and lines that are NOT fully implemented.
- **Not yet started** (nothing in the codebase at all): replace the entire line with `- [ ] <spec text stripped of its original leading marker>`
- **Explicitly absent** (feature is known to be skipped or deferred): replace with `- [NOT IMPLEMENTED] <one-line description of what exists instead, or "nothing">`
- **Partially implemented**: replace with `- [PARTIAL] <what exists> | MISSING: <what doesn't>`

**Rule**: never add `[x]` to a line that does not already contain `[x]` in `gdd/spec.md`. Never modify a line unless it represents a gap.

The result must be diffable: `diff gdd/spec.md gdd/state.md` on this part should show **only the gaps** — implemented items produce zero diff output.

### Part 2 — Extra implementations

Appended after Part 1 as a new top-level section `## EXTRA`. Lists code, endpoints, models, UI pages, or services that exist in the codebase but have no corresponding item in `gdd/spec.md`. These are candidates for removal because gdd/spec.md is authoritative: if something was removed from spec, its implementation is dead weight.

Format each extra item as:
```
- [EXTRA] <what it is and where it lives> — <one sentence on what it does>
```

---

## Assessment Steps

Read `gdd/spec.md` first. Identify what categories of things it describes (models, endpoints, services, UI pages, integrations, etc.), then apply the relevant checks below.

### General approach — spec coverage

For each spec item:
1. Locate the relevant source file(s) by searching the codebase — don't assume paths.
2. Read enough of the file to confirm the item is actually implemented (not just stubbed or commented out).
3. Check that it is wired in: a class defined but never registered, a service never called, or a page that renders a placeholder all count as not implemented.

### General approach — extra implementations

After completing spec coverage, scan the codebase for things that have no spec counterpart:
- Model classes, columns, or tables with no spec entry
- API routes registered in the application entry point that no spec endpoint describes
- Service functions or classes that are called but whose behavior isn't specified
- Frontend pages or major components that spec doesn't mention
- Prompt keys, feature flags, or config keys with no spec reference

Only flag extras that represent meaningful surface area — skip internal helpers, test utilities, and obvious implementation details that aren't user-observable.

### Data models

- Find the model class and verify every field/column the spec names is present with the correct type.
- Check that a migration exists for any schema change (table, column, index).
- Distinguish between a column existing and it being actively populated — a column that is always `null` is `[PARTIAL]`.

### API endpoints

- Confirm the route handler exists with the correct HTTP method and path.
- Confirm the router is registered in the application entry point.
- If a backing service exists but no route — mark `[NOT IMPLEMENTED]` and note the service.

### Services and business logic

- Confirm the function/class exists and contains real logic (not a stub returning `None` or hardcoded values).
- Confirm it is called from the appropriate caller (endpoint, scheduler, pipeline step).
- For algorithmic specs (thresholds, formulas, flags), read the implementation and verify the values match.

### LLM / AI integration

- Verify prompt templates contain the variables the spec names.
- Verify context builders actually populate those variables — a key present in a template but filled with `"Not available"` is `[PARTIAL]`.
- Verify provider abstractions and model-switch mechanisms are wired end-to-end.

### Frontend / UI

- Confirm the file exists in the expected location.
- Check for placeholder indicators ("Coming soon", static hardcoded content, empty returns).
- Verify key interactive elements (charts, forms, API calls) are implemented, not just scaffolded.

---

## Writing gdd/state.md

After completing all checks:

1. Start from `gdd/spec.md` as the template for Part 1 — copy every line exactly.
2. Replace only lines that represent gaps (not started / absent / partial) using the markers above.
3. Update the date in the header comment (the only addition that should appear in every diff).
4. Append Part 2 (`## EXTRA`) with all `[EXTRA]` findings.
5. Write the file to `gdd/state.md` at the repo root.
6. Run `diff gdd/spec.md gdd/state.md` and read through every `<` / `>` line. If any `>` line is a numbered step, prose sentence, or spec bullet that you marked with `[x]` but that marker was NOT in `gdd/spec.md`, you have violated the output contract — go back and fix those lines to be verbatim copies.

Do not add sections that aren't in `gdd/spec.md` to Part 1. Do not reorder Part 1 sections. Part 2 is always last.

---

## Architecture status — `gdd/architecture/status.c4` (only if `gdd/architecture/` exists)

`status.c4` is to `model.c4` what `gdd/state.md` is to `gdd/spec.md`. Regenerate it in the same run, from the same assessment.

1. Run `npx likec4 export json -o dist/model.json .` in `gdd/architecture/` and read every element of kind `system`, `container`, `store`, `component`, `interface` with its `metadata.spec`.
2. For each element, decide its status from the spec ids it references **and** the code:
   - `#implemented` — the code realising the element exists and is wired in (see the checks above), and every referenced F-NN / BR / SC / ERR item is fully implemented in your `gdd/state.md` assessment.
   - `#planned` — nothing realising the element exists yet.
   - `#partial` — anything in between; add `metadata { status '<what is missing>' }` in the same `extend` block (one line, same wording style as `[PARTIAL]` notes).
   - Parents (system, container) are `#implemented` only if all their children are; `#planned` only if all are planned; otherwise `#partial`.
3. Write `status.c4`: a header comment with today's date and the same summary as `gdd/state.md`'s header, then one `extend <fqn> { #tag }` per element, grouped by container, in model order. Exactly one status tag per element; the only other content allowed is `#extra` elements (step 4).
   - **Scoped run**: only rewrite the `extend` blocks of elements whose `metadata.spec` intersects the scope (plus their parents); leave the others untouched.
4. Code that is architecturally significant but has no model element (a service, store, route group or major component) goes into `gdd/state.md`'s `## EXTRA` **and** into `status.c4` as a child element tagged `#extra` inside the `extend` block of the element that hosts it (or of the system for a whole service):
   ```
   extend app.api {
     #partial
     legacyRoute = component 'Legacy route' {
       #extra
       description '<what it is, where it lives> — remove, or spec it via /gdd:specadd'
     }
   }
   ```
   `#extra` elements carry no status tag and no spec ids. They appear red in the `asis` and `gap` views and are hidden from the target views. Never add elements to `model.c4` here — that is `/gdd:specadd`'s job.
5. Run `npm run check` in `gdd/architecture/` and fix `status.c4` until it passes (it fails on missing / duplicate status tags).

