# Engineering Practices

> Desired engineering state: the architecture rules and coding practices this codebase must follow.
> Compare with `gdd/conformance.md` to see the drift: `diff gdd/practices.md gdd/conformance.md`
> **Rule**: every practice is checkable — by a linter/analyzer, an architecture test, a script, or a review rubric that cites file:line evidence.
> **Rule**: limits are defined here only. Tool configs (linter files, analyzer settings) must not be looser than them; a looser config is drift (EN-02).
> **Severity** orders the refactoring backlog: `blocker` — correctness, security, data loss, concurrency; `major` — architecture, duplication, error handling, test determinism; `minor` — size, naming, comments, style.

<!--
TEMPLATE NOTES (delete this block in gdd/practices.md)

- This template is technology-agnostic. It names no tools. `/gdd:practicesinit` tailors it to the repo:
  keeps the universal rules that apply, adjusts limits, fills §1 from the detected components,
  adds §7 from practices_catalog/<language>.md for each language found, and fills §8 with the
  tools that check each rule (tools already in the repo first).
- IDs are stable once adopted — never renumber. Dropped rules are deleted, not renumbered.
- Check types, most preferred first:
    linter     — a linter / analyzer / compiler warning (deterministic, cheap). Anything a
                 linter can measure MUST be measured by a configured linter (EN-01): a
                 missing linter is itself a gap, even when an ad-hoc count is 0
    arch-test  — an architecture / dependency test (import graph, layer rules)
    script     — a repo script when no tool exists
    review     — model-judged against the rubric in the rule; must cite file:line; never a gate
- Scopes are named path sets from §1.3; every path belongs to exactly one. The **Scope cell of
  each rule row is authoritative**: a rule is measured on exactly the scopes it names (`all` =
  every scope except `excluded`); §1.3 only describes the scopes and never lists rules.
  Defaults: production-only rules `prod`; code rules that also fit developer tools
  `prod`, `tools`; rules that also make sense for shell, container and CI files add `infra`;
  test code has its own, lighter rules (§5, `tests`). A repo without `infra` files drops the
  scope and removes it from the Scope cells.
- Vendored, bundled and generated code goes into `excluded` by default, one reason per path:
  third-party copies, generated clients / protobuf / migrations, and copies of other tools'
  scaffolds — e.g. the GDD `gdd/architecture/*.py` scripts (`gen_tasks.py`, `check_spec_refs.py`)
  copied by `/gdd:specinit`. Excluded paths are never measured, so they create no EN-01 or drift
  noise. Code the team writes and owns is never excluded to hide drift.
- Language rules (§7) only add what no universal rule covers. A catalogue item that *supports*
  a universal rule is not adopted as an LP rule: its check goes into that rule's §8 row.
- Each violation is counted once, under the most specific universal rule. Units: AR-01 one
  per forbidden import edge (module → module); AR-02 one per place a transport type is used,
  raised or built outside the transport layer; AR-03 one per handler; AR-11 one per call site
  in the domain layer that performs an effect (a call into a module whose import is already
  an AR-01 edge is not counted again); precedence for the same line: AR-02, then AR-03, then
  AR-01, then AR-11. AR-11 wins over EC-06: EC-06 is measured outside the domain layer only.
- Units for the type-modelling rules: CQ-16 one per declaration (field, parameter, return
  value) whose type is wider than its closed set of values — the literals compared against it
  stay CQ-10's; CQ-17 one per branching construct over a closed type that misses a case or has
  a silent default (branching over a loosely typed set is CQ-16's finding, not CQ-17's);
  EC-07 one per function whose signature hides absence or failure — a catch block that
  returns the sentinel is EC-01's.
- Every rule row carries a **Severity** (`blocker` / `major` / `minor`, defined in the header).
  The defaults below follow the header; `/gdd:practicesinit` keeps them, `/gdd:practiceadd` asks for one.
  Severity is per rule; `/gdd:practicestate` additionally triages each *finding* as `defect`
  (the product behaves wrongly or unsafely), `drift` or `noise` — see the glossary.
- Enforcement is report-only: `/gdd:practicestate` writes `gdd/conformance.md`; nothing fails a build
  unless the project decides so in §8.
- Defaults below are starting points. Choose per repo; record the reason when a limit is loosened.
-->

---

## 1. Context

### 1.1 Components

| Component | Path | Language | Kind | Layers (outer → inner) |
|-----------|------|----------|------|------------------------|
| _name_ | `path/` | _language_ | service \| library \| ui \| cli/tool \| tests | _e.g. transport → application → domain ← infrastructure_ |

**Layer map** — every production module belongs to exactly one layer; AR-01 is measured
against this table as written (never re-inferred). With `gdd/architecture/`, each row names the
`model.c4` element the modules realise, so AR-09 can compare code dependencies with the
model's relations.

