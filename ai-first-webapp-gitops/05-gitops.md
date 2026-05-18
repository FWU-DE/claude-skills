# Phase 5: GitOps Deployment

## Das Grundprinzip

**Kein manuelles Deployment. Niemals.**

Der einzige Weg, Code in Staging oder Prod zu bringen, ist ein Commit im Config-Repo, der von ArgoCD oder Flux automatisch synchronisiert wird. Direkte `kubectl apply`, `helm upgrade` oder SSH-Deployments sind verboten — auch für interne Admins.

Warum: Jeder Deployment-Stand ist versioniert, nachvollziehbar und reproduzierbar. Rollbacks sind ein Git-Revert, kein manueller Eingriff.

---

## Single-Repo-Pattern mit `gitops`-Branch

Wir verwenden ein **Single-Repo** mit einem dedizierten `gitops`-Branch für Deployment-Config:

```
main                         ← App-Code, CI Pipeline, Dockerfile (protected)
gitops                       ← Helm Values mit image.tag (von CI beschrieben)
infra/
├── helm/myapp/
│   ├── Chart.yaml
│   ├── values.yaml           ← Default-Werte
│   └── values-staging.yaml   ← image.tag: sha-abc123f  ← hier schreibt CI rein
├── argocd/staging/
│   └── app.yaml              ← targetRevision: gitops
└── k8s/
```

**Warum Single-Repo?**
- Einfacher für kleine Teams — kein zweites Repo zu pflegen
- Infra-Code und App-Code haben denselben Review-Kontext
- `main` bleibt durch Branch Protection sauber (kein CI-Bot-Commit auf main)
- Der `gitops`-Branch ist ausschließlich für CI-Writes — kein manueller Code dort

**Wichtig:** ArgoCD `targetRevision` zeigt auf `gitops`, nicht `main`.

---

## Der vollständige Deployment-Flow

```
1. PR wird auf main gemergt
         ↓
2. GitHub Actions Build & Deploy startet:
   a. Checks: format, lint, types, audit
   b. Docker Build & Push → ghcr.io/org/myapp:sha-abc123f
   c. Trivy Security Scan
         ↓
3. CI checkt gitops-Branch aus,
   updated infra/helm/myapp/values-staging.yaml (image.tag),
   committed direkt auf gitops-Branch
         ↓
4. ArgoCD erkennt Änderung im gitops-Branch:
   - Synct Staging-Cluster automatisch
   - Staging läuft mit neuem Image
         ↓
5. Manuelles Prod Approval Gate:
   - Interner Maintainer reviewed Staging
   - Promoted values-prod.yaml auf gitops
         ↓
6. ArgoCD synct Prod-Cluster
```

---

## Branch Protection Setup

`main` ist immer protected. Setup via GitHub Rulesets (nicht Classic Protection):

```bash
gh api repos/ORG/REPO/rulesets \
  --method POST \
  --input - <<'EOF'
{
  "name": "Protect main",
  "target": "branch",
  "enforcement": "active",
  "conditions": {
    "ref_name": { "include": ["refs/heads/main"], "exclude": [] }
  },
  "rules": [
    {
      "type": "pull_request",
      "parameters": {
        "required_approving_review_count": 1,
        "dismiss_stale_reviews_on_push": true,
        "require_code_owner_review": false,
        "require_last_push_approval": false,
        "required_review_thread_resolution": false
      }
    },
    {
      "type": "required_status_checks",
      "parameters": {
        "required_status_checks": [{ "context": "checks" }],
        "strict_required_status_checks_policy": false
      }
    },
    { "type": "deletion" },
    { "type": "non_fast_forward" }
  ]
}
EOF
```

**Status Check Context:** Entspricht dem Job-Namen im `static-checks.yml` — `checks`.

**Warum Rulesets statt Classic Protection:** Rulesets unterstützen Bypass-Actors sauber und sind die moderne GitHub-API. Classic Protection ist deprecated.

