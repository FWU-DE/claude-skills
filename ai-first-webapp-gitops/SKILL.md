# Skill: AI-first Web-App-Entwicklung mit GitOps

## Wann diesen Skill verwenden

Immer wenn Fragen zu folgendem Kontext auftauchen:

- Wie wir als Team Requirements, Architektur, Code oder Reviews angehen
- Wie externe Devs / Agenturen in unseren Prozess eingebunden werden
- Wie Deployments funktionieren (CI/CD, GitOps, Staging, Prod)
- Welche Tools wir einsetzen und wie
- Was AI (Claude, Cursor, Claude Code) in welcher Phase übernimmt
- Branch-Strategie, PR-Regeln, Code-Review-Standards
- Wie der Betrieb überwacht wird (Sicherheit, Last, Anomalien, Automatisierung)
- Wie Datenbankmigrationen zero-downtime durchgeführt werden
- Wie Incidents gemanagt und Postmortems geschrieben werden
- Welche DSGVO-Anforderungen in Requirements, Architektur und Code gelten
- Wie ein neues Next.js-Projekt auf Basis des FWU-Templates bootstrapped wird

## Dateien in diesem Skill

| Datei | Inhalt |
|---|---|
| `00-overview.md` | Gesamtüberblick: Phasen, Akteure, Kernprinzipien, Tool-Stack, Verzeichnisstruktur |
| `01-requirements.md` | Task-Workflow: task/ Branches, Ticket-Format, Kanban-Mapping, Agent-Dispatch |
| `02-architecture.md` | Architektur-Phase: ADRs in specifications/, Mermaid-Diagramme, Tech Radar |
| `03-dev-sprint.md` | Dev Sprint: req/ Branches, PR-Templates, CI Docs-Enforcement, Commits |
| `04-review-qa.md` | Review & QA: PR-Prozess, Claude als Review-Assistent, DoD |
| `05-gitops.md` | GitOps Deployment: Two-Repo-Pattern, CI/CD, ArgoCD/Flux, Prod Gate |
| `06-external-devs.md` | Externe Devs: Onboarding, Berechtigungen, Regeln, AI-Pflicht |
| `07-monitoring.md` | Betriebsüberwachung: IT-Sicherheit, Last, Anomalien, Automatisierung |
| `08-db-migrations.md` | Datenbankmigrationen: Zero-Downtime, Expand-Contract, Kubernetes-Integration |
| `09-incident-management.md` | Incident Response: Severity-Level, Rollen, Postmortem-Prozess |
| `10-datenschutz-compliance.md` | DSGVO & Privacy-by-Design: Rechtsgrundlagen, PII in Logs, Betroffenenrechte |
| `11-nextjs-template.md` | FWU Next.js Template als technologische Basis: Stack, Bootstrap, DoD |
| `12-specifications.md` | Specifications-Ordner: Format, Frontmatter-Schema, Templates, CHANGELOG-Konvention, Pflegeprozess |
| `templates/SPEC-template.md` | Vorlage für neue Spec-Dateien (`docs/specifications/*.md`) mit YAML-Frontmatter |
| `templates/spec.schema.json` | JSON Schema (2020-12) für Spec-Frontmatter — wird ins Ziel-Repo nach `docs/specifications/` kopiert |
| `templates/static-checks.yml` | **Verbindliches** Workflow-Template: PR-Checks (format, lint, types, audit) |
| `templates/deploy.yml` | **Verbindliches** Workflow-Template: Build + Deploy für Single-Repo-Apps |
| `templates/deploy-subdir.yml` | **Verbindliches** Workflow-Template: Build + Deploy für Apps in Unterverzeichnissen (cross-repo) |

## Kernprinzipien (Kurzfassung)

1. **AI-first für alle** — Interne wie externe Devs arbeiten immer mit Claude/Cursor, nicht gelegentlich.
2. **Git ist Single Source of Truth** — Code, Docs, Architektur, Config: alles im Repo.
3. **GitOps only** — Kein manuelles Deployment. ArgoCD/Flux ist der einzige Weg in Prod.
4. **Externe nur via PR** — Kein direkter Commit auf `main`. Immer Branch → PR → Review → Merge.
5. **Interne entscheiden** — Architektur, Business Logic, Prod-Freigabe bleiben intern.
6. **FWU Next.js Template als Basis** — Neue Web-Apps starten vom Template (`FWU-DE/nextjs-template`). Abweichungen werden in `docs/specifications/` dokumentiert.
7. **Workflow-Templates sind verbindlich** — Neue Apps verwenden die Templates aus `templates/`. Keine eigenen Workflows von Grund auf erfinden. Änderungen am Template-Pattern werden zuerst hier im Skill gepflegt, dann in alle Projekte übernommen.
8. **Git-native Kanban** — Ticket-Status wird aus Git-Signalen abgeleitet (Branches, PRs, Ordnerinhalt) — kein manuelles Status-Update.
9. **CI erzwingt Docs-Pflicht** — Code-PRs ohne Ticket-Archivierung, Changelog und Spec-Update schlagen in CI fehl (Ausnahme: `skip-docs-check`-Label).

## Verwandte Skills

| Skill | Bezug |
|---|---|
| `engineering-meetings` | Meeting-Struktur für alle Phasen dieses Skills |

## Wie Claude diesen Skill anwenden soll

- Antworten an unsere konkrete Prozessstruktur anpassen, nicht generisch bleiben.
- Bei Code-Beispielen immer unsere Branch-Konventionen und PR-Regeln beachten.
- Wenn Externe etwas fragen: restriktivere Perspektive einnehmen (kein Prod-Zugriff, kein direkter Main-Commit).
- Vorschläge für neue Tools oder Abläufe immer gegen unsere bestehenden Prinzipien abwägen.

## ToDo

Berücksichtigung der in der ISO27001 definierten Prozesse.
