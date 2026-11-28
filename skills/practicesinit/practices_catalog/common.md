# Cross-language tools

Useful when a repo mixes languages, or a language has no native rule for a universal practice.

| Tool | Languages | Covers | Notes |
|------|-----------|--------|-------|
| lizard | C/C++, C#, Java, Kotlin, JS/TS, Python, Rust, Go, Swift, … | CQ-01 length (`-L`), CQ-02 params (`-a`), CQ-04 approx. via cyclomatic (`-C`) | One config for all languages; JSON/CSV output; good fallback |
| jscpd | 150+ languages | CQ-09, TC-02 duplication (`--min-lines`, `--min-tokens`) | Run per scope so test duplication uses TC-02's limit |
| semgrep | most languages | custom AR rules ("routes never execute SQL", "no HTTP errors in domain"), EC-01 patterns | Rules live in the repo (`.semgrep/`); deterministic |
| gitleaks / trufflehog | any | SE-01 secrets in files and history | |
| osv-scanner | most ecosystems | SE-04 known vulnerabilities from lock files | |
| SonarQube / SonarCloud | many | CQ-01..CQ-10, EC-01 | Server-based; use its rule ids in §8 if the org runs it |
| shellcheck, hadolint, actionlint, zizmor / pinact | shell, Dockerfiles, CI workflows | SE-03 pins, EC-01, LP rules for `infra` | See `shell-docker-ci.md` |
| trivy / grype | container images, Dockerfiles | SE-04 for images, misconfigurations | |
| suppression grep (script) | any | EN-03 — inline suppressions without `practice-allow: <ID> <reason>` on the line or the line above | Patterns per language in each tool map's EN-03 row; also `nosemgrep`, `gitleaks:allow` |

## Universal rules that stay `review`

These have no reliable tool in any language; `/gdd:practicestate` judges them with the rubric in the
rule text and must cite file:line evidence:
AR-02 (partly), AR-03 (partly), AR-04, AR-06, AR-07, AR-10, AR-11 (partly), CQ-07, CQ-11, CQ-13, CQ-15, CQ-16, EC-02, EC-03,
EC-04, EC-06, EC-07 (partly: sentinel values), TC-04, TC-05, SE-02.

Rules whose tool map says `script` because no linter exists for that language or file kind (e.g.
CQ-01 for shell) are not EN-01 gaps.

Many AR rules become `arch-test` once the layers are written down: an import / dependency
rule set derived from `gdd/practices.md` §1.1 (and `gdd/architecture/model.c4` for AR-09).
