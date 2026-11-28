---
name: practicesinit
description: Set up gap-driven development's engineering-practices track in the current repository — detect components, languages and existing linters / analyzers / architecture tests, draft gdd/practices.md (layer map, allowed dependencies, scopes, universal rules, language rules, enforcement per rule) from the bundled template and per-language catalogue or from the team's own guidelines, and scaffold a gdd/conformance.md stub. Approval-gated; never installs tools or changes tool configs unasked. Works with or without gdd/spec.md. Use when adopting architecture and code-quality rules in a repo; for later rule changes use /gdd:practiceadd.
---

# Practices Init Skill

> **Layout**: every GDD artifact lives under `gdd/` at the repo root. If `gdd/` is missing but
> `spec.md`, `state.md`, `practices.md`, `tasks/` or a C4 `architecture/` exist at the repo root
> (legacy layout), stop and tell the user to run `/gdd:specinit`, which moves them into `gdd/`.

Invoke this skill to set up the **engineering-practices track** of gap-driven development in the
current repository.

The functional track (`gdd/spec.md` → `gdd/state.md`) does not see architecture or code-quality drift.
This track does: `gdd/practices.md` is the desired engineering state (architecture rules, code
rules, test rules, language rules, how each is enforced), `gdd/conformance.md` is the measured
mirror (`/gdd:practicestate`), and `diff gdd/practices.md gdd/conformance.md` is the refactoring backlog
that `/gdd:specplan` plans like any other gap.

The track is independent of the functional one: it works in a repo without `gdd/spec.md` /
`gdd/state.md`. When `gdd/architecture/model.c4` exists, the layer map references its elements (AR-09).

This skill bundles files **next to this `SKILL.md`** in its own directory:
- `practices_template.md` — the technology-agnostic rule template (§1 context, §2–§6 universal
  rules, §7 language rules, §8 enforcement, §9 waivers, §10 glossary)
- `practices_catalog/` — per language (`python.md`, `javascript-typescript.md`, `csharp.md`,
  `java-kotlin.md`, `rust.md`) a *Detect* section, language rules and a tool map;
  `shell-docker-ci.md` the same for shell scripts, Dockerfiles, compose files and CI workflows
  (the `infra` scope); `common.md` lists cross-language tools; `README.md` explains how the
  catalogue is used

> **Locating bundled files**: this skill's directory is `${CLAUDE_SKILL_DIR}` — read `${CLAUDE_SKILL_DIR}/practices_template.md` and `${CLAUDE_SKILL_DIR}/practices_catalog/` from there. The path differs per install (plugin cache, or a local checkout), so never hardcode it. If the variable above was not replaced by a real path, use the directory this `SKILL.md` was loaded from.

The target repository is the current working directory (the repo root). Operate on its top level
unless the user specifies otherwise.

This skill never changes production code, tests or tool configs, and never installs a tool —
unless the user explicitly asks for a specific config change or installation.

---

## Step 0 — Preconditions

1. **`gdd/practices.md` exists** → do not draft or overwrite it. Say so, and offer instead:
   - `/gdd:practiceadd` to add or change rules,
   - a **re-sync** check: compare `gdd/practices.md` with the bundled template and catalogue and
     list universal or language rules it does not have yet (new template ids, newly detected
     languages, catalogue tools now configured in the repo). Present the list only; adding any
     of them goes through `/gdd:practiceadd`.
   If `gdd/conformance.md` is missing, offer to create the stub (Step 4.2). Then stop.
2. **Workflow guidance** — check `CLAUDE.md` for the `<!-- gdd:start -->` block (it carries the
   engineering-practices rules for every later session).
   - Present → continue.
   - Absent (or no `CLAUDE.md`) → ask once: *"This repo has no gap-driven workflow block in
     CLAUDE.md. Run `/gdd:specinit` first (recommended — it adds the block and only creates files
     that are missing), or continue with practices only?"* On **specinit**, stop and let the
     user run it, then re-run `/gdd:practicesinit`. On **continue**, proceed and note in the report
     that `CLAUDE.md` does not carry the practices guidance. Never inject the block here — that
     is `/gdd:specinit`'s job.
3. Announce: *"Setting up engineering practices here. I'll detect the components, languages and
   tools, draft gdd/practices.md for your approval, then create a gdd/conformance.md stub. No code,
   tool config or dependency will be changed."*

Ask once where to start from: *"Draft gdd/practices.md from the bundled template and the detected
languages, or start from your own guidelines? (template / from <file or text>)"*

---

## Step 1 — Detect

1. **Components and languages** — build files and sources per directory, using the *Detect*
   section of each `practices_catalog/<language>.md`. A component is a deployable or
   publishable unit (service, library, UI, CLI / tool) or a test suite. With
   `gdd/architecture/model.c4`, align components with its containers / components. Also detect
   shell scripts, Dockerfiles, compose files and CI workflows (*Detect* in
   `shell-docker-ci.md`) — they form the `infra` scope.
2. **Existing tools** — linters, analyzers, type checkers, architecture / dependency tests,
   duplication and secret scanners already configured (configs listed in the catalogue's
   *Detect* and `common.md`), the rules they enable and their thresholds, and the project's
   lint / CI command that runs them. Note which paths each tool covers (include / exclude /
   per-file ignores) and count inline suppressions without a `practice-allow` reason (EN-03).
3. **Layers** — per component, the modules / paths and the layer each belongs to, inferred from
   directory names and imports. Mark guesses so the user can correct them in Step 3.
