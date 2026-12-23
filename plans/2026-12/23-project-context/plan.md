# Project context and verification across CAD tools

23 December 2026 · Draft for review · Implementation on hold

[Agreed concept](../22-agent-improvements/concept.md) · [Proof and acceptance cases](test.md)

## Problem

A maintainer opens a print package on another machine. Can they tell which pieces belong together, what was checked, and where to resume editing? Can an agent answer the same questions from a photograph and a project name?

The repository already builds geometry, checks exports, publishes previews and protects named releases. Those operations answer only part of the question. A valid 3MF can still be the wrong bear head for the body on the desk. A successful mesh check tells us little about whether the printed parts fit.

## Resolution

Make the project the starting point. Connect its inputs, editable sources, approved capabilities, results and physical observations across workspaces. Reuse the catalog, project manifests, proof scripts, publication records and web pages. Keep the agent free to decide how to investigate and iterate.

| ID | Topic | Direction or proposal | Confidence | Status |
| --- | --- | --- | --- | --- |
| OP-101 | Agent interface | Linked repository index, one approved route per operation and input type, native execution | High | Agreed |
| OP-102 | Ownership | Shared workbench in cad-context, editable models in model-projects, final geometry in cache and Drive | High | Agreed |
| OP-103 | Verification | cadcon tracks full coverage. Agents coordinate tools, user review and physical evidence | High | Agreed |
| OP-104 | Human interface | Private portfolio and workbench in cadcon. Live sessions belong to tools. Public selection belongs to HomeSmartMesh | High | Agreed |
| OP-105 | Recording coverage | Small project-owned criteria file plus results from existing checks | Medium | Proposed |
| OP-106 | Review and release | Associate review with a specific set of outputs and preserve the association through release | Medium | Proposed |
| OP-107 | First external capability | Evaluate section images from existing geometry only if a real project exposes a gap | Medium | Optional, unapproved |

## Goal and scope

**First useful result.** Starting with a puzzle print package, find its matching pieces and source revision, see which checks apply to that set and identify any outstanding physical test. Starting with the editable project, find the same package. Repeat on a host with different paths.

**Second example.** The NFC whale pairs an existing printed top with a newer grid-generated belly. Record the identity of the physical top, measurements and fit observations without requiring a solid model of the top. An unknown revision stays unknown.

The shared work covers navigation, documentation, coverage, evidence and the two existing private views. Project-specific geometry and checks stay in the model repository. No tool migration, new modelling backend, agent skill, workflow engine, general constraint language, live viewer integration or automatic public posting is in scope. No existing project moves as part of this plan.

## Decisions and open points

**OP-101 to OP-104.** The [concept](../22-agent-improvements/concept.md) defines these boundaries. The maintainer owns tool choice, versions and installation. Agents can combine approved capabilities, write project-specific checks and change their approach. Documentation provides hints and local facts. The milestones below organize repository changes only.

**OP-105 · How much structure does verification need?** Plain Markdown makes design intent easy to read but leaves coverage difficult to compute. Putting every check in the generator manifest couples design intent to generation. Try a short, optional project file with stable criterion IDs, source references, applicability and expected outcomes. Keep explanations in existing notes and calculations in project code. Use the same ID in tool results and manual observations. Add fields only when an acceptance case needs them. Confirm the format against both examples before making it a shared contract.

**OP-106 · What does a review cover?** A source revision identifies the design. A file digest identifies specific bytes. Neither alone can establish that a preview represents the selected print files. Propose a review record listing part IDs, resolved parameters, source identity, relevant input versions, output digests and evidence references. Show the actual print meshes together in their declared assembly placements for a fit review. Keep a cosmetic GLB review scoped to appearance. Compare staged release files with the reviewed set. A changed file loses that review association until checked again. Equivalent regenerated geometry may be demonstrated by a fresh check. Preserve historical releases.

**OP-107 · Is a new tool justified?** An existing project view may answer the question with no new dependency. A maintainer-provisioned tool such as text-to-cad could provide a repeatable section image for a concealed feature. Test only if needed, on the same input with a known internal detail. Compare accuracy, time to usable evidence and setup burden. Keep the existing route if adequate. A new route needs explicit maintainer selection, version and supported inputs. No install or runtime fallback by agents. This decision does not block the rest of the plan.

## Implementation milestones

### A. Make project context discoverable

- Use the existing Markdown entry points to link project identity, source selection, build outputs, verification, publication and recovery. Each entry points to the relevant code or document and, where useful, a short example. Link native help for tool syntax.
- Reconcile [agent interface](../../../specifications/agent-interface/spec.md) language requiring a cadcon command for every artifact with native specialist execution. Scope the [external binary rules](../../../specifications/external-binaries/spec.md) for managed downloads separately from approved system installations and Python dependencies. Align AGENTS.md and WORKFLOW.md, including the outdated project-local output location. Keep existing provisioning mechanisms for their intended use.
- Document one route per supported operation and input type, availability, known limits and the outcome when unavailable. Separate maintainer setup from agent use. Keep tool comparisons out of the agent index.

**Done when** an agent can start from either repository, find the correct project and native documentation and report an unavailable capability without installing or substituting anything.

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

A and B can proceed independently. C can start with disposable fixtures. D needs resolved project IDs and the evidence associations from B and C. Use temporary publication roots for tests. Changes to private projects, real releases and public publication are separate actions.

The largest risks are duplicated project metadata, stale claims after edits and accidental disclosure. Prefer links to existing records, invalidate only dependent claims and test the publication boundary. If a criterion cannot be checked, keep it visible and explain why.

Close when the [acceptance cases](test.md) have recorded outcomes, OP-105 and OP-106 have a maintainer decision, and OP-107 is either assigned or explicitly deferred. Update durable specifications, repository guidance and the plan index with the implemented behavior. Record any remaining physical questions without treating them as software failures.
