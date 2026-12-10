---
name: secure-cloud-run-deployment
description: Deploy a containerized application to Google Cloud Run using Secret Manager for API credentials.
---

# Secure Cloud Run Deployment

1. Verify the active Google Cloud project.
2. Run application tests before deployment.
3. Verify that the Dockerfile exists.
4. Store API keys in Google Secret Manager.
5. Grant the application service account access to the required secrets only.
6. Build the application container using Cloud Build.
7. Deploy the container to Cloud Run using --set-secrets to inject API keys as environment variables.
8. Never hardcode API keys in source code, Dockerfiles, or Git commits.
9. Verify the deployed application and its health endpoint.
10. Document the deployment commands without exposing credentials.
11. Save the deployed application URL in project_url.txt.
