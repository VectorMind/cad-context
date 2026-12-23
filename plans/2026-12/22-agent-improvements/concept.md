# cadcon and the CAD tools around it

## Agreed direction

cadcon stays at the project level. A project can outlive a modelling tool and can use several tools at once.

- **For the maintainer, one engineering environment.** Open a project, follow work in progress, review a revision and find what was published or printed. A specialist viewer can open separately without losing the project context.
- **For agents, one entry point.** cadcon supplies the brief, sources, conventions, acceptance criteria and the approved workflow for each task. Agents decide how to solve the engineering problem within that workflow.

For the NFC toy, the enclosure, organic shell and PCB reference belong to the same project even if they come from different tools. The project should say which revisions fit together.

## Managed tools and routing

The maintainer selects each tool, approves its version and manages its installation as a project dependency, external binary or system application. Agents never install or upgrade tools themselves.

For each task and input type, cadcon gives the agent one approved route and the relevant documentation. Multiple tools can cooperate in a workflow. Where capabilities overlap, the maintainer decides which tool handles the operation before exposing it to agents.

If the route is missing or its tool is unavailable, the agent reports the gap and continues independent work. It does not substitute another tool.

### Unified discovery, native execution

Agents start with cadcon to find the approved tool and project conventions for a task. They then use the tool's native CLI or API directly. This lets agents apply their existing knowledge and consult upstream examples, documentation and built-in help for the approved version.

Add a cadcon command only when it performs project-specific work. For example, taking a snapshot can use the tool's native command. Recording that snapshot as evidence for a specific project revision belongs to cadcon.

## Maintainer evaluation

Keep alternative tools in design discussions, outside the agent instructions. A candidate enters the workflow only when the maintainer assigns it a distinct responsibility or replaces an existing tool.

### Where cad adds value

Both projects use build123d and OpenCascade. In [cad v0.11.30](https://github.com/earthtojake/text-to-cad/tree/v0.11.30), the [browser viewer and snapshot renderer](https://github.com/earthtojake/text-to-cad/blob/v0.11.30/packages/cad/src/cad_server/engine/docs/viewer-and-snapshot.md) use Three.js and OCCT respectively. The integration connects cached rebuilds, a live document, geometric references, sections, measurements and checks. A simple renderer covers only the picture.

## Open questions

1. Which sources and outputs belong in Git, Google Drive and local storage?
2. How should the project web app lead into a live modelling session and back to a reviewed revision?
3. How do we establish that the reviewed geometry is the geometry released for printing?
