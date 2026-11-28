## Architecture Diagram

```text
                 Users / Browser
                       |
                       | HTTP :8080
                       v
              Frontend (Nginx)
                       |
                       | /api proxy
                       | HTTP :8000
                       v
               Backend (Flask)
                       |
                       | PostgreSQL :5432
                       v
                PostgreSQL 16
                       |
                       v
                Persistent Volume
```

### Kubernetes Architecture

```text
                 Browser
                    |
                    v
             Frontend NodePort
                 :30080
                    |
                    v
             Frontend Service
                    |
                    v
             Frontend Pod (Nginx)
                    |
                    v
             Backend Service
                 :8000
                    |
             Backend Pods
                    |
                    v
              Database Service
                 :5432
                    |
                    v
             PostgreSQL StatefulSet
                    |
                    v
                 PVC (1Gi)
```

## Application Ports

| Component | Port | Purpose |
|---|---:|---|
| Frontend | 8080 | HTTP access |
| Frontend NodePort | 30080 | Kubernetes external access |
| Backend | 8000 | Flask REST API |
| PostgreSQL | 5432 | Database connection |

## Design Decisions

### Backend Base Image
A lightweight Python base image is used to reduce image size and unnecessary packages. A multi-stage Docker build separates build-time dependencies from the final runtime image.

### PostgreSQL StatefulSet
PostgreSQL runs as a StatefulSet because it requires stable identity and persistent storage. A PVC ensures database data survives pod replacement.

### Health and Readiness Probes
- `/healthz` checks whether the application process is running without depending on the database.
- `/readyz` checks database connectivity and indicates whether the backend is ready to serve requests.

### CPU and Memory Limits
CPU and memory requests help Kubernetes schedule containers. Limits prevent containers from consuming unlimited cluster resources.

### Kubernetes Secrets
Kubernetes Secrets are used to provide database credentials to application containers. Base64 encoding is not encryption. For production, use a managed secrets service or an encrypted secret-management solution with appropriate access controls.

## Deployment Script

The project includes a deployment script that builds images inside Minikube, creates the required Kubernetes configuration and Secret, applies manifests in the correct order, and waits for application rollouts.

Run:

```bash
./scripts/deploy.sh
```

The script requires Minikube, kubectl and a configured `.env` file.

## Project Versions

## Project Versions

| Component | Version |
|---|---|
| Docker | 27.3.1 |
| Docker Compose | Verify with `docker compose version` |
| kubectl | v1.30.2 |
| Minikube | v1.39.0 |
| Python | 3.12-slim |
| PostgreSQL | 16 |
| Nginx | 1.27-alpine |


