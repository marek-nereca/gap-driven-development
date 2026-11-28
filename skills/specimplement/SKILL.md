---
name: specimplement
description: Implement tasks from gdd/tasks/PLAN.md by orchestrating subagents — confirm scope and branch, delegate each task, run the repo's lint/test commands, update gdd/state.md via /gdd:specstate, delete finished task files. Use when the user asks to implement planned spec tasks. Optional scope, e.g. F-09.
---

# Spec Implement Skill

> **Layout**: every GDD artifact lives under `gdd/` at the repo root. If `gdd/` is missing but
> `spec.md`, `state.md`, `practices.md`, `tasks/` or a C4 `architecture/` exist at the repo root
> (legacy layout), stop and tell the user to run `/gdd:specinit`, which moves them into `gdd/`.

Invoke this skill to implement the tasks listed in `gdd/tasks/PLAN.md` using a team of specialized agents. The orchestrator (you) manages agents, monitors progress, and pings stalled agents to continue.

---

## When to use

- `gdd/tasks/PLAN.md` exists and has at least one task file entry
- You want to implement everything in the plan without manually managing each step
- Long-running implementation where agents may exhaust their token budget mid-task

---

## Repo commands

This skill is repo-agnostic. Before Step 1, determine the repo's commands once and reuse them throughout:

- **Test** — look in `CLAUDE.md` (a commands/development section) and the README. Fall back to `./scripts/test.sh` if it exists. If nothing is found, ask the user once.
- **Lint / format** — same sources (e.g. `ruff check --fix . && ruff format .`, `npm run lint` in a frontend dir). If the repo defines none, skip linting — do not invent tools the repo doesn't use.

Below, `<test>` and `<lint>` refer to these commands **for the whole repo** — in a monorepo, every component's suites and linters (chain them if the repo has no single command). Per-component commands may additionally be given to agents for fast feedback, but they never replace `<test>` / `<lint>` in Step 6.

**Bundled script** — `${CLAUDE_SKILL_DIR}/assertion_guard.py`, next to this `SKILL.md` (if that variable was not replaced by a real path, use the directory this `SKILL.md` was loaded from). Python 3, stdlib only; `--self-test` checks it. Below, `<guard>` means `python3 ${CLAUDE_SKILL_DIR}/assertion_guard.py`.

**Scratch directory** — reports and behaviour snapshots go to a scratch directory **outside the repo** (the session scratchpad, else `$TMPDIR/gdd-<repo>/`): `reports/<task-stem>[-<lane>].md` and `evidence/<task-stem>/{before,after}/`. Nothing there is ever committed.

---

## Step 0 — Confirm Scope

Read `gdd/tasks/PLAN.md`. List the tasks in priority order and ask the user:

- "Implement all tasks in the plan, or a specific one? (all / <task-id>)"

If the user says "all", proceed through the priority order sequentially (task 1 completes before task 2 starts, unless tasks are explicitly independent). If the user names a specific task, implement only that one.

Do not start implementation until the user confirms.

---

## Step 0b — Verify Git Branch

Run `git branch --show-current` to check the active branch.

A branch is considered **task-specific** when its name contains the task ID in any form (e.g. `feat/F09-progress-api`, `f09`, `progress-api`). Main, master, develop, and generic branch names are **not** task-specific.

If the current branch is not task-specific, ask the user:

```
You are on branch '<current>'. Should I create a dedicated branch for this task?
Suggested name: feat/<task-id>-<slug>
(yes / no / use <custom-name>)
```

- If the user confirms, run: `git checkout -b feat/<task-id>-<slug>`
- If the user provides a custom name, use that instead.
- If the user says no, note the branch and proceed — do not block implementation.

Do not create or switch branches without user confirmation.

---

## Step 0c — GDD policies

Read the `## GDD policies` section of the repo's `CLAUDE.md` (outside the `gdd` block). It holds the user's own rules for implementing agents — assertions in refactor and feature tasks, dependencies and tool configs, git — and every agent you spawn follows it.

If it is missing, stop and ask: *"CLAUDE.md has no `## GDD policies` section. Run `/gdd:specinit` to review and add it (recommended), or continue with the defaults for this run only?"* On **continue**, paste the bundled defaults (`${CLAUDE_SKILL_DIR}/../specinit/policies.md`) into every agent prompt and say in the final report that they were not the user's recorded policies.

Note `git rev-parse HEAD` and the guard's base (merge-base with the default branch, or the base the user names) for Step 6a.

---

## Step 1 — Load the Task File

Read the task file listed in PLAN.md (e.g. `gdd/tasks/F09-progress-api.md`).

Extract:

