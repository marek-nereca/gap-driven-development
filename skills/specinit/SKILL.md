---
name: specinit
description: Bootstrap gap-driven development into the current repository — inject the GDD workflow section into CLAUDE.md (merge or create), propose the user-approved `## GDD policies` for implementing agents, create the gdd/ directory, copy gdd/spec_template.md, scaffold empty gdd/spec.md / gdd/state.md, and optionally scaffold a gdd/architecture/ C4 model (LikeC4). Also migrates a legacy layout (spec.md, state.md, practices.md, tasks/, architecture/ at the repo root) into gdd/. The engineering-practices track (gdd/practices.md / gdd/conformance.md) is set up separately by /gdd:practicesinit. Use when adopting the spec-driven workflow in a new repo, to re-sync the workflow guidance in an existing one, or to move root-level GDD files under gdd/.
---

# Spec Init Skill

Invoke this skill to set up **gap-driven development** in the current repository. It is non-destructive and idempotent: existing files are merged, moved with approval, or left alone — never blindly overwritten. Re-running it safely re-syncs the workflow guidance.

This skill bundles files **next to this `SKILL.md`** in its own directory:
- `workflow.md` — the GDD workflow section to inject into the target repo's `CLAUDE.md`
- `policies.md` — the default `## GDD policies` section proposed for the target repo's `CLAUDE.md` (Step 1b)
- `spec_template.md` — the canonical spec schema to copy into the target repo
- `architecture/` — the optional C4 model scaffold (LikeC4): `specification.c4`, `model.c4`, `views.c4` (reference views, `asis`, `gap`), `status.c4`, `tasks.c4` (generated), `gen_tasks.py`, `check_spec_refs.py`, `package.json`, `.gitignore`, `README.md`

> **Locating bundled files**: this skill's directory is `${CLAUDE_SKILL_DIR}` — read `${CLAUDE_SKILL_DIR}/workflow.md`, `${CLAUDE_SKILL_DIR}/policies.md`, `${CLAUDE_SKILL_DIR}/spec_template.md` and `${CLAUDE_SKILL_DIR}/architecture/` from there. The path differs per install (plugin cache, or a local checkout), so never hardcode it. If the variable above was not replaced by a real path, use the directory this `SKILL.md` was loaded from.

The target repository is the current working directory (the repo root).

## Layout

Every GDD artifact lives in one directory, `gdd/`, at the repo root. Only `CLAUDE.md` stays outside it.

```
gdd/
  spec_template.md
  spec.md
  state.md
  tasks/              PLAN.md + one file per gap group (ephemeral)
  architecture/       optional C4 model
  practices.md        optional, /gdd:practicesinit
  conformance.md      optional, /gdd:practicestate
  conformance/        optional, <ID>.txt violation lists
```

Paths inside `gdd/` keep their relative positions (`gdd/architecture/` reads `../spec.md` and `../tasks/`), so the directory moves as one unit.

---

## Step 0 — Announce and confirm

State what you are about to do: *"Setting up gap-driven development here. I'll add a GDD section to CLAUDE.md, create gdd/, copy gdd/spec_template.md, and scaffold empty gdd/spec.md / gdd/state.md. Nothing existing will be overwritten without asking."*

Proceed without further prompting unless a conflict arises in the steps below — the planned questions are: move a legacy root layout into `gdd/` (Step 0b), approve or edit the GDD policies (Step 1b), keep or overwrite an existing `gdd/spec_template.md` (Step 2), and whether to scaffold the optional C4 model (Step 3b).

---

## Step 0b — Migrate a legacy root layout (only if found)

Earlier versions kept the artifacts at the repo root. Look there for any of:

| Root path | Counts as a GDD artifact when | Moves to |
|-----------|-------------------------------|----------|
| `spec_template.md` | always | `gdd/spec_template.md` |
| `spec.md`, `state.md` | `CLAUDE.md` has the `<!-- gdd:start -->` block, or both files exist, or `state.md` has an `## EXTRA` section | `gdd/spec.md`, `gdd/state.md` |
| `tasks/` | it holds `PLAN.md` or task files named `<ID>-<slug>.md` and nothing else | `gdd/tasks/` |
| `architecture/` | it holds `model.c4` and `specification.c4` | `gdd/architecture/` |
| `practices.md`, `conformance.md` | `practices.md` has the *Engineering Practices* header and rule ids (`AR-`, `CQ-`, …) | `gdd/practices.md`, `gdd/conformance.md` |
| `conformance/` | it holds `<ID>.txt` files and `conformance.md` exists | `gdd/conformance/` |

