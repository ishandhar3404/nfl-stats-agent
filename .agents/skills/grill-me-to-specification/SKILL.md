---
name: grill-me-to-specification
license: Apache-2.0
description: |
  Interviews the user relentlessly about a plan, feature request, or system design until reaching a shared understanding, exploring the codebase when necessary. Upon completion of the interview, automatically synthesizes all resolved decisions and emits a formal, comprehensive SPECIFICATION.md file. Use when the user wants to stress-test a design and produce a binding software specification.
metadata:
  version: v1
  publisher: user
---

# Grill Me to Specification

This skill conducts a rigorous, Socratic interrogation loop to refine system architecture and feature designs, culminating in an authoritative `SPECIFICATION.md` file emitted directly to the workspace.

## Execution Workflow

### Step 1: Pre-Interview Codebase Exploration
Before asking questions, inspect the codebase to establish background context:
- Search for existing components, schemas, interfaces, and test setups.
- Do not ask questions that can be answered by exploring the workspace.

### Step 2: Relentless Interrogation & Decision Tree Traversal
- Interrogates every aspect of the proposed plan or design.
- Traverse the decision tree branch-by-branch, resolving dependencies between technical choices sequentially.
- Ask targeted, probing questions about:
  - **Architecture & Interfaces**: Component boundaries, API specs, communication protocols.
  - **Data Models & State**: Schema definitions, persistence, state transitions.
  - **Edge Cases & Failure Modes**: Error handling, retries, degradation strategies.
  - **Trade-offs**: Performance vs. simplicity, speed vs. maintainability.
- Use structured question tools (`ask_question`) where appropriate to present recommended options clearly.

### Step 3: Emitting `SPECIFICATION.md`
When all branches of the decision tree are resolved and shared understanding is complete, create or overwrite `SPECIFICATION.md` in the workspace root (`./SPECIFICATION.md`).

The generated `SPECIFICATION.md` MUST contain:
1. **Title & Executive Summary**: Concise overview of the feature/system and its key objectives.
2. **System Architecture & Design**: Structural overview with Mermaid diagrams (`flowchart`, `sequenceDiagram`, etc.) visualizing data flows and component relationships.
3. **Data Schemas & API Contracts**: Explicit types, request/response payloads, or function signatures.
4. **Resolved Design Decisions**: Record of all design choices made during the interview along with their explicit rationale.
5. **Edge Cases & Error Handling**: Rules for boundary conditions, invalid inputs, and failure recovery.
6. **Implementation Task Breakdown**: Ordered list of granular engineering tasks ready for execution.
