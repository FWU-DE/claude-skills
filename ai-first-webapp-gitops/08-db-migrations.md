# Phase 8: Datenbankmigrationen

## Bootstrap: Neue Datenbank anlegen (Erstdeploy)

Bevor die erste Migration laufen kann, muss die Datenbank selbst existieren. Bei IONOS DBaaS liegt der PostgreSQL-Cluster im **privaten LAN** — er ist von außen nicht erreichbar. Der einzige Weg: einen temporären Pod **innerhalb des Clusters** starten.

### Voraussetzungen

- Kubeconfig für den Ziel-Cluster (bei IONOS via API holen, s.u.)
- Admin-Credentials für den PostgreSQL-Cluster (aus Terraform tfvars oder K8s Secret der bestehenden App)

### Kubeconfig holen (IONOS)

```bash
# IONOS_TOKEN aus .env lesen — nur für einmalige Cluster-Operationen
IONOS_TOKEN=$(grep "IONOS_TOKEN" .env | cut -d'"' -f2)

# Cluster-ID aus Terraform State
CLUSTER_ID=$(cd infra/terraform/environments/staging && \
  terraform output -raw k8s_cluster_id)

curl -s -X GET \
  "https://api.ionos.com/cloudapi/v6/k8s/${CLUSTER_ID}/kubeconfig" \
  -H "Authorization: Bearer ${IONOS_TOKEN}" \
  -o /tmp/staging-kubeconfig.yaml
```

> **IONOS_TOKEN nur fürs Bootstrapping.** Produktive Deploys laufen über ArgoCD, nicht über die IONOS API.

### Datenbank anlegen via temporärem Pod

Die DB-IP ergibt sich aus der `db_cidr` in `infra/terraform/environments/staging/main.tf`.

```bash
KUBECONFIG=/tmp/staging-kubeconfig.yaml kubectl run pg-init \
  --rm -i --restart=Never \
  --image=postgres:17-alpine \
  --env="PGPASSWORD=<DB_PASSWORD>" \
  -- psql -h <DB_CIDR_IP> -U appuser -d app \
  -c "CREATE DATABASE myapp;"
```

Prüfen ob die DB bereits existiert (idempotent):

```bash
  -c "SELECT 1 FROM pg_database WHERE datname='myapp';" \
  -c "CREATE DATABASE myapp;"
```

Der Pod löscht sich nach Ausführung selbst (`--rm`). Kein permanenter Zustand, kein offenes Shell-Fenster.

### Danach: Namespace + Secrets anlegen

```bash
KUBECONFIG=/tmp/staging-kubeconfig.yaml kubectl create namespace myapp

# ghcr-pull-secret aus bestehendem Namespace kopieren
kubectl get secret ghcr-pull-secret -n medienanbieter-portal -o json | \
  python3 -c "
import sys, json
s = json.load(sys.stdin)
s['metadata'] = {'name': 'ghcr-pull-secret', 'namespace': 'myapp'}
print(json.dumps(s))
" | KUBECONFIG=/tmp/staging-kubeconfig.yaml kubectl apply -f -

# App-Secret anlegen
KUBECONFIG=/tmp/staging-kubeconfig.yaml kubectl create secret generic myapp-env \
  -n myapp \
  --from-literal=DATABASE_URL="postgresql://appuser:<PW>@<DB_HOST>:5432/myapp?sslmode=require" \
  --from-literal=BETTER_AUTH_URL="https://staging.myapp.example.com" \
  --from-literal=BETTER_AUTH_SECRET="$(openssl rand -base64 32)"
```

### ArgoCD-App registrieren

```bash
KUBECONFIG=/tmp/staging-kubeconfig.yaml kubectl apply \
  -f infra/argocd/staging/myapp.yaml
```

Ab diesem Punkt übernimmt ArgoCD. Migrations laufen automatisch als Helm Pre-Install Hook beim ersten Sync.

---

## Das Grundprinzip

**Migrationen sind Code. Sie landen im Repo, laufen automatisch, werden nie manuell ausgeführt.**

Eine Datenbankänderung, die nicht als Migration-Skript im Repo ist, existiert offiziell nicht. Kein `ALTER TABLE` per Hand in der Prod-DB — auch nicht "nur schnell". Der einzige Weg: Migration schreiben, PR, CI, GitOps.

---

## Migration-Tool-Auswahl

