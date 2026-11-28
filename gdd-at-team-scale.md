# Gap-Driven Development at Team Scale: From Epic to Committed Spec

Gap-Driven Development describes what happens once a feature is part of `spec.md`: the loop of generating tasks from the diff, implementing them, regenerating `state.md`, and closing the gap. That is the inner loop, and it assumes someone has already decided what the desired final state should be.

But how does a new requirement become part of `spec.md` in the first place? Who decides, and when? And how does that fit with the way the rest of the organization plans work — initiatives, epics, the Later/Next/Now horizons, and Jira as the strategic source of truth? This is the outer loop. It connects the continuous roadmap to the repository's spec so that the gap-driven workflow has something to chew on. Without it, `/gdd:specadd` is a slash command without a process. With it, the spec becomes the natural endpoint of every committed epic, and `state.md` becomes the operational truth about where each commitment stands.

## The inversion, again

The inner loop inverts how implementation work is tracked: stop stacking deltas, maintain a description of the final state, let the diff against the code surface the work.

Planning needs a different inversion. An epic in Jira is a delta — it describes what should change about the product. That framing is correct for shaping. It lets the team estimate, identify risks, and reason about scope. But the moment the team commits to delivering the epic, the framing has to flip. The epic stops being "what we will change" and becomes the *new* description of how the system must behave. The delta gets absorbed into the spec, and the spec is what the team builds against from then on.

`/gdd:specadd` is the operator that performs this flip. It is invoked once per epic, at the moment of commitment.

## Where the horizons land in the spec

The Roadmap Model has three horizons, each expressing a level of confidence rather than a delivery state. The gap-driven workflow operates only against `spec.md`, which represents committed reality. The horizons sit upstream.

In **Later (Discovery)** the epic is an opportunity. The Product Owner articulates a business outcome, sketches scope, names assumptions and risks. The epic is not yet specified in detail and is deliberately not in `spec.md`. Putting opportunities into the spec would defeat the point of having a single source of truth for committed work — the diff would balloon with things nobody has agreed to build.

In **Next (Shaping)** the epic gets the bulk of its specification. Design sessions, ADRs, scope definition with explicit out-of-scope, acceptance criteria, the first slice of stories. The output is *Definition of Ready for Commitment*. The shaping work is not throwaway: the artifact it produces will become the substance of the `spec.md` update once the epic crosses into Now.

In **Now (Delivery)** the Engineering Manager pulls the epic into delivery, and `/gdd:specadd` runs. The epic's specification — the same prose that supported Ready for Commitment — is merged into `spec.md`, replacing or extending the relevant sections. From this point on the epic ceases to exist as a separate planning artifact for the developer. It lives as part of the spec, and its remaining work surfaces as gaps in `state.md`.

The mental model is straightforward. An epic in Later or Next is a *proposed amendment* to `spec.md`. The amendment becomes part of the document only when the team commits to it. Once amended, the document is what you build against.

## The hand-off

`/gdd:specadd` is the only place where the outer loop and the inner loop meet. Before that point, the gap-driven workflow does not see the epic — it is invisible to `/gdd:specnext`, to `/gdd:specplan`, to `state.md`. After that point, the epic disappears as a discrete planning unit and is represented entirely by the gap it opens in the codebase.

This has a useful consequence. An epic in Next can be reshaped, reprioritized, or dropped without disturbing the spec. Shaping happens *outside* the committed system. Only `/gdd:specadd` is irreversible in the same sense that any spec edit is irreversible — once it lands, the gap-driven loop starts surfacing the implications.

It also means the Jira epic and `spec.md` are not two parallel records of the same thing. They are two records of *different* things. The epic captures intent, shaping, and lifecycle through the horizons. The spec captures the committed final state. The hand-off is a one-way translation, and once it has happened, the developer-facing source of truth is the spec, not the ticket.

## Batching and release cadence

Epics are rarely solo. A team typically commits to several in a planning cycle, and several `/gdd:specadd` operations can land in `spec.md` together. When they do, treat the bundle as a version. The gap that opens after a batched `/gdd:specadd` describes everything that must ship for that version to be considered done.

This composes naturally with the three-month Now horizon. Each Next-to-Now pull corresponds to one or more `/gdd:specadd` operations. The team works the resulting gap until `state.md` matches `spec.md` for the affected sections, then releases. The next batch of commitments opens the next gap. That is the cadence.

What this does *not* permit is editing the spec speculatively to cover work the team has not committed to. A pending epic in Next is not in the spec, even if everyone is fairly sure it will land. Until the commitment gate has been crossed, the spec describes only what has been committed.

## Refinement vs. amendment

