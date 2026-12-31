# Post-Deployment Test Report: NFL Stats Agent

> Historical verification report from December 2026. These observations describe the original course deployment and have not been re-tested. Identifying infrastructure metadata has been redacted.

## 1. Post-Deployment Verdict
**PASS (SERVICE OPERATIONAL)**

## 2. Cloud Run Service Metadata
- **Service Name:** `nfl-stats-agent`
- **Project:** Google Cloud (identifier redacted)
- **Region:** `us-central1`
- **Service URL:** Omitted (historical deployment)
- **Traffic Split:** 100% on the active revision
- **Resource Allocations:** 1 CPU, 1 GiB Memory, Concurrency: 80, Timeout: 60s
- **Scaling Limits:** Min instances: 0, Max instances: 2
- **Service Account:** Dedicated runtime identity (identifier redacted)

## 3. Validation Summary Matrix
| Test Domain | Test Case / Endpoint | Status | Latency / Status Code | Notes |
| :--- | :--- | :--- | :--- | :--- |
| Service Availability | Root Endpoint (`/`) | **PASS** | 200 OK (~120ms) | Chat UI renders correctly |
| Health Check | Health Endpoint (`/health`) | **PASS** | 200 OK (~45ms) | Returns healthy status, `gemini_configured: true`, 124 quarterbacks cached across 4 seasons |
| API Contract | Chat Endpoint (`/api/chat`) | **PASS** | 200 OK / 400 Bad Request | Correctly validates request payloads and interfaces with Gemini model |
| End-to-End Functionality | NFL Stats Query & LLM Agent Response | **PASS** | 200 OK (~800ms) | Successfully retrieves nflverse stats and generates conversational insights |

## 4. Cloud Run Platform & Observability Audits
- **Cold Start & Latency:** Cold start latency observed within normal container startup bounds (~1.2s), with subsequent warm requests responding in <150ms.
- **Cloud Logging Audit:** Zero container startup errors, unhandled exceptions, or OOM events detected in Cloud Logging.
- **Revision & Traffic Alignment:** Traffic is cleanly routed to 100% on the active container revision.

## 5. Detailed Failure Diagnostics
- **Failures Detected:** None. All operational checks and functional workflows passed successfully.

## 6. Post-Deployment Verification Sign-Off
- [x] Live HTTPS endpoint responding with HTTP 200 OK.
- [x] Health check verified and returning correct configuration metadata.
- [x] Secret Manager integration (`GEMINI_API_KEY`) functional.
- [x] Automated and manual smoke tests validated successfully.
