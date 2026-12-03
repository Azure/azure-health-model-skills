# Question graph for health-model planning

Use this as an internal dependency graph before writing the flat
`request_for_answers.json` file. Do not create a fourth planning deliverable
unless the caller explicitly requests the graph.

## Node chain

Choose the workload class first. Architecture flavor is optional. Select known
resource types, then name the outcome. A scenario is a separate hypothesis:

`outcome -> flow -> decision -> planning question`

`scenario candidate -> flow -> component -> resource -> signal/evidence -> decision`

Each node has one stable ID and a typed source basis. A resource combination
creates a scenario hypothesis. It does not prove that the resources form a
user flow, that traffic crosses them, or that a fallback works. An outcome may
suggest a scenario but never requires it. Follow only branches compatible with
the selected workload and resource types.

## Evidence states

Reader and measurement records must preserve one of:

| State | Meaning |
|---|---|
| `observed` | The scoped read or query returned the named evidence |
| `absent` | A complete read established that the expected item is absent |
| `denied` | Access was refused |
| `unsupported` | The resource type or operation does not support the lookup |
| `unknown` | Evidence is incomplete, stale, empty, or not yet available |

Never convert denied, unsupported, incomplete, or Unknown into absence. Record
the read scope, query time, source timestamp, identity, and limitations.

## Planning-question metadata

Keep these fields outside the serialized request question:

- `decisionKey`: semantic identity built from subject, role, decision
  attribute, scope, applicability, and answer domain.
- `dependsOn`: hard prerequisite node IDs.
- `suppressedByAbsentEvidence`: optional evidence IDs for which a complete
  `absent` result makes the question inapplicable.
- `resolutionChannel`: `inventory`, `reader`, `measurement`, `assumption`, or
  `user`.
- `answerState`: `unanswered`, `answered`, `unknown`, or `declined`.
- `answerValue`: a typed value required only for an answered question.
- `proposalMode`: `none`, `prefill`, or `assumption`.
- `priorityFactors`: decision impact, downstream gain, uncertainty, and
  answer burden, each from 1 to 5.

## Resolution order

For each gap:

1. Reuse a compatible explicit answer.
2. Resolve discoverable facts through inventory, configuration, code, or a
   complete Reader lookup.
3. Measure current signal usability without turning the measurement into a
   business commitment.
4. Apply a visible and reversible technical assumption.
5. Ask the user only for an unresolved, material decision.

## Frontier

A question is ready when all hard prerequisites have a compatible answer,
direct evidence, or an authorized assumption branch. Only independent
questions from the ready frontier enter one round.

Reader evidence satisfies a prerequisite only when its result is `observed` or
complete `absent`. `denied`, `unsupported`, and `unknown` leave the
prerequisite unsatisfied. Equivalent question nodes share one decision state:
an answered, unknown, declined, or assumption-covered equivalent suppresses
the whole semantic decision for this scope.
Merge equivalent in-scope questions by unioning prerequisites and absence
suppressors. Reject conflicting answer domains, proposals, or answers.

Rank dependency-ready questions lexicographically:

1. Mandatory scope, access, consent, or safety gate.
2. Decision impact.
3. Distinct downstream decisions removed or unlocked.
4. Evidence uncertainty.
5. Lowest answer burden.
6. Stable question ID.

The human plan shows at most three ready questions. The request file retains
the complete applicable backlog in this order.

## Suppression and stopping

Suppress, but do not silently resolve:

- answered questions;
- exact prior decisions with unchanged scope and semantics;
- questions whose gap is closed by complete compatible evidence;
- questions made inapplicable by an earlier decision;
- safe technical assumptions;
- equivalent duplicate questions;
- `unknown` or `declined` answers in the current scope.

Stop adding questions when no ready, nonduplicate, user-owned question can
change a feasible plan. Continue planning with visible assumptions.

## Scenario candidates

At minimum, test these combinations when their resource types are present:

- synchronous request: entry point, compute, authoritative state, and optional
  cache;
- regional continuity: global entry, regional compute, and potentially
  replicated state;
- API and queue: intake, broker, consumer, and completion;
- data ingestion: source or pipeline and a named business-data destination;
- batch and finite work: trigger, finite execution, deadline, and output;
- managed AI: caller, model, retrieval or state, and accepted answer policy.

Ask the disconfirming question before thresholds. For example, a cache beside a
web app could be derived data, session state, a queue-like buffer, or a system
of record.

## Signal and alert boundaries

For a critical flow, pair an idle-sensitive failure or latency signal with
evidence that still emits during quiet periods. A zero-safe failure count can
show no failures, but it cannot prove a healthy idle resource.

Model Unknown separately. Do not rely on `WorstOf` plus
`ignoreUnknown: false` to degrade a parent. An alert belongs to an entity and a
state transition, not to one signal. Resolve impact and rollup first, then
alert placement, states, severity, recipient, and existing-rule disposition.

## Contract boundary

The graph template matches the playground's graph-only metadata. The request
schema remains the output contract. When a planner consumes the graph:

- copy only `id`, `gap_refs`, `question`, `rationale`, and `widget` into each
  serialized request question;
- validate the request with `request_for_answers.schema.json`;
- validate a persisted graph separately with `question_graph.schema.json`;
- apply runtime checks for cross-field constraints JSON Schema cannot express,
  including option membership, numeric bounds, resource scope and equivalent
  decision conflicts;
- keep graph widgets identical to the selected widget branch in the request
  schema, and require the same fields and value types in graph and runtime
  parsers;
- never serialize graph ratings or local prototype feedback.
