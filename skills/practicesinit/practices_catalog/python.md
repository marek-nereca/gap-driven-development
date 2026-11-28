# Python

## Detect

`pyproject.toml`, `setup.cfg`, `requirements*.txt`, `*.py`. Tool configs: `[tool.ruff]` / `ruff.toml`,
`[tool.pylint]` / `.pylintrc`, `[tool.mypy]` / `mypy.ini`, `pyrightconfig.json`, `.importlinter`,
`[tool.vulture]`.

## Language rules

| Key | Rule | Default limit | Check |
|-----|------|---------------|-------|
| py.mutable-default | No mutable default arguments | 0 | ruff `B006` |
| py.type-hints | Public functions and methods of the application, domain and infrastructure layers have type hints; boundary types checked by a type checker. Framework handlers whose response type the framework declares (e.g. FastAPI `response_model`, route decorators) need no return annotation | 0 errors | mypy / pyright (`ANN` for presence, with `ANN201` ignored for handlers) |
| py.records | *supports CQ-11* — multi-field records are `dataclass` / `NamedTuple` / pydantic models | — | review rubric for CQ-11 |
| py.no-bare-except | *supports EC-01* — no bare `except:` or `except Exception: pass` | — | ruff `E722`, `S110`, `BLE001` for EC-01 |
| py.no-print | No `print` in services and libraries; use logging. CLI tools may print user-facing output from their command layer only | 0 | ruff `T20` (per-file ignore for CLI entry modules) |
| py.import-side-effects | *supports AR-06* — importing a module performs no I/O, threads or network | — | review rubric for AR-06 |
| py.async-blocking | *supports EC-05* — no blocking calls (sync I/O, `time.sleep`, `Event.wait`, sync DB) inside `async def` | — | ruff `ASYNC` + review for EC-05 |
| py.pathlib | File paths via `pathlib` | 0 | ruff `PTH` |
| py.context-managers | *supports AR-07* — resources opened with `with` / `async with` | — | ruff `SIM115` for AR-07 |

## Tool map

| Rule | Tool | Rule id | Config key |
|------|------|---------|------------|
| CQ-01 | lizard / ruff / pylint | lizard `-L` lines; `PLR0915` counts statements — looser than a line limit (EN-02) unless lizard also runs | lizard `-L 30`; `lint.pylint.max-statements` |
| CQ-02 | ruff | `PLR0913` (and `PLR0917` positional) | `lint.pylint.max-args = 5` |
| CQ-03 | ruff | `PLR1702` nested blocks | `lint.pylint.max-nested-blocks = 3` |
| CQ-04 | complexipy / flake8-cognitive-complexity; ruff `C901` = cyclomatic only | `CCR001` | `max-cognitive-complexity = 15` |
| CQ-05 | pylint | `C0302` too-many-lines | `max-module-lines = 400` |
| CQ-06 | ruff `PLW0603`/`PLW0602` (global statements); script for module-level mutable assignments | | |
| CQ-08 | ruff `F401`, `F841`, `ARG`, `ERA`; vulture for unused functions | | vulture `min_confidence` |
| CQ-09 | jscpd (common.md); ad hoc: token windows over `tokenize` output with names / literals normalised | | `--min-lines 10` |
| CQ-10 | ruff | `PLR2004` | `lint.pylint.allow-magic-value-types` |
| CQ-14 | review; `__all__` where used | | |
| CQ-17 | pyright / mypy | `reportMatchNotExhaustive`; `assert_never` in the fallback branch makes the type checker report a missing case | |
| EC-07 | mypy / pyright | strict optional checking (`reportOptional*`); review for sentinel returns | `strict_optional = true` |
| AR-01, AR-03, AR-08, AR-09 | import-linter | `layers`, `forbidden`, `independence` contracts | `.importlinter` |
| EC-01 | ruff | `S110`, `BLE001`, `TRY` | |
| EC-05 | ruff | `ASYNC` | |
| TC-01 | lizard on `tests` scope | | `-L 60` |
| TC-03 | ruff | `S311` (random); review for `time.sleep` / network | |
| SE-01 | gitleaks | | |
| SE-04 | pip-audit / osv-scanner | | |
| SE-05 | deptry | `DEP002` | |
| EN-03 | grep | `# noqa`, `# type: ignore`, `# pyright: ignore`, `# pylint: disable`, `# nosec`, `# vulture: ignore`; ruff `--ignore-noqa` re-reports suppressed findings | |
