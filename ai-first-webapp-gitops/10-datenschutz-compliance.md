# Phase 10: Datenschutz & DSGVO-Compliance

## Das Grundprinzip

**Datenschutz ist keine Nachsorge. Er wird in Requirements, Architektur und Code eingebaut — nicht hinterher aufgeklebt.**

Für FWU als öffentliche Bildungseinrichtung mit Minderjährigen als Nutzergruppe gelten besondere Anforderungen. Ein Datenschutzproblem, das nach dem Go-Live entdeckt wird, ist kein technisches Problem mehr — es ist ein rechtliches und politisches.

---

## VIDIS-Prüfkriterien

Für Bildungsangebote gilt zusätzlich zur DSGVO der **VIDIS-Prüfkatalog V0.2 (eduCheck digital)**. Dieser ist für die Zulassung über VIDIS (Vertrauensinfrastruktur für Bildungsidentitäten) zwingend. Die Kriterien sind strenger als die DSGVO-Baseline — insbesondere für Angebote, die sich an Schülerinnen und Schüler (SuS) richten.

**Automatisierte Prüfung:** Den `/vidis-check`-Skill vor jedem Go-Live ausführen. Er prüft alle MUSS-Kriterien aus Code und Konfiguration und produziert einen strukturierten Report.

### Kritische Abweichungen zur DSGVO-Baseline

Diese VIDIS-Anforderungen sind **strenger** als die DSGVO und müssen explizit beachtet werden:

| Kriterium | ID | Was es bedeutet |
|---|---|---|
| **Keine Einwilligung durch SuS** | RDS-EWG-382 | Kein Consent-Banner, kein Opt-in für SuS — auch nicht mit Elternzustimmung. Datenverarbeitung nur auf gesetzlicher Grundlage oder gar nicht. |
| **Keine nicht-essenziellen Cookies** | RDS-CUC-371 ff. | Für SuS: keine Analytics, kein Tracking, kein Fingerprinting — auch nicht opt-in-basiert. |
| **IP-Logs max. 7 Tage** | RDS-SPE-370 | HTTP-Request-Logs und IP-Adressen dürfen maximal 7 Tage gespeichert werden. |
| **Keine Drittinhalte mit Consent** | RDS-DRI-378 | Keine eingebetteten Inhalte (iframes, externe Scripts), die eine Einwilligung voraussetzen. |
| **Kein CDN für Tracking** | RDS-CDN-379 | CDN nur zur Inhaltsauslieferung — kein CDN, das selbst Daten erhebt. |
| **Keine kostenpflichtigen Zusätze** | RDS-KBT-386 | Keine In-App-Käufe, kein Freemium, keine Paywall-Features für SuS. |
| **Werbefrei** | RDS-WER-384/385 | Keine Werbung, keine Verlinkung auf werbefinanzierte Seiten. |
| **Drittländer ausgeschlossen** | RDS-DIL-357/358 | Keine Datenverarbeitung durch Dienste mit Mutterunternehmen oder Subdienstleistern in unsicheren Drittländern. |
| **HTTPS-Pflicht + TLS** | ITS-ENC-359–361 | Nur HTTPS, HTTP-Redirect, kein TLS < 1.2. |

### VIDIS-Architekturvorgaben

Diese Anforderungen müssen bereits in Phase 2 (Architektur) verankert sein:

```
✅ Kein Cookie-Consent-Manager für SuS (nicht nachrüsten — weglassen)
✅ Analytics nur serverseitig und ohne personenbezogene Daten (oder komplett weglassen)
✅ Alle Assets self-hosted oder über DSGVO-konformes EU-CDN ohne eigenes Tracking
✅ Logging-Konfiguration: IP-Retention explizit auf ≤7 Tage gesetzt
✅ Keine Third-Party-Scripts von US-Anbietern ohne SCCs (Google Fonts → self-host)
✅ Kein Zahlungsanbieter direkt im SuS-Bereich
```

