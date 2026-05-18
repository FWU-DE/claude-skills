# Phase 4: Review & QA

## Wer macht was

| Akteur | Aufgabe |
|---|---|
| Intern | Business Logic Review, Architecture Sign-off, Akzeptanztest |
| Claude | Code-Review-Assist, Security-Hints, Refaktorvorschläge, Coverage-Analyse |
| Externe Devs | Review-Feedback umsetzen, Bugfixes, Docs aktualisieren |
| Git | CI-Pflicht vor Merge, Branch Protection, Merge erst nach Approval |

---

## PR-Klassifizierung

Jeder PR wird beim Öffnen automatisch klassifiziert. Die Klasse bestimmt, wie viele Reviewer required sind und wer reviewen muss.

### Klassen und Auslöser

| Label | Auslöser | Required Approvals | Wer muss reviewen |
|---|---|---|---|
| `review:standard` | Alles andere | 1 | Beliebiger interner Reviewer |
| `review:security` | Auth, Permissions, Secrets, CORS, CSP, Encryption | 2 | Mind. 1 Security-Verantwortlicher (CODEOWNERS) |
| `db:destructive` | Migration mit `DROP`, `TRUNCATE`, `DELETE` ohne `WHERE` | 2 | Mind. 1 DB-Verantwortlicher (CODEOWNERS) |
| `review:infrastructure` | Terraform/Pulumi, Kubernetes-Manifeste | 2 | Mind. 1 Infra-Verantwortlicher (CODEOWNERS) |
| `dependencies` | `package.json`, `requirements.txt`, `go.mod` | 1 + Security Scan grün | Beliebiger interner Reviewer |
| `docs-only` | Nur `docs/**`, `*.md`, PR-Template | 1 (kein AI-Review) | Schnell-Review — kein Code, kein CI-Risk |
| _(kein Label)_ | Minor/Patch Dep-Update via Renovate | 0 — Renovate auto-mergt | CI muss grün sein (Bypass Actor) |

Mehrere Labels sind möglich — es gilt immer die strengste Anforderung.

Details zu Renovate Auto-Merge und Bypass Actor Setup: → `13-auto-merge.md`

### Automatische Klassifizierung

Zwei Mechanismen arbeiten zusammen:

**1. Pfad-basiert** — `.github/labeler.yml` (via `actions/labeler`):
```yaml
review:security:
  - src/auth/**
  - src/middleware/auth*
  - src/permissions/**
  - '**/*cors*'
  - '**/*csp*'
  - '**/*secret*'
  - '**/*encrypt*'

review:infrastructure:
  - terraform/**
  - pulumi/**
  - kubernetes/**
  - '.github/workflows/**'

dependencies:
  - package.json
  - package-lock.json
  - requirements*.txt
  - go.mod
  - go.sum
```

**2. Inhalts-basiert** — CI-Skript für destruktive Migrationen (`.github/scripts/check-destructive-migration.sh`):
```bash
#!/bin/bash
# Scannt neue/geänderte Migration-Files auf destruktive Patterns
MIGRATION_FILES=$(git diff --name-only origin/main | grep -E 'migrations?/.*\.(sql|py|ts)$')

if [ -z "$MIGRATION_FILES" ]; then exit 0; fi

DESTRUCTIVE=$(echo "$MIGRATION_FILES" | xargs grep -liE \
  'DROP\s+(TABLE|COLUMN|INDEX)|TRUNCATE|DELETE\s+FROM\s+\w+\s*;')

if [ -n "$DESTRUCTIVE" ]; then
  echo "::warning::Destruktive Migration erkannt: $DESTRUCTIVE"
  gh pr edit "$PR_NUMBER" --add-label "db:destructive"
  exit 0  # Kein Fehler — Label reicht, Enforcement via CODEOWNERS
fi
```

### Enforcement via CODEOWNERS und Rulesets

