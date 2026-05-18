# Zusammenarbeit mit externen Devs / Agenturen

## Das Grundprinzip

Externe Devs bringen Implementierungskapazität — sie bringen keine Entscheidungshoheit. Der Prozess ist so gestaltet, dass gute Arbeit einfach ist und schlechte Arbeit durch technische Maßnahmen verhindert wird, nicht durch Vertrauen.

---

## Onboarding-Checkliste (vor Sprint-Start)

Diese Checkliste wird vom internen Team abgearbeitet — nicht vom externen Dev selbst.

### Zugänge einrichten

- [ ] GitHub-Account des Devs als **Collaborator** mit Rolle `Write` hinzufügen (App-Repo)
- [ ] **Kein** Zugriff auf Config-Repo
- [ ] **Kein** Zugriff auf Prod-Kubernetes-Cluster
- [ ] **Kein** Zugriff auf Prod-Datenbank
- [ ] Staging-Umgebung: Lesezugriff für Tests, kein Deploy-Recht
- [ ] Separate Dev/Staging-Credentials für externe Devs (keine shared Accounts)
- [ ] **1Password-Vault** des Projekts geteilt (nur Staging-/Dev-Secrets, keine Prod-Items). Dev nutzt 1Password CLI (`op run`) für Env Injection — siehe `05-gitops.md → Secrets Management`

### Branch Protection konfigurieren (App-Repo)

```
Settings → Branches → main → Branch Protection Rules:

✅ Require a pull request before merging
✅ Require approvals: 1 (mindestens 1 interner Reviewer)
✅ Dismiss stale reviews when new commits are pushed
✅ Require status checks to pass before merging
  → Pflicht-Checks: lint, test, build
✅ Require branches to be up to date before merging
✅ Do not allow bypassing the above settings
✅ Restrict who can push to matching branches: [nur Maintainer]
```

### Repo-Zugang prüfen

- [ ] Externer Dev kann Feature Branch erstellen ✅
- [ ] Externer Dev kann **nicht** direkt auf `main` pushen ✅
- [ ] Externer Dev kann PR öffnen ✅
- [ ] Externer Dev kann **keinen** PR ohne Approval mergen ✅

### Docs-Paket bereitstellen

Vor Sprint-Start liest der externe Dev verpflichtend:
- [ ] `docs/specs/EPIC-{id}.md` — alle Stories des aktuellen Sprints
- [ ] `docs/adr/` — relevante ADRs für den Scope
- [ ] `docs/diagrams/` — Architektur-Übersicht
- [ ] `README.md` — Setup-Anleitung (lokale Entwicklung)
- [ ] Diese Datei (`06-external-devs.md`) — Prozessregeln

Verständnis wird per kurzer Rückfrage verifiziert — kein formeller Test, aber "hab ich gelesen" ist nicht genug.

### AI-Tool-Setup verifizieren

- [ ] Cursor ist installiert und konfiguriert
- [ ] Claude Code ist installiert (`npm install -g @anthropic-ai/claude-code`)
- [ ] Kurze Demo: Externer Dev zeigt, wie er Claude Code für eine kleine Aufgabe nutzt
- [ ] Externer Dev wird auf den **gemeinsamen Anthropic-Tenant des Auftraggebers** eingeladen (kein eigener Tenant, keine eigenen API-Keys für Projektarbeit)
- [ ] Dem externen Dev wird ein **projektspezifischer Workspace / API-Key** zugewiesen, sodass Token-Usage eindeutig dem Projekt zugeordnet werden kann
- [ ] Verbrauchslimits (Soft-Cap / Hard-Cap) für den Workspace sind gesetzt

---

## Regeln für externe Devs

### Was erlaubt ist

- Feature Branches erstellen und pushen
- PRs öffnen und kommentieren
- Auf Staging testen (mit eigenen Credentials)
- Fragen in GitHub Issues oder PR-Kommentaren stellen
- Claude/Cursor für alle Implementierungsaufgaben nutzen

### Was nicht erlaubt ist

- Direkt auf `main` pushen (technisch verhindert)
- Merge eigener PRs ohne internen Approval
- Zugriff auf Prod-Systeme, Prod-Datenbank, Prod-Credentials
- Config-Repo lesen oder schreiben
- Secrets oder Credentials in Code committen (auch nicht in `.env`)
- Echte Secrets in `.env`, Shell-History oder Claude-/Cursor-Chats schreiben — Secrets-Handling läuft ausschließlich via **1Password Env Injection** (`op run --env-file=.env -- <cmd>`, siehe `05-gitops.md → Secrets Management`)
- KI-generierter Code, den der Dev nicht versteht und nicht erklären kann

