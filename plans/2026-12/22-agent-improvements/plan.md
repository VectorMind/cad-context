# Plan: Refactor cad-context Around cad

Date: 2026-12-22
Status: Strategy accepted by the maintainer on 2026-12-23. OP-006 is still open.
**On hold: execution starts only when the maintainer says so.** Until then, no code,
`AGENTS.md` or project changes; only this plan is edited.

`cad` is the command of [text-to-cad](https://github.com/earthtojake/text-to-cad).
The comparison behind this plan is in [survey.md](survey.md).

## Problem

`cad-context` and `cad` overlap in modelling, export and preview. `cad` also offers
what agents miss here: pictures, sections, overlap and manufacturing checks, fast
rebuilds, and a page that updates while the agent works. Building these again would
be duplicate work.

`cad-context` has things not found in `cad`: a project catalog, Drive publication,
source recovery, dated print releases, independent volume references and export
round trips. Both lack a ready-made check against the brief and a comparison with an
older model.

## Resolution

`cad` creates and shows. `cadcon` accepts, records and publishes. Old parts of
`cad-context` stay until a side by side test shows that they are redundant.

| ID | Work | Result | Status |
| --- | --- | --- | --- |
| W-1 | Shared build123d version | Not needed: each tool keeps its own environment | Dropped |
| W-8 | Discoverable guidance for agents | Any agent finds what `cad` can do, without MCP or a plugin | Documents and errors checked |
| W-2 | `cad` as the modelling loop | Agents create, look and correct with `cad` | Tested on Linux |
| W-3 | Live session page | The maintainer watches the agent model and sees its pictures | Building blocks tested |
| W-4 | `cadcon inspect` and expectations | `verify` checks holes and sizes from the brief | Listing holes tested |
| W-5 | `cadcon compare` | Differences from a reference STEP | Tested, needs a time limit |
| W-6 | Side by side trial | Evidence for each keep or retire decision | Not started |
| W-7 | Retire redundant parts | A smaller `cad-context` | After W-6 |

| ID | Decision | Proposal | Confidence | Status |
| --- | --- | --- | --- | --- |
| OP-001 | How `cad` is installed | `uv tool install`, pinned, outside our lock file | High | Accepted |
| OP-002 | Custom renderer, overlap check, warm worker | Do not build | High | Accepted |
| OP-003 | Live view for the maintainer | `cad`'s browser page first, then a page in our Astro app if needed | Medium | Accepted |
| OP-004 | Where a model lives | `build(params)` generator plus a thin `cad` script | High | Accepted |
| OP-005 | Where expectations live | `project.yaml`, beside the generator | Medium | Accepted |
| OP-006 | Slow comparisons | Exact first, mesh after a time limit | Medium | Open |
| OP-007 | How agents learn `cad` | Its own documents, pinned with the program, linked from `AGENTS.md` | High | Accepted |

## Goal

An agent models a part with `cad` while the maintainer watches in the browser. The
result is accepted only when `cadcon verify` passes against the brief, and is then
published as today. `cad-context` holds only what `cad` does not already do.

## Non-goals

- a second renderer, viewer engine, overlap checker or build server;
- a copy or fork of `text-to-cad`, or its Python code imported by our core;
- moving published projects before the trial is finished.

## The loop

| Step | Tool | Output |
| --- | --- | --- |
| 1. Write expectations from the brief | `project.yaml` | Holes, sizes, solids |
| 2. Create or change the model | `cad run` | Live model |
| 3. Look and correct | `cad model snapshot`, `inspect`, `interference`, `dfm` | Pictures and findings |
| 4. Accept | `cadcon verify` | Measured pass or fail |
| 5. Publish or release | `cadcon project publish`, `project release` | Drive and print files |

### Which tool for which task

Planned text for `AGENTS.md`, kept here until execution starts:

| The agent wants to | Use |
| --- | --- |
| Write down what the brief requires | `project.yaml` |
| Create or change a solid model | `cad run` |
| Create or change a grid model, such as the whale | `cadcon generate` |
| Look, measure, check overlaps | `cad` |
| Decide whether it is finished | `cadcon verify` |
| Publish or prepare a print | `cadcon project` |

1. **One source.** The shape lives in one build123d function, used by both tools.
2. **One direction.** Brief, `cad`, `cadcon verify`, publish. A failed check goes back to
   `cad`.
3. **One judge.** A picture or a passing `cad` check never means finished. Only
   `cadcon verify` on the current code does.
4. **During the comparison,** `cadcon generate` is for existing projects, for grid models
   and for the comparison itself. New solid models start in `cad`.

## W-1: Shared build123d version (dropped)

The maintainer dropped this step. `cad` runs models in its own environment, so our lock
file does not need to match. After the trial, modelling either moves to `cad` or stays
here, and we can then update freely. During the trial the two tools use different
build123d versions, so check that first if a comparison shows a small difference.

## W-8: Discoverable guidance for agents

The interface is Python files and shell commands. An agent rarely writes JSON, and never
the server's internal messages. MCP is not used: `cad` offers its MCP tools to the Codex
app alone.

| Layer | What the agent reads | When |
| --- | --- | --- |
| 1. Our rules | A short section in `AGENTS.md` | Always |
| 2. How to model | `skills/cad/SKILL.md`, 15 KB, about 4,000 tokens | When modelling |
| 3. One topic | A file in `skills/cad/references/`, 3 to 29 KB each | When the task needs it |
| 4. Exact options | `cad --help`, `cad step snapshot --help` | Before a new command |
| 5. Correction | The error message | After a mistake |

Checked on 0.11.30:

- Errors teach. `snap` gave "did you mean 'snapshot'?", and a wrong key in the JSON for a
  section gave "display.clip has no offset; it takes at, axis, enabled, ...".
- The few JSON inputs are optional: display settings, poses and stress studies. The study
  file has its own reference with examples. No JSON Schema file was found.
- The documents are not in the installed package. They are in the repository, and the
  tag `v0.11.30` matches the program. Fetching only `skills/` took 0.5 s and 2 MB.

Work:

1. Pin one version in `config/artifacts.yaml`. `cadcon fetch cad-docs` puts `skills/` of
   that tag in the ignored `.tools/text-to-cad/`. This needs a new source kind.
2. Add a section to `AGENTS.md`, close to this:

```md
## Modelling with cad

- Before modelling, read `.tools/text-to-cad/skills/cad/SKILL.md`. Open its references
  only when the task needs them. If the folder is missing, run `cadcon fetch cad-docs`.
- Run `cad server start` first. Use `cad <type> <operation> --help` for exact options.
- Write model code in `build(params)`. The `cad` script only imports it, at the top of
  the file, and returns its result.
- After each run, look at a snapshot and measure what the brief asks for.
- Exit code 0 is a pass. Any other code is not, including 3, "not checked".
- Do not run `cad update`, `cad plugin install` or `uv tool install --force cad`, even
  if the skill suggests it. The version is pinned.
- `cad` creates. `cadcon verify` accepts. Say "finished" only after `verify` passes.
- Never write a viewer link with its token to a file, log or commit.
```

3. Test it: a fresh agent with only this repository and a brief must build, look at and
   verify a part without further help. Fix the section where it gets stuck.

## W-2: `cad` as the modelling loop

- Keep the generator as plain build123d in `build(params)`. A small script imports it
  and returns the shape from a `@model` function. The bracket and wing ran this way
  unchanged. `cad`'s own guide recommends the same split: a plain helper with arguments,
  and a `@model` function without any.
- Import the generator at the **top** of that script. Imported inside the model
  function, edits were ignored and the old shape returned without an error. A test
  must edit a generator and see the new volume.
- Our loader gives project modules their own namespace. Check that `cad` notices edits
  through it; this was tested only with a plain import.
- `cadcon info` reports the `cad` version. If it is absent, modelling with `cadcon`
  still works and `cad` steps are reported as degraded.
- Set `CAD_TELEMETRY=0`, since usage reporting is on by default.
- Do not run `cad`'s one-line installer, which adds its plugin to every agent app.

## W-3: Live session page

Three views with different purposes:

| View | For | Source | State |
| --- | --- | --- | --- |
| Agent pictures | The agent, to correct itself | `cad model snapshot` | Many, temporary |
| Live session | The maintainer, to watch and steer | Current model | Changing, not accepted |
| Project page | Anyone, to see and download | Published GLB | Verified and stable |

**Ready today: `cad`'s browser page.** Its local server provides it, and each run prints
the address. With the page open, a
hole was changed from 8 to 24 mm. The rebuild took 0.2 s and the page followed about
0.3 s later, without a reload. The maintainer can also pick a face, draw on the model
or write a note there, then copy it as a prompt for the agent.

![The same open page before and after the agent changed the hole](live-view.png)

**Later, only if needed: `/live/<generator>` in the Astro app.**

- the current model, in the existing three.js viewer, reloaded after each run;
- a time line of the pictures the agent looked at, each with its short note;
- the state of the checks: not run, failed with the reason, or passed;
- a clear "work in progress" label, and a button that opens `cad`'s page.

How it works:

1. `cadcon live <generator>` runs the `cad` script, exports a GLB, and writes a
   session record in `.cache/projects/<project-id>/live/<generator>/`.
2. `cadcon look <generator> --note "checking the rear holes"` takes the agent's
   picture and adds it to the record.
3. The page reads that record through a confined Astro route and refreshes on change.

A GLB export of the small test part took 0.5 s and a snapshot 3.4 s. The 3D view
should therefore update first, and the picture follow when ready.

Limits:

- `cad`'s page cannot be placed inside ours. It refuses other sites' frames, and the
  test confirmed this. Do not work around it; link to it.
- The agent's camera is not the maintainer's. Pictures show what the agent saw, not
  what the maintainer is looking at.
- The address contains an access token. Never write it to logs, Drive or Git.
- Session files are cache. Only `project publish` changes the project page.

## W-4: `cadcon inspect` and expectations

List solids, validity, volume, bounds, and each hole with diameter, axis and position.
`verify` compares them with expectations taken from the brief before modelling.

Format illustration only:

```yaml
expect:
  solids: 1
  bounds: [80, 60, 50]
  holes:
    - {diameter: 8, axis: z, at: [20, 39]}
```

- Evidence: with one bracket hole moved by 12 mm, volume and bounds were identical and
  the `cad step inspect` summary did not change. The hole list showed y = 27, not 39.
- It reads STEP files too, so it can judge work from either tool.
- A boss is also a cylinder, so test on which side the material lies. Merge split
  faces. Grid models have no exact holes and get only the general checks.
- An expectation copied from the model instead of the brief proves nothing.

Why it matters: in a [published test](https://arxiv.org/abs/2611.10063), requiring
measurements before "done" cut false claims from 14.1% to 3.2% of attempts.

## W-5: `cadcon compare`

Subtract the model and a reference STEP from each other, in both directions, and
report missing and extra material with its position.

| Case | Missing | Extra | Time |
| --- | --- | --- | --- |
| Bracket against its own STEP | 0 | 0 | 0.02 s |
| One hole moved | 301.6 mm³ | 301.6 mm³ | 0.01 s |
| Wing against an identical wing | 0 | 0 | **40 s** |

Curved faces that coincide are slow, so the command needs a time limit and a mesh
fallback, and must say which method it used. W-6 uses it to compare both tools.

## W-6: Comparison strategy

Three short steps, only the critical questions. Each must pass before the next starts.

| Step | Question | Cost |
| --- | --- | --- |
| A. Same model | Is the shape right, and never an old one? | One session, no modelling agent |
| B. Same brief | Does an agent work better with it? | 6 runs, 10 minutes at most each |
| C. Real part | Does it hold up in real use? | One part that is needed anyway |

**Old side:** `cad-context` at commit `ead3f12`. **New side:** `cad` 0.11.30 with the
guidance of W-8, accepted by `cadcon`. Both run on the maintainer's Windows PC, and
versions do not change during the comparison.

### Step A: Same model

First test the judge: `inspect` and `compare` must pass the correct bracket and reject one
with a moved hole and one with a 9 mm hole. Then build the bracket, one animal-puzzle
piece and the NFC reader's lid from the same source with both sides.

| Check | Pass |
| --- | --- |
| STEP against STEP | Difference below 0.001% of the volume, or explained |
| 3MF | Closed, and opens in the slicer without repair |
| Edit one size, rebuild five times | Always the new shape |

The sides use different build123d versions. Check that first if a small difference
appears.

### Step B: Same brief

One brief: a small box with a screwed lid. It has exact outer sizes, four holes that must
line up, and a stated gap between lid and box. It tests size, position and fit at once.

- Three runs per side, alternating, each in a new session and an empty folder.
- Same agent, model, settings and brief, with the same sentence: measure before saying it
  is finished.
- Stop at 10 minutes. Whatever STEP file exists then is judged; none counts as not
  correct.
- The expected measurements are approved before the first run and never shown to the agent.
- Prepare everything first: `cad` installed, its first download done, its server running.

Record: correct or not, false "finished" claims, minutes, tokens.

### Step C: One real part

Model one needed part with the new loop while watching the live page, then verify,
publish and print it. The maintainer notes whether watching helped and whether it fits.

### How the result decides

| Result | Decision |
| --- | --- |
| Step A fails, or `cad` does not run on Windows | Stop. Keep `cad-context`, use `cad` at most for pictures |
| `cad` has at least 2 fewer correct runs of 3 | Keep modelling in `cad-context`, use `cad` to look and check |
| Same, or 1 run apart | Go to step C and let real use decide |
| `cad` has at least 2 more correct runs of 3 | Go to step C, expecting to choose `cad` |

- Three runs show only large differences. If the result is unclear and matters, add three
  runs per side with the same brief.
- If `cad` makes more false "finished" claims, fix the guidance and repeat step B first.
- Choosing `cad` for new models retires nothing by itself. Each part follows W-7.

Record all runs in `test.md`, including results that favour `cad-context`.

## Grid models after the plan

Grid models such as the NFC whale stay in `cad-context` for good. `cad`'s own
distance-field tool has no Windows build, and `@model` needs a build123d shape, which a
grid mesh is not. `cadcon` therefore remains a modelling tool for grids only.

| Step | Command |
| --- | --- |
| Build | `cadcon --project nfc-whale generate whale-belly` |
| Watch live | `cad viewer <path to whale-belly.stl>` |
| Picture for the agent | `cad stl snapshot <file> out.png` |
| Print check | `cad stl dfm <file> --process printing --technology fdm` |
| Accept | `cadcon --project nfc-whale verify whale-belly` |
| Publish, release | `cadcon project publish`, `cadcon project release` |

Tested on Linux with a free-form mesh of 81,920 triangles: the open page followed the
rewritten STL file after 2 s, and the print check ran. On a mesh `cad` cannot measure
holes, list faces or check overlaps, and there is no STEP file.

Addition to the task table for agents: **smooth or organic shape on a grid: `cadcon
generate`. Everything else: `cad run`.**

### `cadcon` when the plan is complete

| Group | Commands |
| --- | --- |
| Accept | `verify`, `inspect` (new), `compare` (new) |
| Projects | `project ...`, `generators`, `schema`, `paths` |
| Build | `generate`: grid and 2D models. Solids too, unless step A lets their writers retire |
| Setup | `info`, `fetch`, `clean` |
| Web app | `web`: gallery and downloads |
| May go | `demo` |

## W-7: Keep or retire

| Part | Now | Retire only if |
| --- | --- | --- |
| Catalog, publication, recovery, releases, gallery | Keep | Not planned |
| `verify`, analytic references | Keep, extend with W-4 | Not planned |
| Grid models, `generate` for them | Keep | Not planned |
| 2D: SVG, DXF, JSON | Keep | A separate comparison is made |
| STEP, STL, GLB, 3MF writers | Keep during the trial | `cad`'s files pass every check of step A |
| Parameter workbench in the web app | Keep during the trial | The live page and `cad`'s parameters cover its use |
| Airfoil page | Keep | The maintainer no longer uses it |
| OpenSCAD path | Keep | No project uses it |

Retire one part per commit, after its replacement has been used on a real project.
Each removal must be possible to revert alone.

## Decisions and open points

Accepted on 2026-12-23: OP-003, OP-004, OP-005 and OP-007. The options are kept as the
record of what was considered.

**OP-003 Live view for the maintainer** (accepted: `cad`'s browser page first)

- *New page in our Astro app, fed by exports:* fits our projects and shows the agent's pictures and the
  checks. We maintain one page.
- *Only `cad`'s browser page:* nothing to build. No agent pictures, notes or check results.
- *`cad`'s page inside ours:* refused by its security rules.

Start with `cad`'s page alone. Build ours only if the pictures and checks are missed.

**OP-004 Where a model lives** (accepted: generator plus thin script)

- *Generator plus thin script:* works in both tools, easy to leave. Two files.
- *Pure `cad` model:* simplest for `cad`, but ties every model to it.

**OP-005 Where expectations live** (accepted: `project.yaml`)

- *`project.yaml`:* visible and reviewable. Positions that depend on parameters need a
  rule, or apply to the default parameters only.
- *Python function:* follows parameters, but may repeat the model's own mistake.

**OP-006 Slow comparisons** (open, decide in phase 2)

- *Exact, then mesh after a limit:* precise when possible, always finishes.
- *Mesh only:* uniform, but hides small differences.

**OP-007 How agents learn `cad`** (accepted: pinned documents linked from `AGENTS.md`)

- *Pinned documents linked from `AGENTS.md`:* works with any agent, matches the program,
  affects this repository only. We maintain a short section and a fetch step.
- *Their plugin:* nothing to maintain, but it is installed per app, can apply outside
  this repository, and updates on its own.
- *Only `--help`:* always correct, but lacks the modelling advice.
- *MCP:* not available to most agents, and narrower than the command.

## Phases

The phases below start only after the maintainer lifts the hold.

1. **Windows proof.** Install `cad`, take a picture, open the live page, remove `cad`.
   Stop here if this fails.
2. **W-4 and W-5**, then step A of the comparison.
3. **W-8** and **W-2**, so that agents can use `cad`.
4. **W-6** steps B and C. The maintainer decides what to retire.
5. **W-3** Astro live page, only if the maintainer misses the agent's pictures or the
   check results after step C.
6. **W-7**, one part at a time, with specifications, `README.md` and `AGENTS.md`
   updated in the same commit.

## Risks

- **A young project.** `cad` is 0.x and changes often. Pin the version, and run the W-6
  checks again before each upgrade.
- **Stale models.** Covered by the test in W-2 and by `verify` in our own process.
- **Watching replaces checking.** A live view looks convincing. Only `verify` accepts.
- **Two ways to do one thing during the trial.** Keep it short, with the rule above.
- **Windows.** All tests here ran on Linux. The maintainer's PC runs unsigned binaries,
  so Smart App Control is not an obstacle.

## Exit criteria

- One real part has gone from brief to print release through the new loop, on Windows.
- `verify` fails for the bracket with a moved hole, and passes for the correct one.
- Every row of the W-7 table has a recorded decision with evidence.
- Pytest, Ruff and the web app checks pass after each removal.
- A fresh agent completes a part using only the repository's guidance.
- With `cad` uninstalled, `cadcon` can still verify and publish existing projects.