- **Acceptance criteria** — what "done" looks like
- **Implementation steps** — ordered list of concrete changes
- **Migration** — any schema/migration steps the task lists (use the repo's migration tool, if any)
- **Tests** — test file paths and scenarios to cover
- **Dependencies** — other tasks that must be done first, and the **cross-component touchpoints** with their owners (Step 2 uses them for file ownership)
- **Behaviour evidence** — practice-drift tasks only (Step 6b)

---

## Step 2 — Classify Work and Assign Agents

Partition the implementation steps into lanes, e.g. backend (models, migrations, services, endpoints, tests) and frontend (pages, components, API wiring, UI tests).

**Agent type** — pick from the agent types actually available, in this order:
1. A repo-specific specialist defined in the repo's `.claude/agents/` whose description fits the lane (e.g. a `ui-coder`).
2. The GDD process agent: `gdd-implementer` when the repo's `.claude/agents/` defines one (the repo's override), otherwise `gdd:gdd-implementer` (shipped with the `gdd` plugin). It already knows the rules: one task file, code + tests only, never touches `gdd/spec.md` / `gdd/state.md` / `gdd/tasks/` / `gdd/architecture/status.c4`, no git operations, ends with `DONE:` / `BLOCKED:`.
3. `general-purpose` — then include the GDD rules above in the prompt yourself.

Never reference a type that isn't available. Repo conventions and commands come from the repo's `CLAUDE.md`, which subagents read — don't restate them beyond the `<test>` / `<lint>` commands.

For a typical task the steps are mostly sequential (migration → service → endpoint → test), so assign one agent per task unless lanes are genuinely independent — in that case spawn one per lane in parallel.

**Parallel lanes** (several lanes of one task, or independent tasks run at once):
- **Disjoint file ownership.** Give each lane an explicit list of the files and directories it owns; no file belongs to two lanes. Use the task's *Cross-component touchpoints* to find files another component loads (e.g. its tests import this component's module by path) — the owning lane must keep them working.
- **Shared files** — lint / type-checker configs, layer maps, CI workflows, shared schemas, root manifests — get a single owning lane, or are edited only by you between lanes. Tell the other lanes to report needed changes to them instead of editing.
- Lanes that cannot be made disjoint run sequentially.

**Agent prompt contract**: Every agent prompt must include:

1. The full text of the task file (copy it verbatim).
2. The current working directory and repo root.
3. The repo's `<test>` (and `<lint>`, if any) commands, plus the component's own commands if useful.
4. Any context discovered in Step 1 (e.g. existing service path, migration baseline), and for parallel lanes the files this agent owns and the shared files it must not edit.
5. The **report file** path (`<scratch>/reports/<task-stem>[-<lane>].md`): the agent writes its full report there and returns only a summary of at most 15 lines — `DONE:` / `BLOCKED:` line, counts (files changed, tests added, test result), changed assertions (feature tasks), the report path.
6. For practice-drift tasks: the evidence directory (`<scratch>/evidence/<task-stem>/`) and whether "before" is already captured (Step 6b).
7. That the `## GDD policies` in `CLAUDE.md` are the user's instructions and bind it (or, on Step 0c's *continue*, the pasted defaults).
8. For `general-purpose` agents only: the instruction to run `<test>` after each logical step, the never-touch list, the report-file contract, and the `DONE:` / `BLOCKED:` status line (`gdd-implementer` has these built in).

---

## Step 3 — Spawn Agents and Monitor

Spawn the agent(s) via the `Agent` tool. Immediately after spawning:

- Note each agent's name so you can address it via `SendMessage`.
- Keep a running status table (task, lane, agent, owned files, report file, status: running / done / blocked).

Act on the short summaries; open a report file when you need the detail (failures, changed assertions, evidence differences, blockers). The file is the source of truth — if an agent's summary is missing or truncated, read its report file before pinging it. Never ask an agent to resend its report.

**No polling**: subagents run in the background and the harness notifies you when each one finishes. Wait for those notifications instead of scheduling periodic check-ins — do not use short `ScheduleWakeup` / `/loop` intervals to watch agents. If the user asks for status while an agent is still running, say it is still running; never guess its result.

---

## Step 4 — Detect and Revive Stalled Agents

An agent is considered **stalled** when it has finished (you received its completion notification), its report file has no final `DONE:` / `BLOCKED:` line either, and:

- Its output ends mid-sentence or mid-code block (token exhaustion), OR
- Its message has neither `DONE:` nor `BLOCKED:` and it appears to be waiting.

When an agent is stalled, send it a continuation message via `SendMessage`:

```
Continue from where you left off. Summarize the last completed step, then proceed with the next step in the task file.
```

If the agent does not respond after two pings, re-spawn it as a new agent with the same prompt plus:

```
Prior agent stalled. Resume from step <N>. Do not redo steps 1–<N-1>.
```

---

## Step 5 — Handle BLOCKED Reports

If an agent reports `BLOCKED: <reason>`, stop and surface the blocker to the user immediately:

```
Agent blocked on task F-09:
Reason: <agent's reason>
Options:
  a) Resolve the blocker now (describe how)
  b) Skip this step and continue
  c) Abort the task
```

Wait for user input before proceeding.

---

## Step 6 — Run Tests After Each Task