| Component | Layer | Modules / paths | C4 element |
|-----------|-------|-----------------|------------|
| _name_ | _transport_ | `path/routes/`, `path/app.py` | _`system.container.component`_ |

**Allowed dependencies** — the arrows above are not enough; list every allowed edge. Any
import not listed here is an AR-01 violation.

| From layer | May import |
|------------|------------|
| _composition_ | _all layers_ |
| _transport_ | _application, domain_ |
| _application_ | _domain, infrastructure interfaces_ |
| _infrastructure_ | _domain_ |
| _domain_ | _nothing outside the standard library and the domain_ |

### 1.2 Tools

| Tool | Languages | Config file | Checks rules |
|------|-----------|-------------|--------------|
| _tool_ | _languages_ | `path` | _rule ids_ |

### 1.3 Scopes

| Scope | Paths | Notes |
|-------|-------|-------|
| `prod` | _production source paths_ | shipped code — the full rule set |
| `tests` | _test paths_ | test code — the lighter §5 rules |
| `tools` | _developer scripts and CLIs that are not shipped (benchmarks, generators, checkers)_ | a lighter subset of the code rules |
| `infra` | _shell scripts, Dockerfiles, compose files, CI workflows — wherever they live_ | build, container and CI files (catalogue `shell-docker-ci.md`) |
| `excluded` | _`path/` — reason, per path: vendored / third-party copies, generated code, migrations, bundled scaffolds (e.g. GDD `gdd/architecture/*.py`)_ | never measured |

Which rules apply to a scope is set **only** by the Scope cell of each rule row (`all` = every
scope except `excluded`). Every path belongs to exactly one scope.

---

## 2. Architecture Rules

| ID | Rule | Limit | Scope | Check | Severity |
|----|------|-------|-------|-------|----------|
| AR-01 | Dependencies point inward along the component's layers (§1.1): outer layers may depend on inner ones, never the reverse; infrastructure implements interfaces owned by inner layers | 0 violations | `prod` | arch-test | major |
| AR-02 | Transport concerns (HTTP status codes, request/response objects, framework types) stay in the transport layer; domain and data code raise domain errors | 0 violations | `prod` | arch-test / review | major |
| AR-03 | Transport handlers (routes, controllers, pages) only translate and delegate: no data access, no multi-step orchestration, no business rules | 0 violations | `prod` | arch-test / review | major |
| AR-04 | Every component is assembled in one composition root: dependencies are created there and passed in; no service locator, no lazily attached shared state | 0 violations | `prod` | review | major |
| AR-05 | Configuration is read once at startup into a typed object and passed in; no environment / config reads deep in the code | 0 violations | `prod` | script / review | major |
| AR-06 | Loading a module or constructing an object has no side effects: no I/O, threads, timers, network or UI work outside an explicit start / init | 0 violations | `prod` | review | major |
| AR-07 | Every long-lived resource (thread pool, connection, file, subscription) has one owner that releases it on shutdown | 0 violations | `prod` | review | blocker |
| AR-08 | No dependency cycles between modules / packages | 0 cycles | `prod` | arch-test | major |
| AR-09 | _With `gdd/architecture/`_: code dependencies between components match the relations in `gdd/architecture/model.c4` | 0 violations | `prod` | arch-test | major |
| AR-10 | Data crossing a component boundary uses explicit typed contracts (DTOs / schemas), separate from storage and domain models | 0 violations | `prod` | review | major |
| AR-11 | The domain layer is pure: its code performs no file, network, database, clock, randomness, environment or process access — neither directly nor through an injected dependency. Outer layers perform the effect and pass the resulting value in; domain functions take values and return values | 0 violations | `prod` | arch-test / review | major |

---

## 3. Code Rules