**`.github/CODEOWNERS`:**
```
# Security-kritische Pfade — mind. 1 Security-Verantwortlicher required
src/auth/           @org/security-reviewers
src/permissions/    @org/security-reviewers
terraform/          @org/infra-reviewers
kubernetes/         @org/infra-reviewers
migrations/         @org/db-reviewers
```

**GitHub Rulesets** (Settings → Rules → Rulesets):
- Ruleset `security-review`: greift bei Label `review:security` oder `db:destructive` → Required approvals: 2, "Require review from Code Owners": ✅
- Ruleset `standard-review`: Baseline → Required approvals: 1

---

## Der PR-Review-Prozess

### Ablauf

```
PR geöffnet
    → CI klassifiziert PR automatisch (Label wird gesetzt)
    → CI muss grün sein (Pflicht, kein Bypass)
    → Claude First-Pass-Review (optional aber empfohlen)
    → Review-Anforderung gemäß Label (1 oder 2 Approvals, CODEOWNERS)
    → Feedback wird umgesetzt
    → Re-Review bei wesentlichen Änderungen
    → Merge durch Maintainer (internes Team)
```

### Wer reviewed was

**Externe Devs** reviewen sich gegenseitig — das ist sinnvoll für offensichtliche Fehler und Code-Stil, aber **nicht ausreichend** für Merge.

**Internes Team** reviewed verpflichtend jeden PR vor dem Merge. Fokus:
- Stimmt die Implementierung mit der Spec überein?
- Ist die Business Logic korrekt?
- Entspricht der Code unseren Architektur-Entscheidungen (ADRs)?
- Gibt es Security- oder Datenschutz-Probleme?

**Claude** reviewed als erster — entlastet den menschlichen Reviewer von offensichtlichen Problemen.

---

## AI-automatisiertes PR-Review mit GitHub Models

Zusätzlich zum manuellen Claude-Review können Projekte einen automatischen AI-Review-Workflow einrichten, der bei jedem PR-Push einen strukturierten Kommentar postet.

**Tooling:** GitHub Models via `GITHUB_TOKEN` — kein separates Secret nötig.
**Modell:** `gpt-4o-mini` für allgemeines Code-Review, `gpt-4o` für domänenspezifisches Reasoning (z.B. VIDIS-Compliance).

Details zu Entscheidungslogik, Inference-Endpunkt, idempotenten Kommentar-Pattern und Workflow-Templates:
→ `12-github-ai-features.md`

**Wichtig:** Alle AI-Review-Workflows sind nicht-blockend (`exit 0`). Human Review bleibt Pflicht.

---

## Claude als Code-Review-Assistent

### Basis-Prompt für PR-Review

```
Du reviewst folgenden Code-Diff für unser Projekt. 

Kontext:
- Spec/Story: [Link zu docs/specs/EPIC-xxx.md oder Zusammenfassung]
- Verwendeter Stack: [z.B. TypeScript, React, Node.js, PostgreSQL]
- Relevante ADRs: [falls vorhanden]

Prüfe auf:
1. Korrektheit: Implementiert der Code was die Story verlangt?
2. Randfälle: Welche Fehlerfälle werden nicht behandelt?
3. Security: SQL-Injection, XSS, Auth-Bypässe, unsichere Direktzugriffe?
4. Code-Qualität: Duplizierter Code, schlechte Namen, fehlende Typen?
5. Tests: Sind die kritischen Pfade getestet? Was fehlt?

Sei direkt. Unterscheide zwischen "muss geändert werden" und "wäre nice to have".

Code-Diff:
[DIFF EINFÜGEN]
```

### Was Claude gut findet, was Menschen prüfen müssen

**Claude findet zuverlässig:**
- Fehlende Fehlerbehandlung und Edge Cases
- Typfehler und inkonsistente Benennung
- Offensichtliche Security-Schwachstellen (SQL-Injection, fehlende Input-Validation)
- Fehlende oder falsche Tests
- Code-Duplizierung

**Menschen müssen prüfen:**
- Ob die Business Logic fachlich korrekt ist
- Ob die Lösung zur Gesamtarchitektur passt
- Ob Security-Anforderungen vollständig erfüllt sind (Claude übersieht subtile Autorisierungsfehler)
- Performance-Implikationen im Produktionskontext

