# Plan: Grid-Based Models

Date: 2026-12-19
Status: Approved and implemented on 2026-12-19. See [implementation.md](implementation.md).

## Why

Some shapes are easier to describe as a distance function on a 3D grid than as
solids: smooth blends between bodies, a wall of constant thickness inside a free
form, or a cavity grown around components. The grid is then turned into a mesh.

One project works this way so far, the NFC Whale in `model-projects/nfc-reader/whale`.
Because `cad-context` accepts only `build123d`, `shapely` and `openscad`, the whale
runs on its own scripts and repeats what the workbench already does: parameters,
export, mesh checks, preview, publishing and print releases.

## Proposal

Add one small project backend named `mesh`. A generator returns a finished
`trimesh.Trimesh` as `BuildResult.native`. `cad-context` exports and checks it. How
the mesh was made stays in the model project.

| Part | In scope |
| --- | --- |
| `mesh` backend | STL, GLB and single-piece 3MF, with the same re-read checks as today |
| Helper `cad_context.grid` | Grid box and spacing, union, cut, smooth union, offset, and grid to closed mesh |
| Dependencies | Optional extra `grid` with scikit-image and scipy |
| First model | Whale v4 belly as a `project.yaml` generator in `model-projects` |

STEP is out of scope, because a grid has no exact surfaces. A model that needs
STEP or exact holes stays in build123d. Moving the whale's renders and fit checks
is also out of scope.

## What The Measurements Say

Whale v4 belly, measured 2026-12-19. See [test.md](test.md).

| Grid | Shape on the grid | Grid to mesh | Triangles | Volume |
| --- | --- | --- | --- | --- |
| 1.0 mm | 2.4 s | under 0.1 s | 39,484 | 26.29 cm³ |
| 0.5 mm | 20.7 s | 0.2 s | 161,116 | 23.94 cm³ |
| 0.25 mm | 194.4 s | 1.4 s | 638,336 | 24.39 cm³ |

- The time goes into the model's own calculation, so a new backend will not make
  the whale faster. A faster model needs work in the model project.
- Live sliders are realistic at 1.0 mm only, and that grid loses thin features.
  The generator needs a draft and a final spacing, and the web viewer must show
  which one it displays.
- The volume moves by about 2% between 0.5 and 0.25 mm. The usual 1% comparison
  works only between meshes of the same spacing.

## Benefit

The whale gains the viewer, repeatable verification, Drive publication and 3MF
print releases. A second organic enclosure would start with these instead of a copy
of the whale's scripts. With only one user today, keep the backend this small and
do not add a general modelling library.

## Milestones

1. `mesh` backend with export, verification and tests on a synthetic shape of known
   volume. Update `backend-policy`, `model-projects` and `exchange-formats`.
2. `cad_context.grid`, with the sphere and a smooth union as tests.
3. The whale belly as a project generator. Proof: at 0.25 mm the STL matches the
   current file byte for byte, or the difference is explained and within 0.1 mm.
4. Draft and final spacing in the web viewer.

Stop after milestone 3 if the whale does not become simpler to maintain.

## Open Points

| ID | Question | Candidates | Proposal | Confidence |
| --- | --- | --- | --- | --- |
| OP-001 | What the workbench accepts | Finished mesh / raw grid | Finished mesh. It also serves other mesh sources. | High |
| OP-002 | Grid to mesh | scikit-image / `manifold3d` level set | scikit-image. `manifold3d` is already installed, but calls a function for each point, and the whale needs whole-grid distance transforms. | High |
| OP-003 | 3MF writer | build123d Mesher / trimesh | Test both in milestone 1 with the existing 3MF checks | Medium |
| OP-004 | Where the whale's `project.yaml` lives | `model-projects` / Drive | `model-projects`, with Drive for publication | High |

## Exit Criteria

Pytest and Ruff pass, existing generators give the same results, `cadcon verify`
passes for the whale belly, and a clean checkout builds it from the documented
commands.