**CI-Bot und main:** Der github-actions[bot] schreibt **nie** auf `main`. Deploy-Commits gehen auf den `gitops`-Branch. Damit braucht kein Bypass-Actor konfiguriert werden.

---

## GitHub Actions Workflows

## GitHub Actions Workflows

**Alle Workflows basieren auf den verbindlichen Templates in `templates/`.** Nicht von Grund auf neu schreiben.

| Template | Verwendung |
|---|---|
| [`templates/static-checks.yml`](templates/static-checks.yml) | Pflicht auf jedem PR und main-Push: format, lint, types, audit |
| [`templates/deploy.yml`](templates/deploy.yml) | Single-Repo: Code und Helm-Chart im selben Repo |
| [`templates/deploy-subdir.yml`](templates/deploy-subdir.yml) | App in Unterverzeichnis; ArgoCD-Values in separatem Infra-Repo (benötigt `GH_PAT` Secret) |

Jedes Template enthält Kommentare mit allen anzupassenden Stellen (`← anpassen`).

**Vorgehen beim Einrichten eines neuen Projekts:**
1. Template kopieren nach `.github/workflows/`
2. Alle `← anpassen`-Kommentare abarbeiten
3. Template selbst **nicht** modifizieren — Verbesserungen gehören ins Skills-Repo

### ArgoCD App (`infra/argocd/staging/app.yaml`)

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: myapp
  namespace: argocd
  finalizers:
    - resources-finalizer.argocd.argoproj.io
spec:
  project: default
  source:
    repoURL: https://github.com/ORG/REPO
    targetRevision: gitops   # ← gitops-Branch, nicht main
    path: infra/helm/myapp
    helm:
      valueFiles:
        - values-staging.yaml
  destination:
    server: https://kubernetes.default.svc
    namespace: myapp
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
    syncOptions:
      - CreateNamespace=true
```

---

## Container Image Tagging

| Tag | Verwendung |
|---|---|
| `{git-sha}` (z.B. `abc123f`) | Primärer Tag — eindeutig, immutable, für GitOps |
| `latest` | Für lokale Entwicklung — nie in Prod verwenden |
| `v1.2.3` | Für semantische Releases (optional) |

**Regel:** In Staging und Prod wird immer der git-sha-Tag verwendet, nie `latest`. So ist jeder Deployment-Stand exakt reproduzierbar.

---

## ArgoCD vs. Flux

Beide sind gute Optionen. Empfehlung nach Team-Kontext:

| Kriterium | ArgoCD | Flux |
|---|---|---|
| UI | ✅ Starkes GUI | ❌ Nur CLI/GitOps |
| Multi-Cluster | Gut | Sehr gut |
| Einstieg | Etwas steiler | Einfacher |
| Pull-only | ✅ Ja | ✅ Ja |
| Empfehlung wenn... | Team will UI-Überblick | GitOps-first, CLI-affin |

**Gemeinsames Prinzip:** Beide arbeiten nach Pull-Model — der Cluster pulled die Config, niemand pushed Deployments von außen in den Cluster.

---

## Prod Approval Gate

Prod-Deployments brauchen eine explizite Freigabe durch das interne Team. Zwei Optionen:

### Option A: GitHub Environments (einfacher)

Im Config-Repo eine GitHub Environment `production` einrichten:
```yaml
# .github/workflows/promote-prod.yml
jobs:
  deploy-prod:
    environment: production    # ← erfordert Review durch Maintainer
    steps:
      - name: Promote to production
        run: |
          sed -i "s/tag: .*/tag: ${IMAGE_TAG}/" \
            apps/production/myapp/values.yaml
          git commit -am "chore(deploy): promote myapp ${IMAGE_TAG} to prod"
          git push
