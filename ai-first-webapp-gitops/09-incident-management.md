# Phase 9: Incident Management & Postmortems

## Das Grundprinzip

**Incidents werden strukturiert gemanagt, nicht improvisiert.**

Wenn ein Alert feuert, gibt es keine Diskussion über Prozess — der Prozess ist bekannt, Rollen sind klar, Kommunikation läuft nach Schema. Das reduziert Time-to-Resolve und verhindert, dass im Chaos falsche Entscheidungen getroffen werden.

---

## Severity-Levels

| Level | Definition | Beispiele | Reaktionszeit |
|---|---|---|---|
| **P1 — Critical** | Prod komplett down oder Datenverlust aktiv | App nicht erreichbar, DB-Corruption, Security-Breach | Sofort, rund um die Uhr |
| **P2 — High** | Kernfunktion beeinträchtigt, Workaround schwierig | Login schlägt fehl, kritischer API-Endpoint > 50% Fehler | < 30 min während Geschäftszeiten, außerhalb je nach On-Call |
| **P3 — Medium** | Nebenfunktion betroffen, Workaround möglich | Bestimmte Exports fehlerhaft, langsame aber funktionierende Seiten | < 4 Stunden Geschäftszeiten |
| **P4 — Low** | Kosmetisch oder Minor, kein User-Impact | Falsches Label, visueller Darstellungsfehler | Nächster Sprint |

**Faustregel P1 vs. P2:** Kann ein normaler Nutzer seinen primären Use Case noch ausführen? Nein → P1. Mit Einschränkungen → P2.

---

## Rollen im Incident

| Rolle | Aufgabe | Wer |
|---|---|---|
| **Incident Commander (IC)** | Koordiniert, trifft Entscheidungen, gibt Freigaben für Rollback/Fixes | Interner Maintainer (On-Call) |
| **Tech Lead** | Technische Diagnose und Lösungsfindung | Wer die betroffene Komponente am besten kennt |
| **Communicator** | Updates an Stakeholder, Status Page, intern | IC oder zweite Person |

Bei P1: alle drei Rollen sofort besetzen. Bei P2/P3: IC übernimmt meist alle Rollen alleine.

---

## Incident-Ablauf

### 1. Erkennung & Klassifizierung (< 5 min)

Alert feuert in Slack (`#alerts-ops`) oder PagerDuty weckt On-Call.

On-Call-Person öffnet sofort einen Incident-Slack-Thread:

```
🚨 INCIDENT P{1/2} — {Kurzbeschreibung}
Status: Investigating
IC: @name
Started: {Uhrzeit}
```

Severity einschätzen, ggf. weitere Personen einbeziehen.

### 2. Diagnose (parallel, < 15 min bei P1)

Ohne vorher zu "fixen" — erst verstehen:

```bash
# Was läuft gerade?
kubectl get pods -n production
kubectl logs -n production -l app=myapp --tail=50

# Wann hat es angefangen?
# Grafana: Error-Rate-Graph anschauen, Deployment-Marker prüfen

# Letztes Deployment?
git -C config-repo log --oneline -5
```

Diagnose-Erkenntnisse laufend in den Slack-Thread posten — auch Sackgassen.

### 3. Maßnahmen

**Rollback (schnellste Option wenn Deployment der Auslöser):**
```bash
git -C config-repo revert HEAD --no-edit
git push
# ArgoCD/Flux synct automatisch zurück — < 2 min
```

**Fix-and-Deploy (wenn Rollback nicht ausreicht oder kein Deployment-Zusammenhang):**
- Hotfix-Branch von `main`, minimaler Fix, Notfall-PR
- Review durch IC (eine Person reicht bei P1)
- Normaler CI-Lauf (kein `--no-verify`)

**Nichts tun (manchmal richtig):** Wenn Ursache extern ist (Cloud-Provider-Outage, externe API) — Status kommunizieren, nicht in der eigenen Infra herumschrauben.

### 4. Mitigation kommunizieren

Während des Incidents alle 30 min ein Update — auch wenn nichts Neues passiert ist:

```
🔄 INCIDENT UPDATE — {Uhrzeit}
Status: Mitigating
Ursache: Fehlerhaftes Deployment V1.4.2 (erhöhte DB-Abfragezeit durch fehlenden Index)
Maßnahme: Rollback läuft, ETA 5 min
```

Bei P1: interne Führung informieren, sobald > 30 min ohne Resolution.

### 5. Resolution

```
✅ INCIDENT RESOLVED — {Uhrzeit}
Dauer: {X} Minuten
Ursache: {Kurz}
Maßnahme: {Was hat es behoben}
Postmortem: wird innerhalb 48h in docs/postmortems/ abgelegt
```

---

## Status Page

Für nutzer-sichtbare Incidents eine öffentliche oder interne Status Page aktuell halten. Empfehlung: **Upptime** (GitHub-basiert, Status liegt im Repo) oder **Atlassian Statuspage**.

