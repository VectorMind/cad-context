# Test

Status: Passed on 2026-12-19 on `ryzen`.

| Check | Result |
| --- | --- |
| `uv run pytest` | 164 passed, 2 skipped. 13 tests are new. |
| `uv run ruff check .` | Clean |
| `pnpm test`, `pnpm check`, `pnpm build` | 17 passed, no errors, builds |
| `cadcon verify whale-belly` at 0.25 mm | 20 of 20 checks |
| Whale STL at 0.25 mm against the current print file | Identical, SHA-256 `3dc3521b…` |
| Volume from the grid against the mesh | Within 1% at 0.25 and 1.0 mm |
| 3MF with 638,336 triangles | One closed body, same bounds and volume |
| Viewer in headless Chrome | Draft in 5 s, final quality in 186 s. The label follows the model on display. No page errors |

Memory for the whale belly at 0.25 mm was 29.6 GB at first, which failed once on this
32 GB computer. After two changes in the whale's own scripts it is 16.5 GB, with the
same output file.

## Measurements behind the plan

Run on `ryzen`, 2026-12-19, one process, nothing else started by the agent.

| Measurement | Result |
| --- | --- |
| Whale v4 belly at 1.0, 0.5 and 0.25 mm | Closed, one body, at each spacing. Times, triangles and volumes are in the plan. |
| Grid size at 0.25 mm | 49.4 million cells |
| `manifold3d` level set, sphere of 20 mm radius, 1 mm edge | 0.10 s, 188,461 calls, 0.5 µs per call, volume 0.07% off |

Each spacing ran once, so the times are indicative.