| Stack | Empfohlenes Tool |
|---|---|
| Node.js / TypeScript | Prisma Migrate oder Drizzle |
| Python / Django | Django Migrations (built-in) |
| Python / FastAPI | Alembic |
| Java / Spring | Flyway oder Liquibase |
| Sprach-agnostisch | Flyway (SQL-basiert, einfachstes Setup) |

**Empfehlung für neue Projekte:** Prisma Migrate (Node.js) oder Flyway (alle anderen). Beide unterstützen versionierte Migrationshistorie, automatische Ausführung und sind gut mit Kubernetes kompatibel.

---

## Verzeichnisstruktur

```
src/
└── db/
    └── migrations/
        ├── V001__create_users.sql
        ├── V002__add_email_verified.sql
        └── V003__create_sessions.sql
```

Dateinamen: `V{version}__{beschreibung}.sql` (Flyway-Konvention). Beschreibung in snake_case, kurz und präzise.

---

## Migration in Kubernetes ausführen

Migrationen laufen **vor** dem App-Start — nie gleichzeitig, nie danach. Drei Optionen:

### Option A: Startup-Script im Docker-Entrypoint (**Standard für CPTO/FWU-Projekte**)

Migrations laufen als erster Schritt des Container-Starts, bevor die App hochfährt.

```sh
#!/bin/sh
set -e
echo "[entrypoint] Running database migrations..."
node src/db/migrate.mjs
echo "[entrypoint] Starting application..."
exec node server.js
```

```dockerfile
COPY --chmod=755 --chown=nextjs:nodejs docker-entrypoint.sh ./docker-entrypoint.sh
CMD ["./docker-entrypoint.sh"]
```

**Warum `exec`:** Ersetzt den Shell-Prozess durch Node — Node wird PID 1 und empfängt `SIGTERM`/`SIGINT` direkt (korrektes Graceful Shutdown in Kubernetes).

**Warum `set -e`:** Schlägt die Migration fehl, bricht das Script sofort ab — Container crasht, Kubernetes startet ihn mit Backoff neu (CrashLoopBackOff). Keine kaputte App gegen eine unmigrated DB.

**Wann verwenden:** Wenn der Helm-Chart im selben oder einem nicht direkt zugänglichen Repo liegt und kein `initContainers`-Support in den Chart-Templates vorhanden ist. Selbst enthalten im App-Image — keine Infrastruktur-Änderungen nötig.

---

### Option B: Init Container (bevorzugt wenn Helm-Chart co-lokiert)

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: myapp
spec:
  template:
    spec:
      initContainers:
        - name: db-migrate
          image: ghcr.io/org/myapp:{{ image_tag }}
          command: ["npm", "run", "db:migrate"]
          env:
            - name: DATABASE_URL
              valueFrom:
                secretKeyRef:
                  name: myapp-secrets
                  key: database-url
      containers:
        - name: myapp
          image: ghcr.io/org/myapp:{{ image_tag }}
```

**Vorteil:** Deployment startet erst, wenn Migration erfolgreich. Bei Fehler: Deployment stoppt, Rollout wird nicht fortgesetzt.

### Option C: Kubernetes Job (für große Migrationen)

```yaml
apiVersion: batch/v1
kind: Job
metadata:
  name: db-migrate-{{ image_tag }}
spec:
  backoffLimit: 0   # kein Retry bei Fehler
  template:
    spec:
      restartPolicy: Never
      containers:
        - name: migrate
          image: ghcr.io/org/myapp:{{ image_tag }}
          command: ["npm", "run", "db:migrate"]
