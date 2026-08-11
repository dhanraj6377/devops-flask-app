# DevOps Challenge: Minimal Production-Style Application Stack

## Overview
This repository contains the solution for the 90-Minute DevOps Infrastructure Challenge. It demonstrates a complete end-to-end deployment of a minimal application stack using Kubernetes, Jenkins for CI/CD, and GitHub Container Registry (GHCR) for image hosting.

## Architecture & Tools
* **Application:** Python Flask (Backend)
* **Database/Dependency:** Redis
* **Containerization:** Docker
* **CI/CD:** Jenkins (Pipeline)
* **Container Registry:** GitHub Container Registry (GHCR)
* **Kubernetes:** `kind` (Kubernetes IN Docker)

## Project Structure
```text
.
├── app/
│   ├── app.py              # Flask application code
│   ├── requirements.txt    # Python dependencies
│   └── Dockerfile          # Containerization instructions
├── k8s/
│   ├── redis.yaml          # Redis Deployment & Service
│   └── app.yaml            # Flask App Deployment & NodePort Service (with Probes)
└── Jenkinsfile             # Jenkins CI/CD pipeline configuration
```

## Prerequisites
* Docker Desktop running.
* `kind` installed and a cluster running (`kind create cluster`).
* Jenkins running locally with Docker executable in its `PATH`.
* A GitHub Personal Access Token (PAT) with `write:packages` and `read:packages` permissions.

## Setup Instructions

### 1. Kubernetes Secret for GHCR
To allow the `kind` cluster to pull images from GHCR, create a Kubernetes secret:
```bash
kubectl create secret docker-registry github-registry-secret \
  --docker-server=ghcr.io \
  --docker-username=dhanraj6377 \
  --docker-password=<YOUR_GITHUB_PAT>
```

### 2. Jenkins Setup
1. Add global credentials in Jenkins (ID: `dockerhub-credentials`) containing your GitHub username and PAT.
2. Ensure Docker is in the Jenkins PATH (`Manage Jenkins` -> `System` -> `Global properties` -> `Environment variables` -> `PATH+EXTRA` = `/usr/local/bin:/opt/homebrew/bin`).
3. Create a new Pipeline job pointing to this GitHub repository (`https://github.com/dhanraj6377/devops-flask-app.git`).

## CI/CD Pipeline Flow
The Jenkins pipeline (`Jenkinsfile`) automates the following steps:
1. **Checkout:** Clones the code from the GitHub repository.
2. **Build:** Builds the Docker image for the Flask application.
3. **Push:** Authenticates securely with GHCR using Jenkins credentials and pushes the image.
4. **Deploy:** Applies the Kubernetes manifests (`redis.yaml` and `app.yaml`) and waits for the rollout to complete successfully.

## Reliability Improvement: Probes
**Implemented:** Liveness and Readiness Probes.
* **Why:** To ensure Kubernetes only routes traffic to the Flask application when it is fully ready and successfully connected to the Redis database.
* **Problem Solved:** Prevents 500 errors for end-users if the database connection drops or the backend takes too long to initialize. If the liveness probe fails, Kubernetes automatically restarts the pod.
* **Tradeoff:** Introduces slight overhead on the database because every pod pings Redis frequently (every 5-10 seconds). In a large-scale cluster, this could cause unnecessary database strain.

## Intentional Failure Simulation & Debugging
During the demo, a failure was intentionally introduced to demonstrate debugging capabilities:
1. **The Failure:** Modified the `REDIS_HOST` environment variable in `k8s/app.yaml` to an unresolvable hostname (`redis-typo`).
2. **Symptoms:** Running `kubectl get pods` showed the Flask pods failing to reach the `READY 1/1` state.
3. **Debugging Steps:**
   * Checked pod events: `kubectl describe pod <flask-app-pod-name>` revealed `Warning: Unhealthy - Readiness probe failed`.
   * Checked environment variables: `kubectl exec -it <pod-name> -- env | grep REDIS` showed the incorrect hostname.
4. **Resolution:** Fixed the typo in the manifest, reapplied it (`kubectl apply -f k8s/app.yaml`), and verified the pods stabilized into a `Running` state.

## Tradeoffs & Production Considerations
To complete the assignment within the time limit, certain simplifications were made:
1. **Storage:** Redis is deployed without Persistent Volumes (PVC). In production, a managed service (like AWS ElastiCache) or a StatefulSet with PVCs is required to prevent data loss upon pod restarts.
2. **Secrets Management:** The database connection strings/passwords (if applied) were kept simple. In a real-world scenario, tools like HashiCorp Vault, AWS Secrets Manager, or Kubernetes ExternalSecrets would be utilized.
3. **Ingress:** A simple `NodePort` was used for local access. A production environment would use an Ingress Controller (like NGINX or ALB) with TLS termination.