Updates auf der Status Page parallel zum Slack-Thread. Nutzer nicht im Unklaren lassen — eine kurze Meldung ("Wir untersuchen einen Fehler") ist besser als Stille.

---

## On-Call-Rotation

Klare Regeln, damit niemand dauerhaft überlastet wird:

- On-Call-Rotation im Team dokumentieren (z.B. wöchentlich rotierend)
- P1/P2 außerhalb Geschäftszeiten: nur On-Call-Person wird geweckt (PagerDuty Escalation Policy)
- Ausgleich: Wer nachts geweckt wurde, kann den nächsten Morgen later starten
- On-Call-Übergabe: kurze schriftliche Übergabe was gerade beobachtet wird

---

## Postmortem

Jeder P1 und jeder P2 der > 1h gedauert hat bekommt ein Postmortem. Innerhalb von 48 Stunden nach Resolution.

**Blameless Prinzip:** Postmortems benennen Systemprobleme, keine Schuldigen. "Der Prozess hat keine automatische Validierung für diesen Fall" ist das Ziel, nicht "Person X hat es verbockt."

### Postmortem-Template (`docs/postmortems/YYYY-MM-DD-{titel}.md`)

```markdown
# Postmortem: {Titel}

**Datum:** {YYYY-MM-DD}
**Severity:** P{1/2}
**Dauer:** {X} Minuten
**Autor:** {Name}
**Reviewer:** {Name}

## Zusammenfassung

Ein Satz: Was ist passiert, was war der Impact, wie wurde es behoben.

## Timeline

| Uhrzeit | Ereignis |
|---|---|
| 14:32 | Alert `HighErrorRate` feuert in Slack |
| 14:35 | On-Call beginnt Diagnose |
| 14:41 | Ursache identifiziert: fehlendes DB-Index nach Migration |
| 14:48 | Rollback initiiert |
| 14:51 | Error-Rate normalisiert, Incident resolved |

## Ursache (Root Cause)

Was war die technische Ursache? Warum hat sie den Incident ausgelöst?

## Beitragende Faktoren

Was hat es ermöglicht oder verschlimmert? (Keine Schuldigen — Systeme, Prozesse, Lücken)

- CI-Test hat die Migration nur gegen leere DB getestet, nicht gegen Prod-ähnliche Datenlast
- Kein Alert auf DB-Query-Latenz war konfiguriert

## Impact

- Wie viele Nutzer betroffen?
- Welche Funktionen?
- Datenverlust? (Ja/Nein)

## Was hat gut funktioniert

- Rollback war in < 3 Minuten ausgeführt
- Slack-Thread hat die Timeline klar dokumentiert

## Action Items

| Maßnahme | Owner | Deadline | Issue |
|---|---|---|---|
| DB-Latenz-Alert in Prometheus-Rules ergänzen | @name | {Datum} | #123 |
| Migration-CI gegen Datenmenge-Benchmark testen | @name | {Datum} | #124 |

## Lessons Learned

Was würden wir beim nächsten Mal anders machen?
```

### Postmortem-Review

Postmortem-PRs werden innerhalb von 72h reviewed und gemergt. Action Items landen als Issues im Repo — nicht als Absichtserklärungen im Text.

---

## Checkliste: Incident-Bereitschaft

### Einmalig einrichten
- [ ] PagerDuty oder Alertmanager mit On-Call-Rotation konfiguriert
- [ ] Slack-Kanal `#alerts-ops` und `#incidents` angelegt
- [ ] Status Page eingerichtet und im Team bekannt
- [ ] Postmortem-Template in `docs/postmortems/` committed
- [ ] Severity-Definitionen im Team abgestimmt
- [ ] Rollback-Prozess einmal geprobt (wer hat Config-Repo-Zugriff?)

### Laufend
- [ ] Nach jedem P1/P2: Postmortem innerhalb 48h
- [ ] Action Items aus Postmortems werden tatsächlich umgesetzt (Backlog-Check)
- [ ] On-Call-Rotation aktuell und fair

---

## Claude im Incident

Claude kann im Stress wertvolle Diagnose-Hilfe leisten:

```
Wir haben gerade einen P1: Error-Rate 40% in unserer Node.js-App seit 14:32.
Letztes Deployment war um 14:15 (Datenbankmigraton V023, fügt Index auf users.email hinzu).
Hier sind die letzten 50 Log-Zeilen: [LOGS]
Hier ist die Migration: [SQL]
Was sind die wahrscheinlichsten Ursachen? Diagnoseschritte?
```

```
Hilf mir, ein Postmortem für diesen Incident zu schreiben.
Timeline: [TIMELINE AUS SLACK-THREAD]
Root Cause: [BESCHREIBUNG]
Welche Action Items sollten wir ableiten?
```
