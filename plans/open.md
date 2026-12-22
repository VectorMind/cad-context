# Open Plans

Plan packets with work still outstanding. See each folder for details.

| Plan | Date | Summary | Status |
| --- | --- | --- | --- |
| [Agent Modelling Improvements](./2026-12/22-agent-improvements/plan.md) | 2026-12-22 | Feature checks, render, reference comparison, fit checks and further agent improvements in one plan. | Draft, under discussion |

Carried forward as a future candidate rather than as an open packet: the
OP-204 escalation from a per-request `cadcon` subprocess to a warm worker.
Regeneration of a B-rep shape now costs 2.3–3.5 s for the bracket and
3.8–6.1 s for the wing loft, nearly all of it process startup and the OCCT
import — the loft itself is ~0.15 s. The cache-barriere handoff measured the
same bottleneck at ~9.6 s for a cold SSR regeneration.
