# Practices catalogue

Language-specific input for `gdd/practices.md`. `practices_template.md` stays technology-agnostic;
these files say, per language:

1. **Detect** — files that mark the language / build system, and tool configs to look for.
2. **Language rules** — practices that only make sense in that language. They are adopted into
   `gdd/practices.md` §7 with repo-local `LP-NN` ids (catalogue keys like `py.mutable-default` are
   only for reference). Items marked *supports <ID>* are **not** adopted as LP rules: they add
   their check / rubric to that universal rule's §8 row, so one violation is never counted twice.
   An adopted LP rule gets a Severity per the template header — `blocker` when a violation is a
   correctness / security / concurrency risk (e.g. a mutable default argument), `minor` for
   style (e.g. `pathlib`), `major` otherwise.
3. **Tool map** — how each universal rule (AR / CQ / EC / TC / SE) is checked in that language:
   tool, rule id and config key, plus an EN-03 row with the inline suppression syntaxes to grep.
   Used to fill `gdd/practices.md` §8.

`common.md` lists cross-language tools (duplication, secrets, metrics for many languages,
suppression grep). `shell-docker-ci.md` covers shell scripts, Dockerfiles, compose files and CI
workflows — not a component language but the `infra` scope, adopted as one §7 subsection.

Rules for using the catalogue:
- Prefer tools the repo already uses; propose new tools, never add them unasked.
- A tool rule only counts when its threshold and measurement semantics are no looser than the
  limit in `gdd/practices.md` (EN-02) and it runs on every path of the rule's scope (EN-01). A
  stricter tool is fine — it is noted, not drift.
- Where no tool exists, the check is `script` (small repo script) or `review`.
- Tool names and rule ids change between versions — verify against the installed version
  before writing configs.

Files: `common.md`, `python.md`, `javascript-typescript.md`, `csharp.md`, `java-kotlin.md`, `rust.md`,
`shell-docker-ci.md`.
