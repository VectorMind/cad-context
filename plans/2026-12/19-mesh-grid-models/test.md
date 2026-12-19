# Test

Status: No implementation yet. These are the measurements behind the plan.

Run on `ryzen`, 2026-12-19, one process, nothing else started by the agent.

| Measurement | Result |
| --- | --- |
| Whale v4 belly at 1.0, 0.5 and 0.25 mm | Closed, one body, at each spacing. Times, triangles and volumes are in the plan. |
| Grid size at 0.25 mm | 49.4 million cells |
| `manifold3d` level set, sphere of 20 mm radius, 1 mm edge | 0.10 s, 188,461 calls, 0.5 µs per call, volume 0.07% off |

Each spacing ran once, so the times are indicative.
