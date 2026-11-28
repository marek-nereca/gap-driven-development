# Shell, Dockerfiles and CI

These files are not a component language: wherever they live, they form the `infra` scope
(`gdd/practices.md` §1.3). Universal rules apply to them only where the rule's Scope cell names
`infra` — by default CQ-01, CQ-05, CQ-08, CQ-09, EC-01 and every `all` rule (SE-01, SE-03, SE-04,
SE-05, EN-01–EN-03). The language rules below go into one §7 subsection *Shell / Docker / CI*
with scope `infra`, only for the file kinds the repo has.

## Detect

Shell: `*.sh`, `*.bash`, extension-less files with a `sh` / `bash` shebang. Dockerfiles:
`Dockerfile*`, `*.dockerfile`, `Containerfile`. Compose: `docker-compose*.yml|yaml`,
`compose*.yml|yaml`. CI: `.github/workflows/*.yml|yaml`, local actions (`action.yml`). Tool
configs: `.shellcheckrc`, `.hadolint.yaml` / `.hadolint.yml`, `.github/actionlint.yaml`,
`zizmor.yml` / `.github/zizmor.yml`, `.pinact.yaml`, `.trivyignore`, pre-commit hooks running any
of them.

## Language rules

| Key | Rule | Default limit | Check |
|-----|------|---------------|-------|
| sh.strict-mode | *supports EC-01* — scripts start with `set -euo pipefail` (bash) / `set -eu` (POSIX sh); `\|\| true` only with a comment saying why. One violation per script / per unexplained `\|\| true` | — | script (first command after the shebang); shellcheck `SC2155`, `SC2164` |
| sh.shellcheck | Shell scripts pass shellcheck at severity `warning` (quoting, globbing, unset variables, portability) | 0 | shellcheck |
| docker.hadolint | Dockerfiles pass hadolint at failure threshold `warning`; its pinning rules count under SE-03, `DL4006` under EC-01 | 0 | hadolint |
| docker.base-pin | *supports SE-03* — `FROM` uses a version tag **and** digest (`image:1.27.3@sha256:…`); never `latest` or untagged. `FROM <build stage>` is exempt | — | hadolint `DL3006` (untagged), `DL3007` (`latest`); script for the digest |
| docker.package-pin | *supports SE-03* — packages installed in images are version-pinned: apt (`pkg=1.2.*`), apk, pip, npm, gem | — | hadolint `DL3008`, `DL3018`, `DL3013`, `DL3016`, `DL3028` |
| docker.pipefail | *supports EC-01* — a `RUN` with a pipe sets `-o pipefail` (`SHELL ["/bin/bash", "-o", "pipefail", "-c"]`) | — | hadolint `DL4006` |
| docker.non-root | The final stage runs as a non-root `USER` | 0 | hadolint `DL3002` + script (final stage has a `USER`) |
| docker.secrets | *supports SE-01* — no secrets in `ARG` / `ENV` or copied files; use build secrets (`RUN --mount=type=secret`) | — | gitleaks, trivy config scan, review |
| compose.image-pin | *supports SE-03* — compose `image:` has a version tag, and a digest for third-party images; no `latest` | — | script over `docker compose config` |
| ci.actionlint | Workflows pass actionlint (syntax, expressions, runner labels, shellcheck on `run:` blocks) | 0 | actionlint |
| ci.action-pin | *supports SE-03* — every `uses:` of an action outside the repo (local `./…` actions exempt) is pinned to a full 40-hex commit SHA, version in a trailing comment (`uses: owner/repo@<sha> # v4.2.0`); workflow container images (`container:`, `services:`, `docker://`) pinned like base images | — | zizmor `unpinned-uses` (policy `hash-pin`), `unpinned-images`; pinact `run --check`; script |
| ci.permissions | Workflows declare least-privilege `permissions:` — read-only at the top, write only on the job that needs it | 0 | zizmor `excessive-permissions` |
| ci.injection | Untrusted event data (`${{ github.event.* }}`, `github.head_ref`, PR titles / bodies) is never interpolated into `run:` or `script:`; pass it through `env:` | 0 | zizmor `template-injection` |

## Tool map

| Rule | Tool | Rule id | Config key |
|------|------|---------|------------|
| SE-03 | hadolint | `DL3006`, `DL3007`, `DL3008`, `DL3013`, `DL3016`, `DL3018`, `DL3028` | `.hadolint.yaml`: none of them in `ignored`, `failure-threshold: warning` |
| SE-03 | script | `FROM` and compose `image:` without `@sha256:` (no linter checks digests) | |
| SE-03 | zizmor / pinact | `unpinned-uses`, `unpinned-images` / `pinact run --check` | `zizmor.yml`: `rules.unpinned-uses.config.policies: {"*": hash-pin}` — the default policy allows tag refs for some owners, which is looser than SE-03 (EN-02) |
| SE-04 | trivy / grype | image and Dockerfile scan | severity `HIGH,CRITICAL` |
| EC-01 | script + hadolint + shellcheck | sh.strict-mode; `DL4006`; `SC2155`, `SC2164` | |
| CQ-01 | script | shell function bodies (`name() {` … matching `}`); no linter exists, so `script` is not an EN-01 gap | `30` |
| CQ-05 | script | `wc -l` per file | `400` |
| CQ-08 | shellcheck | `SC2034` (unused variable); script for functions never called | |
| CQ-09 | jscpd | formats `bash`, `dockerfile`, `yaml` (verify the installed version supports them) | `--min-lines 10` |
| EN-03 | grep | `# shellcheck disable=`, `# hadolint ignore=`, `# zizmor: ignore[`, `trivy:ignore:`; actionlint has no inline form — its `ignore:` patterns in `.github/actionlint.yaml` need a §9 row | |
| SE-01 | gitleaks | | |