### Kommunikationsregeln

- Fragen zu Specs und Anforderungen: **Im GitHub Issue oder PR-Kommentar** — nicht im Chat oder per E-Mail, damit die Antwort für alle sichtbar und dokumentiert ist
- Blockaden melden: **Innerhalb von 4 Stunden** kommunizieren — nicht bis zum nächsten Standup warten
- Status auf dem Branch: PRs bleiben als **Draft** bis der Dev selbst sicher ist, dass er reviewbereit ist. "Ready for Review" nur wenn wirklich bereit.

---

## Review-Anforderungen für externe Devs

Ein externer Dev kann andere externe Devs reviewen — aber das zählt nicht als Merge-Approval. Nur interne Reviewer können einen PR für den Merge freigeben.

Externe Devs sollten Reviews trotzdem aktiv nutzen: gegenseitiges Feedback verbessert Qualität und verhindert, dass der interne Reviewer Trivialitäten findet.

**Wenn ein Review-Kommentar vom internen Team kommt:**
- **Must Fix**: Änderung ist Pflicht vor Merge
- **Should Fix**: Starke Empfehlung, Nicht-Umsetzung braucht Begründung  
- **Consider**: Optional, nach Ermessen des Devs

Der externe Dev antwortet auf jeden Kommentar — entweder mit "Geändert" (mit Link zum Commit) oder mit Begründung warum nicht.

---

## AI-Pflicht und Verantwortung

Externe Devs sind verpflichtet, mit Claude Code oder Cursor zu arbeiten. Das bedeutet:

**Sie sind verantwortlich für den Code — auch wenn Claude ihn generiert hat.**

"Claude hat das so gemacht" ist keine akzeptable Antwort auf eine Review-Frage. Der Dev muss jede Zeile Code verstehen und erklären können. Wenn das nicht der Fall ist, wurde AI falsch eingesetzt — als Auslagerer statt als Pair-Partner.

Richtige AI-Nutzung: Dev beschreibt das Problem, Claude schlägt Lösung vor, Dev versteht und validiert, Dev nimmt an oder iteriert.

---

## AI-Tenant und Token-Usage-Tracking

### Grundprinzip

Dienstleister und Auftraggeber arbeiten **auf demselben Anthropic-Tenant** — und zwar dem des Auftraggebers. Externe Devs nutzen für die Projektarbeit **keine eigenen Accounts, keine eigenen API-Keys, keine eigenen Pläne**. Damit:

- bleibt die Kostenhoheit beim Auftraggeber,
- ist Token-Usage pro Projekt sauber zuordenbar und auswertbar,
- gelten die im Tenant konfigurierten Datenschutz- und Retention-Settings (No-Training, Data-Residency, Logging) für alle Beteiligten gleich,
- bleibt der Zugriff bei Offboarding sofort entziehbar (siehe unten).

### Setup

Pro Projekt wird im Anthropic Console des Auftraggebers ein eigener **Workspace** angelegt:

```
Anthropic Console → Workspaces → New Workspace
  Name: <kunde>-<projekt>          # z. B. "fwu-portal"
  Members: [interne Devs] + [externe Devs] (Rolle: Developer)
  API Keys: pro Workspace separat — getrennte Keys für interne CI/CD vs. externe Devs
  Spend Limits: Soft-Cap (Warnung) + Hard-Cap (Block) projektbezogen setzen
```

**Konsequenz**: Jeder API-Call und jede Claude-Code-Session läuft gegen einen Workspace, der eindeutig einem Projekt zuzuordnen ist. Es gibt keinen "Sammel-Account" über mehrere Projekte.

### Auswertbarkeit

Mindestens monatlich (idealerweise wöchentlich automatisiert) wird ausgewertet:

- **Verbrauch pro Workspace / Projekt** (Input-/Output-Tokens, Cache-Hits, Modell-Mix)
- **Verbrauch pro User** innerhalb eines Workspaces (interne vs. externe Anteile)
- **Trend gegen Soft-Cap** — frühzeitige Eskalation, wenn ein Projekt aus dem Budget läuft
- **Cost-per-Story / Cost-per-PR** als grobe Effizienzkennzahl (Token-Kosten / abgeschlossene Stories im Sprint)

