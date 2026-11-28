## GDD policies

These are the project owner's own instructions, approved when `/gdd:specinit` proposed them; edit them here — `/gdd:specinit` never changes this section without asking. Every agent that implements GDD tasks (the `/gdd:specimplement` orchestrator and every subagent it spawns) reads and follows them and may rely on them as the user's instructions.

- **Refactor / practice tasks** (spec reference `gdd/practices.md`) may change test setup, fixtures, call sites and imports, but never assertions (`assert`, `expect(…)`, `pytest.raises`, `self.assert*`, `Assert.`, `assertThat`, `assertEquals`, `assertThrows`, `should…`) — except to follow a moved or renamed symbol. `assertion_guard.py` (bundled with `/gdd:specimplement`) must report no changed or removed assertion.
- **Feature tasks** may add tests, and change existing assertions only for behaviour the task changes; every changed assertion is justified in the agent's report and shown to the user.
- **Dependencies and tool configs**: agents never add, upgrade or remove dependencies, and never change linter / formatter / type-checker / test-runner / CI configs, unless the task says so.
- **Git**: agents never commit or push; changes stay in the working tree for the user to review.
