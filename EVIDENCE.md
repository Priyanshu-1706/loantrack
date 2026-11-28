# EVIDENCE

Environment: macOS, Docker 27.3.1, Git 2.50.1.

## Part B: Docker

### Images and size (backend under 300 MB)
```
$ docker images | grep loantrack
loantrack-frontend   latest   f57e445b0b0f   4 minutes ago   49.7MB
loantrack-backend    latest   e47b886e9ab3   4 minutes ago   171MB
```

### Non-root users
```
$ docker compose exec backend whoami
appuser
$ docker compose exec frontend whoami
nginx
```

### Containers healthy, only the frontend port is published
```
$ docker compose ps
NAME                   SERVICE    STATUS                        PORTS
loantrack-backend-1    backend    Up About a minute (healthy)   8000/tcp
loantrack-db-1         db         Up About a minute (healthy)   5432/tcp
loantrack-frontend-1   frontend   Up About a minute (healthy)   0.0.0.0:8080->8080/tcp
```

### Health endpoints through the frontend proxy
```
$ curl -s localhost:8080/api/healthz
{"pod":"7aa9145121f1","status":"ok"}
$ curl -s localhost:8080/api/readyz
{"pod":"7aa9145121f1","status":"ready"}
```

## Part C: Database and connectivity

### Row added in the UI is visible in the DB container
```
$ docker compose exec db psql -U loantrack -d loantrack -c "SELECT id, borrower_name, property_city FROM loans ORDER BY id;"
 id | borrower_name | property_city
----+---------------+---------------
  1 | Aarav Sharma  | Prayagraj
  2 | Priya Verma   | Lucknow
  3 | Rohan Gupta   | Delhi
  4 | Sneha Singh   | Varanasi
  5 | Vikram Yadav  | Kanpur
  6 | Anjali Mishra | Mumbai
  7 | cdfvgbhnm     | msam
(7 rows)
```
Row 7 was added through the UI form.

### Backend started before the database: retry with backoff, then recovery
```
$ docker compose down
$ docker compose up -d --no-deps backend
$ docker compose logs backend
backend-1  | WARNING db not ready (attempt 2): could not translate host name "db" to address: Name or service not known | retrying in 2s
backend-1  | WARNING db not ready (attempt 3): could not translate host name "db" to address: Name or service not known | retrying in 4s
backend-1  | WARNING db not ready (attempt 4): could not translate host name "db" to address: Name or service not known | retrying in 8s
healthz 200
readyz 503

$ docker compose up -d db
$ docker compose logs backend | tail -5
backend-1  | WARNING readyz failed: database pool not ready
backend-1  | WARNING db not ready (attempt 5): could not translate host name "db" to address: Name or service not known | retrying in 16s
backend-1  | 2026-11-28 09:12:02,315 INFO database connected on attempt 6, pool ready
```
While the DB was down, /healthz stayed 200 and /readyz returned 503. The backend did not crash and recovered on its own.

### Persistence
```
$ docker compose down && docker compose up -d
$ docker compose exec db psql -U loantrack -d loantrack -c "SELECT count(*) FROM loans;"
 count
-------
     7

$ docker compose down -v && docker compose up -d
$ docker compose exec db psql -U loantrack -d loantrack -c "SELECT count(*) FROM loans;"
 count
-------
     6
```
`down` keeps the named volume, so data survived (7 rows). `down -v` deleted the volume, so the DB was rebuilt from the migration and seed (6 rows, my added row is gone).

## UI screenshot (Docker)
![UI on Docker](docs/ui-docker.png)

## Part D: Kubernetes
TODO