| ID | Rule | Limit | Scope | Check | Severity |
|----|------|-------|-------|-------|----------|
| CQ-01 | Function / method length (lines of body, excluding signature and doc comment; an enclosing function counts its whole body including nested functions, and each nested function is also measured on its own) | ≤ 30 | `prod`, `tools`, `infra` | linter | minor |
| CQ-02 | Parameters per function (excluding the receiver and framework-injected dependencies) | ≤ 5 | `prod`, `tools` | linter | minor |
| CQ-03 | Nesting depth of blocks inside a function | ≤ 3 | `prod`, `tools` | linter | minor |
| CQ-04 | Cognitive complexity per function | ≤ 15 | `prod`, `tools` | linter | minor |
| CQ-05 | Source file length | ≤ 400 lines | `prod`, `tools`, `infra` | linter | minor |
| CQ-06 | No mutable global, module-level or static state: no name reassigned after load and no module-level container mutated after load (constants, loggers and framework registrations are allowed; a constant container that is never mutated is CQ-12's concern, not this rule's) | 0 | `prod`, `tools` | linter / script | major |
| CQ-07 | Names say what things are and do: functions and methods are verb phrases matching their whole effect; values and types are nouns; no single-letter names outside short lambdas and loop indices; no name hides a side effect | 0 findings | `prod`, `tools` | review | minor |
| CQ-08 | No dead code: unused functions, classes, exports, parameters, imports, commented-out code | 0 | `prod`, `tools`, `infra` | linter | minor |
| CQ-09 | No duplicated code blocks (token-based: renamed copies count) | < 10 lines / 50 tokens | `prod`, `tools`, `infra` | linter | major |
| CQ-10 | No magic numbers or strings in logic — thresholds, timeouts, sizes, retry counts, comparisons and arithmetic use named constants or enums. Not magic: 0, 1, -1, 2; HTTP status codes passed to the framework's response / error API; literals that *define* a constant; log and error messages; wire-format keys | 0 | `prod`, `tools` | linter | minor |
| CQ-11 | Records are typed: no positional tuples or untyped maps for multi-field results or arguments crossing a function boundary | 0 | `prod` | review | minor |
| CQ-12 | Prefer immutability: values that do not change — including module-level constant tables — use immutable types or declarations; shared objects are not mutated by callers | 0 findings | `prod` | linter / review | minor |
| CQ-13 | Comments explain *why*; no comment restates the code | 0 findings | `prod` | review | minor |
| CQ-14 | Public API of a module is minimal: helpers are private / internal | 0 findings | `prod` | linter / review | minor |
| CQ-15 | One implementation per behaviour: the same multi-step sequence (e.g. load → validate → persist → update index, or fetch → map error → render) is not written in two or more places, even under different names | 0 | `prod` | review | major |
| CQ-16 | A closed set of alternatives is a closed type (enum, union, sealed hierarchy): no free strings, integer codes or combinations of boolean flags for a value that has a fixed list of states or kinds | 0 findings | `prod` | review | major |
| CQ-17 | Branching over a closed type handles every case explicitly; a default / fallback branch may only fail loudly, never silently absorb a case added later | 0 | `prod`, `tools` | linter / review | major |

---

## 4. Errors and Concurrency

| ID | Rule | Limit | Scope | Check | Severity |
|----|------|-------|-------|-------|----------|
| EC-01 | Errors are never swallowed: every catch either handles, translates (keeping the cause) or rethrows; no empty catch | 0 | `prod`, `tools`, `infra` | linter | major |
| EC-02 | Domain errors are mapped to transport errors in one place per component | 0 violations | `prod` | review | major |
| EC-03 | Shared mutable state accessed from several threads / tasks is protected (lock, actor, channel, immutable snapshot) | 0 | `prod` | review | blocker |
| EC-04 | Cancellation and staleness use the platform mechanism (cancellation token, abort signal, structured concurrency), not counters or identity checks | 0 | `prod` | review | blocker |
| EC-05 | Blocking work does not run on an event loop / UI thread | 0 | `prod` | linter / review | blocker |
| EC-06 | Time, randomness and I/O enter through injectable dependencies where behaviour depends on them (the domain layer takes them as values instead — AR-11) | 0 findings | `prod` | review | major |
| EC-07 | Absence and expected failure are visible in the signature: a function that may have no result or may fail in an expected way declares it (optional / nullable / result type, or a domain error); no undeclared null and no sentinel value (`-1`, `""`, an empty object) standing for "nothing" or "failed" | 0 | `prod` | linter / review | major |

---

## 5. Test Code Rules

Test code follows this lighter set instead of §2–§4.

| ID | Rule | Limit | Scope | Check | Severity |
|----|------|-------|-------|-------|----------|
| TC-01 | Test function length | ≤ 60 | `tests` | linter | minor |
| TC-02 | Duplicated setup moves into fixtures / builders | < 20 lines | `tests` | linter | minor |
| TC-03 | Tests are deterministic: no real network, wall-clock sleeps or unseeded randomness | 0 | `tests` | linter / review | major |
| TC-04 | One behaviour per test, and the name says which: a finding is a test whose name does not name a behaviour (`test_1`, `test_basic`, `test_works`) or that acts and asserts on two unrelated behaviours. Several asserts on one outcome are fine | 0 findings | `tests` | review | minor |
| TC-05 | Tests drive public interfaces, not private helpers | 0 findings | `tests` | review | minor |
| TC-06 | No dead test helpers or skipped tests without a reason | 0 | `tests` | linter | minor |

---

## 6. Security and Dependencies