---

## Relevanter Rechtsrahmen (FWU-Kontext)

| Regelwerk | Relevanz |
|---|---|
| **DSGVO** (EU 2016/679) | Basis für alle personenbezogenen Daten |
| **BDSG** (Bundesdatenschutzgesetz) | Nationale Ergänzung zur DSGVO |
| **Länderspezifische Schuldatenschutzgesetze** | Für Schülerinnen und Schüler besonders streng — je nach Bundesland verschieden |
| **Art. 8 DSGVO** — Kinder | Einwilligung unter 16 Jahren braucht Elternzustimmung |
| **Art. 9 DSGVO** — Besondere Kategorien | Gesundheit, Herkunft, politische Meinung: erhöhte Anforderungen |

Bei Unsicherheit: Datenschutzbeauftragte (DSB) frühzeitig einbinden — nicht nach der Architektur-Entscheidung.

---

## Privacy-by-Design: die sieben Grundsätze

Privacy-by-Design (Art. 25 DSGVO) bedeutet: Datenschutz wird in die Systemarchitektur eingebaut, nicht durch Einstellungen nachgerüstet.

1. **Proaktiv, nicht reaktiv** — Datenschutzrisiken vor der Implementierung antizipieren
2. **Privacy als Standard** — Ohne Nutzeraktion greift die datenschutzfreundlichste Einstellung
3. **Privacy in die Architektur eingebaut** — Nicht als Add-on
4. **Volle Funktionalität** — Datenschutz darf keine Kernfunktionen zerstören
5. **End-to-End-Sicherheit** — Daten geschützt durch den gesamten Lebenszyklus
6. **Transparenz** — Nutzer wissen, was gespeichert wird
7. **Nutzerzentriert** — Daten gehören dem Nutzer, nicht dem System

---

## Datenschutz in den Entwicklungsphasen

### Phase 1 — Requirements

Für jede User Story mit personenbezogenen Daten:

```markdown
## Datenschutz-Notizen (Pflichtfeld wenn Daten involviert)

- Welche personenbezogenen Daten werden verarbeitet?
- Rechtsgrundlage: Einwilligung / Vertrag / berechtigtes Interesse / gesetzliche Pflicht
- Speicherdauer: wie lange, warum
- Löschkonzept: wie werden Daten gelöscht?
- Minderjährige betroffen? Elternzustimmung nötig?
```

**Keine User Story mit Datenverarbeitung ohne diese Felder** — das ist Teil der Definition of Ready.

Claude für Datenschutz-Lückenanalyse:
```
Analysiere diese User Story auf DSGVO-Risiken.
Nutzergruppe: Schüler 10-18 Jahre.
Story: [TEXT]
Was fehlt an Datenschutzüberlegungen? Welche Rechtsgrundlage ist angemessen?
```

### Phase 2 — Architektur

Pflicht-ADRs bei datenschutzrelevanten Entscheidungen:

- **Wahl des Cloud-Anbieters**: EU-Rechenzentrum, Standardvertragsklauseln, ggf. Angemessenheitsbeschluss
- **Logging-Strategie**: was landet in Logs, wie lange, wer hat Zugriff
- **Analytics/Tracking**: erst Datenschutzfolgenabschätzung (DSFA), dann Architektur
- **Authentifizierung**: OAuth-Provider-Wahl (DSGVO-konformer Anbieter?)

**Datenschutzfolgenabschätzung (DSFA, Art. 35 DSGVO)** ist Pflicht bei:
- Systematischer Überwachung
- Verarbeitung besonderer Kategorien (Art. 9)
- Nutzerdaten im großen Maßstab
- Minderjährigen als Hauptzielgruppe

### Phase 3 — Coding

#### Was nie in Logs landen darf