---

## Test-Strategie

### Umgekehrte Testpyramide

```
    [E2E Tests]              ← Mehrzahl — jede User Journey, jedes Akzeptanzkriterium
  [Integration Tests]        ← API-Contracts, kritische DB-Queries
[Unit Tests]                 ← Nur komplexe isolierte Logik ohne UI-Äquivalent
```

Der Fokus liegt auf Playwright-E2E-Tests, nicht auf Unit Tests. Begründung: E2E-Tests prüfen das System so, wie Nutzer es erleben — sie fangen Regressionsfehler, die Unit Tests strukturell nicht sehen können (Routing, Auth-Flow, UI-State, Zusammenspiel von Komponenten). Mit Claude sind E2E-Tests schnell generiert und wartbar.

Unit Tests werden nur geschrieben, wenn die Logik komplex genug ist, dass ein E2E-Test sie nicht hinreichend abdeckt — z.B. Berechnungslogik, Parsing, Algorithmen.

### Was getestet werden muss (Minimum)

- **Jede User Story**: Playwright-E2E-Test für jeden Happy Path und den wichtigsten Fehlerfall
- **Berechtigungen**: Jede geschützte Route mit korrekter und fehlender Berechtigung per E2E-Test
- **Komplexe Geschäftslogik ohne UI**: Unit Test, wenn E2E nicht ausreicht

### E2E Tests mit Playwright

Playwright ist das primäre Tool für E2E-Tests. Es läuft headless in CI und lokal mit Browser-UI.

**Setup:**
```bash
npx playwright install --with-deps
```

**Dateistruktur:**
```
tests/
├── e2e/                  # Playwright E2E Tests
│   ├── auth.spec.ts
│   ├── checkout.spec.ts
│   └── fixtures/         # Shared page objects und helpers
├── integration/
└── unit/
```

**Playwright-Konfiguration (`playwright.config.ts`):**
```ts
import { defineConfig } from '@playwright/test';

export default defineConfig({
  testDir: './tests/e2e',
  use: {
    baseURL: process.env.BASE_URL ?? 'http://localhost:3000',
    trace: 'on-first-retry',
  },
  projects: [
    { name: 'chromium', use: { browserName: 'chromium' } },
  ],
});
```

**CI-Integration (GitHub Actions):**
```yaml
- name: Install Playwright
  run: npx playwright install --with-deps chromium

- name: Run E2E Tests
  run: npx playwright test
  env:
    BASE_URL: http://localhost:3000

- uses: actions/upload-artifact@v4
  if: failure()
  with:
    name: playwright-report
    path: playwright-report/
```

**Claude für Playwright-Test-Generierung:**

```
Hier ist meine User Story / Akzeptanzkriterien: [KRITERIEN]

Generiere einen Playwright-Test in TypeScript.
- Nutze das Page Object Pattern
- Teste den Happy Path und den wichtigsten Fehlerfall
- Verwende `data-testid`-Attribute für Selektoren (keine CSS-Klassen oder XPath)
- Schreibe aussagekräftige `test.step()`-Beschreibungen
```

**Selektoren-Konvention:** Playwright-Tests greifen ausschließlich über `data-testid`-Attribute zu. CSS-Klassen und XPath sind fragil und verboten.

```html
<!-- Im Komponenten-Code -->
<button data-testid="submit-order">Bestellen</button>
```

```ts
// Im Test
await page.getByTestId('submit-order').click();
```

### Claude für Unit-Test-Generierung (Ausnahmefall)

Unit Tests nur, wenn die Logik zu komplex für E2E oder vollständig UI-unabhängig ist:

```
Hier ist meine Funktion: [CODE]

Diese Logik hat kein direktes UI-Äquivalent, das ein Playwright-Test abdecken würde.

Generiere Unit Tests in [Jest/Pytest/...].
Decke ab: Happy Path, alle relevanten Fehlerfälle, Edge Cases.
Nutze AAA-Pattern (Arrange, Act, Assert).
Kein Mocking von Dingen, die auch real laufen können.
```

