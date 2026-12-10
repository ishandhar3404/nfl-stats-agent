---
name: specification-to-plan
license: Apache-2.0
description: |
  Analyzes an existing SPECIFICATION.md document in the workspace and generates a detailed, step-by-step implementation plan saved to PLAN.md. Use after completing a specification phase to transition into structured execution planning.
metadata:
  version: v1
  publisher: user
---

# Specification to Plan

This skill reads an authoritative `SPECIFICATION.md` document from the workspace root and transforms it into a concrete, actionable, and testable implementation plan emitted directly to `PLAN.md`.

## Execution Workflow

### Step 1: Analyze `SPECIFICATION.md` & Existing Workspace
- Inspect `./SPECIFICATION.md` in the workspace root.
- Parse key requirements: core architecture, data schemas, API contracts, design trade-offs, edge cases, and task breakdowns.
- Inspect current workspace files to distinguish existing baseline code from missing components.

### Step 2: Construct Phased Execution Blueprint
Organize implementation steps into sequential phases:
- **Phase 1: Environment & Core Setup**: Dependencies, directory structures, environment variables, base types/schemas.
- **Phase 2: Core Domain & Data Layer**: Database models, state handling, domain logic, and core algorithms.
- **Phase 3: APIs, Interfaces & Components**: Endpoints, UI views, background workers, or external services.
- **Phase 4: Edge Cases & Resilience**: Validation rules, retry mechanisms, rate limits, and failure fallback handling.
- **Phase 5: Verification & Quality Assurance**: Test suites (unit/integration), build validation, and specification compliance checks.

### Step 3: Emit `PLAN.md`
Create or overwrite `PLAN.md` in the workspace root (`./PLAN.md`).

The emitted `PLAN.md` MUST include:
1. **Overview**: Summary of the build goal linked to `SPECIFICATION.md`.
2. **Prerequisites & Dependencies**: Environment requirements and libraries to install.
3. **Phased Task Breakdown**: Granular tasks with explicit details for each:
   - Target file paths to create or edit.
   - Specific component or logic implementation details.
   - Empirical verification commands (e.g., unit test command, build command, or execution script).
4. **Completion Criteria**: Definition of done for each phase and overall project readiness.