None found → skip this step silently.

Otherwise:

1. **Check for conflicts.** A root artifact whose target already exists in `gdd/` is never moved or merged: show both paths and ask which one to keep. A `tasks/` or `architecture/` directory that also holds files that are not GDD's is not moved: list those files and ask. A `gdd/` directory that exists and holds unrelated content: ask before using it.
2. **Show the plan and ask once**: list every move (`spec.md → gdd/spec.md`, …) and ask *"Move these into gdd/? (yes / no)"*. On **no**, stop the whole skill — the other skills work only on `gdd/`, so do not leave a half-initialised repo; say that nothing was changed.
3. **Move.** `mkdir -p gdd`, then `git mv <path> gdd/<path>` for each tracked path (keeps history); plain `mv` for untracked paths or outside git. Move directories as a whole, so ignored content (`architecture/node_modules/`, `dist/`) goes with them. Do not commit.
4. **Fix references to the old paths.** Search the repo outside `gdd/` (skip `.git/`, `node_modules/`, build output) for the moved paths. Typical places: CI workflows (`working-directory: architecture`), `package.json` / `Makefile` scripts, linter and formatter ignore lists, `.gitignore`, `README` and other docs, `CLAUDE.md` outside the `gdd` block, code comments that cite `spec.md`. Inside `gdd/`, fix only root-relative paths: `gdd/practices.md` §1.2, §1.3 and §8 (e.g. the `excluded` path `architecture/*.py` → `gdd/architecture/*.py`), the header lines of `gdd/spec.md` / `gdd/state.md` / `gdd/practices.md` / `gdd/conformance.md` that print the `diff` command, and paths in task files. Relative links between artifacts (`../spec.md` from the C4 model, links inside `gdd/tasks/PLAN.md`) stay as they are. Show the list of edits and apply it after approval; these are path-only edits, so they are allowed in files that are otherwise written only by other skills.
5. **Verify.** `diff gdd/spec.md gdd/state.md` runs; with `gdd/architecture/` and its `node_modules/` present, `npm run check` passes there. Search once more for the old paths and report anything left.

Then continue with Step 1 — the re-synced `CLAUDE.md` block already uses the `gdd/` paths.

---

## Step 1 — Inject the GDD section into CLAUDE.md

The injected block is delimited by sentinel markers so it can be updated in place on re-runs:

```
<!-- gdd:start -->
...contents of the bundled workflow.md...
<!-- gdd:end -->
```

Logic:

1. Read the bundled `workflow.md` from this skill's directory.
2. Check for `CLAUDE.md` at the repo root.
   - **No CLAUDE.md** → create it. Start with a top `# CLAUDE.md` heading and a one-line intro, then the marker block wrapping `workflow.md`'s contents.
   - **CLAUDE.md exists, contains `<!-- gdd:start -->`** → replace everything between `<!-- gdd:start -->` and `<!-- gdd:end -->` (inclusive of the content, keeping the markers) with the current `workflow.md` contents. Report it as an **update/re-sync**.
   - **CLAUDE.md exists, no markers** → append the marker block (with a blank line before it) to the end. Do **not** modify the project's existing content. Report it as a **merge**.

Never duplicate the block. Never remove or reorder the project's own CLAUDE.md content.

---

## Step 1b — GDD policies (approved once by the user)

`CLAUDE.md` also carries a `## GDD policies` section **outside** the `gdd:start` / `gdd:end` block: the project owns it, re-syncs of the block never touch it. It holds the user's own rules for implementing agents — what refactor and feature tasks may do to tests, dependencies and tool configs, and git. Because it is the user's text in `CLAUDE.md`, subagents may rely on it as the user's instructions (an orchestrator's message alone is not). `/gdd:specimplement` refuses to start without it.

1. **Section absent** → show the bundled `policies.md` as the proposed defaults and ask once: *"Add these GDD policies to CLAUDE.md as your instructions for implementing agents? (yes / edit / no)"*. On **yes** write it as is; on **edit** apply the user's changes, re-show, then write; on **no** write nothing and say that `/gdd:specimplement` will ask again. Place it directly **above** the `<!-- gdd:start -->` marker (or at the end of a new `CLAUDE.md`, before the block). Never write the policies without this approval.
2. **Section present** → never rewrite it. Compare it with the bundled `policies.md` and list default policies it does not cover yet (new bullets in a newer version). If there are any, ask whether to append them — each one only on approval; the user's wording of existing bullets stays untouched. Report it as **re-synced** (n added) or **unchanged**.