4. **Scopes** — production, test, developer-tool, `infra` and excluded paths. Put into
   `excluded` **by default**, each with a one-line reason: vendored / third-party copies,
   generated code (clients, protobuf, ORM migrations), and bundled copies of other tools'
   scaffolds — e.g. GDD's own `gdd/architecture/*.py` (`gen_tasks.py`, `check_spec_refs.py`) that
   `/gdd:specinit` copies into the repo. They are not the team's code to refactor, and measuring
   them only creates EN-01 / drift noise. Never exclude code the team owns to hide drift.

---

## Step 2 — Draft `gdd/practices.md`

Start from the bundled `practices_template.md`.

**From the user's guidelines** (if given): map them first — the same id where a template rule
matches (their limit wins), a new id in the right section otherwise — then add the template
rules they do not cover. List the mapping in the draft so the user sees what came from where.

Fill:
- **§1 Context**
  - §1.1 the components found, their languages, kinds and layers; the **layer map** — every
    production module assigned to exactly one layer, with the `model.c4` element it realises in
    the *C4 element* column when `gdd/architecture/` exists (drop the column otherwise); the
    **allowed dependencies** table listing every permitted layer edge.
  - §1.2 the tools already in the repo, their config files and the rules they check.
  - §1.3 the scopes `prod` / `tests` / `tools` / `infra` / `excluded` with real paths;
    `excluded` names a reason per path. Drop a scope the repo does not have.
- **§2–§6** the universal rules that apply, with the template's default limits (or the user's)
  and its default **Severity** (`blocker` / `major` / `minor`); a severity the user's guidelines
  set wins.
  Drop rules that cannot apply (e.g. AR-09 without `gdd/architecture/`); ids of dropped rules are
  not reused. Each rule's **Scope cell is authoritative** — it alone says where the rule is
  measured; keep the template's defaults, remove scopes the repo dropped, and never list rules
  in §1.3.
- **§7** one subsection per detected language from the catalogue, with `LP-NN` ids — only items
  **not** marked *supports <ID>*; those go into the universal rule's §8 row instead, so one
  violation is never counted twice. Adapt items to the component kind (e.g. a CLI may print).
  With `infra` files, add a *Shell / Docker / CI* subsection from `shell-docker-ci.md` (scope
  `infra`, only the file kinds present). Give each LP rule a Severity (catalogue `README.md`).
- **§8** EN-01 / EN-02 / EN-03, then per rule and component the check — existing tools first,
  then catalogue suggestions marked `none (proposed: <tool>)`. Every rule the catalogue maps to
  a tool must end up enforced by one on every in-scope path (EN-01): proposing the tool is part
  of the draft, and a rule left without it — or with paths the tool skips — is reported as a
  gap (`[NO TOOL]` / `[PARTIAL TOOL]`). Where an existing tool is **looser** than the limit
  (higher threshold, or a measure that can hide violations), note it as `[CONFIG]` drift
  (EN-02); a **stricter** tool is not drift — note it as stricter.
- **§9** empty, unless the user's guidelines contain exceptions.
- Delete the template's notes block.

---

## Step 3 — Present for approval

Show the draft, grouped so it can be reviewed quickly:
- components, layer map (guesses marked) and allowed dependencies,
- rules, limits and severities, with any limit or severity changed from the template default
  and why,
- enforcement per rule: existing tools, proposed tools, review-only rules,
- `excluded` paths and their reasons,
- known `[CONFIG]` mismatches (looser tools), `[PARTIAL TOOL]` coverage gaps, stricter tools,
  and the number of unexplained suppressions (EN-03).

Ask: *"Write gdd/practices.md? (Writing changes no code and no tool config; proposed tools are only
listed.)"* Apply corrections and re-present if the user changes anything substantial.

Never add or install a tool or change a tool config here unless the user says so explicitly for
that tool or file.

---

## Step 4 — Write

1. Write `gdd/practices.md` (create `gdd/` if it does not exist).
2. Create `gdd/conformance.md` (only if absent) as a stub with the header `/gdd:practicestate` writes:

   ```
   # Engineering Conformance

   > Generated by /gdd:practicestate — not yet measured. Mirrors gdd/practices.md with measured drift. Do not edit by hand.
   ```

Do not create `gdd/conformance/` — `/gdd:practicestate` writes it.

---

## Step 5 — Report and print next steps

Summarize: `CLAUDE.md` workflow block (present / missing — run `/gdd:specinit`), `gdd/practices.md`
(drafted from template / from guidelines / already present), `gdd/conformance.md` (stub created /
already present), components and languages detected, rules adopted per section, tools found,
tools proposed and partial coverage (EN-01 gaps), config mismatches (EN-02), unexplained
suppressions (EN-03), excluded paths.

Then print the next steps:

1. Run *`/gdd:practicestate`* for the baseline — it writes `gdd/conformance.md` and
   `gdd/conformance/<ID>.txt`.
2. `diff gdd/practices.md gdd/conformance.md` is the engineering backlog — run *`/gdd:specplan`* to turn it
   into tasks (missing tools first, as tooling tasks).
3. Later rule changes: *`/gdd:practiceadd`*.

---

## Notes on idempotency

- Safe to run multiple times: an existing `gdd/practices.md` or `gdd/conformance.md` is never
  overwritten; a re-run only offers the re-sync check (Step 0).
- Copy-based distribution: improving the bundled template or catalogue does not change repos
  already set up — the re-sync check lists what is new, `/gdd:practiceadd` adopts it.
- This skill never deletes anything.