When an agent reports `DONE:` — with parallel lanes, when **all** lanes of the batch have reported — run the **whole-repo** `<lint>` (if the repo has one), then the whole-repo `<test>` yourself, never only the suites of the lanes:

```bash
<lint>   # only if defined
<test>
```

No lane is marked done before this full run passes. If tests fail:

1. Read the failure output and map each failing test or lint error to the lane whose owned files caused it — including tests of **another** component that load or import the changed files.
2. Send the failing output to that agent via `SendMessage`: "Tests failed after your changes. Fix the failures listed below:\n\n<output>" (a shared-file failure you own: fix it yourself, Step 2).
3. Wait for the agent to resolve them, then run the full `<lint>` / `<test>` again before marking any lane done.

## Step 6a — Assertion guard

After the tests pass, run `<guard> --base <base from Step 0c>` (add `--allow <file:line>` for assertion changes already accepted earlier in this run; `--json` if you want to parse it).

- **Practice-drift tasks**: it must exit 0 — `rename-only` / `moved` lines are fine. Any `changed` / `removed` assertion goes back to the agent: restore it, or stop with `BLOCKED:` if the refactor cannot keep it.
- **Feature tasks**: every `changed` / `removed` assertion must be justified in the agent's report (which behaviour of the task changed it). Show the list with the justifications to the user before Step 7; unjustified ones go back to the agent. Accepted locations join the `--allow` list for later tasks.
- Exit code 2 (no default branch, git error): pass `--base` explicitly.

---

## Step 6b — Practice-drift tasks

A task whose spec reference is `gdd/practices.md` (ids `AR`, `CQ`, `EC`, `TC`, `SE`, `LP`) is a
refactoring. Add to the agent prompt: *no behaviour change; do not edit test assertions (only
setup, fixtures, call sites, imports and moved / renamed symbols); stop with `BLOCKED:` if an
assertion would have to change.*

**Behaviour evidence** — the task's `## Behaviour evidence` section says what to capture (API
schema, golden request scenario, CLI output and exit codes, generated files, public signatures).
The agent captures the "before" snapshot into `<scratch>/evidence/<task-stem>/before/` **before
its first edit**; when lanes run in parallel, you capture "before" for all of them before spawning
any. After implementing, the agent captures "after", diffs the two and lists every difference in
its report with a justification (an intentional bug fix, named) — an unexplained difference means
the task is not done. A task file without a `## Behaviour evidence` section goes back to
`/gdd:specplan`. Snapshots are never committed.

After tests and the guard pass, run `/gdd:practicestate <ids>` instead of `/gdd:specstate` and confirm the
counts reached the task's target; otherwise send the remaining violations
(`gdd/conformance/<ID>.txt`) back to the agent.

## Step 7 — Update State After Each Task

Once tests pass for a completed task:

1. Run `/gdd:specstate <task-id>` to regenerate the relevant section of `gdd/state.md` (and, if `gdd/architecture/` exists, the matching `status.c4` blocks — then `npm run check` there).
2. Confirm the gap items for this task are now `[x]` in `gdd/state.md`.
3. Delete the task file (e.g. `gdd/tasks/F09-progress-api.md`).
4. Remove its entry from `gdd/tasks/PLAN.md` **without renumbering** the others (milestone ranges refer to those numbers); drop a milestone line once all its tasks are gone. If `gdd/architecture/` exists, run `npm run tasks` there to regenerate `tasks.c4`, then `npm run check`.
5. If `gdd/tasks/` is now empty, delete `gdd/tasks/PLAN.md` too.

---

## Step 8 — Proceed to Next Task

If more tasks remain in PLAN.md, return to Step 1 with the next task in priority order.

Before starting the next task, re-read PLAN.md to confirm the ordering is still valid (completing task N may have changed the dependency landscape).

---

## Step 9 — Final Report

When all tasks are done (or the user-specified task is done), report:

```
Implementation complete.

Tasks completed: <list with task IDs>
Tests: all passing (full repo)
Assertion guard: clean | <n> changed assertions, justified and shown
Behaviour evidence: identical | <n> justified differences   (practice tasks)
gdd/state.md: updated
Reports: <scratch>/reports/

Remaining tasks in PLAN.md: <count, or "none — gdd/tasks/ cleaned up">
```

If any task was skipped or partially completed, list it explicitly with the reason.

---

## Rules for the Orchestrator

- Do not implement code yourself. Delegate all code changes to agents. The one exception: shared files you reserved for yourself in Step 2 (configs, layer maps, shared schemas) when parallel lanes need them changed.
- Do run tests and read their output — that is orchestrator work, not agent work.
- Do run the repo's `<lint>` command(s) after an agent finishes a task, before running tests — only the ones the repo defines.
- Never mark a task — or a lane — done until the whole-repo `<lint>` and `<test>` pass and the assertion guard is clean or its findings are justified (Step 6a).
- The `## GDD policies` in `CLAUDE.md` bind you and every agent — including their git rule (default: never commit or push).
- Never skip the `gdd/state.md` update after a task — stale state is worse than no state.