---

## Step 2 — Copy spec_template.md

Create `gdd/` if it does not exist.

1. Check for `gdd/spec_template.md`.
   - **Absent** → copy the bundled `spec_template.md` there.
   - **Present** → do **not** overwrite. Ask the user: *"gdd/spec_template.md already exists. Overwrite with the canonical version, keep the existing one, or show a diff?"* Act on their answer.

---

## Step 3 — Scaffold gdd/spec.md and gdd/state.md (only if absent)

These are the working artifacts. Only create them if missing — never clobber real specs.

1. **`gdd/spec.md` absent** → create a minimal stub: the header comment block from the template plus a note: `> Populate from gdd/spec_template.md. All acceptance criteria here must be [x].` Do not copy the full template body into `gdd/spec.md` — it is the *filled-in* spec, the template is the schema.
2. **`gdd/state.md` absent** → create a minimal stub with a header note: `> Generated by /gdd:specstate. Mirrors gdd/spec.md structure with real status. Do not edit by hand.` and an empty `## EXTRA` section.
3. If either exists, leave it untouched and say so.

---

## Step 3b — Optional: scaffold the C4 architecture model

Skip silently if `gdd/architecture/` already exists (say so in the report; never overwrite model files).

Otherwise ask once: *"Also set up a C4 architecture model (`gdd/architecture/`, LikeC4 diagrams with a status overlay)? Needs Node ≥ 22.22 to view. (yes / no)"*

On **yes**:
1. Copy the bundled `architecture/` directory to `gdd/architecture/` (all files, including `.gitignore`).
2. If `gdd/spec.md` already has content, offer to draft `model.c4` from it now: actors and external systems from §1.2/§9, containers from §1.3/§8, components from §6 and the F-NN blocks, relations labelled with §4 endpoints — every element with `metadata { spec '…' }`. Present the draft for approval before writing; then add one `#planned` per new element to `status.c4` and tell the user to run `/gdd:specstate` to set real status.
3. If Node ≥ 22.22 is available, run `npm install` and `npm run check` in `gdd/architecture/`; otherwise print the commands.
4. Mention the CI snippet in `gdd/architecture/README.md`; do not edit CI files unasked.

On **no**: nothing — every skill treats `gdd/architecture/` as optional.

---

> Engineering practices (`gdd/practices.md` / `gdd/conformance.md`): run `/gdd:practicesinit` — not set up here.

---

## Step 4 — Report and print next steps

Summarize exactly what happened to each of: the legacy layout (migrated — list the moves and the reference edits / none found / declined), `CLAUDE.md` (created / merged / re-synced), GDD policies (written / edited by the user / re-synced / unchanged / declined), `gdd/spec_template.md` (copied / skipped), `gdd/spec.md` and `gdd/state.md` (scaffolded / left as-is), `gdd/architecture/` (scaffolded / already present / declined). If `gdd/practices.md` is absent, add one line: *"Engineering practices (architecture and code rules, measured drift): run `/gdd:practicesinit`."*

Then print the next steps:

1. *Fill in `gdd/spec.md`* from `gdd/spec_template.md`, describing the desired final state (all acceptance criteria `[x]`).
2. Run *`/gdd:specstate`* to generate `gdd/state.md` from the actual codebase.
3. `diff gdd/spec.md gdd/state.md` is now your backlog — run *`/gdd:specplan`* to turn the gap into tasks.
4. Optional engineering practices: run *`/gdd:practicesinit`* (then *`/gdd:practicestate`* for the baseline); `diff gdd/practices.md gdd/conformance.md` is the engineering backlog, planned by the same *`/gdd:specplan`*.

After a migration, say that the moves are not committed and suggest committing them on their own, before other changes, so the renames stay readable in history.

---

## Notes on idempotency

- Safe to run multiple times. The marker block in CLAUDE.md is the re-sync mechanism — improving the bundled `workflow.md` and re-running `/gdd:specinit` updates the block in every repo you re-init, without touching project-specific content.
- `## GDD policies` is project content: a re-run only proposes missing default bullets, each on approval.
- Copy-based distribution means already-initialized repos do **not** auto-update; re-run `/gdd:specinit` to pull the latest workflow guidance.
- This skill never deletes anything. The migration only moves files, and only after approval.
