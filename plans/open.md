# Open Plans

Plan packets with work still outstanding. See each folder for details.

| Plan | Date | Summary | Status |
| --- | --- | --- | --- |
| [Adopt text-to-cad through a project-level tool architecture](./2026-12/23-project-context/plan.md) | 2026-12-23 | Define tool ownership first, then qualify text-to-cad for new solids and inspection with cadcon verification. | Draft for review, implementation on hold |
| [Refactor cad-context Around cad](./2026-12/22-agent-improvements/plan.md) | 2026-12-22 | `cad` creates and shows, `cadcon` accepts and publishes. Live session page, checks against the brief, and a trial before anything is retired. | Strategy accepted, execution on hold |

Carried forward as a future candidate rather than as an open packet: the
OP-204 escalation from a per-request `cadcon` subprocess to a warm worker.
Regeneration of a B-rep shape now costs 2.3–3.5 s for the bracket and
3.8–6.1 s for the wing loft, nearly all of it process startup and the OCCT
import — the loft itself is ~0.15 s. The cache-barriere handoff measured the
same bottleneck at ~9.6 s for a cold SSR regeneration.
