# AI-first Web-App-Entwicklung — Gesamtüberblick

## Die Phasen

```
⓪ Tech-Basis (Next.js Template)  →  ① Requirements  →  ② Architektur  →  ③ Dev Sprint  →  ④ Review & QA  →  ⑤ GitOps Deploy  →  ⑦ Monitoring  →  ⑧ DB-Migrationen / ⑨ Incidents / ⑩ Datenschutz
```

Phase 0 (`11-nextjs-template.md`) läuft einmal pro Projekt: Bootstrap aus dem [FWU Next.js Template](https://github.com/FWU-DE/nextjs-template). Alle weiteren Phasen bauen auf dieser Tech-Basis auf.

Jede Phase ist AI-augmented: Claude ist nicht Werkzeug, das man gelegentlich aufruft, sondern ständiger Pair-Partner für alle Beteiligten. Der Unterschied zum klassischen Workflow: Claude übernimmt die Strukturarbeit (Formulieren, Dokumentieren, Reviewen), damit Menschen sich auf Entscheidungen konzentrieren können.

---

## Die vier Akteure

### Kunde / Intern-Team
Fachliche Entscheidungsträger und kompetente interne Entwickler. Sie definieren Requirements, treffen Architekturentscheidungen, bauen strategische Kernkomponenten selbst und geben inhaltliche Inkrmenete frei. Sie sind die letzte Instanz in Review und Akzeptanz.

###  AI-Tools
Kein Akteur im klassischen Sinn, sondern Verstärker für alle anderen. KI ist in jeder Phase aktiv: Requirements strukturieren, Architektur-Docs draften, Code generieren, Layouts und UX designen, Tests schreiben, Reviews unterstützen, Release Notes produzieren. Die primären Tools: **Claude.ai** (Chat/Planung), **Claude Code** (Terminal/Agentic Coding), **Cursor** (IDE mit AI).

### Externe Devs / Dienstleister
Implementierungskapazität für Features, die nicht intern gebaut werden. AI-assisted Coding ist Pflicht, nicht Option. Sie bringen technisches Feedback in Requirements und Architektur ein, entscheiden aber nichts.

### Git & GitOps-Infrastruktur
Git ist die Single Source of Truth für alles: Code, Dokumentation, Architektur-Diagramme, Infrastructure-as-Code, Deployment-Config. Kein Dokument lebt ausschließlich in Confluence oder anderen Tools — Specs, ADRs und Runbooks landen als Markdown im Repo. Deployments laufen ausschließlich über GitOps (ArgoCD oder Flux), nie manuell.

---

## Kernprinzipien

### AI-first bedeutet: AI für alle, immer
Externe Devs, die ohne Claude Code arbeiten wollen, passen nicht in diesen Prozess. Das wird im Onboarding geklärt, nicht nachträglich. Gleiches gilt intern: Claude gehört zur Arbeitsroutine wie der Browser.

### Git als Single Source of Truth
Wenn ein Dokument nicht im Repo ist, existiert es offiziell nicht. Das gilt für:
- `docs/tasks/todo/` — Offene Anforderungs-Tickets (ein `.md` pro Task)
- `docs/tasks/archived/` — Abgeschlossene Tickets (nach Merge des Implementierungs-PR hierher verschoben)
- `docs/specifications/` — Lebendige Produkt-Wissensbasis: Features, ADRs, Diagramme, Runbooks — alles an einem Ort
- `docs/CHANGELOG.md` — Änderungsprotokoll (Keep a Changelog-Format)

Übergreifende ADRs (Entscheidungen für alle Projekte) leben in einem separaten `architecture-decisions`-Repo. Projektspezifische ADRs werden als Abschnitte in den relevanten `docs/specifications/`-Dateien dokumentiert.

Jira, GitHub Projects und Confluence können als Mirror oder UI dienen, sind aber nie die primäre Quelle.

### Neue Projekte starten vom Template
Kein Projekt beginnt auf der grünen Wiese. Das zentrale `project-template`-Repo enthält ein leeres, vollständig konfiguriertes Projekt (CI, Linting, Playwright, Dockerfile, ADR-Template). `gh repo create --template org/project-template` ist der Startpunkt.

### Externe Devs durch Prozess kontrollieren, nicht durch Vertrauen
Branch Protection, required Reviews und CI-Pflicht ersetzen Vertrauen. Ein externer Dev kann nichts in Prod bringen ohne: grüne CI, mindestens einen internen Reviewer und Merge durch einen Maintainer.

### Kein manuelles Deployment, niemals
Jedes Deployment in Staging und Prod läuft über GitOps. Direkte `kubectl apply` oder manuelle Deployments sind verboten — auch für interne Admins. Der Config-Repo-Commit ist der einzige Deploy-Mechanismus.

### Infrastruktur ist Code, nicht Konfiguration
Alle Infrastruktur wird als IaC (Terraform oder Pulumi) versioniert und lebt im Repo. Kein manuelles Klicken in Cloud-Konsolen. Infrastrukturänderungen laufen durch denselben PR-Prozess wie App-Code — mit Plan-Output im Review und Maintainer-Approval für Prod. Infrastrukturentscheidungen werden als ADRs in `docs/specifications/` dokumentiert.

---

## Tool-Stack

| Bereich | Tool | Zweck |
|---|---|---|
| Projekt-Bootstrap | [FWU Next.js Template](https://github.com/FWU-DE/nextjs-template) | Technologische Basis jeder neuen Web-App — siehe `11-nextjs-template.md` |
| Web-Framework | Next.js 16 (App Router) | Standard-Framework, aus dem Template |
| Sprache | TypeScript (strict) | Pflicht in allen neuen Projekten |
| ORM / DB | Drizzle ORM + PostgreSQL 17 (pgvector) | Datenpersistenz, Template-Default |
| Auth | better-auth | E-Mail/Passwort + Verifikation, Template-Default |
| UI | Tailwind 4 + shadcn/ui (New York) | Design-System-Standard |
| Package Manager | pnpm (Corepack) | Einziger erlaubter PM |
| AI Chat & Planung | Claude.ai | Requirements, Architektur-Docs, ADRs, Reviews |
| AI Coding (Terminal) | Claude Code | Agentic Coding, Test-Generierung, Refactoring |
| Versionskontrolle | GitHub / GitLab | Repo, PRs, Branch Protection, CI/CD |
| CI/CD | GitHub Actions | Lint, Test, SAST, Docker Build, Registry Push |
| E2E Testing | Playwright | Browser-basierte End-to-End-Tests für kritische User Journeys |
| Container Registry | GHCR / ECR | Image-Speicher mit Versionierung |
| GitOps | ArgoCD oder Flux | Automatisches Sync von Config-Repo zu Cluster |
| Infrastructure as Code | Terraform / Pulumi | Versionierte Infrastruktur, Änderungen nur via PR |
| Laufzeit | Kubernetes | Container-Orchestrierung |
| Diagramme als Code | Mermaid | Architektur-Diagramme direkt im Repo |
| Task-Tracking | Linear / Jira | Optional-Mirror, nicht primäre Quelle |
| Credential Manager||

---

## Umgebungen

Es gibt genau zwei Deployment-Umgebungen:

| Umgebung | Zweck | Deployment | Freigabe |
|---|---|---|---|
| **Staging** | Akzeptanztest, QA, interne Abnahme | Automatisch nach jedem Merge auf `main` | Kein manueller Schritt |
| **Prod** | Produktionsbetrieb | Manuelles Approval Gate | Interner Maintainer |

Kein lokales Dev-Deployment in geteilte Umgebungen. Staging ist immer auf dem aktuellen Stand von `main`.

---

## Der GitOps Deployment-Flow (Kurzversion)

```
PR merge → main
    → GitHub Actions CI (lint → test → SAST → docker build)
    → Container Registry push (Image-Tag: git-sha)
    → Config-Repo update (image tag im Helm values / Kustomize)
    → ArgoCD/Flux auto-sync → Staging
    → Manuelles Prod Approval Gate
    → ArgoCD/Flux sync → Prod
```

Details: siehe `05-gitops.md`.

---

## Verzeichnisstruktur im App-Repo (Standard aus dem FWU Next.js Template)

Diese Struktur kommt aus dem [Template](https://github.com/FWU-DE/nextjs-template) und wird beim Bootstrap übernommen. Der Block `docs/` wird beim Setup ergänzt (Template liefert ihn nicht mit). Details: `11-nextjs-template.md`.

```
/
├── src/                    # Anwendungscode (Next.js App Router)
│   ├── app/
│   │   ├── (app)/          # geschützte Routen
│   │   ├── (auth)/         # Login/Register/Logout
│   │   └── api/            # API-Routen, u.a. better-auth Catch-all
│   ├── auth/               # better-auth Server + Client + Utils
│   ├── components/ui/      # shadcn/ui-Komponenten
│   ├── db/                 # Drizzle: schema/, functions/, migrations/
│   ├── env/                # @t3-oss/env-nextjs Schema
│   └── utils/              # cn(), Helper
├── tests/                  # Tests (Vitest + Playwright — beim Bootstrap zu ergänzen)
├── docs/                   # ergänzend zum Template anlegen
│   ├── tasks/
│   │   ├── todo/           # Offene Anforderungs-Tickets (task/ Branch → PR → merge)
│   │   └── archived/       # Abgeschlossene Tickets (req/ Branch implementiert + archiviert)
│   ├── specifications/     # Lebendige Wissensbasis: Features, ADRs, Diagramme, Runbooks
│   └── CHANGELOG.md        # Keep a Changelog-Format, bei jedem Code-PR aktualisiert
├── scripts/
│   ├── checks.sh           # format:check + lint + types
│   └── pipeline.sh         # CI-äquivalenter Lokal-Run inkl. audit + build
├── .github/
│   ├── workflows/          # GitHub Actions CI/CD (static-checks.yml im Template)
│   └── PULL_REQUEST_TEMPLATE.md
├── Dockerfile              # Multi-Stage, output: 'standalone'
├── docker-compose.yml      # Lokale Dev-Umgebung (pgvector/pgvector:0.8.1-pg17)
├── components.json         # shadcn/ui Config
├── next.config.ts
└── README.md
```