```

In GitHub Settings → Environments → `production` → Required reviewers: [interne Maintainer]

### Option B: ArgoCD Sync Policy (mehr Kontrolle)

In ArgoCD die Production-App auf `syncPolicy: manual` setzen — Sync läuft nur, wenn ein Maintainer in der ArgoCD-UI auf "Sync" klickt.

---

## Infrastructure as Code

### Grundsatz

Alle Infrastruktur ist als Code versioniert und lebt im Config-Repo (oder einem dedizierten Infra-Repo). Kein manuelles Klicken in Cloud-Konsolen, kein `kubectl apply` von der lokalen Maschine. Was nicht im Repo steht, existiert nicht.

```
infra-repo/
├── terraform/              # oder pulumi/
│   ├── staging/
│   │   ├── main.tf
│   │   └── variables.tf
│   └── production/
│       ├── main.tf
│       └── variables.tf
├── kubernetes/
│   ├── base/               # Shared Manifests
│   └── overlays/           # Kustomize Overlays pro Umgebung
└── helm/
    └── myapp/
```

### Workflow für Infrastrukturänderungen

Infrastrukturänderungen laufen durch denselben Review-Prozess wie App-Code — kein Sonderweg:

```
1. Branch erstellen (z.B. infra/add-redis-cache)
         ↓
2. IaC-Änderung implementieren (Terraform/Pulumi)
         ↓
3. terraform plan / pulumi preview im PR-Kommentar veröffentlichen
   → CI führt Plan automatisch aus und postet Output
         ↓
4. Review durch internen Maintainer (Pflicht)
   → Plan lesen, nicht nur Diff
         ↓
5. Merge → CI führt terraform apply / pulumi up aus
   → Nur auf Staging automatisch
         ↓
6. Manuelles Approval für Prod-Apply (wie App-Deployments)
```

### Infrastrukturentscheidungen dokumentieren

Jede wesentliche Infrastrukturentscheidung bekommt ein ADR in `docs/adr/`. Beispiele für ADR-würdige Entscheidungen:

- Wahl des Cloud-Providers oder Managed Services
- Netzwerk-Topologie (VPC, Subnets, Ingress)
- Backup- und Retention-Strategie
- Skalierungsstrategie (HPA, Knotengruppen)
- Entscheidung für Terraform vs. Pulumi

**ADR-Template:**
```markdown
# ADR-042: Managed PostgreSQL statt Self-hosted

**Status:** Accepted  
**Datum:** {Datum}

## Kontext
[Warum musste eine Entscheidung getroffen werden?]

## Entscheidung
[Was wurde entschieden?]

## Konsequenzen
[Was ändert sich dadurch? Tradeoffs?]
```

### Drift-Erkennung

IaC und tatsächlicher Infrastrukturzustand können auseinanderlaufen — z.B. durch manuelle Notfall-Eingriffe. CI prüft regelmäßig auf Drift:

```yaml
# .github/workflows/infra-drift.yml
on:
  schedule:
    - cron: '0 6 * * *'   # täglich 06:00 UTC

jobs:
  drift-check:
    steps:
      - name: Terraform Plan (drift detection)
        run: terraform plan -detailed-exitcode
        # exit code 2 = Drift erkannt → CI schlägt fehl → Alert
```

Erkannter Drift wird als Issue geöffnet und muss durch einen PR behoben werden — nicht durch manuellen Apply.

---

## Secrets Management

Secrets gehören **niemals** in Git — auch nicht verschlüsselt im App-Repo. Und sie gehören **niemals in den Chat-Kontext** von Claude / Cursor / Copilot, auch nicht "kurz zum Debuggen".

### Klassifizierung

| Klasse | Beispiele | Handhabung |
|---|---|---|
| **Kritisch** | Prod-DB-Credentials, Stripe-Live-Keys, OAuth-Client-Secrets, `BETTER_AUTH_SECRET` Prod, signing keys | 1Password + just-in-time Injection. Reale Werte sehen nur die Personen, die sie zwingend brauchen. Kein Persistieren in `.env`-Dateien, keine Shell-History, kein Chat. |
| **Sensibel** | Staging-DB-Credentials, Test-API-Keys gegen externe Services | 1Password-Vault, Injection in lokale Dev-Sessions. |
| **Public/Dummy** | Lokale Postgres-Passwörter aus `docker-compose`, Beispielwerte in `.env.example` | Können im Repo stehen — sind keine echten Secrets. |

### Cluster / Runtime

**Empfohlene Optionen für Cluster-Secrets:**
- **Kubernetes Secrets** (einfach, für den Anfang ausreichend)
- **Sealed Secrets** (verschlüsselte Secrets im Git — nur public key im Repo)
- **External Secrets Operator** mit Vault oder AWS Secrets Manager (für höhere Anforderungen)

Secrets werden im Config-Repo als Referenzen hinterlegt, nie als Klartext.

### Local Development & CI: 1Password Env Injection

Kritische und sensible Secrets werden lokal **ausschließlich über 1Password CLI / Connect injiziert** — nie als Klartext in `.env` und nie als persistente Shell-Env.

**Setup pro Projekt:**

```bash
# Einmalig: 1Password CLI installieren und am Account einloggen
brew install 1password-cli
op signin

