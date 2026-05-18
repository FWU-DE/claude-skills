# Phase 1: Requirements & Task Workflow

## Wer macht was

| Akteur | Aufgabe |
|---|---|
| Intern / Extern | Task-Ticket erstellen: `task/`-Branch anlegen, Markdown-Datei in `docs/tasks/todo/` schreiben, PR stellen |
| Claude | Ticket-Entwurf strukturieren, Lücken identifizieren, Akzeptanzkriterien formulieren |
| Intern | PR mit dem Ticket-Entwurf reviewen und approven — kein Merge ohne menschliches Approval |
| GitHub Actions | Nach Merge auf `main`: neues Ticket in `docs/tasks/todo/` erkannt → Implementierungs-Agent wird dispatched |
| Git | Tickets leben in `docs/tasks/todo/` (offen) und `docs/tasks/archived/` (erledigt) |

---

## Das Grundprinzip: Jede Idee wird direkt zum Ticket

Mit AI gibt es keine sinnvolle Zwischenstufe zwischen "grober Idee" und "strukturiertem Ticket". Wer eine Anforderung hat, öffnet sofort einen `task/`-Branch und schreibt ein Ticket — Claude hilft, es zu strukturieren. Kein Backlog-Grooming, keine Vorplanung in externen Tools.

---

## Branch-Naming-Konvention

| Branch-Präfix | Bedeutung | Ziel-PR |
|---|---|---|
| `task/{slug}` | Erstellt ein neues Anforderungs-Ticket | Fügt `docs/tasks/todo/{slug}.md` hinzu |
| `req/{slug}` | Implementiert ein bestehendes Ticket | Archiviert `docs/tasks/todo/{slug}.md`, aktualisiert Specs + Changelog |

Der `{slug}` in `req/{slug}` **muss** exakt dem Dateinamen des Tickets in `docs/tasks/todo/` entsprechen. Das ist der Mechanismus, mit dem das CPTO-Dashboard einen offenen PR einem Ticket zuordnet.

**Beispiel:**
```
task/user-authentication     → erstellt docs/tasks/todo/user-authentication.md
req/user-authentication      → implementiert das Feature, archiviert das Ticket
```

---

## Der Ticket-Workflow

### Schritt 1 — `task/`-Branch erstellen

```bash
git checkout -b task/user-authentication
```

### Schritt 2 — Ticket-Datei anlegen

Datei anlegen unter `docs/tasks/todo/{slug}.md`. Der Dateiname (slug) muss:
- Kleinbuchstaben und Bindestriche verwenden (`user-authentication`, nicht `UserAuth`)
- Knapp und beschreibend sein (3–6 Wörter)
- Eindeutig im Repo sein

#### Ticket-Entwurf mit Claude generieren

Rohbeschreibung in natürlicher Sprache reicht als Input — Claude strukturiert daraus ein vollständiges Ticket:

```
Du bist ein erfahrener Product Owner in einem Software-Entwicklungsteam.
Ich beschreibe dir ein Feature in groben Worten. Erstelle daraus ein Ticket
im Format unseres Task-Templates mit:

1. Einem klaren Titel (max. 8 Wörter)
2. Business Goal (was lösen wir und für wen)
3. Einer User Story im Format:
   "Als [Rolle] möchte ich [konkrete Aktion], damit [messbarer Nutzen]."
4. 3–5 Akzeptanzkriterien, die:
   - konkret und testbar sind (kein "der Nutzer sieht eine Meldung")
   - als automatisierter Playwright-Test formulierbar wären
   - Randfälle und Fehlerfälle einschließen
5. Scope (In Scope / Out of Scope)
6. 3–5 offene Fragen, die vor der Implementierung geklärt sein müssen

Rohbeschreibung: [TEXT]
```

#### Gap-Analyse nach dem Entwurf

Nachdem Claude das Ticket erstellt hat, diese Folgefrage stellen:

```
Welche Edge Cases, Fehlerfälle und nicht-funktionalen Anforderungen
(Performance, Sicherheit, Datenschutz, Barrierefreiheit) fehlen noch
in der Beschreibung und wären für die Implementierung relevant?
```

### Schritt 3 — PR stellen

Der PR darf **ausschließlich** Änderungen in `docs/tasks/todo/` enthalten. Kein Code, keine Spec-Updates. Das ist ein reines Ticket-PR.

PR-Titel-Konvention: `task: {kurze Beschreibung}`

```
task: add user authentication requirement
```

### Schritt 4 — Menschliches Approval

Ein internes Teammitglied reviewed das Ticket auf:
- Ist das Business Goal klar?
- Sind Akzeptanzkriterien konkret und testbar?
- Sind offene Fragen identifiziert, die die Implementierung blockieren könnten?

Merge erst nach Approval.

### Schritt 5 — Automatischer Agent-Dispatch

