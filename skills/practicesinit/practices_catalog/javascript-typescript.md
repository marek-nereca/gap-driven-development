# JavaScript / TypeScript

## Detect

`package.json`, `tsconfig.json`, `*.js`, `*.mjs`, `*.ts`, `*.tsx`. Tool configs: `eslint.config.*` /
`.eslintrc*`, `tsconfig.json` (`strict`), `.dependency-cruiser.*`, `knip.json`, `biome.json`.

## Language rules

| Key | Rule | Default limit | Check |
|-----|------|---------------|-------|
| js.modules | ES modules only; no globals on `window` / implicit globals | 0 | ESLint `no-implicit-globals`, `no-restricted-globals` |
| js.no-top-level-effects | *supports AR-04, AR-06* — modules export functions / classes; DOM lookups, listeners and fetches start from an explicit `init` called by one entry module per page | — | review rubric for AR-06 |
| js.abort | *supports EC-04* — superseded requests are cancelled with `AbortController`; no error or result of a superseded request is shown | — | review rubric for EC-04 |
| js.const | `const` by default, no `var` | 0 | ESLint `prefer-const`, `no-var` |
| js.strict-ts | TypeScript `strict: true`; no `any` in production code | 0 | `tsc --noEmit`, `@typescript-eslint/no-explicit-any` |
| js.async | Every promise is awaited or explicitly handled | 0 | `@typescript-eslint/no-floating-promises` (TS) / review (JS) |
| js.dom-builders | *supports CQ-09, CQ-15* — repeated DOM construction and API calls live in shared modules, not copied per page | — | jscpd + review for CQ-15 |
| js.eqeq | Strict equality | 0 | ESLint `eqeqeq` |

## Ad-hoc measurement

Without ESLint, parse with an installed JS parser (`acorn`, `esprima`, `typescript`) through `node`; regex / brace matching is a last resort and must be reported as low confidence.

## Tool map

| Rule | Tool | Rule id | Config key |
|------|------|---------|------------|
| CQ-01 | ESLint | `max-lines-per-function` | `{ max: 30, skipBlankLines: true, skipComments: true }` |
| CQ-02 | ESLint | `max-params` | `{ max: 5 }` |
| CQ-03 | ESLint | `max-depth` | `{ max: 3 }` |
| CQ-04 | eslint-plugin-sonarjs | `sonarjs/cognitive-complexity` | `15` |
| CQ-05 | ESLint | `max-lines` | `{ max: 400 }` |
| CQ-06 | ESLint (partial) | `no-implicit-globals`; script / review for module-level `let` state | |
| CQ-08 | ESLint `no-unused-vars`; knip for unused files and exports | | |
| CQ-09 | jscpd | | `--min-lines 10` |
| CQ-10 | ESLint | `no-magic-numbers` | `ignore: [0, 1, -1]` |
| CQ-17 | typescript-eslint (TS) / review (JS) | `@typescript-eslint/switch-exhaustiveness-check` | |
| EC-07 | tsc (TS) / review (JS) | `strictNullChecks` (part of `strict`); review for sentinel returns | `tsconfig.json` |
| AR-01, AR-08, AR-09 | dependency-cruiser | `forbidden` rules, `no-circular` | `.dependency-cruiser.cjs` |
| EC-01 | ESLint | `no-empty`, `sonarjs/no-ignored-exceptions` | |
| TC-01 | ESLint override for `tests` | `max-lines-per-function` | `60` |
| TC-03 | review (`setTimeout` waits, real network) | | |
| SE-01 | gitleaks | | |
| SE-04 | `npm audit` / osv-scanner | | |
| SE-05 | knip / depcheck | | |
| EN-03 | grep | `eslint-disable` (all forms), `@ts-ignore`, `@ts-expect-error`, `@ts-nocheck`, `biome-ignore`, `knip-ignore`; `eslint --no-inline-config` re-reports suppressed findings | |