# Pro Projekt: einen Vault zuweisen, z. B. "FWU – Portal"
# Secrets dort als Items pflegen (1 Item pro logischem Secret)
```

**`.env`-Datei verweist auf 1Password-Referenzen statt auf Klartext:**

```bash
# .env  (committed-bar in dieser Form, weil keine Klartext-Werte enthalten)
DATABASE_URL=op://FWU-Portal/Postgres-Staging/connection_string
BETTER_AUTH_SECRET=op://FWU-Portal/better-auth/secret
STRIPE_SECRET_KEY=op://FWU-Portal/Stripe-Test/secret_key
```

**Start der Anwendung läuft immer durch `op run`:**

```bash
# package.json
{
  "scripts": {
    "dev": "op run --env-file=.env -- next dev",
    "db:migrate": "op run --env-file=.env -- drizzle-kit migrate",
    "test:integration": "op run --env-file=.env -- vitest run integration"
  }
}
```

**Konsequenzen:**

- Reale Werte existieren nur **im Speicher des Kindprozesses** (`next dev`, `vitest`, …) und sind außerhalb davon nicht sichtbar.
- Andere Prozesse auf demselben Rechner können die Werte **nicht** über `printenv` oder `/proc/<pid>/environ`-Auslesen anderer Sessions abgreifen.
- Eine versehentlich getippte `printenv` oder `echo $DATABASE_URL` in der normalen Shell zeigt nichts Reales — die Variablen sind dort nicht gesetzt.
- AI-Tools (Claude Code, Cursor) sehen in der Repo-`.env` nur die `op://`-Referenzen, niemals den eigentlichen Wert. Damit können reale Secrets nicht versehentlich in den Chat-Kontext oder in Modell-Logs landen.

**CI / GitHub Actions:**

Für CI gilt dasselbe Prinzip — keine Klartext-Secrets in `env:`-Blöcken, sondern Injection über die 1Password Service Account-Action:

```yaml
- uses: 1password/load-secrets-action@v2
  with:
    export-env: false              # Nur in den nachfolgenden Step injizieren, nicht global
  env:
    OP_SERVICE_ACCOUNT_TOKEN: ${{ secrets.OP_SERVICE_ACCOUNT_TOKEN }}
    DATABASE_URL: op://FWU-Portal/Postgres-CI/connection_string

- run: pnpm test:integration       # Nur dieser Step sieht das Secret
```

`export-env: false` ist Pflicht, damit Folge-Steps und potentiell durch sie aufgerufene Sub-Aktionen das Secret **nicht** weitergeerbt bekommen.

### Hard-Regeln

