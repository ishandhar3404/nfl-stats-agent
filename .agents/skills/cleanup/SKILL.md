---
name: cleanup
license: Apache-2.0
description: |
  Safely cleans up and de-provisions resources created for the Guestbook application. Deletes the Google Cloud Run service guestbook-service in us-central1, checks and cleans up application-specific database resources, and removes Guestbook application source and test files while strictly preserving all custom skills in .agents/skills/. Requires explicit user confirmation prior to EACH deletion action.
metadata:
  version: v1
  publisher: user
---

# Guestbook Application Cleanup Skill

This skill provides a safe, step-by-step procedure for tearing down and deleting resources associated with the **Guestbook Application**, both on Google Cloud Platform and locally in the workspace.

> [!CAUTION]
> **Safety Rules & Safeguards**:
> 1. **Explicit Approval per Deletion**: You MUST ask for user approval prior to EACH deletion operation (Cloud Run deletion, database resource deletion, local file removal).
> 2. **Pre-Deletion Inventory Display**: Always list and show the user the exact list of resources or files that will be deleted BEFORE requesting approval or executing any command.
> 3. **Preserve Skills Directory**: NEVER delete `.agents/skills/` or any custom skill instructions.
> 4. **Preserve Unrelated GCP Resources**: NEVER delete or modify the Google Cloud Project (`gcloud projects delete`) or resources belonging to previous labs/other applications.

---

## 📋 Cleanup Execution Plan

### Step 1: Pre-Cleanup Inventory & Inspection
Before initiating any deletions, inspect and prepare a comprehensive manifest of target resources:

1. **Cloud Run Service**:
   - Verify existence of `guestbook-service` in region `us-central1`:
     ```bash
     gcloud run services describe guestbook-service --region=us-central1 --format="value(status.url)"
     ```
   - Target resource to delete: `Cloud Run Service: guestbook-service (region: us-central1)`

2. **Backend Database Verification**:
   - Verify storage architecture used by the Guestbook application.
   - *Note*: The Guestbook application uses **in-memory storage** within the Flask container.
   - Confirm no dedicated Cloud SQL instances, Firestore databases, or BigQuery datasets were created specifically for this service.
   - **Do NOT delete** any existing Cloud SQL instances, Spanner instances, or BigQuery datasets belonging to other applications or previous labs.

3. **Workspace File & Artifact Inventory**:
   - List all local files and directories created for the Guestbook application:
     - Application source & tests: `app.py`, `test_app.py`, `templates/`, `Dockerfile`, `.dockerignore`, `requirements.txt`
     - Documentation & Reports: `SPECIFICATION.md`, `PLAN.md`, `PRE-TEST.md`, `POST-TEST.md`, `POST-SECURITY.md`, `LOG.md`
     - Virtual environment & caches: `.venv/`, `__pycache__/`
   - Confirm preserved items:
     - `.agents/skills/` (MUST BE PRESERVED)
     - `.git/` repository structure

---

### Step 2: Delete Cloud Run Service (`guestbook-service`)

1. **Display Target Action**:
   - Present the exact deletion command and resource details to the user:
     ```
     Target: Cloud Run Service 'guestbook-service' in region 'us-central1'
     Command: gcloud run services delete guestbook-service --region=us-central1 --quiet
     ```

2. **Request User Approval**:
   - Prompt the user for explicit confirmation before executing the Cloud Run deletion.

3. **Execute Deletion**:
   - Upon receiving explicit approval, run:
     ```bash
     gcloud run services delete guestbook-service --region=us-central1 --quiet
     ```
   - Confirm successful deletion by checking service status.

---

### Step 3: Database & Backend Resource Cleanup

1. **Verify Backend Status**:
   - Confirm that the Guestbook app ran strictly with in-memory Python list storage.

2. **Action**:
   - If any database resources were created specifically for Guestbook, display them to the user, request explicit approval, and delete them.
   - If no dedicated database resources exist (default), report: *"No dedicated backend database resources found (in-memory storage was used)."*
   - Ensure no project-level databases or external lab resources are touched.

---

### Step 4: Workspace Source & Artifact File Cleanup

1. **Display Target Files**:
   - Present the full file manifest to be deleted:
     ```
     Files/Directories to delete:
     - app.py
     - test_app.py
     - templates/
     - Dockerfile
     - .dockerignore
     - requirements.txt
     - SPECIFICATION.md
     - PLAN.md
     - PRE-TEST.md
     - POST-TEST.md
     - POST-SECURITY.md
     - LOG.md
     - .venv/
     - __pycache__/

     Preserved directories:
     - .agents/skills/ (Preserved)
     - .git/ (Preserved)
     ```

2. **Request User Approval**:
   - Prompt the user for explicit confirmation before removing local workspace files.

3. **Execute File Cleanup**:
   - Upon receiving explicit approval, remove the target files:
     ```bash
     rm -rf app.py test_app.py templates Dockerfile .dockerignore requirements.txt SPECIFICATION.md PLAN.md PRE-TEST.md POST-TEST.md POST-SECURITY.md LOG.md .venv __pycache__
     ```
   - Verify remaining directory contents to ensure `.agents/skills/` remains intact.

---

### Step 5: Verification & Completion Report

1. Confirm `guestbook-service` no longer exists in Cloud Run.
2. Confirm workspace clean status while verifying `.agents/skills/` is preserved.
3. Provide summary report of all completed deletion actions.
