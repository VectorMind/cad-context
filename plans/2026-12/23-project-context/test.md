# Tool architecture and text-to-cad adoption checks

23 December 2026 · Planning review only · [Plan](plan.md)

## Document review

Reviewed against the [concept](../22-agent-improvements/concept.md) and repository baseline `4955637`. The concept is internally consistent. Tool selection belongs to the maintainer, while agents decide which questions need answering. The new plan keeps those responsibilities separate.

| Review | Expected | Finding |
| --- | --- | --- |
| Scope | Every agreed responsibility has an owner | A1 defines routing, A2 proves native adoption, B covers storage, C covers verification, D covers private views and release evidence |
| Current contracts | Identify differences before implementing | The CLI-only artifact rule, download-only provisioning language and older workspace output guidance need alignment in A1 |
| Project examples | Exercise different geometry and revision relationships | The puzzle manifest declares separate pieces. The whale manifest identifies a v4 belly for a printed v1 top |
| Verification reuse | Identify gaps in current checks | A generator rebuild can validate exports. Existing source hashing skips Markdown, so a change to a requirement there needs separate tracking |
| Adoption boundary | Separate project ownership from tool selection | The maintainer selected text-to-cad for new solids. Existing generators retain ownership. The earlier packet remains untouched. |

## Acceptance cases for implementation

All cases below are unrun. Use temporary source copies, cache and publication roots. Do not write to real Drive destinations or create real print releases. Use synthetic material in shared fixtures.

| Case | Exercise | Expected result |
| --- | --- | --- |
| A1 | Give a fresh agent one operation and input type, then remove the selected tool | One documented route. The agent reports the missing capability and can continue unrelated checks without installation |
| A1a | Classify a new solid, an existing puzzle generator, a grid and a 2D profile. Propose a second route for an occupied operation | Each resolves to one owner. The competing proposal stays outside agent guidance until the maintainer assigns a distinct scope or replacement |
| A2a | On provisioned Windows, build a new lid with native cad. Edit a helper to move a mounting hole while retaining overall dimensions | No agent installation. The live view, section and fresh STEP agree with the new coordinates. A stale export fails the check |
| A2b | Run interference, motion and manufacturing checks with paired good and defective fixtures | Known overlap, out-of-range motion and process-specific defect are identified. Record unsupported cases explicitly |
| A2c | Supply actual STEP and 3MF outputs to cadcon, then substitute stale or damaged files | Current files pass applicable measurements and package checks. Invalid files fail without rebuilding a parallel generator |
| A2d | Stage the reviewed lid as a temporary release. Repeat a legacy solid and a grid build with cad unavailable | Staged digests match the reviewed files. Existing generators remain usable. New cad operations report unavailable without switching providers |
| B1 | Bind the same ID under two host layouts, including a nested source folder | The same project and destination resolve from either checkout. Shared records contain no host paths |
| B2 | Try two candidate roots, then disconnect Drive, then remove local source and cache | Ambiguity is explicit. Local editing remains possible without Drive. A published view works alone with portable references |
| C1 | Combine a photo, an estimate and a conflicting measured value | The discrepancy is visible. An unscaled photo cannot establish an exact clearance |
| C2 | Change only an acceptance limit so a previously passing measurement fails. Then change only a gallery caption | The verdict changes without requiring fresh geometry. The caption leaves the geometric verdict intact |
| C3 | Use a grid belly and an existing printed top. Supply no physical result, then add a fit observation | Mesh checks remain distinct from physical fit. The observation identifies its tested pair and does not apply to a new belly |
| C4 | Load a legacy project without criteria, then a check that cannot run | Export results remain available. Neither case reports full requirements coverage |
| D1 | Substitute a valid earlier puzzle piece while retaining the approved preview | The changed set is identified. The preview cannot confer fit approval on the replacement |
| D2 | Change a staged print file after review. Retry with the correct set and attempt to overwrite a dated release | Mismatch detected before publication. Correct files match the recorded digests. Existing releases remain intact |
| D3 | Browse without a modelling server, clear cache and inspect published data | Working and published states remain distinguishable. Public output receives no private metadata. No automatic public deployment |

## Commands for the implementation record

Run in a maintainer-provisioned checkout with isolated fixtures. Record versions, commands, observed results and residual gaps here. Record the qualified cad version, exact native commands, fixture values, observations and export hashes for A2. The commands below are existing cadcon and web entry points. Add the new case-specific tests as their interfaces settle.

```sh
uv run cadcon --no-project info
uv run cadcon project list
uv run pytest tests/test_project_catalog.py tests/test_publication.py tests/test_three_mf.py
uv run pytest
uv run ruff check .
pnpm --dir webapp check
pnpm --dir webapp test
pnpm --dir webapp build
```

No runtime, browser, physical or installation tests were performed for this planning change.
