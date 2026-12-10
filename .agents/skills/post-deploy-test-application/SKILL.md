---
name: post-deploy-test-application
license: Apache-2.0
description: |
  Implements, configures, and executes a comprehensive set of post-deployment verification tests for an application deployed to Google Cloud Run. Validates service health, HTTP endpoints, business functionality, and Cloud Run-specific metrics (logs, latency, cold starts, container status). Emits results to POST-TEST.md. Use immediately after deploying a Cloud Run service.
metadata:
  version: v1
  publisher: user
---

# Post-Deploy Test Application (Cloud Run)

This skill validates the operational readiness, health, and functionality of an application following its deployment to Google Cloud Run. It executes synthetic smoke tests, endpoint verification, and Cloud Run platform audits, recording all findings in `POST-TEST.md`.

## Execution Workflow

### Step 1: Cloud Run Service Discovery & Inspection
- Query Cloud Run service details using `gcloud run services describe <SERVICE_NAME> --region=<REGION> --format=json`.
- Extract key deployment metadata:
  - Deployed Service URL
  - Active Revision ID & Traffic split percentage (ensure 100% traffic allocation)
  - Container Image Digest
  - Service Environment Variables & Secrets bindings
  - Resource allocations (Memory, CPU limit, Concurrency setting)
  - Ingress settings & IAM invoker policies (`roles/run.invoker`)

### Step 2: Execute Post-Deployment Validation Suite
Execute verification across 4 target domains:

1. **Service Availability & Infrastructure Check**:
   - Ping root URL and `/healthz`, `/health`, or `/ready` endpoints.
   - Verify HTTPS certificate validity and HTTP status codes (`200 OK`).
   - Validate proper header responses (`Content-Type`, CORS headers, Security headers).

2. **HTTP Endpoints & API Contract Tests**:
   - Issue HTTP requests across key endpoints defined in `SPECIFICATION.md`.
   - Validate response body schemas, status codes, and error responses.

3. **End-to-End Application Functionality**:
   - Perform smoke tests covering critical user workflows and transactions.
   - Confirm successful downstream connectivity (Cloud SQL, BigQuery, Firestore, Redis, Cloud Storage).

4. **Cloud Run Platform & Observability Audits**:
   - **Cold Start & Latency**: Test initial container spin-up response latency vs. warm instance latency.
   - **Cloud Logging Audit**: Query Cloud Logging (`gcloud logging read`) for container startup errors, unhandled exceptions, or memory allocation warnings (`Container terminated due to memory limit`).
   - **Revision & Traffic Alignment**: Ensure traffic is routed cleanly to the newest revision without regression on secondary revisions.

### Step 3: Emit `POST-TEST.md`
Create or overwrite `POST-TEST.md` in the workspace root (`./POST-TEST.md`).

The generated `POST-TEST.md` MUST contain:
1. **Post-Deployment Verdict**: Prominent `PASS (SERVICE OPERATIONAL)` or `FAIL (SERVICE DEGRADED / UNHEALTHY)` header.
2. **Cloud Run Service Metadata**:
   - Service Name, Region, Service URL
   - Revision ID, Image Digest, Traffic Split %
   - Assigned Memory/CPU & Concurrency limits
3. **Validation Summary Matrix**:
   | Test Domain | Test Case / Endpoint | Status | Latency / Status Code | Notes |
   | :--- | :--- | :--- | :--- | :--- |
4. **Cloud Run Platform Audit Details**:
   - Cold Start Latency vs. Warm Response Time
   - Cloud Logging Error & Warning Summary
   - IAM Invoker & Authentication status
5. **Detailed Failure Diagnostics**: Tracebacks, unexpected HTTP status codes, or log entries for any failed test.
6. **Post-Deployment Verification Sign-Off**: Final operational sign-off checklist confirming live production health.
