# cadcon and the CAD tools around it

## Agreed direction

cadcon stays at the project level. A project can outlive a modelling tool and can use several tools at once.

- **For the maintainer, one engineering environment.** Open a project, follow work in progress, review a revision and find what was published or printed. A specialist viewer can open separately without losing the project context.
- **For agents, a project manager.** cadcon supplies the brief, sources, conventions, available tools and acceptance criteria. Agents can use each tool directly, read its own documentation and write project-specific code.

For the NFC toy, the enclosure, organic shell and PCB reference belong to the same project even if they come from different tools. The project should say which revisions fit together.

## Landscape for discussion

The following choices are candidates. No migration or installation is implied.

| Need | First option to evaluate | Reason to look further |
| --- | --- | --- |
| Dimensioned mechanical parts | Existing build123d generators | A design requires a native editable sketch or coupled constraints |
| Iterative modelling and inspection | text-to-cad (`cad`) | A static picture or an existing viewer may already suffice |
| Single mesh image | Existing Blender scripts or PyVista | Need face references, sections or live feedback |
| Organic printable forms | cadcon distance grids | Need invented surfaces or character assets |
| Character generation and rig inspection | 3d-character-context as a sibling | Bring the selected asset into the mechanical project for fit and print checks |
| Coupled geometric constraints | CadQuery for assembly placement, FreeCAD Sketcher or Fusion for sketches | Test whether explicit construction and parameter variation already satisfy the brief |

### Where cad adds value

Both projects use build123d and OpenCascade. In [cad v0.11.30](https://github.com/earthtojake/text-to-cad/tree/v0.11.30), the [browser viewer and snapshot renderer](https://github.com/earthtojake/text-to-cad/blob/v0.11.30/packages/cad/src/cad_server/engine/docs/viewer-and-snapshot.md) use Three.js and OCCT respectively. The integration connects cached rebuilds, a live document, geometric references, sections, measurements and checks. A simple renderer covers only the picture.

### Proposed rule for adding tools

Start with a project task that the current tools handle poorly. Try the smallest alternative directly. Keep it when it improves the verified result, saves recurring effort or delivers a required format. Record a short usage example and a link to the tool's documentation. Add shared integration only when several projects repeat the same work.

## Open questions

1. What should an agent learn about the available tools on opening a project? What can it discover on demand?
2. Which sources and outputs belong in Git, Google Drive and local storage?
3. How should the project web app lead into a live modelling session and back to a reviewed revision?
4. How do we establish that the reviewed geometry is the geometry released for printing?
