# Java / Kotlin

## Detect

`pom.xml`, `build.gradle(.kts)`, `settings.gradle(.kts)`, `*.java`, `*.kt`. Tool configs:
`checkstyle.xml`, PMD ruleset, SpotBugs / Error Prone setup, `detekt.yml`, `.editorconfig` (ktlint),
ArchUnit test classes.

## Language rules

| Key | Rule | Default limit | Check |
|-----|------|---------------|-------|
| jvm.constructor-injection | *supports AR-04* — Constructor injection only; no field injection (`@Autowired` / `@Inject` on fields) | — | ArchUnit `NO_CLASSES_SHOULD_USE_FIELD_INJECTION` |
| jvm.immutable-values | *supports CQ-11, CQ-12* — Value objects are `record` (Java) / `data class` with `val` (Kotlin) | — | review |
| jvm.optional | `Optional` only as a return type, never a field or parameter | 0 | review / Sonar `S3553` |
| kt.no-bang-bang | No `!!` in production code | 0 | detekt `UnsafeCallOnNullableType` |
| kt.structured-concurrency | *supports AR-07, EC-04* — No `GlobalScope`; coroutines run in an owned scope | — | detekt `GlobalCoroutineUsage` |
| kt.sealed-results | Expected failures are sealed result types, not exceptions | 0 findings | review |
| jvm.no-static-mutable | *supports CQ-06* — No mutable `static` fields / top-level `var` | — | Sonar `S2696` / detekt `TopLevelPropertyNaming` + review |
| jvm.resources | *supports AR-07* — try-with-resources / `use {}` for closeables | — | PMD `CloseResource`, detekt |

## Tool map

| Rule | Java tool / rule | Kotlin tool / rule | Config |
|------|------------------|--------------------|--------|
| CQ-01 | Checkstyle `MethodLength` | detekt `LongMethod` | `max = 30` / `threshold: 30` |
| CQ-02 | Checkstyle `ParameterNumber` | detekt `LongParameterList` | `max = 5` / `functionThreshold: 5` |
| CQ-03 | Checkstyle `NestedIfDepth`, `NestedForDepth` | detekt `NestedBlockDepth` | `3` |
| CQ-04 | PMD `CognitiveComplexity` | detekt `CognitiveComplexMethod` | `15` |
| CQ-05 | Checkstyle `FileLength` | detekt `LargeClass` (approx.) | `400` |
| CQ-08 | PMD `UnusedPrivateMethod`, `UnusedLocalVariable` | detekt `UnusedPrivateMember`, `UnusedParameter` | |
| CQ-09 | PMD CPD | jscpd / CPD | `minimumTokens` |
| CQ-10 | Checkstyle `MagicNumber` | detekt `MagicNumber` | |
| CQ-17 | compiler (switch expressions over sealed types / enums); Error Prone `MissingCasesInEnumSwitch` | compiler (`when` over sealed types / enums); detekt `ElseCaseInsteadOfExhaustiveWhen` | |
| EC-07 | NullAway / JSpecify annotations; review for sentinel returns | compiler null-safety; review for sentinel returns | |
| AR-01, AR-03, AR-08, AR-09 | ArchUnit `layeredArchitecture()`, `slices().should().beFreeOfCycles()` | ArchUnit / Konsist | test class |
| EC-01 | PMD `EmptyCatchBlock`, Error Prone | detekt `SwallowedException`, `EmptyCatchBlock` | |
| TC-01 | Checkstyle on test sources | detekt test overrides | `60` |
| SE-04 | OWASP dependency-check / osv-scanner | same | |
| EN-03 | grep `@SuppressWarnings`, `// NOPMD`, `CHECKSTYLE:OFF`, `@SuppressFBWarnings` | grep `@Suppress(`, `@file:Suppress` | |
