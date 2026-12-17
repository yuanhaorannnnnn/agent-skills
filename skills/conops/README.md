# conops: review-ready technical design documents

`conops` turns an agreed problem, its constraints, and available implementation
evidence into a design document (`md | html | both`, default `md`) for product, development, and test
review. It answers **how the change works and why that choice is acceptable**;
it is a technical design document, not a PRD or a feature announcement.

The complete execution contract is [`SKILL.md`](SKILL.md). This README is a
short guide to the reasoning shape and the handoff boundary.

`conops` owns the technical-design content workflow; `breach` owns general HTML
presentation. They compose by responsibility rather than split content topics.
Invoke `conops` only when the task calls for a technical design, regardless of
`md | html | both`. A test report or discussion does not invoke `conops` merely
because it is presented as HTML.

## The design spine

Keep the document readable as one chain:

```text
constraints → decision → mechanism → trade-offs → verification
```

- **Constraints** state the user-visible goal, compatibility limits, existing
  interfaces, excluded scope, and evidence gaps. Mark unresolved parameters as
  open questions instead of inventing defaults.
- **Decision** states the selected behavior and the alternatives rejected. A
  review should be able to approve or reject this sentence directly.
- **Mechanism** maps the decision to flow, data, interfaces, core logic, and
  concrete code locations. Include units, defaults, states, and failure
  behavior where they are part of the contract.
- **Trade-offs** name the cost, risk, or limitation introduced by the choice
  and the mitigation or follow-up boundary. Do not turn a limitation into a
  performance or product claim without evidence.
- **Verification** turns the decision into review points, layered tests, and
  acceptance criteria. Separate static checks, offline measurements, and real
  runtime evidence.

## A compact review-ready example

The following is a shape example, not a claim about an existing product:

```text
Constraint: Existing clients consume one timestamped frame type; the first
release must preserve that contract and must not add a second transport.

Decision: Add the new measurement as an optional field on the existing frame;
when unavailable, retain the current field value and expose an explicit state.

Mechanism: Validate configuration at startup, populate the field in the frame
assembly path, propagate the state through serialization, and keep old clients
validating the unchanged required fields.

Trade-off: One frame carries more conditional data, so payload size and the
unavailable state need explicit limits and compatibility tests.

Verification: Check schema compatibility, startup rejection of invalid input,
field/state behavior for available and unavailable data, and a runtime frame
sequence with timestamps and units.
```

The real document should replace this shape with observed paths, exact field
names, measured values, and evidence-backed acceptance criteria.

## Suggested document flow

Use the adaptable content checklist from [`SKILL.md`](SKILL.md), while keeping each
section decision-oriented:

1. State the problem and the one-sentence decision.
2. Make included and excluded scope explicit; exclusions should be at least as
   concrete as inclusions.
3. Describe user-visible behavior before internal architecture.
4. Show the flow and data model, then explain the core logic and failure paths.
5. Give product and test reviewers choices and test cases, not assignments.
6. End with acceptance criteria, risks, code navigation, current status, and a
   checkbox decision record.

Keep the design in the development repository, alongside related work.
A prepared document still awaits review. The shared output boundary is
documented in [`canon-output-contract.md`](../../references/canon-output-contract.md).

## Evidence and scope boundary

Conversation decisions and the current task contract establish intent. Existing
code and referenced files establish implementation facts. Runtime commands and
measurements establish runtime facts. Keep those categories distinguishable;
absence of a measurement is not a passing result. Use the CARLA-specific
constraints only when that domain applies, from
[`carla-sensor-design.md`](references/carla-sensor-design.md).

Run the bundled quality gate against the finished document:

```bash
python3 skills/conops/scripts/quality_gate.py <path-to-design-doc.md-or-index.html>
```

The legacy-named gate is a structure lint only: readable, nonempty, non-placeholder body. It does not require fixed headings, balance scope counts, or ban words. Its pass is not design approval. Semantic review owns factual accuracy, trade-offs, evidence strength, and executable acceptance. For empirical or calibration designs, read the shared `../../references/research-admission.md` before proposing a fit.

Before implementation, two optional pre-implementation checks are available: [`references/grill-me.md`](references/grill-me.md) for in-context decision-tree questioning with the user, and [`references/blind-review.md`](references/blind-review.md) for context-isolated read-only subagent review (zero-context comprehension paraphrase + codebase implementation-readiness audit). Run a blind review when the user requests it or accepts a proposal to review a significant cross-module design or complex interface. Route unresolved architectural disputes to `warroom`.

## Boundary with `breach`

`conops` owns facts, scope, architecture, acceptance criteria, and review
decisions. Output format is a delivery choice:

- `md` (default): save, check, and deliver Markdown.
- `html`: approve the content contract, then call `breach` General page mode;
  check and deliver HTML directly. No Markdown file or extra Markdown delivery
  is required. A natural-language HTML-only request selects this mode.
- `both`: Markdown is the maintenance source; HTML derives from the same
  approved prose. Check both artifacts and regenerate HTML after prose changes.

Hand approved prose, target project, output path, and content mode to
[`breach`](../breach/README.md). `breach` owns layout, visual integration,
rendering, and provenance; it must not rewrite the approved technical conclusion
or make static HTML stand in for runtime evidence.

HTML retains the selected content, using semantic headings and lists. The lint reads static HTML text;
it ignores head metadata, scripts, styles, and comments, and does not execute
JavaScript or compute CSS visibility. Breach visual checks remain required.
Keep both formats together unless the project or caller specifies separate locations.