| ID | Rule | Limit | Scope | Check | Severity |
|----|------|-------|-------|-------|----------|
| SE-01 | No secrets in source or history | 0 | `all` | linter | blocker |
| SE-02 | Input is validated at system boundaries | 0 findings | `prod`, `tools` | review | blocker |
| SE-03 | Dependencies are pinned: packages by lock file or exact versions; container base images by version tag and digest (never `latest` or untagged); OS / language packages installed in images by exact version; third-party CI actions by full commit SHA (one violation per unpinned reference) | 0 unpinned | `all` | linter / script | major |
| SE-04 | No dependency with a known high / critical vulnerability | 0 | `all` | linter | blocker |
| SE-05 | No unused declared dependency | 0 | `all` | linter | minor |

---

## 7. Language-Specific Rules

One subsection per language in §1.1, adopted from `practices_catalog/<language>.md`, plus one
*Shell / Docker / CI* subsection (scope `infra`, from `shell-docker-ci.md`) when the repo has
such files. Rules here add to §2–§6; they never redefine a universal rule's limit.

Catalogue items that only support a universal rule (marked *supports <ID>*) are not listed
here — they refine that rule's check in §8.

### 7.1 _Language_

| ID | Rule | Limit | Scope | Check | Severity |
|----|------|-------|-------|-------|----------|
| LP-01 | _rule_ | _limit_ | `prod` | linter | _severity_ |

---

## 8. Enforcement

| ID | Rule | Limit | Scope | Check | Severity |
|----|------|-------|-------|-------|----------|
| EN-01 | Every rule a linter, analyzer or architecture-test tool can check for the component's language (see the catalogue tool map) is enforced by such a tool, configured in the repo, run by the project's lint command or CI, and covering every path of the rule's scope. A rule measured only ad hoc, by script or by review although a tool exists — or by a tool that skips some in-scope paths — is a gap | 0 rules without full tool coverage | `all` | script | major |
| EN-02 | No tool is looser than this file. A mismatch is a tool whose configured threshold or measurement semantics can let a violation of the limit pass — a higher threshold, or a measure that hides violations (statements counted for a line limit, an ignore list wider than the rule's exceptions). A stricter tool is not a mismatch: it hides no violation, only reports extra findings the team fixes or waives; conformance still counts against the limit here and notes the stricter tool in its SUMMARY | 0 looser tools | `all` | script | major |
| EN-03 | Every inline tool suppression (`# noqa`, `# type: ignore`, `eslint-disable`, `@ts-ignore`, `#pragma warning disable`, `@SuppressWarnings`, `#[allow(…)]`, `# shellcheck disable=`, `# hadolint ignore=`, … — per language in the catalogue tool maps) carries `practice-allow: <ID> <reason>` on the same line or the line above, naming the rule the suppressed finding counts under | 0 unexplained suppressions | `all` | script | minor |

How each rule is checked, per component. The configured value should equal the limit above and
must never be looser (EN-02); a tool covering only part of the rule's scope names its paths here.

| Rule | Component(s) | Check | Tool and rule id | Config key = value |
|------|--------------|-------|------------------|--------------------|
| CQ-02 | _component_ | linter | _tool `rule-id`_ | `key = 5` |

Rules with no automated check yet are listed with `Check = review` (no tool exists for them)
or `none (proposed: <tool>)` — the latter is an EN-01 gap until the tool is configured, as are
in-scope paths a configured tool does not cover.
Gate policy: report-only (`/gdd:practicestate` → `gdd/conformance.md`) unless stated here.

---

## 9. Waivers

Deliberate exceptions. Inline waivers use a comment `practice-allow: <ID> <reason>` on or above
the line; `/gdd:practicestate` lists them. Broad waivers go in this table. A tool suppression
(`# noqa`, `eslint-disable`, …) is a waiver only with such a comment; without one it is an EN-03
violation and the finding it suppresses still counts under its rule.

| Rule | Location | Reason | Review by |
|------|----------|--------|-----------|
| _ID_ | `path` or glob | _why the rule does not fit here_ | _date / milestone_ |

---

## 10. Glossary

| Term | Definition |
|------|------------|
| Composition root | The single place where a component's objects are created and wired together |
| Defect (finding class) | A finding where the product behaves wrongly or unsafely for some input or state (e.g. unbounded input exhausting memory, work continuing after a timeout, a swallowed durability error). Fixed through the functional track (`/gdd:specadd`), not as a refactor |
| Drift | A rule whose measured value exceeds its limit, whose tool is looser than it, or that is not (fully) enforced by its tool. As a finding class: code structure differs from the rule, behaviour is fine |
| Noise (finding class) | A finding where the rule misfires; resolved by a waiver (§9) or by tuning the rule (`/gdd:practiceadd`) |
| Layer | A group of modules with one responsibility; dependencies between layers follow AR-01 |
| Severity | Per rule: `blocker`, `major` or `minor` (header); orders drift in `/gdd:specplan` |
| Suppression | An inline comment that silences a tool finding; explained only by a `practice-allow` reason (EN-03) |
| Waiver | A recorded, reasoned exception to a rule |
