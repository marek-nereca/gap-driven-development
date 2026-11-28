# gap-driven-development

A spec-driven workflow for building software against a defined desired state. The backlog is always `diff gdd/spec.md gdd/state.md`.

## How it works

Everything lives in one directory, `gdd/`. Three artifacts drive the workflow (plus an optional architecture model):

- **`gdd/spec.md`** — the desired final state of the system. Every feature, rule, and constraint with all acceptance criteria marked `[x]`. Stable IDs (`F-NN`, `BR-NN`, `SC-NN`) referenced across code, docs, and tasks.
- **`gdd/state.md`** — mirrors `gdd/spec.md` exactly in structure, but marks each item with its actual status: `[x]`, `[ ]`, `[PARTIAL]`, or `[NOT IMPLEMENTED]`. An `## EXTRA` section lists things in the codebase that have no corresponding spec entry.
- **`gdd/architecture/`** *(optional)* — a C4 model (LikeC4) of the desired structure, with a status overlay that mirrors `gdd/state.md`, so the gap shows up in zoomable diagrams.
- **`gdd/tasks/`** — ephemeral task files generated from the gap. One file per gap group (e.g. `F07-chat.md`), plus a `gdd/tasks/PLAN.md` priority index. Deleted when the gap closes.

The diff between `gdd/spec.md` and `gdd/state.md` is the backlog. Keep the structure of both files identical so the diff stays meaningful.

## Workflow

1. **Spec first.** Add the feature to `gdd/spec.md` before writing any code. Use `/gdd:specadd`.
2. **Diff shows the gap.** `diff gdd/spec.md gdd/state.md` reveals what's unbuilt.
3. **Plan from the gap.** Generate task files with `/gdd:specplan`.
4. **Implement.** Build exactly what the spec describes — nothing more.
5. **Verify and update state.** Run `/gdd:specstate` to assess and mark items `[x]`.
6. **Close tasks.** Run `/gdd:specclose` to delete completed task files and clean up.

## Installation (Claude Code)

GDD ships as a Claude Code plugin named `gdd`; this repository is also its marketplace.

```
/plugin marketplace add marek-nereca/gap-driven-development
/plugin install gdd@gap-driven-development
```

Then run `/gdd:specinit` in the repository that should adopt the workflow. Update later with `/plugin marketplace update gap-driven-development`.

**For a team** — commit this to the adopting repo's `.claude/settings.json`; teammates are offered the plugin once they trust the folder:

```json
{
  "extraKnownMarketplaces": {
    "gap-driven-development": {
      "source": { "source": "github", "repo": "marek-nereca/gap-driven-development" }
    }
  },
  "enabledPlugins": { "gdd@gap-driven-development": true }
}
```

**Working on the skills themselves** — clone the repo and start Claude Code with `claude --plugin-dir <path-to-clone>`; the skills then load live from the working tree.

## Slash commands (Claude Code)

| Command | Purpose |
|---------|---------|
| `/gdd:specinit` | Set up GDD in a repo (optionally with the C4 `gdd/architecture/` model) and the user-approved `## GDD policies` for implementing agents, re-sync its guidance, or move a root-level layout into `gdd/` |
| `/gdd:specadd` | Add a new feature to `gdd/spec.md` — invoke before any code |
| `/gdd:specreview` | Audit `gdd/spec.md` (and the C4 model) for consistency; approval-gated |
| `/gdd:specplan` | Generate `gdd/tasks/` from the current gap (drift ordered by severity; defects proposed as `/gdd:specadd` items); accepts `/gdd:specplan F-07` |
| `/gdd:specnext` | Recommend the next task to implement |
| `/gdd:specimplement` | Implement tasks using an agent team — disjoint lanes, whole-repo test + lint, assertion guard, behaviour evidence for refactors; accepts `/gdd:specimplement F-09` |
| `/gdd:specstate` | Regenerate `gdd/state.md` from the codebase; accepts `/gdd:specstate F-07` |
| `/gdd:specclose` | Update `gdd/state.md`, delete completed task files and report changed test assertions at PR time |
| `/gdd:practicesinit` | Set up the optional engineering-practices track: draft `gdd/practices.md` for the repo's languages and tools, plus a `gdd/conformance.md` stub |
| `/gdd:practiceadd` | Add or change an architecture / coding rule in `gdd/practices.md` (optional engineering track) |
| `/gdd:practicestate` | Measure `gdd/conformance.md` (drift against `gdd/practices.md`) with linters, arch tests and review, triaging findings as defect / drift / noise; report-only |

## Files in this repo

| File | Purpose |
|------|---------|
| `DEVELOPMENT.md` | Full workflow rules, artifact definitions, and anti-patterns |
| `skills/specinit/spec_template.md` | Canonical schema that all `gdd/spec.md` files must follow; `/gdd:specinit` copies it to `gdd/spec_template.md` (the root `spec_template.md` is a symlink to it) |
| `skills/` | Skill implementations for the slash commands above |
| `skills/specinit/architecture/` | Scaffold for the optional C4 model (LikeC4) |
| `skills/practicesinit/practices_template.md` | Technology-agnostic template for the optional `gdd/practices.md` (architecture, code, test, security rules) |
| `skills/practicesinit/practices_catalog/` | Per-language rules and tool maps (Python, JS/TS, C#, Java/Kotlin, Rust, shell / Docker / CI, cross-language) |
| `skills/specinit/policies.md` | Default `## GDD policies` that `/gdd:specinit` proposes for the target repo's `CLAUDE.md` |
| `skills/specimplement/assertion_guard.py` | Reports removed / changed test assertions against a base ref (stdlib Python; `--self-test`) |
| `agents/gdd-implementer.md` | Subagent `/gdd:specimplement` delegates one task file to (code + tests only, report file + short `DONE:`/`BLOCKED:` summary) |
| `.claude-plugin/` | Plugin manifest (`plugin.json`) and marketplace catalog (`marketplace.json`) |

## Rules

- `gdd/spec.md` is authoritative. Code not described in `gdd/spec.md` belongs in `gdd/state.md`'s `## EXTRA`.
- Never leave `[ ]` boxes in `gdd/spec.md` — the spec describes what *must* be true, not what *is currently* true.
- `gdd/state.md` is a snapshot, not a changelog. Rewrite it to reflect current reality.
- Never commit stale task files for work already marked `[x]` in `gdd/state.md`.
