# Phase 7: Betriebsüberwachung — Sicherheit, Last & Anomalien

## Das Grundprinzip

**Kein manuelles Monitoring im Tagesgeschäft.**

Der Betrieb ist so weit automatisiert, dass das Team nur noch für Entscheidungen eingreift — nicht für Routineprüfungen. Alerts laufen automatisch, Dependency-Updates kommen als PR, Security-Scans blocken direkt in CI. Menschen werden nur für wirklich kritische Ereignisse geweckt.

---

## Übersicht: Drei Ebenen der Überwachung

```
┌─────────────────────────────────────────────────────────┐
│  Ebene 1: IT-Sicherheit                                 │
│  Schwachstellen, Dependencies, Images, Laufzeit         │
├─────────────────────────────────────────────────────────┤
│  Ebene 2: Last & Performance                            │
│  Ressourcen, Latenz, Error-Rate, SLOs                   │
├─────────────────────────────────────────────────────────┤
│  Ebene 3: Anomalien & Incidents                         │
│  Abweichungen von Baselines, Alert-Routing, Runbooks    │
└─────────────────────────────────────────────────────────┘
         ↓ alle drei laufen automatisch, Mensch nur bei Alarm
```

---

## Observability-Stack

| Komponente | Tool | Zweck |
|---|---|---|
| Metriken | Prometheus + Grafana | Zeitreihen, Dashboards, Alerting |
| Logs | Loki + Grafana | Log-Aggregation, Suche, Korrelation |
| Traces | Tempo + Grafana | Distributed Tracing (optional, bei Bedarf) |
| Uptime | Grafana Synthetic Monitoring, Checkly oder Uptime Kuma | Externe Verfügbarkeitsprüfung |
| Security | Falco | Laufzeit-Anomalien im Cluster |
| Dependency Updates | Renovate | Automatische Update-PRs |
| Image-Scanning | Trivy | CVE-Scan im CI und periodisch |

Grafana ist der zentrale Einstiegspunkt: ein Dashboard zeigt Metriken, Logs und Traces in einer Oberfläche.

---

## Ebene 1: IT-Sicherheit

### Dependency-Updates automatisieren (Renovate)

Renovate läuft als GitHub App oder selbst-gehosteter Bot und öffnet automatisch PRs für veraltete Dependencies — ohne manuellen Scan.

**`renovate.json` im App-Repo:**
```json
{
  "$schema": "https://docs.renovatebot.com/renovate-schema.json",
  "extends": ["config:recommended"],
  "schedule": ["before 6am on Monday"],
  "automerge": true,
  "automergeType": "pr",
  "packageRules": [
    {
      "matchUpdateTypes": ["patch", "minor"],
      "matchCurrentVersion": "!/^0/",
      "automerge": true
    },
    {
      "matchUpdateTypes": ["major"],
      "automerge": false,
      "addLabels": ["dependency-major"]
    },
    {
      "matchDepTypes": ["devDependencies"],
      "automerge": true
    }
  ],
  "vulnerabilityAlerts": {
    "enabled": true,
    "automerge": true
  }
}
```

**Verhalten:**
- Patch/Minor-Updates ohne Breaking-Change-Risiko: automerge nach grüner CI
- Major-Updates: PR öffnen, Review notwendig
- Security-Fixes (CVEs): sofort PR + automerge wenn CI grün

### Container-Image-Scanning (Trivy)

Trivy läuft in zwei Kontexten:

**1. In CI bei jedem Build** (`ci.yml` erweitern):
```yaml
      - name: Scan container image for CVEs
        uses: aquasecurity/trivy-action@master
        with:
          image-ref: ghcr.io/${{ github.repository }}:${{ github.sha }}
          format: sarif
          output: trivy-results.sarif
          severity: CRITICAL,HIGH
          exit-code: '1'   # bricht den Build bei CRITICAL/HIGH ab

      - name: Upload Trivy scan results to GitHub Security
        uses: github/codeql-action/upload-sarif@v3
        with:
          sarif_file: trivy-results.sarif
```

**2. Periodisch im Cluster** (CronJob im Config-Repo):
```yaml
apiVersion: batch/v1
kind: CronJob
metadata:
  name: trivy-cluster-scan
spec:
  schedule: "0 3 * * *"    # täglich 03:00 Uhr
  jobTemplate:
    spec:
      template:
        spec:
          containers:
            - name: trivy
              image: aquasec/trivy:latest
              args:
                - k8s
                - --report=summary
                - --severity=CRITICAL,HIGH
                - cluster
```

Findings landen über SARIF in GitHub Security Advisories — sichtbar im Repo, ohne separates Security-Tool.

