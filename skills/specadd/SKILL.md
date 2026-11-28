---
name: specadd
description: Add a new feature to gdd/spec.md in gap-driven development — scope check, next F-NN id, a few clarifying questions, a draft that follows gdd/spec_template.md, approval, then insert into gdd/spec.md (and gdd/architecture/model.c4 when structure changes and a C4 model exists) and show the gap. Never writes code or touches gdd/state.md. Use for any new feature, endpoint, entity, business rule or constraint request in a repo with gdd/spec.md / gdd/state.md, before any implementation.
---

# New Feature Skill

> **Layout**: every GDD artifact lives under `gdd/` at the repo root. If `gdd/` is missing but
> `spec.md`, `state.md`, `practices.md`, `tasks/` or a C4 `architecture/` exist at the repo root
> (legacy layout), stop and tell the user to run `/gdd:specinit`, which moves them into `gdd/`.

Invoke this skill whenever a new feature is requested. It enforces the gap-driven workflow: the spec is written and approved first, code comes after. Skipping the workflow is allowed only with explicit user permission.

---

## Step 0 — Scope Assessment

Before anything else, classify the request.

**Small / cosmetical** — does not change gdd/spec.md. Examples:
- Bug fix in already-specified behavior
- UI label rename, color, spacing tweak
- Null check or guard for an edge case already implied by the spec
- Refactor with no behavior change

State the assessment plainly: *"This looks like a [bug fix / cosmetical change / small tweak] rather than a new feature. It doesn't require a spec update. Proceed without the full workflow?"*

Wait for the user's answer:
- **Yes, skip** → go directly to implementation. No further steps from this skill apply.
- **No, follow the workflow** → continue with Step 1.

**Real feature** — requires a gdd/spec.md update. Examples:
- New user-observable capability
- New page, new endpoint, new entity, new integration
- Changed behavior that invalidates an existing acceptance criterion
- New business rule or system constraint

For real features, follow the full workflow below. Do not ask permission to skip.

**When in doubt, treat as a real feature.**

---

## Step 1 — Assign F-NN ID

Read `gdd/spec.md` and find the next available F-NN number. Announce it: *"This will be F-14 in gdd/spec.md."*

If the request only adds a data model entry, endpoint, business rule, or constraint without a top-level feature, state that — then skip to the relevant spec section in Step 3.

---

## Step 2 — Ask Clarifying Questions

Do not ask questions the request already answers. Aim for ≤ 5 questions total. Ask only what is needed to fill the spec fields below.

Group the questions logically. Do not enumerate all fields mechanically — exercise judgment about which are genuinely unclear.

**Questions to consider** (pick only the unanswered ones):

*Actor and trigger*
- Who initiates this? (Athlete / Admin / System / External event / Schedule)
- What starts it? (User action, API call, post-sync pipeline, another feature completing)

*Behavior and edge cases*
- What are the observable steps in the happy path?
- What should happen when [the most likely failure]?
- Are there alternative flows (resource not found, upstream unavailable, user cancels)?

*Acceptance Criteria* — the most important group; must be measurable
- How do we know this feature is done? Push for at least 2 specific, numeric, or binary criteria. Reject adjectives ("fast", "clean", "correct") without measurements.
- What edge case must be handled explicitly?
- What error case must be handled, and what should the user see?

*Data model* (ask only if clearly needed)
- New entity or new fields on an existing entity?
- Any invariants — uniqueness, range, relationship constraints?

*API* (ask only if not obvious)
- New endpoint(s) or change to existing?
- Any non-obvious request/response shape?

*Business rules* (ask only if there are domain invariants)
- Any rule that applies regardless of which code path triggers this? ("X is never auto-saved", "Y fires only after N consecutive occurrences", "Z is always null in v1")

---

## Step 3 — Draft the Spec Addition

Using the answers, write the complete spec entries following `gdd/spec_template.md`. Include only the sections the feature actually touches.

**F-NN block** (always required for a real feature):
```
### F-NN: <Name>

**Actor**: …
**Preconditions**: …
**Trigger**: …

**Behavior**:
1. …

**Alternative flows**:
- <condition> → <what happens>

**Postconditions**:
- …

**Acceptance Criteria**:
- [x] <measurable criterion>
- [x] <edge case>
- [x] <error case and outcome>
```

All acceptance criteria use `[x]` — spec represents desired final state.

**§3 Data Model** — add an Entity section if the feature requires new or changed fields.

**§4 API** — add endpoint entries for each new route.

**§5 Business Rules** — add BR-NN rows for any new domain invariants.

**§8 System Constraints** — add SC-NN rows for hard constraints.

**§10 Error Catalog** — add ERR-* rows for named error conditions.

**§11 Glossary** — add terms only if genuinely new to the domain.

**Architecture model** — only if `gdd/architecture/` exists. If the feature adds or changes structure — a container (service), store, component, interface, external system, or a call between them — draft the matching `gdd/architecture/model.c4` change (and `views.c4` if a new container needs its component view or a key flow deserves a `dynamic view`):
- every new or changed element carries `metadata { spec '<this F-NN and related ids>' }`; relations are labelled with the real endpoint or call;
- interfaces carry their signature in `description`; field-level detail stays in the spec — `link`, don't copy;
- a purely behavioural feature (no structural change) only adds its F-NN to the `metadata.spec` of the element(s) that will implement it — every F-NN must be referenced by the model.

Present the model change next to the spec draft so both are approved together.

Present the full draft and ask: *"Does this spec look correct? Any changes before I write it to gdd/spec.md? (Writing the spec does not start implementation.)"*

**Do not write any code or edit gdd/spec.md until the user approves.**

---

## Step 4 — Write to gdd/spec.md

Once approved, insert the additions into `gdd/spec.md` in the correct positions:
- F-NN block → §2, after the last existing F-NN, before §3
- Data model entries → §3, numbered sequentially
- API entries → §4, numbered sequentially
- Business rule rows → appended to the §5 table
- Constraint rows → appended to the §8 table
- Error catalog rows → appended to the §10 table
- Glossary rows → §11 table, alphabetical order

Maintain the existing formatting exactly (table alignment, heading levels, section separators).

If `gdd/architecture/` exists and a model change was approved:
- apply it to `model.c4` / `views.c4`;
- append one `extend <fqn> { #planned }` to `status.c4` for each **brand-new** element only — never change existing status tags (that is `/gdd:specstate`'s job).

---

## Step 5 — Show the Gap

Run `diff gdd/spec.md gdd/state.md | grep -A30 'F-NN'` (substituting the actual feature ID) and show only the lines relevant to the new feature. This confirms what will be built and nothing more. Do not dump the full diff.

If `gdd/architecture/` exists, run `npm run check` there (validate + spec ↔ model consistency) and report the result; the new elements appear in the `gap` view.

