# Architecture model (C4, LikeC4)

The structural counterpart of `spec.md`: what the system is made of, how the parts talk, and how much
of it exists today. Part of gap-driven development — see the *Architecture model* section in `CLAUDE.md`.

## Use

Requires Node ≥ 22.22 (LikeC4 1.59).

```bash
cd gdd/architecture
npm install          # once; LikeC4 pinned in package.json
npm start            # live site (URL printed) — click elements to zoom in
npm run check        # validate + spec ↔ model consistency (run in CI too)
npm run tasks        # regenerate tasks.c4 (roadmap, milestones, task views) from tasks/
```

PNG export (optional): `PLAYWRIGHT_BROWSERS_PATH=<dir> npx playwright install chromium && npx likec4 export png -o <dir> .`

## Files

| File | Role | GDD counterpart | Written by |
|------|------|-----------------|------------|
| `specification.c4` | Element kinds (one per C4 level), status tags, status styles | `spec_template.md` | `/gdd:specinit` |
| `model.c4` | Desired structure and relations, each element with `metadata { spec '…' }` | `spec.md` | `/gdd:specadd`, `/gdd:specreview` |
| `views.c4` (+ `deployment.c4`) | `index` (context), `containers`, one view per container, flows, `asis`, `gap` | — | `/gdd:specadd`, `/gdd:specreview` |
| `status.c4` | One `#implemented` / `#partial` / `#planned` per element via `extend`; code not in the target added as `#extra` child elements | `state.md` (incl. `## EXTRA`) | `/gdd:specstate`, `/gdd:specclose` |
| `tasks.c4` | **Generated** (`npm run tasks`): task tags/views, `milestone_m<k>` views, `roadmap` | `tasks/` (task **Model elements**, `PLAN.md` Priority Order + Milestones) | `gen_tasks.py`, run by `/gdd:specplan`, `/gdd:specimplement`, `/gdd:specclose` |
| `gen_tasks.py` | Predicts each element's status per milestone (same rules as `/gdd:specstate`) and writes `tasks.c4` | — | `/gdd:specinit` |
| `check_spec_refs.py` | Every element has spec ids, every id exists, every F-NN is modelled, one status per element, `#extra` has none, no stale task tags | — | `/gdd:specinit` |

## Three architectures, one model

| Architecture | Counterpart | Views |
|--------------|-------------|-------|
| Reference (target) | `spec.md` | `index`, `containers`, per-container views — `#extra` excluded |
| Current (as-is) | `state.md` | `asis` — everything not `#planned`, `#extra` included |
| Proposed (plan) | `tasks/` | `roadmap` — whole system coloured by the milestone that delivers each element; `milestone_m<k>` — the system after each milestone (today `asis` → M1 → … → target); `task_<stem>` — one task's slice |

Tasks never add elements: anything a task needs must already be in `model.c4` (otherwise it's a spec change → `/gdd:specadd`).

Colour = status: **grey dashed = planned**, dashed border = partial, **red = extra** (exists, not in target), kind colour = implemented.

## Gotchas (LikeC4 1.59)

- Deployment views reject `global style` → no status colouring there.
- A dynamic-view step from a parent to its own child is invalid; model calls between siblings.
- `include *` in a deployment view doesn't expand nested nodes — list `host`, `host.*` explicitly.

## CI (GitHub Actions example)

```yaml
  architecture:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with: { node-version: "22" }
      - run: npm ci && npm run check
        working-directory: gdd/architecture
```