```typescript
// ❌ NIEMALS: personenbezogene Daten in Logs
logger.info(`User login: email=${user.email}, ip=${req.ip}`);
logger.error(`Payment failed for user ${user.id}, card ending ${card.last4}`);

// ✅ Anonymisiert: nur IDs, keine identifizierenden Merkmale
logger.info(`User login: user_id=${user.id}, success=true`);
logger.error(`Payment failed: transaction_id=${txId}, error_code=${err.code}`);
```

**Faustregel:** Logs sind oft das erste, was bei einem Security-Incident herausgegeben werden muss. Keine Daten in Logs, die man nicht einem Anwalt zeigen möchte.

#### Pseudonymisierung und Anonymisierung

```typescript
// Pseudonymisierung: ID statt Name in Analysen
const analyticsEvent = {
  user_id_hash: crypto.createHash('sha256').update(userId + SALT).digest('hex'),
  action: 'page_view',
  timestamp: new Date().toISOString(),
  // NICHT: name, email, ip
};

// Anonymisierung für Reports: k-Anonymität sicherstellen
// Keine Gruppe kleiner als k=5 Personen in Reports ausgeben
```

#### IP-Log-Retention (VIDIS RDS-SPE-370)

HTTP-Request-Logs mit IP-Adressen dürfen maximal **7 Tage** gespeichert werden. Das muss in der Infrastruktur-Konfiguration erzwungen werden, nicht nur dokumentiert:

```nginx
# nginx: Access-Log-Retention auf 7 Tage begrenzen
# via logrotate oder Fluentd/Vector-Pipeline
```

```yaml
# Kubernetes: Log-Retention in Fluentd/Vector-Config
[SOURCES.nginx_access]
  type = "file"
  include = ["/var/log/nginx/access.log"]

[SINKS.loki]
  type = "loki"
  labels.retention = "7d"   # Loki-Retention-Policy: 7 Tage
```

```typescript
// Datenbankeinträge mit IP: nie länger als 7 Tage
// CronJob löscht täglich veraltete Request-Logs
await db.request_logs.deleteMany({
  where: {
    created_at: { lt: new Date(Date.now() - 7 * 24 * 60 * 60 * 1000) }
  }
});
```

#### Datensparsamkeit im Datenbankschema

```sql
-- ❌ Zu viele Daten gesammelt
CREATE TABLE users (
  id UUID PRIMARY KEY,
  name VARCHAR(255),
  email VARCHAR(255),
  birth_date DATE,       -- wirklich nötig?
  address TEXT,          -- wirklich nötig?
  phone VARCHAR(50),     -- wirklich nötig?
  ip_address INET,       -- session-gebunden speichern, nicht permanent
  created_at TIMESTAMPTZ
);

-- ✅ Minimal, was für die Funktion nötig ist
CREATE TABLE users (
  id UUID PRIMARY KEY,
  email VARCHAR(255) UNIQUE NOT NULL,
  display_name VARCHAR(100),  -- kein Klarname wenn vermeidbar
  created_at TIMESTAMPTZ DEFAULT NOW()
);
```

#### Löschkonzept implementieren

Jede Tabelle mit personenbezogenen Daten braucht ein Löschkonzept:

```typescript
// Soft Delete + scheduled Hard Delete
const deleteUser = async (userId: string) => {
  // Soft Delete sofort (User kann sich nicht mehr einloggen)
  await db.users.update({
    where: { id: userId },
    data: { deleted_at: new Date(), email: `deleted-${userId}@deleted.invalid` }
  });

  // Hard Delete nach Aufbewahrungsfrist (z.B. 30 Tage)
  // läuft als CronJob
};
```

CronJob für periodischen Hard-Delete:
```yaml
apiVersion: batch/v1
kind: CronJob
metadata:
  name: gdpr-hard-delete
spec:
  schedule: "0 2 * * *"   # täglich 02:00 Uhr
  jobTemplate:
    spec:
      template:
        spec:
          containers:
            - name: cleanup
              image: ghcr.io/org/myapp:latest
              command: ["node", "scripts/gdpr-cleanup.js"]
```

