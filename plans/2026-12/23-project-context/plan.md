# Adopt text-to-cad through a project-level tool architecture

23 December 2026 · Draft for review · Implementation on hold

[Agreed concept](../22-agent-improvements/concept.md) · [Proof and acceptance cases](test.md)

## Problem

Both cadcon and [text-to-cad](https://github.com/earthtojake/text-to-cad) can generate solid models. Giving an agent both paths without assigning ownership risks conflicting edits, duplicate builds and verification of a different part from the one reviewed.

## Resolution

Define the project and tool boundaries first. Then adopt text-to-cad (`cad`) for new mechanical solids and specialist inspection. cadcon remains responsible for project context, verification coverage, publication and the private workbench. The same boundaries let the maintainer add a future capability without expanding the agent's tool choices for existing tasks.

| ID | Topic | Direction or proposal | Confidence | Status |
| --- | --- | --- | --- | --- |
| OP-101 | Agent interface | Linked repository index, one approved route per operation and input type, native execution | High | Agreed |
| OP-102 | Ownership | Shared workbench in cad-context, editable models in model-projects, final geometry in cache and Drive | High | Agreed |
| OP-103 | Verification | cadcon tracks full coverage. Agents coordinate tools, user review and physical evidence | High | Agreed |
| OP-104 | Human interface | Private portfolio and workbench in cadcon. Live sessions belong to tools. Public selection belongs to HomeSmartMesh | High | Agreed |
| OP-105 | Recording coverage | Small project-owned criteria file plus results from existing checks | Medium | Proposed |
| OP-106 | Review and release | Associate review with a specific set of outputs and preserve the association through release | Medium | Proposed |
| OP-107 | Adopt text-to-cad | Selected for new solid modelling and specialist inspection after architecture and technical qualification | High | Direction agreed, qualification pending |

## Goal and scope

**Primary outcome.** An agent can model and revise a new enclosure lid in `cad`, inspect a section, check its mating geometry and hand the resulting files to cadcon for verification and a staged print package. The maintainer can trace the package to the reviewed revision. No second modelling implementation is needed.

**Existing solid project.** Starting with a puzzle print package, find its matching pieces and source revision, see which checks apply to that set and identify any outstanding physical test. Starting with the editable project, find the same package. Repeat on a host with different paths.

**Second example.** The NFC whale pairs an existing printed top with a newer grid-generated belly. Record the identity of the physical top, measurements and fit observations without requiring a solid model of the top. An unknown revision stays unknown.

The shared work covers navigation, documentation, coverage, evidence and the two existing private views. Project-specific geometry and checks stay in the model repository. No bulk project conversion, second geometry kernel, agent skill, workflow engine, general constraint language, live viewer integration or automatic public posting is in scope. No existing project moves as part of this plan.

## Decisions and open points

**OP-101 to OP-104.** The [concept](../22-agent-improvements/concept.md) defines these boundaries. The maintainer owns tool choice, versions and installation. Agents can combine approved capabilities, write project-specific checks and change their approach. Documentation provides hints and local facts. The milestones below organize repository changes only.

**OP-105 · How much structure does verification need?** Plain Markdown makes design intent easy to read but leaves coverage difficult to compute. Putting every check in the generator manifest couples design intent to generation. Try a short, optional project file with stable criterion IDs, source references, applicability and expected outcomes. Keep explanations in existing notes and calculations in project code. Use the same ID in tool results and manual observations. Add fields only when an acceptance case needs them. Confirm the format against both examples before making it a shared contract.

**OP-106 · What does a review cover?** A source revision identifies the design. A file digest identifies specific bytes. Neither alone can establish that a preview represents the selected print files. Propose a review record listing part IDs, resolved parameters, source identity, relevant input versions, output digests and evidence references. Show the actual print meshes together in their declared assembly placements for a fit review. Keep a cosmetic GLB review scoped to appearance. Compare staged release files with the reviewed set. A changed file loses that review association until checked again. Equivalent regenerated geometry may be demonstrated by a fresh check. Preserve historical releases.

**OP-107 · Adoption boundary.** Using `cad` only for pictures would leave new modelling on the existing path. Converting every generator would couple existing projects to a new runtime. The agreed direction assigns new solids to `cad` and preserves declared existing generators. The maintainer selects the version and provisions it before qualification. The architecture can pass independently, but adoption remains incomplete until the tool passes.

## Which tool owns the operation?

These are the target routes after qualification. Resolve the operation against the individual model and its inputs, since a project can contain both a mechanical lid and an organic shell.

| Operation and input | Assigned route |
| --- | --- |
| Create a new mechanical solid or edit a cad-authored model | Native `cad` script, run and export |
| Edit or rebuild an existing cadcon solid generator | Its declared cadcon generator until an explicit maintainer migration |
| Create or edit grid geometry or standalone 2D project geometry | Native cadcon grid or 2D path |
| Inspect supported geometry during modelling, including sections, interference, motion or manufacturing checks | Native `cad` operations qualified for that input. Live sessions stay there |
| Review project coverage, verify deliverables, publish or release | cadcon, using native tool results and project checks where appropriate |

A project's existing declaration takes precedence for edits. An unrecognized source or unsupported operation is a reported gap. Agents can investigate the design freely within the assigned tools. They do not discover replacements, install, upgrade, silently switch tools or convert a project to get around a missing route.

## Implementation milestones

### A1. Define the architecture before integrating tools

- Distinguish model ownership from operations on its outputs. Reuse generator declarations for existing models. For a native external model, define the minimum reference to its source entry point, parameters, output paths and revision. Keep provider-specific runtime state outside project identity.
- Define how a maintainer adds or replaces a route. Document its distinct responsibility, supported inputs, approved version, provisioning, native usage, outputs, failure behavior and a repeatable qualification case. Resolve overlaps before activation. Test with a hypothetical second provider on paper. No plugin registry or automatic tool search is required.

- Use the existing Markdown entry points to link project identity, source selection, build outputs, verification, publication and recovery. Each entry points to the relevant code or document and, where useful, a short example. Link native help for tool syntax.
- Reconcile [agent interface](../../../specifications/agent-interface/spec.md) language requiring a cadcon command for every artifact with native specialist execution. Scope the [external binary rules](../../../specifications/external-binaries/spec.md) for managed downloads separately from approved system installations and Python dependencies. Align AGENTS.md and WORKFLOW.md, including the outdated project-local output location. Keep existing provisioning mechanisms for their intended use.
- Document one route per supported operation and input type, availability, known limits and the outcome when unavailable. Separate maintainer setup from agent use. Keep tool comparisons out of the agent index.

**Done when** an agent can start from either repository, find the correct project and native documentation and report an unavailable capability without installing or substituting anything.

### A2. Qualify and adopt text-to-cad

- On the maintainer's provisioned Windows host, check the selected CLI, server and modelling dependencies. Confirm that normal use requires no agent-triggered dependency installation. Document the native commands and version-matched references in the index.
- Use a disposable lid and base fixture. Change a mounting feature in an imported helper and check the new location in the live model, section and exported geometry. Exercise interference with a known clash, a motion limit and a manufacturing check with a known defect. Record supported formats and limitations.
- Keep the parametric source in a model-project fixture and export into a confined cache. Extend project verification to read the supplied artifacts and native evidence directly. Existing `verify` rebuilds a generator, so calling it on a separate implementation cannot establish the result of this trial. Reuse STEP and 3MF readers and keep the existing print checks.
- Prove a minimal handoff before expanding the web or reporting work. Activate only qualified routes with maintainer approval. If a capability fails, record the gap and leave active routes unchanged for that scope.

**Done when** an agent can revise and inspect the lid through native commands and cadcon can check the actual exports. A stale revision must be detected. No duplicate generator, wrapper CLI or live session integration is required.

### B. Connect the three workspaces

- Extend [catalog resolution](../../../src/cad_context/project_catalog.py) only where needed. Reuse stable IDs, root-relative paths, local bindings and environment overrides. Resolve nested projects by declared path. Distinguish an unavailable root from an ambiguous one.
- Link the source project, workbench guidance and project-specific Drive destination in both directions. Use portable references in authorized private metadata. Keep host paths, credentials and private source links out of public content.
- Inventory the Drive-rooted airfoil-wing and reference-parts entries separately. Report unresolved ownership without moving data. Preserve browsing without a checkout and model work without Drive.

**Done when** the same project resolves on two different host layouts and a Drive-only reader can identify its source and workbench instructions subject to access rights.

### C. Show what the evidence establishes

- For each example, capture a minimum useful set of requirements from user input. Link the relevant excerpt, measurement or photo with its units and origin. Label estimates and conflicts. Keep private conversations out of exports.
- Reuse [generator verification](../../../src/cad_context/cli.py), project proof scripts and native tools. Describe each check consistently by purpose, inputs, invocation, result interpretation, evidence and limits. Support a human observation without requiring a tool run.
- Distinguish a measured pass, a failure, an unanswered criterion and evidence from an older revision. A project with no declared criteria has unknown coverage. An unavailable check cannot pass. Record the evidence that supports each claim.
- Separate generation inputs from verification inputs. [Publication](../../../src/cad_context/publication.py) currently excludes Markdown from source identity and allows reuse after proof-only edits. Track relevant requirements explicitly. A changed acceptance value must refresh its verdict even if the same geometry can be reused. A caption edit alone should leave geometric evidence valid.

**Done when** a changed requirement, a mismatched puzzle piece and an untested physical fit each produce a distinct, explainable result.

### D. Connect review, publication and the web app

- Extend existing project pages and the workbench with revision, part set, parameters, evidence and open questions. Label working, published and released outputs distinctly. Keep published views readable after cache loss.
- Exercise OP-106 against [existing publication and recovery rules](../../../specifications/project-publication/spec.md). Keep full export checks, source recovery, explicit named releases and overwrite protection. A print for a first fit test can carry a pending physical check. Never claim that test passed.
- Preserve the minimum durable review summary with the appropriate private project or release. Keep raw logs and disposable geometry in cache. Allow an observation to reference an existing release without rewriting it.

**Done when** the maintainer can identify the exact set reviewed, see limitations, find the printed revision and record later feedback without a live CAD server.

## Dependencies, risks and completion

A1 comes first. A2 and B then share its project boundaries. C uses A2's actual exports and existing project fixtures. D connects the results from A2, B and C. These dependencies govern implementation only. Agents decide their own modelling and verification sequence. Use temporary publication roots for tests. Changes to private projects, real releases and public publication are separate actions.

The largest risks are duplicated project metadata, stale claims after edits and accidental disclosure. Prefer links to existing records, invalidate only dependent claims and test the publication boundary. If a criterion cannot be checked, keep it visible and explain why.

Close when the [acceptance cases](test.md) have recorded outcomes, OP-105 and OP-106 have a maintainer decision, and OP-107 has passed qualification with a new solid taken through staged release. Demonstrate that existing solids and grids still use their declared routes. Documentation alone cannot close adoption. Update durable specifications, repository guidance and the plan index with the implemented behavior. Record any remaining physical questions without treating them as software failures.
