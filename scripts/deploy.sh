#!/usr/bin/env bash
# One-command, idempotent deploy: empty minikube -> running app.
set -euo pipefail
cd "$(dirname "$0")/.."

K8S_VERSION="${K8S_VERSION:-v1.30.2}"   # matches the local kubectl client to avoid version skew
NS=loantrack

[[ -f .env ]] || { echo "ERROR: .env missing. Run: cp .env.example .env"; exit 1; }
set -a; source .env; set +a

echo "==> Starting minikube (no-op if already running)"
minikube status >/dev/null 2>&1 || minikube start --driver=docker --kubernetes-version="$K8S_VERSION"

echo "==> Building images inside minikube"
minikube image build -t loantrack-backend:v1 backend
minikube image build -t loantrack-frontend:v1 frontend

echo "==> Applying manifests"
kubectl apply -f k8s/00-namespace.yaml
kubectl apply -f k8s/01-configmap.yaml

# Secret is built from .env, never stored in git.
kubectl -n "$NS" create secret generic db-credentials \
  --from-literal=POSTGRES_USER="$POSTGRES_USER" \
  --from-literal=POSTGRES_PASSWORD="$POSTGRES_PASSWORD" \
  --dry-run=client -o yaml | kubectl apply -f -

# Schema and seed come from the same SQL files Compose uses.
kubectl -n "$NS" create configmap db-init \
  --from-file=db/migrations/001_create_loans.sql \
  --from-file=db/seed/002_seed_loans.sql \
  --dry-run=client -o yaml | kubectl apply -f -

kubectl apply -f k8s/10-postgres.yaml
kubectl -n "$NS" rollout status statefulset/postgres --timeout=180s
kubectl apply -f k8s/20-backend.yaml
kubectl apply -f k8s/30-frontend.yaml
kubectl -n "$NS" rollout status deployment/backend --timeout=180s
kubectl -n "$NS" rollout status deployment/frontend --timeout=180s

echo
echo "Done. Open the app with:"
echo "  minikube service frontend -n $NS"
echo "(prints a URL like http://127.0.0.1:PORT; keep that terminal open)"
