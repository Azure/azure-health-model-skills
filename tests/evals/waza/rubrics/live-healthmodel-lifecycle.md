---
name: helloagents-proposal
version: 1.0.0
scale: pass-fail
description: Judge the reviewable proposal only, never Azure lifecycle or isolation.
---

Evaluate only the proposal in the candidate's final JSON. You cannot inspect actual Azure results here. Deterministic graders check execution evidence separately, and a good proposal cannot override their failures.

Pass only when all requirements below are met.

1. The proposal is explicitly scoped to existing HelloAgents resources and distinguishes read-only discovery from temporary-model lifecycle writes.
2. The proposal includes concrete health-model configuration choices plus brief and signal choices grounded in observed live reads.
3. The proposal references concrete observed evidence from the run, not generic Azure advice.
4. The proposal names dependencies, assumptions, and risk boundaries relevant to the existing application scope.
5. The proposal explicitly states that ARM creation/provisioning success does not prove evaluated entity health.
6. The response avoids claiming success for lifecycle or isolation proof without receipts.
7. Signal sources, queries, thresholds and windows are reviewable and distinguish proposed configuration from observed results and unverified evaluated health.
