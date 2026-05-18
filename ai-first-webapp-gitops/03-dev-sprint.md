# Phase 3: Dev Sprint

## Wer macht was

| Akteur | Aufgabe |
|---|---|
| Intern | Kernkomponenten selbst bauen, externe Devs fachlich führen, Fragen beantworten |
| Claude | Code generieren, Tests schreiben, Debugging-Partner, Inline-Docs |
| Externe Devs | Feature Branches entwickeln (AI-assisted), PRs stellen |
| Git | Feature Branches → PRs → CI-Pipeline |

---

## Branch-Strategie

Wir nutzen **GitHub Flow** (kein GitFlow): `main` ist immer deploybar, Features kommen per Branch + PR.

```
main (protected, immer deploybar)
├── task/user-authentication          ← erstellt docs/tasks/todo/user-authentication.md
├── req/user-authentication           ← implementiert das Feature, archiviert das Ticket
├── fix/auth-token-refresh            ← Bugfix ohne zugehöriges Ticket
└── chore/update-dependencies         ← Tooling, keine Spec-Pflicht (skip-docs-check)
```

### Branch-Namenskonvention

| Präfix | Verwendung | Docs-Pflicht |
|---|---|---|
| `task/{slug}` | Neues Anforderungs-Ticket erstellen | Nur `docs/tasks/todo/` — kein Code |
| `req/{slug}` | Ticket implementieren | Code + Ticket archivieren + Specs + Changelog |
| `fix/{slug}` | Bugfix (ohne eigenes Ticket) | Changelog-Update empfohlen |
| `refactor/{slug}` | Refactoring ohne Funktionsänderung | `skip-docs-check`-Label verwenden |
| `chore/{slug}` | Tooling, Dependencies, Config | `skip-docs-check`-Label verwenden |

Der `{slug}` in `req/{slug}` **muss exakt** dem Dateinamen in `docs/tasks/todo/` entsprechen — das ist der Mechanismus, mit dem das CPTO-Dashboard den PR dem Ticket zuordnet.

**Regel:** Kein Branch lebt länger als 3–5 Werktage. Große Features werden in kleinere `req/`-PRs aufgeteilt.

---

## Commit-Konventionen (Conventional Commits)

```
{typ}({scope}): {kurze Beschreibung im Imperativ}

[optionaler Body — was und warum, nicht wie]

[optionaler Footer: BREAKING CHANGE, closes #issue]
```

| Typ | Verwendung |
|---|---|
| `feat` | Neues Feature (triggert Minor-Version) |
| `fix` | Bugfix (triggert Patch-Version) |
| `docs` | Nur Dokumentation |
| `refactor` | Kein Feature, kein Fix |
| `test` | Tests hinzufügen oder ändern |
| `chore` | Tooling, Dependencies |
| `perf` | Performance-Verbesserung |

**Beispiele:**
```
req(user-authentication): implement login flow with better-auth
fix(auth): prevent token refresh race condition
task(invoice-download): add requirement ticket
chore: update pnpm dependencies
```

**Schlechte Commits (nicht erlaubt):**
```
fix stuff
WIP
changes
```

Claude kann helfen, gute Commit-Messages zu formulieren:
```
Schreibe eine Conventional-Commit-Message für folgende Änderung: [BESCHREIBUNG]
```

---

## AI-first Coding mit Claude Code und Cursor

### Pflicht-Setup für alle Devs (intern und extern)

Jeder Dev arbeitet mit mindestens einem dieser Tools aktiv:
- **Claude Code** (Terminal): Für agentic Tasks — ganze Features implementieren, Tests generieren, Refactoring
- **Cursor** (IDE): Für tägliches Coding, Inline-Completions, Chat im Editor-Kontext

Wer ohne AI-Tools arbeitet, arbeitet nicht in diesem Prozess.

### Kontext für Claude beim Coding

Claude produziert besseren Code, wenn er den Projektkontext kennt. Zu Beginn einer Session relevante Dateien mitgeben:

```bash
# Mit Claude Code: Kontext explizit laden
claude "Lies dir docs/tasks/todo/invoice-download.md und 
src/services/ durch, dann implementiere das Feature.
Archiviere das Ticket nach Fertigstellung und aktualisiere
docs/CHANGELOG.md und docs/specifications/."
```

