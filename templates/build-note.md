# Build note — `<key>` `<what was built>` · `<date>`

> Written by the builder when the artifact is handed over (`method/build-method.md` §7). It
> goes next to the artifact or into the pull request description. It is not a review: it
> says what shaped the work and what still needs judging, so the reviewer starts from the
> decisions instead of rediscovering them.

- **Artifact:** `<design file + frame keys | branch / PR | spec path>`
- **Brief:** `<path to the design brief, or "inline below">`
- **Medium / platform:** `<…>`
- **Opened before building:** `<shipped screens · components · references · the source of a port>`

## Rules applied

- Lens pack: `<01, 04, 05, 07, …>`
- Project rows followed: `<archetype · decision>, …`
- Catalog IDs walked (handoff-bound builds): `<IDs or sections>`

## Conflicts and resolutions

<!-- Every conflict between two rules, and how the precedence order in SKILL.md resolved it. -->

| Conflict | Resolution | Precedence step |
|---|---|---|
| | | |

## Deviations from `warning` rules

<!-- Each with its reason; the review reads these as `context`, not `debt`. -->

| Rule | Deviation | Reason |
|---|---|---|
| | | |

## States delivered

<!-- The state matrix from the brief, marked delivered / missing. Any missing required state
     blocks the handoff. -->

| Screen / component | Required states | Delivered | Missing |
|---|---|---|---|
| | | | |

Stress set rendered: `<which of: longest string · unbreakable string · zero items · 320 px ·
200 % zoom · RTL>`; not rendered: `<…>`.

## Pre-flight self-check

- Blur: `<one zone of highest contrast? which>`
- Grayscale: `<hierarchy survives? what was adjusted>`
- Route: 1 `<…>` → 2 `<…>` → 3 `<…>`
- Every `blocking` constraint satisfied: `<yes | list what is not, and why the handoff waits>`
- Reference compared section by section: `<n/a | the frame, and what still differs>`
- Copies of changed elements updated: `<n/a | where, and what was checked next to them>`
- Hand-built where the library has it: `<nothing | what, and why>`

## Open decisions (owner's call)

- `<decision-needed row followed: which way, why (neighbours)>`
- `<direction choice: A / B, what each optimises, builder's hypothesis>`

## Needs review

<!-- What the builder could not check, so silence is not mistaken for a pass. -->

- Not checkable in this medium: `<runtime | keyboard | screen reader | network | motion | real content>`
- Lenses not loaded: `<…>`

## Rule-candidates for `design-decisions.md`

<!-- Project-specific choices made during the build. Proposed only; the owner writes the log. -->

| Proposed decision | Why | Reference (this artifact) |
|---|---|---|
| | | |

## Next step

Review in review mode — input: `<design file | branch | staging URL>`, lenses:
`<pack>`, purpose: `<check against the style | handoff gate>`.
