---
name: practiceadd
description: Add or change an engineering practice in gdd/practices.md (gap-driven development's architecture & code-quality track) — a checkable rule with id, limit, scope and enforcement (linter / arch-test / script / review), or import practices the user provides. Approval-gated; never refactors code and never writes gdd/conformance.md. Use when the user wants a new coding or architecture rule, a changed limit, or to adopt their team's guidelines.
---

# Practice Add Skill

> **Layout**: every GDD artifact lives under `gdd/` at the repo root. If `gdd/` is missing but
> `spec.md`, `state.md`, `practices.md`, `tasks/` or a C4 `architecture/` exist at the repo root
> (legacy layout), stop and tell the user to run `/gdd:specinit`, which moves them into `gdd/`.

`gdd/practices.md` is the engineering counterpart of `gdd/spec.md`: the desired architecture and code
practices. `gdd/conformance.md` mirrors it with measured drift (`/gdd:practicestate`), and
`diff gdd/practices.md gdd/conformance.md` is the refactoring backlog that `/gdd:specplan` turns into tasks.

This skill edits `gdd/practices.md` (and, with approval, tool config files). It **never changes
production code** and **never writes `gdd/conformance.md`**.

If `gdd/practices.md` does not exist, stop and suggest `/gdd:practicesinit` (it scaffolds and tailors it).

---

## Step 0 — Classify the request

- **New rule** — a practice not yet covered (e.g. "no SQL in routes").
- **Changed rule** — a limit, scope, check or severity of an existing id (e.g. "params ≤ 4").
- **Import** — the user provides guidelines (a file, a wiki page, an existing `.editorconfig` /
  linter config, pasted text): map each item to an existing id, a changed limit, or a new rule.
- **Waiver** — a reasoned exception (§9), or the `practice-allow: <ID> <reason>` an existing
  tool suppression needs (EN-03). `/gdd:practicestate` proposes these for findings it triaged as
  `noise`; a rule that misfires repeatedly is a **changed rule** (narrower text, scope or limit).
- **Scope change** — e.g. a path into `excluded` (vendored, generated, bundled scaffold — with
  its reason).

If the request is really a product behaviour (user-observable), say so and suggest `/gdd:specadd`.

---

## Step 1 — Read the context

1. Read `gdd/practices.md` fully: ids, §1 components / tools / scopes, §8 enforcement, §9 waivers.
2. Read the bundled `practices_template.md` and `practices_catalog/` from the sibling
   `practicesinit` skill: `${CLAUDE_SKILL_DIR}/../practicesinit/` (if that variable was not
   replaced by a real path, resolve it relative to the directory this `SKILL.md` was loaded
   from). Reuse a template / catalogue
   rule before inventing one — same wording, same default limit.
3. Find the tools the repo already has (configs listed in §1.2 and the catalogue's *Detect*).

---

## Step 2 — Make it checkable

Ask only what is unclear (≤ 5 questions):
- **Limit** — a number or `0 violations`. Reject adjectives ("clean", "small").
- **Severity** — always ask, proposing one per the `gdd/practices.md` header: `blocker`
  (correctness / security / data loss / concurrency), `major` (architecture, duplication,
  errors, test determinism) or `minor` (size, naming, comments, style). It orders the drift in
  `/gdd:specplan`. (A repo whose `gdd/practices.md` has no Severity column yet: offer to add it to
  every rule table with the template defaults, as one approved edit.)
- **Scope** — one or more named scopes from §1.3 (`prod`, `tools`, `infra`, `tests`) or `all`.
  The rule row's Scope cell is authoritative; §1.3 never lists rules. Test code uses §5 rules,
  not §2–§4.
- **Check** — in order of preference: an existing tool's rule → a tool the catalogue suggests
  (proposed, not added) → `arch-test` → `script` → `review` with a rubric precise enough to cite
  file:line.
- **Rationale** — one line, only if the rule is not self-explanatory.

Ids: next free id in the section — `AR` architecture, `CQ` code, `EC` errors/concurrency,
`TC` test code, `SE` security/dependencies, `LP` language-specific (§7, with a language
subsection). Never renumber or reuse an id.

---

## Step 3 — Draft and approve

Present, together:
- the rule row(s) for §2–§7, Severity cell included,
- the §8 enforcement row(s): component, check, tool and rule id, `config key = value`,
- the tool config change needed so the configured value equals the limit and the tool covers
  every in-scope path (diff) — never looser (EN-02); a stricter existing value may stay — or
  "none — tool not installed (proposed: <tool>)",
- any §9 waiver rows.

Ask: *"Write this to gdd/practices.md? Apply the config change too? (Writing does not refactor any code.)"*

Respect the repo's own rules about tools (e.g. a CLAUDE.md "don't add linters unasked"):
installing a new tool always needs an explicit yes.

---

## Step 4 — Write

1. Insert rows in the right section, keeping table formatting. Changed rules are edited in place
   (same id). Removed rules are deleted, ids not reused.
2. Apply approved config changes.
3. Do not touch `gdd/conformance.md`.

---

## Step 5 — Report

- Ids added / changed, and their check type.
- Config files changed (or proposed).
- Next: *"Run `/gdd:practicestate <ID>` to measure the drift; `/gdd:specplan <ID>` turns it into tasks."*