Im Cursor-Chat reicht es, relevante Dateien zu öffnen — Cursor indexiert das Projekt automatisch.

### Was Claude übernimmt, was der Dev entscheidet

**Claude übernimmt:**
- Boilerplate und repetitiven Code
- Unit-Test-Gerüste aus Akzeptanzkriterien
- Inline-Dokumentation und JSDoc/Docstrings
- Error Handling und Logging nach unserem Standard
- Typen und Interfaces ableiten

**Der Dev entscheidet:**
- Ob der generierte Code fachlich korrekt ist
- Ob die Business Logic stimmt (nur intern bei kritischen Komponenten)
- Performance-kritische Implementierungen
- Security-relevante Logik (immer Review durch Senior)

---

## PR-Template

Es gibt zwei PR-Typen mit unterschiedlichen Templates.

### Template A: Ticket-PR (`task/`-Branch)

```markdown
## Ticket
{Kurze Beschreibung des neuen Anforderungs-Tickets}

## Checkliste
- [ ] Nur Änderungen in `docs/tasks/todo/` — kein Code
- [ ] Akzeptanzkriterien sind konkret und testbar
- [ ] Offene Fragen, die die Implementierung blockieren könnten, sind dokumentiert
```

### Template B: Implementierungs-PR (`req/`-Branch)

```markdown
## Was wurde geändert?
{Kurze Beschreibung der Änderung — was, nicht wie}

## Implementiertes Ticket
`docs/tasks/todo/{slug}.md` → `docs/tasks/archived/{slug}.md`

## Art der Änderung
- [ ] Neues Feature (req/)
- [ ] Bugfix (fix/)
- [ ] Refactoring — kein Ticket erforderlich (skip-docs-check)
- [ ] Chore — kein Ticket erforderlich (skip-docs-check)

## Wie wurde getestet?
- [ ] Unit Tests geschrieben/aktualisiert
- [ ] Playwright E2E-Test für neue User Journeys vorhanden
- [ ] Manuell getestet (Beschreibung: ...)

## Docs-Checkliste (CI erzwingt dies — entfällt bei skip-docs-check)
- [ ] `docs/tasks/todo/{slug}.md` nach `docs/tasks/archived/` verschoben
- [ ] `docs/CHANGELOG.md` aktualisiert
- [ ] `docs/specifications/` aktualisiert oder neue Spec-Datei angelegt

## Allgemeine Checkliste
- [ ] Code folgt unseren Konventionen (Linter grün)
- [ ] Tests sind grün
- [ ] Keine sensiblen Daten (Keys, Passwörter) im Code
- [ ] Selbst-Review durchgeführt

## Screenshots / Recordings (bei UI-Änderungen)
{Optional}

## Reviewer-Hinweise
{Was soll der Reviewer besonders beachten?}
```

Dieses Template liegt in `.github/PULL_REQUEST_TEMPLATE.md` im Repo.

---

## CI-Enforcement: Docs-Pflicht bei Code-PRs

Jeder PR, der Code-Dateien außerhalb von `docs/` und `.github/` ändert, muss auch:

1. Eine Datei von `docs/tasks/todo/` nach `docs/tasks/archived/` verschieben
2. `docs/CHANGELOG.md` aktualisieren
3. Mindestens eine Datei in `docs/specifications/` hinzufügen oder ändern

Ein GitHub Actions Workflow prüft dies automatisch und lässt den PR fehlschlagen, wenn eine Bedingung nicht erfüllt ist.

### Ausnahme: `skip-docs-check`-Label

PRs mit dem Label `skip-docs-check` überspringen die Prüfung. Das Label ist für:
- Reine Refactorings ohne Funktionsänderung
- Dependency-Updates (`chore/`)
- CI/Tooling-Änderungen
- Hotfixes, für die kein Ticket existiert

Das Label muss bewusst gesetzt werden — es ist kein Standard.

### Workflow-Definition (`.github/workflows/docs-check.yml`)

