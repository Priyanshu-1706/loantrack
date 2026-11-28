
# LoanTrack Troubleshooting Log

## 1. Backend Database Connection Failure

**Symptom:**
Backend could not connect to PostgreSQL because the database service was unavailable. Logs showed connection errors and retry warnings.

**Diagnosis:**
- Checked backend logs using `docker compose logs backend`.
- Checked database container status using `docker compose ps`.
- Checked `/healthz` and `/readyz` endpoints.

**Root Cause:**
The backend started before PostgreSQL was available. Database hostname resolution/connection failed during startup.

**Fix:**
- Started the PostgreSQL service.
- Backend retried the connection using exponential backoff.
- Database connection pool became ready automatically.

**Verification:**
- `/healthz` returned HTTP 200.
- `/readyz` returned HTTP 503 while the database was unavailable.
- After database recovery, `/readyz` became healthy and backend logs confirmed database connection.

## 2. Controlled Test: PostgreSQL Pod Recovery in Kubernetes

**Symptom:**
The PostgreSQL pod was manually deleted during a recovery test.

**Diagnosis:**
- Checked PostgreSQL pod status using `kubectl get pods -n loantrack`.
- Checked StatefulSet using `kubectl get statefulset -n loantrack`.
- Checked persistent volume claim using `kubectl get pvc -n loantrack`.

**Root Cause:**
The PostgreSQL pod was intentionally deleted to test Kubernetes self-healing.

**Fix:**
- Kubernetes StatefulSet automatically created a replacement pod.
- Waited for the replacement pod to become Ready.

**Verification:**
- PostgreSQL pod returned to `1/1 Running`.
- PVC remained `Bound`.
- Queried the loans API after recovery.
- Existing loan records were still available.

## 3. Controlled Test: Backend Pod Self-Healing

**Symptom:**
One backend pod was manually deleted during the Kubernetes recovery test.

**Diagnosis:**
- Checked backend pods using `kubectl get pods -n loantrack`.
- Checked Deployment status using `kubectl get deployment backend -n loantrack`.

**Root Cause:**
The pod was intentionally deleted to verify Kubernetes Deployment self-healing.

**Fix:**
- Kubernetes ReplicaSet automatically created a replacement backend pod.
- Waited for the replacement pod to become Ready.

**Verification:**
- Backend Deployment returned to 3/3 Ready replicas.
- The replacement pod reached `1/1 Running`.
- Backend API requests succeeded after recovery.
