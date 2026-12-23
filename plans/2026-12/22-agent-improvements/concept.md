# cadcon and the CAD tools around it

## Agreed direction

cadcon stays at the project level. A project can outlive a modelling tool and can use several tools at once.

- **For the maintainer, one engineering environment.** Browse the full portfolio, inspect project details in the workbench, review revisions and find what was published or printed.
- **For agents, one entry point.** cadcon indexes the repository's concepts, project sources, approved tools and acceptance criteria. Agents choose how to solve the problem, in what order to work and when to iterate.

## Documentation as a repository index

Use ordinary linked documentation. Each entry explains a local concept, where it lives and how it relates to other parts of the project. Link to relevant code, examples and upstream references. Keep practical hints focused on local conventions, known limitations and lessons from real projects.

Examples are optional. There are no agent skills or prescribed workflows. General CAD knowledge stays with the agent and the upstream documentation.

For the NFC toy, the enclosure, organic shell and PCB reference belong to the same project even if they come from different tools. The project should say which revisions fit together.

## Managed tools and routing

The maintainer selects each tool, approves its version and manages its installation as a project dependency, external binary or system application. Agents never install or upgrade tools themselves.

For each task and input type, cadcon gives the agent one approved route and the relevant documentation. Agents can combine several capabilities as needed. Where capabilities overlap, the maintainer decides which tool handles the operation before exposing it to agents.

If the route is missing or its tool is unavailable, the agent reports the gap and continues independent work. It does not substitute another tool.

### Unified discovery, native execution

Agents start with cadcon to find the approved tool and project conventions for a task. They then use the tool's native CLI or API directly. This lets agents apply their existing knowledge and consult upstream examples, documentation and built-in help for the approved version.

Add a cadcon command only when it performs project-specific work. For example, taking a snapshot can use the tool's native command. Recording that snapshot as evidence for a specific project revision belongs to cadcon.

## From user input to verification

cadcon owns the complete project verification specification and tracks coverage. The agent coordinates the work from the first user input through modelling, review and physical feedback. It can delegate individual checks to approved tools and use their results directly.

Planning and implementation determine the specific checks and how to verify that released geometry matches the reviewed revision.

The verification specification makes these questions answerable in any order.

- **Inputs.** Which chat messages, sketches, photos and measurements inform the design? Which values are measured or estimated, in what units, and where do sources disagree?
- **Criteria.** What does each input imply for dimensions, visual intent or physical fit? Which requirements remain unresolved?
- **Checks.** Which approved capabilities, human observations or physical tests can establish each criterion?
- **Evidence.** Which method, revision and artifact does each result cover? What passed, failed or remains unverified after the latest changes?

Every check follows the same documentation structure across tools. Describe what it verifies, required inputs, how to run it, how to interpret the result, what evidence to retain and what the method cannot establish.

For example, a photo can identify the connector that needs an opening. A caliper measurement supplies its width. The agent checks the opening against the required clearance in the model and records an actual plug insertion test separately.

## Workspace ownership and links

| Workspace | What belongs here |
| --- | --- |
| [cad-context](https://github.com/VectorMind/cad-context) | Shared tools, dependencies, reusable libraries, agent guidance and the web app |
| [model-projects](https://github.com/VectorMind/model-projects) | Git-versioned parametric sources, requirements, original inputs, generators, parameters and project-specific checks |
| Google Drive | Published final geometry, portfolios, photographs and named print releases |

The local cadcon cache holds intermediate builds, previews and final geometry. Publishing copies final geometry to Google Drive. Source and geometry serve different purposes and can coexist without designating a single authoritative artifact. Drive recovery snapshots are backup copies. Edits belong in model-projects.

Each workspace should lead to the other two. Use stable project IDs and portable references in shared files. Starting from either checkout, an agent should find the other checkout and the project's Drive destination. Starting from a published item, it should find the source project and the workbench instructions.

Resolve local paths on each host. Reuse cadcon's root bindings in the Git-ignored `config/projects.local.yaml` and environment overrides. A host without local checkouts can follow repository and Drive links. Keep machine-specific paths out of shared references.

The current catalog still points `airfoil-wing` and `reference-parts` at the `models` root with Drive candidates. Review those entries separately before any migration.

## Portfolio, workbench and live sessions

The cadcon web app covers the full project collection, including work that stays private. Its portfolio brings together project summaries, images and downloads. Its workbench exposes the engineering details behind each project, including models, parameters, measurements and revisions.

[HomeSmartMesh](https://github.com/HomeSmartMesh/homesmartmesh.github.io) presents selected projects to the public. The maintainer chooses what to feature and how much detail to share. Publishing project outputs to Google Drive does not publish them on HomeSmartMesh.

Each modelling tool owns its live session. The maintainer can watch and steer work directly in that tool. The cadcon web app operates independently of live sessions.

## Maintainer evaluation

Keep alternative tools in design discussions, outside the agent instructions. A candidate enters the tool index only when the maintainer assigns it a distinct responsibility or replaces an existing tool.

### Where cad adds value

Both projects use build123d and OpenCascade. In [cad v0.11.30](https://github.com/earthtojake/text-to-cad/tree/v0.11.30), the [browser viewer and snapshot renderer](https://github.com/earthtojake/text-to-cad/blob/v0.11.30/packages/cad/src/cad_server/engine/docs/viewer-and-snapshot.md) use Three.js and OCCT respectively. The integration connects cached rebuilds, a live document, geometric references, sections, measurements and checks. A simple renderer covers only the picture.