### Laufzeit-Sicherheit (Falco)

Falco überwacht das Laufzeitverhalten der Pods und schlägt Alarm bei verdächtigen Aktionen (Shell-Spawn in Container, unerwartete Netzwerkverbindungen, Dateizugriffe auf `/etc/passwd`):

```yaml
# falco-rules.yaml (im Config-Repo unter infrastructure/falco/)
- rule: Shell spawned in container
  desc: Unexpected shell process inside a production container
  condition: >
    spawned_process and container
    and proc.name in (bash, sh, zsh)
    and not proc.pname in (entrypoint.sh, run.sh)
  output: >
    Shell spawned (container=%container.name image=%container.image.repository
    user=%user.name cmd=%proc.cmdline)
  priority: WARNING
  tags: [runtime-security]
```

Falco-Alerts gehen direkt an Alertmanager → Slack-Kanal `#security-alerts`.

### GitHub Dependabot Security Alerts

Zusätzlich zu Renovate: Dependabot Security Alerts im GitHub-Repo aktivieren (Settings → Security → Dependabot). Diese greifen auch, wenn ein CVE für eine bereits installierte Version bekannt wird — unabhängig vom Renovate-Zeitplan.

---

## Ebene 2: Last & Performance

### Prometheus + kube-state-metrics

Standard-Setup via Helm-Chart:

```bash
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm install kube-prometheus-stack prometheus-community/kube-prometheus-stack \
  --namespace monitoring \
  --create-namespace \
  --values infra/prometheus-values.yaml
```

**`infra/prometheus-values.yaml` (Minimalconfig):**
```yaml
grafana:
  enabled: true
  adminPassword: "${GRAFANA_ADMIN_PASSWORD}"
  ingress:
    enabled: true
    hosts: [grafana.internal.example.com]

prometheus:
  prometheusSpec:
    retention: 30d
    storageSpec:
      volumeClaimTemplate:
        spec:
          resources:
            requests:
              storage: 50Gi

alertmanager:
  config:
    route:
      receiver: slack-ops
      group_by: [alertname, namespace]
      group_wait: 30s
      repeat_interval: 4h
    receivers:
      - name: slack-ops
        slack_configs:
          - api_url: "${SLACK_WEBHOOK_URL}"
            channel: '#alerts-ops'
            title: '{{ .GroupLabels.alertname }}'
            text: '{{ range .Alerts }}{{ .Annotations.description }}{{ end }}'
```

### SLOs definieren — was "gesund" bedeutet

Bevor Alerts sinnvoll konfiguriert werden können, müssen SLOs (Service Level Objectives) definiert sein:

| Metrik | SLO | Alert bei |
|---|---|---|
| Verfügbarkeit | 99,5 % / 30 Tage | < 99 % im 1h-Fenster |
| p95-Latenz | < 500 ms | > 1.000 ms über 5 min |
| Error-Rate (5xx) | < 0,5 % | > 2 % über 5 min |
| Pod Restart Rate | 0 / h normal | > 3 Restarts / 10 min |

SLOs im Repo dokumentieren (`docs/runbooks/slo.md`), damit alle wissen, was einen Alert auslöst.

### Alerting Rules (Prometheus)

```yaml
# config-repo/infrastructure/prometheus/rules/app-alerts.yaml
apiVersion: monitoring.coreos.com/v1
kind: PrometheusRule
metadata:
  name: myapp-alerts
  namespace: monitoring
spec:
  groups:
    - name: myapp.availability
      rules:
        - alert: HighErrorRate
          expr: |
            sum(rate(http_requests_total{status=~"5.."}[5m]))
            / sum(rate(http_requests_total[5m])) > 0.02
          for: 5m
          labels:
            severity: critical
          annotations:
            summary: "Hohe Error-Rate in {{ $labels.namespace }}"
            description: "Error-Rate bei {{ $value | humanizePercentage }} (Threshold: 2%)"
            runbook: "https://github.com/org/app-repo/blob/main/docs/runbooks/high-error-rate.md"

        - alert: HighLatencyP95
          expr: |
            histogram_quantile(0.95,
              sum(rate(http_request_duration_seconds_bucket[5m])) by (le)
            ) > 1.0
          for: 5m
          labels:
            severity: warning
          annotations:
            summary: "p95-Latenz erhöht"
            description: "p95 liegt bei {{ $value | humanizeDuration }}"

        - alert: PodCrashLooping
          expr: |
            increase(kube_pod_container_status_restarts_total[10m]) > 3
          for: 0m
          labels:
            severity: critical
          annotations:
            summary: "Pod {{ $labels.pod }} crashloopt"
            runbook: "https://github.com/org/app-repo/blob/main/docs/runbooks/crashloop.md"

        - alert: HighMemoryUsage
          expr: |
            container_memory_working_set_bytes
            / container_spec_memory_limit_bytes > 0.85
          for: 10m
          labels:
            severity: warning
          annotations:
            summary: "Memory-Auslastung > 85% in {{ $labels.container }}"
```