### Phase 4 — Review & QA

Datenschutz-Checkliste für jeden PR mit Datenverarbeitung:

- [ ] Keine personenbezogenen Daten in Logs
- [ ] Datenbankschema: nur notwendige Felder
- [ ] Löschpfade implementiert und getestet
- [ ] Verschlüsselung at-rest und in-transit konfiguriert
- [ ] Kein Klartext-PII in Error-Messages (die zum Client gehen)
- [ ] Audit-Log für sensible Operationen (Datenzugriff, Änderungen)

---

## Auftragsverarbeitung (AVV)

Externe Devs und externe Cloud-Dienste, die personenbezogene Daten verarbeiten, brauchen einen **Auftragsverarbeitungsvertrag (AVV)** nach Art. 28 DSGVO.

**Wann AVV nötig:**

| Szenario | AVV nötig? |
|---|---|
| Externe Agentur entwickelt und hat Zugriff auf Prod-DB | ✅ Ja |
| Externe Agentur entwickelt nur, kein Prod-Zugriff | ❌ Nein |
| Cloud-Provider (AWS, Azure, GCP) hostet die App | ✅ Ja (Standard-AVV des Providers nutzen) |
| SaaS-Tool für Fehlertracking (Sentry, Datadog) | ✅ Ja, wenn Nutzerdaten im Trace landen können |
| GitHub für Code-Hosting | ✅ Ja (GitHub Data Protection Agreement) |

**Wichtig für externe Devs:** Kein Zugriff auf Prod-Datenbanken ohne AVV. Im Zweifelsfall: anonymisiertes Datenbankdump für lokale Entwicklung bereitstellen, nie echter Prod-Dump.

---

## Cloud-Anbieter und Drittland-Transfers

Daten außerhalb der EU/EWR übertragen ist grundsätzlich nur erlaubt mit:
- Angemessenheitsbeschluss der EU-Kommission (z.B. UK, Japan, USA unter EU-US Data Privacy Framework)
- Standardvertragsklauseln (SCCs)
- Binding Corporate Rules

**Praktische Empfehlung:** EU-Rechenzentren bevorzugen. Bei US-Anbietern (AWS, Azure, Google) die EU-Region explizit konfigurieren und AVV + SCCs abschließen.

```yaml
# Kubernetes-Deployment: explizit EU-Region erzwingen
affinity:
  nodeAffinity:
    requiredDuringSchedulingIgnoredDuringExecution:
      nodeSelectorTerms:
        - matchExpressions:
            - key: topology.kubernetes.io/region
              operator: In
              values: [eu-central-1, eu-west-1]  # AWS EU-Regionen
```

---

## Auskunft, Löschung und Datenportabilität (Betroffenenrechte)

DSGVO-Rechte müssen technisch umsetzbar sein:

| Recht | Art. | Frist | Technische Umsetzung |
|---|---|---|---|
| Auskunft | 15 | 1 Monat | API-Endpoint oder Admin-Funktion: alle Daten zu einer User-ID exportieren |
| Berichtigung | 16 | 1 Monat | User-Profil editierbar |
| Löschung ("Recht auf Vergessenwerden") | 17 | 1 Monat | Löschfunktion implementiert, inkl. Backups (Plan!) |
| Datenportabilität | 20 | 1 Monat | Maschinenlesbarer Export (JSON/CSV) |
| Widerspruch | 21 | Sofort | Opt-out für berechtigte Interessen |

Diese Funktionen müssen **vor Go-Live** implementiert und getestet sein — nicht als Backlog-Item.

---

## Audit-Log für sensible Operationen

Für Datenzugriffe, die nachvollziehbar sein müssen:

```typescript
// Audit-Log: wer hat was wann auf wessen Daten zugegriffen?
const auditLog = async (params: {
  actor_id: string;
  action: 'read' | 'update' | 'delete' | 'export';
  resource_type: string;
  resource_id: string;
  context?: string;
}) => {
  await db.audit_logs.create({
    data: {
      ...params,
      timestamp: new Date(),
      // KEIN Inhalt der Daten — nur Metadaten
    }
  });
};
```

