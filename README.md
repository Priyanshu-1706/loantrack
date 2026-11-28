# LoanTrack

LoanTrack is a three-tier loan management application built using Flask, PostgreSQL, HTML, Nginx, Docker Compose and Kubernetes.

## Architecture

- **Frontend:** HTML served through Nginx
- **Backend:** Python Flask REST API
- **Database:** PostgreSQL 16
- **Containerization:** Docker and Docker Compose
- **Orchestration:** Kubernetes (Minikube)

## Features

- View loan records.
- Add new loan records.
- REST API for loan management.
- Health and readiness endpoints.
- PostgreSQL database migrations and seed data.
- Persistent database storage.
- Docker multi-stage backend build and non-root containers.
- Kubernetes scaling, self-healing, rolling updates and rollback.

## Project Structure

```text
loantrack/
├── backend/
├── frontend/
├── db/
│   ├── migrations/
│   └── seed/
├── k8s/
├── scripts/
├── docs/
│   └── kubernetes/
├── docker-compose.yml
├── .env.example
└── EVIDENCE.md
```

## Prerequisites

- Docker and Docker Compose
- kubectl
- Minikube (for Kubernetes deployment)

## Run Locally with Docker Compose

1. Clone the repository:

   ```bash
   git clone https://github.com/Priyanshu-1706/loantrack.git
   cd loantrack
   ```

2. Create the environment file:

   ```bash
   cp .env.example .env
   ```

3. Update the database password in `.env`.

4. Build and start the application:

   ```bash
   docker compose up -d --build
   ```

5. Open the frontend:

   http://localhost:8080

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/loans` | List loans |
| POST | `/loans` | Add a loan |
| GET | `/healthz` | Application health |
| GET | `/readyz` | Database readiness |

When accessed through the frontend Nginx proxy, API requests use the `/api` prefix.

## Kubernetes Deployment

1. Start Minikube:

   ```bash
   minikube start
   ```

2. Review Kubernetes manifests and configure the database Secret using the example manifest.

3. Deploy the application:

   ```bash
   ./scripts/deploy.sh
   ```

4. Check resources:

   ```bash
   kubectl get all,pvc -n loantrack
   ```

5. Access the frontend:

   ```bash
   minikube service frontend -n loantrack
   ```

## Evidence and Documentation

- [Testing Evidence](EVIDENCE.md)
- Kubernetes resource evidence: `docs/kubernetes/`
- Docker UI screenshot: `docs/ui-docker.png`

## License

This project was developed as part of a DevOps/SRE assignment.