**Jeder Alert verlinkt auf ein Runbook** — kein Alert ohne Handlungsanweisung.

### Horizontal Pod Autoscaling

HPA skaliert die App automatisch bei Last — kein manueller Eingriff:

```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: myapp-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: myapp
  minReplicas: 2
  maxReplicas: 10
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: 70
    - type: Resource
      resource:
        name: memory
        target:
          type: Utilization
          averageUtilization: 80
```

Kubernetes kümmert sich um Scale-Up und Scale-Down. Das Team wird nur informiert, wenn die Kapazitätsgrenze (`maxReplicas`) erreicht wird.

---

## Ebene 3: Anomalien & Incident-Response

### Anomalie-Erkennung via Baseline-Alerts

Neben absoluten Schwellenwerten überwachen relative Abweichungen:

```yaml
    - name: myapp.anomalies
      rules:
        - alert: RequestRateDrop
          expr: |
            sum(rate(http_requests_total[5m]))
            < (sum(rate(http_requests_total[1h] offset 7d)) * 0.5)
          for: 10m
          labels:
            severity: warning
          annotations:
            description: "Request-Rate um > 50% gegenüber Vorwoche gesunken — möglicher Ausfall"

        - alert: UnusualErrorSpike
          expr: |
            sum(rate(http_requests_total{status=~"5.."}[5m]))
            > (sum(rate(http_requests_total{status=~"5.."}[1h] offset 7d)) * 3)
          for: 5m
          labels:
            severity: critical
          annotations:
            description: "Error-Rate 3x über Vorwochenwert — möglicher Incident"
```

### Alert-Routing nach Schwere

```
CRITICAL  →  Slack #alerts-ops  +  PagerDuty (weckt On-Call)
WARNING   →  Slack #alerts-ops  (kein Pager)
INFO      →  Slack #alerts-info (nachts stumm)
SECURITY  →  Slack #security-alerts  +  PagerDuty
```

**Wichtig:** Nachts (22–07 Uhr) nur CRITICAL und SECURITY wecken. Alertmanager-Konfiguration mit `time_intervals` entsprechend konfigurieren.

### Runbooks als Code

Jeder Alert, der auf `main` landet, braucht ein Runbook in `docs/runbooks/`. Runbooks sind Markdown-Dateien mit:

```markdown
# Runbook: High Error Rate

## Symptom
Alert `HighErrorRate` — Error-Rate > 2% über 5 Minuten.

## Sofortmaßnahmen
1. Letztes Deployment prüfen: `git log --oneline -5` im Config-Repo
2. Rollback wenn Deployment kürzlich: `git revert HEAD && git push`
3. Pod-Logs prüfen: `kubectl logs -n production -l app=myapp --tail=100`

## Ursachen und Lösungen
| Ursache | Diagnose | Lösung |
|---|---|---|
| Fehlerhaftes Deployment | Error-Rate startet nach Deploy | Rollback |
| Externe Abhängigkeit down | Fehler nur für bestimmte Endpoints | Retry-Logik, Circuit Breaker |
| Kapazitätsproblem | CPU/Memory-Alerts gleichzeitig | HPA-Limit erhöhen |

## Eskalation
Bei anhaltenden Fehlern (> 30 min) oder unbekannter Ursache:
Slack-Thread in #alerts-ops öffnen, On-Call-Maintainer notifizieren.
```

Claude kann fehlende Runbooks generieren:
```
Erstelle ein Runbook für den Alert "PodCrashLooping" in unserer Kubernetes-Umgebung.
Stack: Node.js-App, PostgreSQL-Sidecar, Prometheus-Monitoring.
Typische Ursachen und Diagnoseschritte als Markdown-Tabelle.
```

### Post-Deployment-Anomaliefenster

Nach jedem Prod-Deployment gilt ein automatisches 15-Minuten-Beobachtungsfenster:

```yaml
# .github/workflows/post-deploy-watch.yml
- name: Post-deploy monitoring window
  run: |
    echo "Watching error rate for 15 minutes post-deploy..."
    END=$((SECONDS + 900))
    while [ $SECONDS -lt $END ]; do
      ERROR_RATE=$(curl -s "${PROMETHEUS_URL}/api/v1/query" \
        --data-urlencode 'query=sum(rate(http_requests_total{status=~"5.."}[2m]))/sum(rate(http_requests_total[2m]))' \
        | jq '.data.result[0].value[1]' -r)
      if (( $(echo "$ERROR_RATE > 0.05" | bc -l) )); then
        echo "::error::Error rate spiked after deploy: ${ERROR_RATE}"
        exit 1
      fi
      sleep 60
    done
    echo "Post-deploy window clear."
```