`/gdd:specadd` is the gate for *amending* the spec — adding new behaviour the team has committed to. It is not the only way `spec.md` legitimately changes. During implementation, an engineer (or the implementing agent) will often find that a section of the spec is correct but underspecified — the desired behaviour is right, but the prose leaves enough latitude that the implementation could legitimately go several ways. That is a sign the spec needs *refinement*, not *amendment*. Sharpening "the system should rate-limit requests" into "the system should rate-limit requests to N per minute per API key, returning 429 on excess" does not add commitment; it makes precise a commitment already made. Refinement of this kind belongs in `spec.md` directly, made as the implementation reveals the need, and is part of the work — not a violation of the gate.

The line between refinement and amendment is occasionally a judgement call. A useful test: would a stakeholder reviewing the change in Now consider it a scope addition? If yes, it is an amendment and belongs upstream in shaping. If no — if the new prose only sharpens what was already promised — it is refinement and lands in the spec directly. When in doubt, raise it; quiet scope creep through "refinements" is one of the easier ways to erode the commitment gate.

Architectural decisions are a different category and do not belong in `spec.md` at all. The spec is technology-agnostic by intent, in the same way the epic that produced it was technology-agnostic. *How* the behaviour is realized — which library, which queue, which storage engine, which module boundary — lives in ADRs or a separate `architecture.md` referenced from the spec. This keeps the spec stable across implementation changes: replacing a queueing technology should not require touching the description of what the system does. It also keeps the gap-driven loop focused on the right diff. The diff between `spec.md` and `state.md` answers "does the system do what it should?"; the diff between an ADR and the codebase answers "is it built the way we decided?" — related but distinct questions, best kept on separate axes.

## What's hard about this

Two coordination problems appear at team scale that do not exist in solo use.

The first is conflicting amendments. Two epics in Next may both propose changes to the same area of `spec.md`. In solo use you simply edit the file. In a team, one person may be shaping epic A and another epic B, both targeting the same release. The shaping artifacts need to be coherent before `/gdd:specadd` runs. The simplest discipline is to resolve conflicts during shaping — make the proposed spec edits explicit in the epic, review them as part of Ready for Commitment, and reconcile overlaps before either epic enters Now. The cost of getting this wrong is a `spec.md` that contradicts itself, which the gap-driven loop will then dutifully implement.

The second is keeping refinement from drifting into amendment. The previous section drew the line: sharpening already-committed behaviour is fine; adding new behaviour belongs upstream in shaping. The hazard is that in the heat of implementation, the line gets fuzzy. A "small clarification" can quietly extend scope; a "bug fix to the spec" can be a stakeholder request that should have entered through Later. The Roadmap Model's anti-patterns apply here too: starting execution before commitment, overloading Now, treating Later as a parking lot for things you are already building. The discipline is the same — when a spec edit feels load-bearing, route it through the horizons.

## What changes for the team

For the **Product Owner**, shaping in Next now has a concrete artifact as its endpoint. The epic must produce a spec amendment — text that can be merged into `spec.md`. That tightens the Ready for Commitment definition: it is not enough to have a clear outcome and unambiguous acceptance criteria; shaping must produce the actual prose that will become part of the document. The benefit is that this prose is then reused, not re-derived, when the team begins implementation.

For the **Engineering Manager**, the commitment gate becomes a literal merge. Pulling an epic into Now means running `/gdd:specadd`. The EM's role as gate-keeper on what enters Now is mechanically enforced — there is no way for delivery to start against an epic whose amendment has not landed in the spec.

For the **team**, the inner loop is unchanged. The gap-driven workflow continues to operate against `spec.md` and `state.md`. What changes is the source of new gaps: gaps no longer appear because "a feature got added"; they appear because an epic has been formally committed to. "What should we work on next?" becomes a conversation about which gap to close, not which ticket to pick up. Refinement of already-committed sections of the spec — sharpening prose to better guide the implementing agent, capturing edge cases as they surface — is expected during delivery and lands directly in `spec.md`. Architectural choices made along the way belong in ADRs alongside the spec, not inside it.

For **stakeholders outside the team**, the visibility model from the Roadmap Model still holds. Initiatives carry strategic intent, epics carry capability work and horizon information, and the Continuous Roadmap shows where things sit. The spec is an internal artifact and does not change what leadership sees. It changes what the team builds against once a commitment is made.

## Where to find it

The Gap-Driven Development methodology and its skills are at [github.com/marek-nereca/gap-driven-development](https://github.com/marek-nereca/gap-driven-development). The original Gap-Driven Development article is [in the same repository](blog-gap-driven-development.md).

The two pieces are meant to be load-bearing in both directions. The Roadmap Model handles intent, prioritization, and commitment. Gap-driven development handles execution and reconciliation. `/gdd:specadd` is the seam that joins them.
