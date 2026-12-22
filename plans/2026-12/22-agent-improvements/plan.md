# Plan: Agent Modelling Improvements

Date: 2026-12-22
Status: Draft, under discussion. Not approved, nothing implemented.

One plan for several improvements. Each has an ID, can be accepted, changed or
dropped alone, and is implemented as its own phase. New ideas go to
[Ideas to add](#ideas-to-add) first.

## Problem

An agent can build and measure a model with `cadcon`, but it cannot see it,
compare it with a reference, or check that separate pieces fit together.

The proof has a gap that measurements alone do not close. In a test, one base hole
of the bracket was moved by 12 mm. Volume and bounds stayed identical
(48,713.628 mm³, 80 x 60 x 50 mm), and those are what `verify` compares.

## Resolution

| ID | Improvement | What it gives | Size | Feasibility | Status |
| --- | --- | --- | --- | --- | --- |
| IMP-1 | `cadcon render` | A picture of the model the agent can open | Small | Tested, works | Proposed |
| IMP-2 | `cadcon compare` | Missing and extra material against a reference STEP | Small | Tested, needs a time limit | Proposed |
| IMP-3 | Fit check between pieces | Overlap volume and smallest gap | Medium | Geometry tested, declaration open | Proposed |
| IMP-4 | Warm worker | Faster repeated builds | Medium | Known bottleneck, not tested here | Candidate |
| IMP-5 | Benchmark on fixed briefs | Tokens, attempts and checks passed | Small | Not tested | Candidate |

| ID | Decision | Proposal | Confidence | Status |
| --- | --- | --- | --- | --- |
| OP-001 | Renderer | Small numpy renderer in the package | High | Open |
| OP-002 | Default picture | One 960 px sheet: front, right, top, iso | Medium | Open |
| OP-003 | Section cuts | `manifold3d` plane trim | High | Open |
| OP-004 | Slow comparisons | Exact first, mesh comparison after a time limit | Medium | Open |
| OP-005 | Where a fit is declared | In the project's `project.yaml` | Medium | Open |
| OP-006 | Effect on `verify` | Render never. Declared fits: yes | Medium | Open |

## Goal

After changing a model, an agent can see it, measure how it differs from a
reference and check that its pieces fit, using documented `cadcon` commands on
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

Touching faces and wanted press fits need a rule, so a fit may also declare an
allowed overlap. Curved pieces may be as slow as in IMP-2.

Tests: a clear fit, a clash, touching faces, and an allowed press fit.

## IMP-4: Warm worker

Already carried in `plans/open.md` as OP-204. Most of a rebuild is process start
and the OCCT import. It gains value if agents render after every change. Measure
the time saved across a real modelling session before accepting it.

## IMP-5: Benchmark on fixed briefs

Give the same 4 or 5 briefs to an agent using `cad-context` and to Claude 3D
Builds. Record tokens, attempts, time and measured checks passed, with several
runs each. It shows where build123d costs an agent the most, and whether IMP-1 to
IMP-3 help. Run it once before IMP-1 for a baseline.

## Ideas to add

Space for the maintainer's further improvements. An idea moves to the table above
once it has a problem, a proposal and a feasibility check.

| Idea | Problem it solves | Feasibility |
| --- | --- | --- |
| | | |

## Open points

**OP-001 Renderer**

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
- *Fits:* a declared fit is a measurement, so `verify` can fail on it. The
  alternative is a separate command, which keeps `verify` about one generator.

## Phases

1. IMP-5 baseline, if accepted.
2. IMP-1: sheet and views, then sections.
3. IMP-2.
4. IMP-3, once OP-005 and OP-006 are decided.
5. IMP-4, if the measurements justify it.

Each phase updates `README.md`, `AGENTS.md` and the affected specifications, and
is useful if the work stops there.

## Dependencies and risks

- **New dependency:** Pillow for IMP-1. Nothing new is expected for IMP-2 and IMP-3.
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
- Bracket and wing sheets render in under 2 s each, excluding the build.
- Given a copied bracket with one hole moved, `verify` passes, an agent finds the
  mistake from the brief and the picture, and `compare` reports it.
