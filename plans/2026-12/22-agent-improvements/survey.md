# Survey: text-to-cad And cad-context

Date: 2026-12-22. Requested by the maintainer.

Compared: [text-to-cad](https://github.com/earthtojake/text-to-cad) `cad` 0.11.30
(commit `505e299`, MIT) and `cad-context` at `ead3f12`. Findings come from reading
both repositories and running `cad` on Linux with Python 3.13. Windows was not tested.

## Conclusion

- `text-to-cad` is not a geometry backend. It builds with build123d on OpenCascade,
  as `cad-context` does, so a `backend: text-to-cad` would add no second engine.
- It is a strong **companion tool**: rendering, overlap checks, manufacturing checks,
  stress checks and a warm server.
- `cad-context` should keep what `text-to-cad` was not found to offer: independent
  references, export round trips, comparison with an old model, and the project,
  publication and print release workflow.
- Connect them through STEP, STL and 3MF files, with `cad` as an optional external
  tool in its own environment. Do not import it into the core.

## Layer by layer

| Layer | text-to-cad | cad-context | Overlap |
| --- | --- | --- | --- |
| Agent instructions | Skills for many agent apps | `AGENTS.md`, `WORKFLOW.md`, specifications | Partial |
| Authoring | `@model` functions in build123d | `build(params)` with a typed parameter model | High |
| Geometry engine | build123d 0.13 on OpenCascade | build123d 0.11.1 in the lock file, on OpenCascade | Same |
| Other geometry | Distance fields (no Windows build), 2D, KiCad boards | Distance-field grids, Shapely 2D, OpenSCAD | Partial |
| Rebuild | Warm server with caching | New process each time | They lead |
| Exports | STEP, STL, 3MF, GLB, DXF | The same, plus SVG, JSON and SCAD | High |
| Seeing the model | Snapshots, sections, live viewer | Web viewer for people | They lead |
| Fit and motion | Exact overlaps, joints, joint limits | None | They lead |
| Manufacturing, stress | CNC, sheet, molding, printing, CalculiX | None | They lead |
| Proof of the export | None found as a built-in check | Analytic volume, re-import, closed mesh | We lead |
| Check against the brief | Asserts and check scripts, by convention | None yet (W-4) | Open in both |
| Comparison with a reference | None found as a command | None yet (W-5) | Open in both |
| Projects and releases | Project layout guidance | Catalog, storage roots, publication, dated print releases | We lead |

Size: about 160,000 lines of Python in their package against 5,600 here. Matching
them feature by feature is not realistic.

## What was tested

| Test | Result |
| --- | --- |
| Snapshot of the bracket STEP | 5.6 s first time, 0.3 s when repeated |
| Section at x = 20 mm | Works, 4.1 s, cut face highlighted |
| Snapshot of an STL with 327,680 triangles | 6.7 s, so `mesh` models can be drawn |
| Overlap, 7.6 mm peg in the 8 mm hole | None reported, 2.8 s |
| Overlap, 8.4 mm peg | 30.91 mm³ reported, exit code 1, 1.7 s |
| 3D printing and CNC checks of the bracket | Both ran, in 3.7 s and 2.1 s |
| Bracket with one hole moved 12 mm | `cad step inspect` summary is identical, so W-4 is still needed |
| Our unchanged bracket and wing builders called from a small `@model` script | Work. A wing build took 0.5 s on the warm server, against 2.7 s for `cadcon generate`, which also exports and measures |

## Risks

- **Stale results.** When the adapter imported our builder inside the model function,
  an edit to the builder was ignored: the old volume came back, with exit code 0, even
  after a server restart. Importing it at the top of the script fixed it. Any adapter
  must do that and have a test for it.
- **Version clash.** `cad` requires build123d 0.13.x; our lock file has 0.11.1. In
  separate environments this does not matter, and the upgrade works (W-1 in the plan).
- **Fast change.** It is a 0.x project with several migration guides. Pin a version.
- **Usage reporting is on by default.** Set `CAD_TELEMETRY=0` when `cadcon` calls it.
- **Weight.** One environment with its build123d extra took 951 MB. It also runs a
  background server.
- **Windows.** Its install guide says that Smart App Control must be off, or WSL used,
  on Windows 11. Check this first, since Windows is our acceptance platform.

## Options

| Option | For | Against |
| --- | --- | --- |
| A. Compete | Full control | Rebuilds work that already exists |
| B. Add as a `backend` | Fits an existing word | Same engine twice. It would mix who builds the shape with who inspects it |
| **C. Optional companion tool over files** | Quick gain, loose coupling, easy to remove | A second install, slower first call |
| D. Author in text-to-cad, use cad-context for proof and release | Least duplication in the long run | Large migration, deep dependency on a young project |

**Proposal at the time: C now.** The maintainer then chose to move towards D in steps,
with a side by side trial before anything is retired. See [plan.md](plan.md).

The backend policy already has the right precedent: OpenSCAD is an external tool that
may be absent, and its absence is reported as degraded. The same rule fits `cad`.

## Limits of this survey

"None found" means not found in its command list, skills and a search of its code,
not proof of absence. Its stress, drawing, KiCad and robotics features were not run.
