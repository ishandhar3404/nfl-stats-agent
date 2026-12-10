---
name: pre-deploy-test-application
license: Apache-2.0
description: |
  Implements, configures, and executes a comprehensive set of pre-deployment validation tests (unit, integration, static analysis, build verification) for an application before deployment. Emits empirical execution results and a readiness verdict to PRE-TEST.md. Use after code implementation is completed but prior to deployment.
metadata:
  version: v1
  publisher: user
---

# Pre-Deploy Test Application

This skill validates an application's production readiness by discovering or authoring missing test suites, executing all verification stages (static analysis, unit/integration tests, build checks), and emitting an authoritative test execution report to `PRE-TEST.md`.

## Execution Workflow

### Step 1: Inspection & Test Gap Analysis
- Inspect project files to identify existing test runners, linters, and build commands (e.g., `pytest`, `jest`, `cargo test`, `go test`, `npm test`, `eslint`, `tsc`, `ruff`).
- Cross-reference `SPECIFICATION.md` and `PLAN.md` (if present in the workspace) to ensure all critical features, endpoints, and edge cases have test coverage.

### Step 2: Implement Missing Pre-Deployment Tests
- If critical functionality or spec-defined edge cases lack test coverage, write or expand test files in the workspace test directory (e.g., `tests/`, `__tests__/`, `src/test/`).
- Ensure test coverage spans:
  - **Unit Tests**: Domain logic, state transformations, utility functions.
  - **Integration & API Tests**: Request/response contracts, mock service boundaries, database queries.
  - **Static Analysis & Type Checking**: Linting, type checking (`tsc`, `mypy`, `pyright`, `eslint`).
  - **Build Verification**: Clean production compilation check (`npm run build`, `cargo build --release`, `python -m build`).

### Step 3: Execute Test Suite & Capture Empirical Evidence
- Execute static analysis, unit/integration tests, and build checks via terminal commands.
- Record precise metrics: total tests run, passes, failures, skips, test duration, and code coverage (if available).
- Do NOT mask, ignore, or swallow test failures. If errors occur, capture exact logs and tracebacks.

### Step 4: Emit `PRE-TEST.md`
Create or overwrite `PRE-TEST.md` in the workspace root (`./PRE-TEST.md`).

The generated `PRE-TEST.md` MUST include:
1. **Deployment Readiness Verdict**: Prominent `PASS (READY FOR DEPLOYMENT)` or `FAIL (DEPLOYMENT BLOCKED)` header.
2. **Execution Metadata**: Timestamp, test environment, runtime platform, commit/branch info (if git is used).
3. **Test Execution Matrix**: Summary table covering:
   | Test Suite / Category | Status | Total | Passed | Failed | Duration |
   | :--- | :--- | :--- | :--- | :--- | :--- |
4. **Detailed Failure Diagnostics**: Un-truncated error tracebacks, failing assertions, and recommended remediation for any failed tests.
5. **Code Coverage Summary**: Percentage of statements/lines/branches covered by test suites (if coverage tool is active).
6. **Pre-Deploy Sign-Off Checklist**: Final checklist items (e.g., clean build, zero linter errors, no security vulnerabilities) required before deployment proceed.
