# C#

## Detect

`*.sln`, `*.csproj`, `Directory.Build.props`, `*.cs`. Tool configs: `.editorconfig` (analyzer severities),
`Directory.Build.props` (`<Nullable>`, `<AnalysisLevel>`, `<EnforceCodeStyleInBuild>`), SonarAnalyzer
package references, `*.ruleset` / `.globalconfig`, ArchUnitNET / NetArchTest test projects.

## Language rules

| Key | Rule | Default limit | Check |
|-----|------|---------------|-------|
| cs.nullable | *supports EC-07* — Nullable reference types enabled; no `!` null-forgiving in production code | — | `<Nullable>enable</Nullable>`, CS86xx warnings for EC-07 |
| cs.async | *supports EC-05* — Async all the way: no `.Result`, `.Wait()`, `async void` (except event handlers) | — | VSTHRD002, VSTHRD100, S4462 |
| cs.cancellation | *supports EC-04* — `CancellationToken` accepted and forwarded on async I/O | — | CA2016 |
| cs.dispose | *supports AR-07* — `IDisposable` / `IAsyncDisposable` owned and disposed; DI owns service lifetimes | — | CA2000, CA1816, IDISP (IDisposableAnalyzers) |
| cs.di | *supports AR-04* — Constructor injection via the DI container; no `IServiceProvider` resolution outside the composition root | — | review / ArchUnitNET |
| cs.options | *supports AR-05* — Configuration bound once with the Options pattern | — | review |
| cs.records | *supports CQ-11, CQ-12* — DTOs and value objects are `record` / `readonly record struct` | — | review |
| cs.sealed | Classes are `sealed` unless designed for inheritance | 0 | CA1852 |
| cs.exceptions | *supports EC-02* — Specific exception types; domain exceptions mapped by middleware / filters | — | CA1031, review |

## Tool map

| Rule | Tool | Rule id | Config key |
|------|------|---------|------------|
| CQ-01 | SonarAnalyzer | `S138` | `max = 30` (rule parameter) |
| CQ-02 | SonarAnalyzer | `S107` | `max = 5` |
| CQ-03 | SonarAnalyzer | `S134` | `max = 3` |
| CQ-04 | SonarAnalyzer | `S3776` | `threshold = 15` |
| CQ-05 | SonarAnalyzer | `S104` | `maximum = 400` |
| CQ-06 | SonarAnalyzer | `S2223` (non-constant static fields), `S2696` | |
| CQ-08 | Roslyn | `IDE0051`, `IDE0052`, `IDE0060`, `CS0168` | `.editorconfig` severity |
| CQ-09 | jscpd / Sonar duplication | | |
| CQ-10 | SonarAnalyzer | `S109` | |
| CQ-12 | Roslyn | `IDE0044` (readonly fields) | |
| CQ-17 | Roslyn | `CS8509`, `CS8524` (switch expression not exhaustive), `IDE0010`, `IDE0072` (missing cases) | `.editorconfig` severity |
| EC-07 | Roslyn | `<Nullable>enable</Nullable>`, CS86xx warnings; review for sentinel returns | `Directory.Build.props` |
| AR-01, AR-03, AR-08, AR-09 | ArchUnitNET / NetArchTest | layer and dependency rules as tests | test project |
| EC-01 | SonarAnalyzer / Roslyn | `S2486`, `S108`, `CA1031` | |
| TC-01 | SonarAnalyzer on test projects | `S138` | `max = 60` |
| SE-01 | gitleaks | | |
| SE-04 | `dotnet list package --vulnerable` / osv-scanner | | |
| EN-03 | grep | `#pragma warning disable`, `[SuppressMessage(`, `// ReSharper disable`; `<NoWarn>` in project files needs a §9 row | |
