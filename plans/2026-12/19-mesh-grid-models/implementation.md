# Implementation

## Progress

`▰▰▰▰ Done` All four milestones landed on 2026-12-19. No open follow-ups.

## What landed

- **Backend.** A project may declare `backend: mesh` and return a finished
  `trimesh.Trimesh`. STL, GLB and 3MF work. STEP and SCAD are refused in the
  manifest. An open, empty or inside-out mesh is refused before a file is replaced.
- **Verification.** A grid model publishes `volume_grid`, counted on the grid points.
  `verify` and `project rebuild` use it when there is no analytic volume.
- **Helper.** `cad_context.grid` has the grid box, union, cut, smooth union, offset,
  mask distance, volume and the conversion to a closed mesh. The `grid` extra adds
  scikit-image and scipy.
- **Whale.** `model-projects/nfc-reader/whale` is a project named `nfc-whale`. Its
  generator replaces the whale's own export script.
- **Viewer.** `exposure.<id>.draft` holds values for a quick first view. The viewer
  starts there, offers final quality and names what is on display. The time limit for
  one generation went from 3 to 15 minutes.

## Decisions

| Topic | Decision | Reason |
| --- | --- | --- |
| OP-003, 3MF writer | lib3mf, which build123d already installs | trimesh's writer needs `networkx` and was not usable in the default installation. lib3mf takes the triangles unchanged. |
| Stop after milestone 3? | Continued | The whale lost its export and mesh code and gained verification, 3MF and the viewer. Its drawings and fit checks still run in their own environment. |
| Draft parameter | Not editable, only its declared value is accepted | A browser cannot request a very fine grid and exhaust the memory. |

The catalog entry for the whale has no publication folder. Its print files are still
copied to Drive by hand.