Bei erhöhter Error-Rate: Pipeline schlägt fehl, automatisch wird ein Rollback-PR im Config-Repo geöffnet.

---

## Automatisierungsgrad im Tagesgeschäft

| Aufgabe | Automatisiert | Mensch nur wenn... |
|---|---|---|
| Dependency-Updates (Patch/Minor) | ✅ Renovate öffnet und mergt PR | Major-Update oder CI schlägt fehl |
| Security-Fixes in Dependencies | ✅ Renovate automerge | CVE ohne Fix verfügbar |
| Image-Scanning | ✅ Trivy in CI + Nacht-CronJob | CRITICAL-Finding ohne Patch |
| Laufzeit-Anomalien | ✅ Falco → Alert | Unbekannte Angriffsform |
| Scale-Up bei Last | ✅ HPA | maxReplicas erreicht |
| Alert bei Error-Rate | ✅ Alertmanager → Slack/Pager | Immer (Mensch entscheidet) |
| Rollback nach Deploy-Fehler | ✅ Post-Deploy-Script | Kompliziertere Migration nötig |
| Uptime-Check | ✅ Synthetic Monitoring | Alert bei Ausfall |
| Nacht-Alerts triage | ✅ Nur CRITICAL weckt | CRITICAL tatsächlich kritisch |

**Ziel:** Das Team bekommt wöchentlich eine automatische Zusammenfassung (Alertmanager + Grafana Report), nicht täglich manuelle Checks.

---

## Wöchentlicher Security-Report (automatisiert)

GitHub Actions erzeugt jeden Montag eine Zusammenfassung:

```yaml
# .github/workflows/weekly-security-report.yml
name: Weekly Security Report

on:
  schedule:
    - cron: '0 8 * * 1'   # Montag 08:00 Uhr

jobs:
  report:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Run Trivy filesystem scan
        uses: aquasecurity/trivy-action@master
        with:
          scan-type: fs
          format: table
          severity: CRITICAL,HIGH,MEDIUM

      - name: Check open Dependabot alerts
        run: |
          gh api repos/${{ github.repository }}/dependabot/alerts \
            --jq '[.[] | select(.state=="open")] | length'
        env:
          GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}

      - name: Post report to Slack
        run: |
          # Report-Zusammenfassung an #security-weekly
```

---

## Checkliste: Monitoring-Setup

### Einmalig einrichten
- [ ] Prometheus + Grafana via Helm im Cluster installieren
- [ ] Alertmanager mit Slack-Webhook und PagerDuty konfigurieren
- [ ] Renovate als GitHub App aktivieren und `renovate.json` committen
- [ ] Trivy in CI-Pipeline integrieren (Exit-Code bei CRITICAL)
- [ ] Falco im Cluster deployen und Rules konfigurieren
- [ ] GitHub Dependabot Security Alerts aktivieren
- [ ] SLOs dokumentieren (`docs/runbooks/slo.md`)
- [ ] Erste Alerting-Rules ins Config-Repo committen
- [ ] HPA für alle Produktions-Deployments konfigurieren

### Pro Alert
- [ ] Runbook-Link in der Alert-Annotation vorhanden
- [ ] Runbook existiert in `docs/runbooks/`
- [ ] Severity korrekt gesetzt (CRITICAL weckt On-Call)
- [ ] Alert im Staging getestet (kann man triggern)

### Laufend (automatisch)
- Renovate öffnet wöchentlich Update-PRs
- Trivy scannt täglich Cluster-Images
- Wöchentlicher Security-Report landet in Slack
- Grafana-Dashboards zeigen laufend Metriken

---

## Verzeichnisstruktur (Ergänzung)

```
config-repo/
└── infrastructure/
    ├── prometheus/
    │   ├── values.yaml          # Helm-Values für kube-prometheus-stack
    │   └── rules/
    │       ├── app-alerts.yaml  # PrometheusRule für die App
    │       └── slo-alerts.yaml  # SLO-basierte Alerts
    ├── falco/
    │   └── falco-rules.yaml     # Laufzeit-Sicherheitsregeln
    └── hpa/
        └── myapp-hpa.yaml       # HorizontalPodAutoscaler

app-repo/
└── docs/
    └── runbooks/
        ├── slo.md               # SLO-Definitionen
        ├── high-error-rate.md
        ├── crashloop.md
        └── high-memory.md
```