Audit-Logs sind schreibgeschützt (kein Update, kein Delete durch App-Code) und haben eine eigene Aufbewahrungsfrist (oft länger als die Daten selbst).

---

## Verzeichnis von Verarbeitungstätigkeiten (VVT)

Art. 30 DSGVO: jede Organisation muss ein VVT führen. Für jede neue Datenverarbeitung im Projekt muss ein Eintrag im VVT ergänzt werden — das macht der Datenschutzbeauftragte, aber Entwickler liefern die Informationen:

- Name und Zweck der Verarbeitung
- Kategorien der betroffenen Personen
- Kategorien der Daten
- Rechtsgrundlage
- Speicherdauer
- Empfänger / Auftragsverarbeiter
- Technische Schutzmaßnahmen

Template im Repo: `docs/datenschutz/vvt-template.md` — bei neuen Features ausfüllen und an DSB schicken.

---

## Checkliste: Datenschutz pro Projektphase

### Requirements
- [ ] Datenschutz-Notizen in jeder Story mit Datenverarbeitung
- [ ] Rechtsgrundlage für jede Verarbeitung benannt
- [ ] Löschfristen definiert
- [ ] DSFA geprüft (nötig bei Minderjährigen oder großem Umfang)

### Architektur
- [ ] Cloud-Provider: EU-Region, AVV vorhanden, kein Drittland-Zugriff durch Mutterunternehmen (VIDIS RDS-DIL-357/358)
- [ ] Logging-Strategie: kein PII in Logs, IP-Retention ≤7 Tage konfiguriert (VIDIS RDS-SPE-370)
- [ ] Encryption at-rest und in-transit in Architektur eingeplant (VIDIS ITS-ENC-359–361)
- [ ] Betroffenenrechte (Auskunft, Löschung, Export) in Architektur vorgesehen
- [ ] Kein Cookie-Consent-Manager für SuS eingeplant (VIDIS RDS-EWG-382)
- [ ] Alle externen Assets self-hosted oder DSGVO-konformes EU-CDN ohne Tracking (VIDIS RDS-CDN-379)
- [ ] Keine Third-Party-Scripts, die Einwilligung erfordern (VIDIS RDS-DRI-378)

### Development
- [ ] Kein PII in Logs (Code-Review-Check)
- [ ] Datensparsamkeit im Schema
- [ ] Löschfunktion implementiert
- [ ] Audit-Log für sensible Operationen

### Externe Devs / Auftragsverarbeiter
- [ ] AVV vorhanden bevor Prod-Zugriff
- [ ] Kein echter Prod-Datenbankdump für lokale Entwicklung
- [ ] Offboarding: Zugriff sofort entziehen, Daten auf Geräten löschen lassen

### Go-Live
- [ ] VVT-Eintrag beim DSB eingereicht
- [ ] Datenschutzerklärung aktuell und vollständig (Art. 13/14 DSGVO, VIDIS RDS-IPF-367)
- [ ] Impressum vollständig (§§ 5, 6 DDG, VIDIS RDS-IPF-366)
- [ ] Betroffenenrechte getestet (Auskunft anfordern, Löschung anfordern, Export)
- [ ] Kein Cookie-Consent-Banner für SuS vorhanden (VIDIS RDS-EWG-382)
- [ ] HTTPS + HTTP-Redirect + TLS ≥1.2 verifiziert (VIDIS ITS-ENC-359–361)
- [ ] IP-Log-Retention ≤7 Tage in Produktion verifiziert (VIDIS RDS-SPE-370)
- [ ] `/vidis-check`-Skill ausgeführt, alle MUSS-Kriterien PASS oder MANUELL geklärt
- [ ] DSB hat Freigabe gegeben