```yaml
name: Docs Check
on:
  pull_request:
    branches: [main]

jobs:
  check-docs:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0

      - name: Skip if label present
        id: skip
        run: |
          LABELS=$(gh pr view ${{ github.event.pull_request.number }} --json labels -q '.labels[].name')
          if echo "$LABELS" | grep -q "skip-docs-check"; then
            echo "skip=true" >> $GITHUB_OUTPUT
          else
            echo "skip=false" >> $GITHUB_OUTPUT
          fi
        env:
          GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}

      - name: Check for code changes
        if: steps.skip.outputs.skip == 'false'
        id: code-changes
        run: |
          CHANGED=$(git diff --name-only origin/main...HEAD | grep -vE '^(docs/|\.github/)' || true)
          if [ -n "$CHANGED" ]; then
            echo "has_code_changes=true" >> $GITHUB_OUTPUT
          else
            echo "has_code_changes=false" >> $GITHUB_OUTPUT
          fi

      - name: Verify ticket archived
        if: steps.skip.outputs.skip == 'false' && steps.code-changes.outputs.has_code_changes == 'true'
        run: |
          ARCHIVED=$(git diff --name-only --diff-filter=A origin/main...HEAD | grep '^docs/tasks/archived/' || true)
          if [ -z "$ARCHIVED" ]; then
            echo "::error::No ticket archived. Move docs/tasks/todo/{slug}.md to docs/tasks/archived/."
            exit 1
          fi

      - name: Verify changelog updated
        if: steps.skip.outputs.skip == 'false' && steps.code-changes.outputs.has_code_changes == 'true'
        run: |
          CHANGELOG=$(git diff --name-only origin/main...HEAD | grep '^docs/CHANGELOG.md' || true)
          if [ -z "$CHANGELOG" ]; then
            echo "::error::docs/CHANGELOG.md was not updated."
            exit 1
          fi

      - name: Verify specifications updated
        if: steps.skip.outputs.skip == 'false' && steps.code-changes.outputs.has_code_changes == 'true'
        run: |
          SPECS=$(git diff --name-only origin/main...HEAD | grep '^docs/specifications/' || true)
          if [ -z "$SPECS" ]; then
            echo "::error::No file in docs/specifications/ was updated."
            exit 1
          fi
```

---

## Welche Komponenten baut intern, welche extern?

Diese Entscheidung wird pro Epic in der Architektur-Phase getroffen. Als Orientierung:

**Intern baut:**
- Business Logic, die direkt auf Unternehmens-Know-how basiert
- Auth/Berechtigungssystem
- Datenbankschema und Migrationen
- Integration mit kritischen Drittsystemen (ERP, Zahlungsdienstleister)
- Monitoring, Alerting, Security-relevante Komponenten

**Extern kann bauen:**
- UI-Komponenten und Screens (nach internem Design-Spec)
- CRUD-Features mit klar definierten APIs
- Datenimport/-export-Features
- Reports und Dashboards mit klarer Spec

**Mischform:** Externes Dev baut, internes Team reviewed intensiv und gibt Sign-off.

---

## Kommunikation mit externen Devs im Sprint

- Fragen zu Specs: Über GitHub Issue oder PR-Kommentar — nicht über Direktnachricht, damit Kontext sichtbar bleibt
- Blockaden melden: Innerhalb von 4 Stunden — nicht erst am nächsten Tag
- Interne Antwortzeit auf externe Fragen: Innerhalb von 1 Werktag
- Statusupdates: Täglich im Daily (async oder sync je nach Setup)
- Code-Fragen: "Ich habe Claude gefragt, er schlägt X vor — ist das mit eurer Architektur vereinbar?" ist ein guter Stil für externe Devs

---

## Häufige Fehler im Dev Sprint

**Externe Devs committen direkt auf `main`.** Verhindert durch Branch Protection — aber das Setup muss vor Sprint-Start gemacht sein. Siehe `06-external-devs.md`.

**PRs werden zu groß.** Über 400 geänderte Zeilen wird ein PR schwer reviewbar. Besser aufteilen. Claude kann helfen: "Wie könnte ich dieses Feature in zwei kleinere PRs aufteilen?"

**AI-generierter Code wird nicht verstanden.** Externe Devs müssen erklären können, was ihr Code tut. Kein "Claude hat das so gemacht" als Antwort auf eine Review-Frage. Das gilt als nicht akzeptabel.

**Specs werden während des Sprints geändert ohne PR.** Wenn eine Spec sich ändert, kommt die Änderung als PR — auch für Docs.