```

Job im Config-Repo anlegen, bevor das Deployment-Update committed wird. ArgoCD führt Job und Deployment in der richtigen Reihenfolge aus.

---

## Zero-Downtime-Migrationen: das Expand-Contract-Pattern

Das häufigste Problem: eine Migration blockiert die laufende App, weil alte und neue Version gleichzeitig gegen dieselbe DB laufen (Rolling Update).

**Regel:** Jede Breaking-Change-Migration braucht mindestens zwei Deployments.

### Phase 1 — Expand (additive Änderung, backwards-compatible)

Neue Spalte hinzufügen, aber **nicht** die alte sofort entfernen:

```sql
-- V010__add_display_name.sql
ALTER TABLE users ADD COLUMN display_name VARCHAR(255);
```

App-Code: neue Spalte schreiben, aber noch nicht voraussetzen. Alte und neue App-Version laufen gleichzeitig.

### Phase 2 — Migrate (Daten überführen)

```sql
-- V011__backfill_display_name.sql
UPDATE users SET display_name = name WHERE display_name IS NULL;
ALTER TABLE users ALTER COLUMN display_name SET NOT NULL;
```

### Phase 3 — Contract (alte Spalte entfernen)

Erst wenn **alle** App-Instanzen auf die neue Version umgestellt sind:

```sql
-- V012__drop_old_name.sql
ALTER TABLE users DROP COLUMN name;
```

### Schnellreferenz: was ist backwards-compatible?

| Operation | Sicher in einer Release | Braucht Expand-Contract |
|---|---|---|
| Spalte hinzufügen (nullable) | ✅ | — |
| Index hinzufügen (CONCURRENTLY) | ✅ | — |
| Tabelle hinzufügen | ✅ | — |
| Spalte umbenennen | ❌ | ✅ Expand-Contract |
| Spalte entfernen | ❌ | ✅ Expand-Contract |
| Spaltentyp ändern | ❌ | ✅ Expand-Contract |
| NOT NULL auf bestehende Spalte | ❌ | ✅ Backfill zuerst |
| Unique Constraint hinzufügen | ❌ | ✅ Duplikate prüfen zuerst |

---

## Gefährliche Operationen

Folgende SQL-Operationen können die gesamte App blockieren (Full Table Lock) und brauchen besondere Behandlung:

| Operation | Problem | Lösung |
|---|---|---|
| `ALTER TABLE ADD COLUMN DEFAULT` (PostgreSQL < 11) | Table Rewrite | Spalte ohne Default adden, dann Backfill |
| `CREATE INDEX` ohne CONCURRENTLY | Tabelle locked | Immer `CREATE INDEX CONCURRENTLY` |
| `ALTER TABLE ADD FOREIGN KEY` | Tabelle validiert synchron | `NOT VALID` + separater `VALIDATE CONSTRAINT` Job |
| Large `UPDATE` ohne Pagination | Lock contention | Batch-Update in Chunks |

Claude kann gefährliche Migrationen erkennen:
```
Review diese Migration auf Lock-Risiken für PostgreSQL 15 mit ~10M Rows.
Schlage eine zero-downtime Alternative vor.
[MIGRATION SQL]
```

---

## Migrationen in CI testen

Jede Migration wird in CI gegen eine echte (leere) Datenbank ausgeführt:

```yaml
# .github/workflows/ci.yml (Ergänzung)
  test-migrations:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres:15
        env:
          POSTGRES_PASSWORD: testpass
          POSTGRES_DB: testdb
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
    steps:
      - uses: actions/checkout@v4
      - name: Run migrations
        run: npm run db:migrate
        env:
          DATABASE_URL: postgresql://postgres:testpass@localhost:5432/testdb
      - name: Run migration rollback (wenn supported)
        run: npm run db:migrate:down || echo "No rollback configured"
```

**Außerdem:** Wöchentlich Migrationen gegen einen Prod-Snapshot testen (anonymisiert — ohne personenbezogene Daten).

---

## Rollback-Strategie

Migrationsfehler in Prod sind kritisch. Grundregel: **Migrationen sind forward-only**. Rollback bedeutet eine neue Migration, keine Rückwärtsmigration.

**Warum:** Rollback-Skripte sind fehleranfällig und werden selten getestet. Eine neue korrigierende Migration ist sicherer und besser reviewbar.

**Ausnahme:** Wenn die Migration noch nicht auf Prod gelaufen ist, kann der Init Container einfach gestoppt werden — kein Rollback nötig, der Deployment-Rollout wird abgebrochen.

**Notfall-Prozedur bei fehlgeschlagener Migration in Prod:**
1. Deployment einfrieren (kein weiterer Rollout)
2. Root Cause in Migration-Skript identifizieren
3. Korrigierende Migration schreiben (V{n+1}__fix_...)
4. Durch normalen PR-Prozess (kann fast immer nicht warten — Notfall-PR mit minimalem Review)
5. Postmortem schreiben (`09-incident-management.md`)

---

## Checkliste: Migration reviewen

Vor dem Merge jedes PRs mit Datenbankänderungen:

- [ ] Migrationsdatei korrekt benannt und versioniert
- [ ] Keine Breaking Changes ohne Expand-Contract-Plan
- [ ] Keine `CREATE INDEX` ohne `CONCURRENTLY`
- [ ] Kein `ALTER TABLE` mit Full-Table-Lock-Risiko
- [ ] Große Batch-Updates in Chunks aufgeteilt
- [ ] CI-Migration-Test grün
- [ ] Migrationsinhalt im PR beschrieben (was ändert sich, warum)
- [ ] Backwards-Compatible mit der aktuell laufenden App-Version