- **Niemals** echte Secrets in `.env`, `.env.local`, `docker-compose.override.yml` o. ä. ablegen — auch nicht "nur kurz".
- **Niemals** echte Secrets in einen Claude-/Cursor-/ChatGPT-Chat einfügen, auch nicht zum Debugging. Wenn ein Wert für die AI-Analyse gebraucht wird, wird er **vorher rotiert oder anonymisiert**.
- **Niemals** echte Secrets in der Shell-History landen lassen (`HISTFILE=/dev/null` oder Leerzeichen-Prefix für die eine Befehlszeile, falls absolut nötig — besser: gar nicht erst eintippen, sondern via `op run` injizieren).
- Wenn ein Secret doch einmal in Klartext aufgetaucht ist (Chat, Log, Screenshot, falsche Datei), gilt es als **kompromittiert** und wird sofort rotiert. Kein „ist nicht so schlimm".

---

## Rollback

```bash
# In Config-Repo: Revert des letzten Config-Commits
git revert HEAD --no-edit
git push

# ArgoCD/Flux erkennt Änderung und synct automatisch zurück
# Dauert typischerweise < 2 Minuten
```

Kein manuelles `kubectl rollout undo` notwendig.

---

## Cluster-Status prüfen (read-only)

Direkter Cluster-Zugriff via kubectl/kubeconfig ist für reguläre Debugging-Situationen **nicht nötig und nicht erwünscht**. ArgoCD bietet eine vollständige Read-API.

```bash
# Login
TOKEN=$(curl -sk https://argocd.<domain>/api/v1/session \
  -X POST -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"<pw>"}' \
  | python3 -c "import json,sys; print(json.load(sys.stdin)['token'])")

# App-Übersicht: sync + health aller Apps
curl -sk -H "Authorization: Bearer $TOKEN" \
  https://argocd.<domain>/api/v1/applications \
  | python3 -c "
import json, sys
for app in json.load(sys.stdin)['items']:
    print(app['metadata']['name'],
          app['status']['sync']['status'],
          app['status']['health']['status'])
"

# Resource-Tree einer App (Pods, Ingress, Certificates, …)
curl -sk -H "Authorization: Bearer $TOKEN" \
  "https://argocd.<domain>/api/v1/applications/myapp/resource-tree" \
  | python3 -c "
import json, sys
for n in json.load(sys.stdin)['nodes']:
    print(n['kind']+'/'+n['name'], n.get('namespace',''), n.get('health',{}).get('status',''))
"

# Einzelne Ressource (z.B. cert-manager Certificate)
curl -sk -H "Authorization: Bearer $TOKEN" \
  "https://argocd.<domain>/api/v1/applications/myapp/resource?namespace=myapp&resourceName=myapp-tls&version=v1&group=cert-manager.io&kind=Certificate" \
  | python3 -c "
import json, sys
d = json.load(sys.stdin)
m = json.loads(d.get('manifest','{}'))
print(json.dumps(m.get('status',{}), indent=2))
"
```

### TLS-Zertifikate prüfen

```bash
# openssl ist zuverlässiger als curl -v (macOS-CA-Cache kann frisch ausgestellte Certs ablehnen)
echo | openssl s_client -connect <host>:443 -servername <host> 2>/dev/null \
  | openssl x509 -noout -text | grep -E "Issuer:|Not After|DNS:"
```

Wenn nginx-ingress das **Fake Certificate** (`CN=Kubernetes Ingress Controller Fake Certificate`) ausliefert, ist cert-manager noch nicht fertig oder der `ClusterIssuer` fehlt. ArgoCD Resource-Tree zeigt ob das `Certificate`-Objekt `Healthy` ist.

---

## Monitoring & Alerting (Post-Deploy)

Nach dem Prod-Deployment prüft das interne Team:

- [ ] ArgoCD/Flux zeigt `Synced` und `Healthy`
- [ ] Error-Rate in Monitoring (Prometheus/Grafana) nicht erhöht
- [ ] Keine neuen Alerting-Trigger in den ersten 10 Minuten
- [ ] Spot-Check der kritischen User Journeys (Smoke Test)

Claude kann Smoke-Test-Skripte generieren:
```
Generiere einen Smoke-Test-Skript für unsere API nach einem Deployment.
Zu testende Endpunkte: [LISTE]. Erwartete Response-Codes und Basis-Assertions.
```
