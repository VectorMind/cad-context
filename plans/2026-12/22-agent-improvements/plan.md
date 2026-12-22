# Plan: Agent Modelling Improvements

Date: 2026-12-22
Status: Draft, under discussion. Not approved, nothing implemented.

One plan for several improvements. Each has an ID, can be accepted, changed or
dropped alone, and is implemented as its own phase. New ideas go to
[Ideas to add](#ideas-to-add) first.

The comparison with `text-to-cad` behind several choices is in [survey.md](survey.md).

## Problem

An agent can build and measure a model with `cadcon`, but it cannot list its
features, see it, compare it with a reference, or check that pieces fit together.

The proof has a gap that measurements alone do not close. In a test, one base hole
of the bracket was moved by 12 mm. Volume and bounds stayed identical
(48,713.628 mm³, 80 x 60 x 50 mm), and those are what `verify` compares.

## Resolution

| ID | Improvement | What it gives | Size | Feasibility | Status |
| --- | --- | --- | --- | --- | --- |
| IMP-6 | `cadcon inspect` and expectations | Measured holes and sizes, checked against the brief | Small | Listing holes tested, rest open | Proposed, first |
| IMP-8 | Update build123d from 0.11.1 to 0.13 | The same version as text-to-cad, so models run in both | Small | Tested on Linux, Windows open | Proposed |
| IMP-7 | Optional companion tool: text-to-cad's `cad` | Pictures, overlap and manufacturing checks without building them | Small | Tested on Linux, Windows open | Proposed |
| IMP-1 | `cadcon render` | A picture of the model the agent can open | Small | Tested two ways | Proposed, through IMP-7 |
| IMP-2 | `cadcon compare` | Missing and extra material against a reference STEP | Small | Tested, needs a time limit | Proposed |
| IMP-3 | Fit check between pieces | Overlap volume and smallest gap | Medium | Geometry tested, declaration open | Proposed, overlaps through IMP-7 |
| IMP-4 | Warm worker | Faster repeated builds | Medium | Their server tested with our builders | On hold until IMP-7 is used |
| IMP-5 | Benchmarks | An outside score, plus tokens and attempts | Small | Public benchmark accepts build123d | Candidate |

| ID | Decision | Proposal | Confidence | Status |
| --- | --- | --- | --- | --- |
| OP-001 | Renderer | `cad` snapshot; own numpy renderer only as a fallback | Medium | Open |
| OP-002 | Default picture | One 960 px sheet: front, right, top, iso | Medium | Open |
| OP-003 | Section cuts | `manifold3d` plane trim | High | Open |
| OP-004 | Slow comparisons | Exact first, mesh comparison after a time limit | Medium | Open |
| OP-005 | Where a fit is declared | In the project's `project.yaml` | Medium | Open |
| OP-006 | Effect on `verify` | Render never. Declared fits and expectations: yes | Medium | Open |
| OP-007 | Where expectations live | In `project.yaml`, beside the generator | Medium | Open |
| OP-008 | Relation to text-to-cad | Optional companion tool over files, not a backend | High | Open |

## Goal

After changing a model, an agent can check it against the brief, see it, measure
how it differs from a reference and check that its pieces fit, using documented `cadcon` commands on
Windows and Linux, without a browser or GPU.

## Scope

In scope: commands, their result files, tests, `AGENTS.md` guidance and the
affected specifications.

Non-goals:

- embedding Partdown, the language of Claude 3D Builds, or its kernel: no public
  licence was found;
- stress tests in the core: a large dependency whose results mislead without good
  loads and materials. Export STEP to a dedicated tool;
- photorealism, animation, dimensioned drawings, or a second preview app.

## What public benchmarks show

Read on 2026-12-22, partly through summaries. Check details before relying on them.

| Benchmark | Input and output | Scored by |
| --- | --- | --- |
| [BenchCAD](https://github.com/BenchCAD/BenchCAD-main) | Pictures or edits to CadQuery code | Overlap with a reference solid |
| [CADGenBench](https://github.com/huggingface/cadgenbench) | Drawing or STEP edit to STEP, any tool | Validity, shape, interfaces, topology |
| [CADTestBench](https://arxiv.org/abs/2605.07807) | Text to CadQuery | Executable tests of the brief |
| [Silent failures](https://arxiv.org/abs/2611.10063) | Text to build123d | Measured checks, and whether "done" was true |
| [WatchYourSTEP](https://arxiv.org/abs/2612.26367) | Text to a build123d assembly in STEP | 44 engineering checks |

What this changes here:

- **Measure before claiming.** Requiring measurements before "done" cut silent
  failures from 14.1% to 3.2% of attempts. This is the reason for IMP-6.
- **Tests written from the brief help.** They raised the pass rate by about 10
  points over a plain agent loop on short briefs.
- **Pictures may not help.** In CADTestBench, four-view renders did not improve
  results and cost many tokens. IMP-1 must prove its value in a trial.
- **A design checklist helps assemblies.** It raised one agent's design-rule pass
  rate from 42% to 73%, while extra geometry tools barely helped. IMP-3 should
  therefore come with a short checklist in `AGENTS.md`.

## IMP-6: `cadcon inspect` and expectations

```text
cadcon inspect <generator> [-p key=value]
```

- Lists solids, validity, volume, bounds, centre of mass, and each cylindrical
  face with its diameter, axis and position.
- A generator may declare expectations taken from the brief, before modelling.
  `verify` measures them and fails with expected and actual values.
- `AGENTS.md` rule: do not report a model as finished until `verify` has run on
  the current code, and state any requirement that was not checked.

Illustration only, since the format is open (OP-007):

```yaml
expect:
  solids: 1
  bounds: [80, 60, 50]
  holes:
    - {diameter: 8, axis: z, at: [20, 39]}
    - {diameter: 8, axis: z, at: [60, 39]}
```

Evidence: listing the bracket's four holes took under 0.001 s. With one hole moved
by 12 mm it reported y = 27 instead of y = 39, while volume and bounds were equal.

Limits: a round boss and a hole are both cylinders, so material inside or outside
must be tested. Split faces must be merged. `mesh` generators have no exact
cylinders, so only the general measurements apply. An expectation copied from the
model instead of the brief proves nothing.

Tests: moved, missing and resized holes; a boss is not a hole; a split hole counts
once; parameters that move a hole; an expectation that is wrong on purpose.

## IMP-7: text-to-cad as an optional companion tool

`text-to-cad` uses the same geometry engine, so it is not a backend. `cadcon` would
call its `cad` command on exported STEP and STL files:

| Need | Command | Our wrapper |
| --- | --- | --- |
| Picture, section | `cad step snapshot`, `cad stl snapshot` | IMP-1 |
| Overlap between pieces | `cad step interference` | IMP-3 |
| Can it be printed, milled, bent? | `cad step dfm` | Later, if wanted |

- Installed apart with `uv tool install`, at a pinned version, never imported.
- Absent tool: `cadcon info` reports it, and dependent commands return `degraded`.
- Called with `CAD_TELEMETRY=0`, since its usage reporting is on by default.
- Results are recorded in the usual result files, with the `cad` version.
- A picture or manufacturing check never replaces `verify`.

First step: prove install, server start, snapshot and overlap check on native
Windows. If that fails, use the numpy renderer and drop the rest. Smart App Control
is not an obstacle: the maintainer's PC runs unsigned binaries.

Agents need one clear rule for two tools, in `AGENTS.md`:

| Task | Tool |
| --- | --- |
| Create or change a model, export, verify, publish | `cadcon`, always |
| Look at a model, check overlaps or manufacturing | `cad`, through `cadcon` once wrapped |
| A quick experiment outside any project | Either |

A model has one source: its generator in the project. A trial made with `cad` becomes
a project model only once it is a `build(params)` generator that passes `verify`.
Files exported by `cad` are never published.

## IMP-8: Same build123d version

Update the lock file to build123d 0.13.0, the line `text-to-cad` requires.

Evidence, Python 3.12 on Linux: both packages installed together without conflicts,
the test suite passed as it did on 0.11.1, and `verify` passed 8 of 8 checks for the
bracket and for the wing.

- Models stay plain build123d, so either tool can run them and either can be dropped.
- Keep `cad` out of our lock file, even as an extra. It requires build123d below 0.14,
  which would then decide when `cad-context` may upgrade.
- Before accepting: test on native Windows, and compare the animal puzzle and the
  whale with their accepted versions, since the kernel moves from OpenCascade 7.9 to 8.0.

## IMP-1: `cadcon render`

```text
cadcon render <generator> [-p key=value] [--view front|back|left|right|top|bottom|iso]
                          [--section x=20] [--size 960] [--out-dir <path>]
```

- Writes `<artifact root>/<generator>.render.png`, a fixed path, replaced atomically.
- Shows four labelled views and the overall size. One `--view` fills the picture.
- `--section x=20` removes the material above x = 20 mm and shows the cut.
- Works for `build123d` and `mesh` generators. 2D generators return a clear error,
  since they already export SVG.
- Leaves existing STEP, STL, GLB and 3MF files untouched.

The picture comes from `cad` (IMP-7). The evidence below is for our own renderer,
kept as the fallback.

Evidence, with [render_spike.py](render_spike.py) and [render-spike.png](render-spike.png):

| Mesh | Triangles | Four views, 960 px, excluding the build |
| --- | --- | --- |
| `bracket-build123d` | 2,052 | 0.7 s |
| `wing-build123d` | 708 | 0.6 s |
| Test sphere | 327,680 | 3.1 s |

- The bracket's front silhouette measured 3,905.4 mm² against 3,899.5 mm² from
  its parameters, so the renderer can be tested by number.
- Scanning triangles row by row matters. Scanning their bounding boxes took 5.4 s
  and 13.6 s on the two parts.
- A `manifold3d` section of the bracket took 0.015 s and stayed watertight.

Tests: silhouette area within 1%; background visible through the holes; an
asymmetric part is not mirrored; near parts hide far parts; section bounds end at
the plane; other artifacts keep their hashes; bad input gives exit code 1.

## IMP-2: `cadcon compare`

```text
cadcon compare <generator> <reference.step> [-p key=value] [--tolerance 0.01]
```

- Reports volume and bounds of both, then the volume and position of material that
  is missing from, or extra to, the reference.
- Meant for rebuilding older models, as in the animal-puzzle migration.
- Fails when the difference exceeds the tolerance.

Evidence, using build123d solid subtraction in both directions:

| Case | Missing | Extra | Time |
| --- | --- | --- | --- |
| Bracket against its own STEP | 0 | 0 | 0.02 s |
| Holes of 9 mm instead of 8 mm | 320.4 mm³ | 0 | 0.03 s |
| One hole moved, same volume and bounds | 301.6 mm³ | 301.6 mm³ | 0.01 s |
| Wing against an identical wing | 0 | 0 | **40 s** |

The wing shows the limit: curved surfaces that coincide are slow to subtract. The
command needs a time limit and a mesh fallback, and must say which method it used.

Tests: the four cases above, a shifted reference, and an unreadable STEP file.

## IMP-3: Fit check between pieces

Pieces are separate generators, so nothing checks that they fit together. A
project would declare which pieces meet, where they sit and the gap required.

Illustration only, since the format is open (OP-005):

```yaml
fits:
  - id: peg-in-bracket
    parts: [bracket, {id: peg, at: [20, 30, 3]}]
    min_gap: 0.15
```

Evidence, a peg in the bracket's 8 mm hole:

| Peg | Overlap | Smallest gap | Time |
| --- | --- | --- | --- |
| 7.6 mm | 0 | 0.2 mm | 0.006 s |
| 8.4 mm | 30.9 mm³ | 0 | 0.007 s |

`cad step interference` found the same overlap, 30.91 mm³. It reports overlaps, not
a minimum gap, so the gap stays ours to measure.

Touching faces and wanted press fits need a rule, so a fit may also declare an
allowed overlap. Curved pieces may be as slow as in IMP-2.

Tests: a clear fit, a clash, touching faces, and an allowed press fit.

## IMP-4: Warm worker

Already carried in `plans/open.md` as OP-204. Most of a rebuild is process start
and the OCCT import. It gains value if agents render after every change. Measure
the time saved across a real modelling session before accepting it.

`text-to-cad` already has such a server, and it ran our unchanged builders. Do not
build another before IMP-7 has been used. Its stale-result risk is in the survey.

## IMP-5: Benchmarks

`cad-context` is a workbench, not a model, so a score always describes a model and
the workbench together. Compare the same model with and without each improvement.

1. **Small own set.** 4 or 5 briefs with measured checks, several runs each, also
   given to Claude 3D Builds. Record tokens, attempts, time and false "done" claims.
   Run it before IMP-6 for a baseline.
2. **CADGenBench.** The best outside fit: 81 tasks, any tool, one STEP file each.
   Its baseline supports build123d. Try a few tasks before a full submission.
3. **WatchYourSTEP.** Only after IMP-3, since it scores assemblies.

BenchCAD is a weak fit: it asks for CadQuery programs, which the core does not
support. Benchmark code and data stay outside this repository, and their licences
must be checked first.

## Ideas to add

Space for the maintainer's further improvements. An idea moves to the table above
once it has a problem, a proposal and a feasibility check.

| Idea | Problem it solves | Feasibility |
| --- | --- | --- |
| | | |

## Open points

**OP-001 Renderer**

- *`cad` snapshot:* maintained by others, sharp edges, sections and STL support. Needs
  a second install and a background server.
- *numpy renderer:* about 145 lines in the spike, no GPU or display. Needs Pillow declared as a
  direct dependency. We maintain it.
- *VTK off-screen:* faster and richer, but its modules took 564 MB, and it depends
  on the machine's graphics setup.
- *build123d line drawing:* no new dependency and exact edges, but no shading, and
  no support for `mesh` generators.
- *Browser screenshot of the web app:* same look as the viewer, but needs Node, a
  browser and a running server.

**OP-002 Default picture**

- *One sheet:* one image for the agent to read.
- *One file per view:* more detail, more reads. `--view` covers this case.

**OP-003 Section cuts**

- *`manifold3d`:* already a core dependency, fast, needs a closed mesh.
- *build123d cut:* exact, but not available for `mesh` generators.

**OP-004 Slow comparisons**

- *Exact, then mesh after a time limit:* precise when possible, always finishes.
- *Mesh only:* fast and uniform, but small differences drown in the mesh error.
- *Exact only:* simplest, but can block for a long time.

**OP-005 Where a fit is declared**

- *`project.yaml`:* visible, versioned, no code. Limited to simple positions.
- *A Python assembly module:* handles any position, but is a larger contract.
- *Command options only:* smallest, but the check is easily forgotten.

**OP-006 Effect on `verify`**

- *Render:* none. `WORKFLOW.md` says "looks right" alone is never proof.
- *Fits and expectations:* these are measurements, so `verify` can fail on them. The
  alternative is a separate command, which keeps `verify` about one generator.

**OP-007 Where expectations live**

- *`project.yaml`:* visible beside the generator and easy to review. Positions that
  depend on parameters need a rule, or apply to default parameters only.
- *A Python function in the generator module:* follows parameters easily, but the
  same code may then define both the model and its check.
- *A separate test file:* the most independent, but easily forgotten.

**OP-008 Relation to text-to-cad**

- *Companion tool over files:* loose coupling, easy to remove, keeps environments apart.
- *Backend:* wrong layer, since it would add the same engine again.
- *Compete:* rebuilds what exists, with far fewer people.
- *Author there, prove here:* least duplication, but a large migration. Reconsider
  after real use on one project.

## Phases

1. IMP-5 own set, for a baseline.
2. IMP-8, then IMP-6: `inspect`, then expectations in `verify`, then the `AGENTS.md` rule.
3. IMP-2.
4. IMP-7: Windows proof first, then IMP-1 through it. Keep pictures only if the trial
   shows value.
5. IMP-3 with its design checklist, once OP-005 and OP-006 are decided.
6. IMP-4, only if a need remains.

Each phase updates `README.md`, `AGENTS.md` and the affected specifications, and
is useful if the work stops there.

## Dependencies and risks

- **New dependency:** none in the core. IMP-7 is an optional external tool. The
  fallback renderer would need Pillow.
- **Agents trust the picture too much.** Guidance keeps `verify` mandatory.
- **Small features vanish at 960 px.** `--view`, `--size` and `--section` help.
- **Slow geometry.** Curved comparisons need the limit in OP-004. Test the renderer
  on the NFC Whale at its final spacing (638,336 triangles).
- **The plan grows too large.** Accept and close improvements one at a time.

All measurements here come from Linux, Python 3.13, build123d 0.15.0 and 2 CPU
cores. The repository pins Python 3.12, and native Windows was not tested.

## Exit criteria

- Every improvement is implemented and proven, or explicitly dropped.
- Its tests pass, with Pytest and Ruff clean, on native Windows.
- Bracket and wing pictures are produced on native Windows, or IMP-1 is dropped.
- For a copied bracket with one hole moved, `verify` fails on the declared
  expectation and `compare` reports the difference. A trial records whether an agent
  also finds it from the brief and the picture alone.