Nach dem Merge auf `main` erkennt ein GitHub Actions Workflow das neue Ticket in `docs/tasks/todo/` und übergibt es dem **GitHub Copilot Coding Agent** zur Implementierung. Kein zusätzliches Secret erforderlich — nur `GITHUB_TOKEN`.

**Drei Dateien einrichten:**

| Datei | Zweck |
|---|---|
| `templates/task-to-issue.yml` | Erkennt neue Spec-Datei → erstellt GitHub Issue mit Label `copilot-implement` |
| `templates/assign-copilot.yml` | Weist Copilot automatisch zu, sobald das Label gesetzt wird |
| `templates/AGENTS.md.template` | Implementierungsanweisungen für den Copilot-Agenten |

**Einmalige Einrichtung im GitHub-Repo:**
- Label `copilot-implement` anlegen: GitHub → Settings → Labels → New label

**Ablauf:**
```
task/-PR merge → docs/tasks/todo/{slug}.md auf main
    ↓ task-to-issue.yml
GitHub Issue erstellt (Spec-Inhalt als Body)
    ↓ assign-copilot.yml
Copilot wird zugewiesen
    ↓ GitHub Copilot Coding Agent
Branch req/{slug} + Draft-PR erstellt
```

**Alternative mit Claude Code Agent** (mehr Kontrolle über Modell und Prompt, erfordert `ANTHROPIC_API_KEY` als GitHub Secret):
Workflow-Template: `templates/task-auto-implement.yml`

---

## Ticket-File-Template

```markdown
# {Kurzer Feature-Titel}

**Slug:** {dateiname-ohne-md}
**Erstellt:** {YYYY-MM-DD}
**Owner:** {Name}

## Business Goal
{Was lösen wir, für wen, warum jetzt? — 2–4 Sätze, keine Implementierungsdetails}

## User Story
Als {Rolle} möchte ich {konkrete Aktion}, damit {messbarer Nutzen}.

## Akzeptanzkriterien
- [ ] {Konkretes, testbares Kriterium — könnte direkt als Playwright-Test formuliert werden}
- [ ] {Fehlerfallbehandlung}
- [ ] {Berechtigungs-/Sicherheitsprüfung falls relevant}

## Scope
**In Scope:** {Was gehört dazu}
**Out of Scope:** {Was explizit nicht}

## Offene Fragen
- {Frage, die vor Implementierungsstart beantwortet sein muss}

## Technische Notizen
{Optional: Hinweise auf relevante Specs, ADRs oder bestehende Komponenten}
```

---

## Qualitätsstandard für Akzeptanzkriterien

### Zu vage (nicht akzeptabel)
- ✗ "Der Nutzer kann sich anmelden."
- ✗ "Das System zeigt eine Fehlermeldung."
- ✗ "Der Zugriff ist eingeschränkt."

### Konkret und testbar (Standard)
- ✓ "Ein nicht eingeloggter Nutzer, der `/dashboard` aufruft, wird zu `/login` weitergeleitet."
- ✓ "Bei falschem Passwort erscheint die Meldung 'Ungültige Zugangsdaten' — keine technischen Details werden preisgegeben."
- ✓ "Ein Nutzer mit Rolle `viewer` erhält HTTP 403, wenn er `POST /api/projects` aufruft."

**Daumenregel:** Könnte Claude aus diesem Kriterium direkt einen Playwright-Test generieren? Wenn nein, ist es zu vage.

---

## Kanban-Mapping

Das CPTO-Dashboard leitet den Status jedes Tickets aus Git ab — kein manuelles Status-Update nötig:

| Kanban-Lane | Git-Signal |
|---|---|
| **Brainstorm** | `task/`-Branch existiert (mit oder ohne offenen PR) |
| **To Do** | Datei in `docs/tasks/todo/` auf `main`, kein offener `req/{slug}`-PR |
| **Approval** | Offener PR mit `req/`-Präfix (Implementierungs-PR wartet auf Review) |
| **Done** | Datei in `docs/tasks/archived/` auf `main` |

---

## Häufige Fehler

**Ticket-PR enthält Code.** Ticket-PRs sind rein dokumentarisch — nur `docs/tasks/todo/`. Code kommt in `req/`-PRs.

**Slug im `req/`-Branch stimmt nicht mit Dateiname überein.** Wenn das Ticket `docs/tasks/todo/user-auth.md` heißt, muss der Implementierungsbranch `req/user-auth` heißen — exakt. Sonst erkennt das Dashboard die Verknüpfung nicht.

**Mehrere Tickets in einem PR.** Ein `task/`-PR = ein Ticket. Mehrere Anforderungen → mehrere `task/`-Branches.

**Offene Fragen nicht dokumentiert.** Wenn die Implementierung etwas unklar ist, muss das im Ticket stehen — nicht in Slack oder als PR-Kommentar, der verloren geht.
