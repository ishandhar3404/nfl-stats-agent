---
name: post-deploy-test-security
license: Apache-2.0
description: |
  Implements, configures, and executes a comprehensive set of post-deployment security checks for an application deployed to Google Cloud Run. Tests authentication, authorization, public access permissions, exposed secrets, insecure configurations, security headers, and common web vulnerabilities. Emits results to POST-SECURITY.md. Use after deploying a Cloud Run service to verify security posture.
metadata:
  version: v1
  publisher: user
---

# Post-Deploy Test Security (Cloud Run)

This skill conducts security verification tests and security posture audits for applications deployed to Google Cloud Run. It tests public access boundaries, IAM permissions, secrets management, HTTP security headers, authentication/authorization controls, and common web vulnerabilities, recording all findings in `POST-SECURITY.md`.

## Execution Workflow

### Step 1: Cloud Run Security Posture & IAM Audit
- Audit Cloud Run service IAM bindings via `gcloud run services get-iam-policy <SERVICE_NAME> --region=<REGION> --format=json`:
  - Check for `allUsers` or `allAuthenticatedUsers` assigned `roles/run.invoker`.
- Inspect service environment variables and configuration via `gcloud run services describe <SERVICE_NAME> --region=<REGION> --format=json`:
  - Verify that no plaintext API keys, passwords, database URIs, or tokens are present in environment variables. Ensure Google Secret Manager bindings are utilized instead.
  - Audit Ingress settings (`all`, `internal`, `internal-and-cloud-load-balancing`).

### Step 2: Execute Synthetic Security Tests
Execute tests across 6 key security domains:

1. **Authentication Verification**:
   - Test protected endpoints without credentials to confirm HTTP `401 Unauthorized`.
   - Test endpoints with malformed, expired, or tampered JWTs/tokens to verify proper rejection.

2. **Authorization & Access Control**:
   - Test endpoints with low-privilege credentials attempting high-privilege actions (BOLA/IDOR and RBAC boundary checks).

3. **Public Access & Perimeter Control**:
   - Verify unauthenticated public access matches intended architectural design in `SPECIFICATION.md`.

4. **Secrets & Sensitive Data Leakage Audit**:
   - Probe HTTP response headers and error endpoints to ensure stack traces, server banners (`X-Powered-By`, `Server`), internal IP addresses, or debug outputs are not exposed.

5. **Security Headers & Insecure Configuration Check**:
   - Audit required HTTP Security Headers:
     - `Strict-Transport-Security` (HSTS)
     - `Content-Security-Policy` (CSP)
     - `X-Frame-Options` (Clickjacking protection)
     - `X-Content-Type-Options: nosniff`
     - `Referrer-Policy`
     - `Permissions-Policy`
   - Audit CORS policy (`Access-Control-Allow-Origin`) to ensure wildcards (`*`) are not used alongside credentials.

6. **Common Web Vulnerabilities Check**:
   - Issue basic security probes for Reflection XSS, SQL/Command Injection resistance, and CSRF header enforcement on state-modifying requests (`POST`, `PUT`, `DELETE`).

### Step 3: Emit `POST-SECURITY.md`
Create or overwrite `POST-SECURITY.md` in the workspace root (`./POST-SECURITY.md`).

The generated `POST-SECURITY.md` MUST contain:
1. **Security Readiness Verdict**: `PASS (SECURE - NO CRITICAL / HIGH FINDINGS)` or `FAIL (CRITICAL / HIGH SECURITY VULNERABILITIES DETECTED)`.
2. **Cloud Run Security Configuration Summary**:
   - IAM Invoker Status (`allUsers` binding present: Yes/No)
   - Secret Manager Usage (Plaintext env secrets detected: Yes/No)
   - Ingress Policy & Service URL
3. **Security Finding Matrix**:
   | Domain | Security Check | Status | Severity | Details & Observed Header / Response |
   | :--- | :--- | :--- | :--- | :--- |
4. **Detailed Vulnerability Remediation**:
   - Explicit remediation commands (e.g., `gcloud run services remove-iam-policy-binding`, Secret Manager integration steps, or middleware header additions) for every failing check.
5. **Security Sign-Off Checklist**: Pre-flight security verification checklist.