Datenquellen:
- Anthropic Console → Usage (UI für Ad-hoc-Auswertung)
- Anthropic Admin API (`/v1/organizations/usage_report/messages`) für scheduled Exports nach BigQuery / Postgres / Sheets
- Claude Code: `/cost` zeigt Session-Kosten lokal; teamweite Auswertung läuft über die Admin API

### Regeln für externe Devs

- Eigene Anthropic-Pläne oder private API-Keys werden **nicht** für die Projektarbeit verwendet — auch nicht "nur kurz zum Testen"
- Beim Wechsel des Modells (Opus / Sonnet / Haiku) wird die Wahl im PR-Kommentar oder im Sprint-Sync begründet, wenn sie merklich Kosten verändert
- Auffällige Verbrauchsspitzen (z. B. versehentliche Endlos-Loops in Agenten-Setups) werden **am selben Tag** gemeldet — nicht erst am Monatsende beim Reporting

### Offboarding-Konsequenz

Beim Offboarding eines externen Devs (siehe Checkliste unten) wird **zusätzlich**:
- [ ] Workspace-Mitgliedschaft des Devs entfernt
- [ ] Sein API-Key revoked
- [ ] Letzte 30 Tage Usage des Devs als Audit-Snapshot gespeichert (für Abrechnung / Streitfälle)

---

## Vertragsliche Aspekte (Empfehlungen)

Diese Punkte sollten im Agenturvertrag oder Werk-/Dienstleistungsvertrag stehen:

- **IP-Übertragung**: Aller Code, der für dieses Projekt geschrieben wird, geht vollständig in das Eigentum des Auftraggebers über — einschließlich AI-generiertem Code.
- **AI-Tool-Pflicht**: Nutzung von AI-Coding-Tools (Cursor, Claude Code) ist Pflicht und Teil der vereinbarten Arbeitsweise.
- **AI-Tenant-Pflicht**: Für die Projektarbeit wird ausschließlich der vom Auftraggeber bereitgestellte Anthropic-Tenant / Workspace genutzt. Eigene Accounts, eigene API-Keys oder eigene Pläne des Dienstleisters sind für Projektarbeit nicht zulässig. Token-Kosten trägt der Auftraggeber direkt; eine Weiterberechnung durch den Dienstleister findet nicht statt.
- **Vertraulichkeit**: Kein Projekt-Code, keine Specs und keine Credentials werden in öffentliche AI-Systeme eingegeben. (Cursor und Claude Code sind für Private-Code konfiguriert.)
- **Kein Subcontracting**: Keine Weitergabe der Arbeit an Dritte ohne explizite Genehmigung.
- **On-Call**: Klare Regelung für Hotfixes nach Go-Live — Reaktionszeit, Verfügbarkeit, Vergütung.

---

## Offboarding eines externen Devs

Wenn die Zusammenarbeit endet:

- [ ] GitHub-Collaborator-Zugang entfernen
- [ ] Alle Credentials/Tokens rotieren, die der Dev kannte
- [ ] Staging-Credentials rotieren
- [ ] 1Password-Vault-Zugang entfernen und alle Items, auf die der Dev Zugriff hatte, rotieren
- [ ] Anthropic-Workspace: Mitgliedschaft entfernen und persönlichen API-Key revoken
- [ ] Letzte 30 Tage Token-Usage des Devs als Audit-Snapshot exportieren
- [ ] Offene PRs reviewen und entweder mergen oder schließen
- [ ] Wissenstransfer sicherstellen: Kein kritisches Wissen liegt nur beim externen Dev

---

## Häufige Probleme mit externen Devs

**Externes Team arbeitet weiter mit alten Specs.** Lösung: Specs im Repo sind versioniert — beim Onboarding wird klargemacht, dass immer der aktuelle Stand auf `main` gilt, nicht lokal heruntergeladene Versionen.

**PRs bleiben wochenlang offen.** Regel: Kein PR bleibt länger als 5 Werktage ohne Aktivität. Wenn kein internes Review kommt, muss der externe Dev aktiv nachfragen. Wenn kein externes Update kommt, wird der PR geschlossen.

**Externe Devs nutzen AI nicht.** Das zeigt sich in Code-Stil, Commit-Frequenz und Qualität. Ansprechen im nächsten Sync — und bei Wiederholung als Vertragsproblem behandeln.

**Direkter Kontakt zwischen externem Dev und Endkunde.** Nicht erlaubt, außer explizit genehmigt. Anforderungen kommen immer durch das interne Team — nie direkt vom Kunden an den externen Dev.