### Coverage-Erwartungen

Primäre Messgröße ist E2E-Coverage der Akzeptanzkriterien, nicht Code-Coverage-Prozent.

| Bereich | Erwartung |
|---|---|
| User Journeys (Playwright) | 100% der Akzeptanzkriterien abgedeckt |
| API-Endpunkte | Playwright-Test oder Integration Test für Happy Path + Auth-Fehler |
| Komplexe Geschäftslogik (Unit) | 80% Code-Coverage, nur wenn kein E2E-Äquivalent |
| Utilities / Helpers (Unit) | 90% Code-Coverage, nur wenn kein E2E-Äquivalent |

Code-Coverage-Reports (Jest/Pytest) werden weiterhin in CI generiert — als Indikator, ob isolierte Logik ohne Playwright-Abdeckung getestet ist. Nicht als primäres Qualitätsziel.

---

## Definition of Done

Ein PR gilt als fertig zum Merge, wenn:

- [ ] CI ist grün (alle Checks bestanden)
- [ ] Alle Akzeptanzkriterien der Story sind implementiert
- [ ] Unit Tests für neue Logik sind vorhanden (Coverage-Schwellen eingehalten)
- [ ] Playwright E2E-Test für neue User Journeys vorhanden (falls UI-relevant)
- [ ] Kein neuer Code ohne Fehlerbehandlung für externe Aufrufe (API, DB, Services)
- [ ] Kein `console.log` / Debug-Output im Code
- [ ] Linting ohne Fehler
- [ ] Keine TODOs ohne zugehöriges Issue
- [ ] PR-Label wurde automatisch gesetzt (CI classify-pr grün)
- [ ] Review-Anforderungen gemäß Label erfüllt (standard: 1, security/db:destructive: 2 inkl. CODEOWNERS)
- [ ] Mindestens 1 interner Reviewer hat approved
- [ ] CI ist nach letztem Commit noch grün
- [ ] PR-Template ist vollständig ausgefüllt

---

## Akzeptanztest durch interne Mitarbeiter

Vor dem Deployment auf Staging (oder danach, falls automatisch deployed) macht das interne Team einen manuellen Akzeptanztest gegen die Story-Kriterien. Dieser Test ist kein Code-Review — er ist eine fachliche Abnahme.

**Akzeptanztest-Protokoll (kurz):**
```markdown
# Akzeptanztest EPIC-001, Story 1.2

**Datum:** {Datum}  
**Tester:** {Name}  
**Umgebung:** Staging

| Kriterium | Status | Notiz |
|---|---|---|
| PDF enthält alle §14 UStG Pflichtangaben | ✅ | |
| Steuerberater sieht nur eigene Mandanten | ✅ | |
| Fehlerfall: PDF-Generierung schlägt fehl | ❌ | Fehlermeldung zu technisch |

**Ergebnis:** Bedingt bestanden — Story 1.2 braucht Fix für Fehlertext
```

Dieses Protokoll wird als Kommentar im PR oder als Datei in `docs/acceptance-tests/` committed.

---

## Häufige Fehler in Review & QA

**Review als Formalität behandeln.** "Sieht gut aus" ohne tatsächliches Lesen ist kein Review. Wenn ein Review unter 5 Minuten dauert, war es zu schnell.

**Nur auf Code schauen, nicht auf Tests.** Tests sind Teil der Lieferung. Fehlende Tests sind ein Reject-Grund.

**Externe Devs können nicht erklären, was ihr Code tut.** "Claude hat das gemacht" ist keine akzeptable Antwort. Dev muss den Code verstehen und erklären können — das ist Teil der professionellen Verantwortung.

**CI ist rot und Merge trotzdem.** Niemals. Kein Bypass, keine Ausnahme. Wenn CI kaputt ist, wird CI gefixt — nicht der Merge erzwungen.
