# Specifications: Lebendige Projekt-Wissensbasis

## Zweck

Der `docs/specifications/`-Ordner ist die einzige Quelle der Wahrheit über das, was eine Anwendung **tut** — aus Nutzerperspektive geschrieben, für Menschen und AI-Agenten gleichermaßen lesbar.

Er ersetzt die früheren separaten Ordner `docs/adr/`, `docs/diagrams/` und `docs/runbooks/`. Architekturentscheidungen, Diagramme und Betriebsdokumentation leben als Abschnitte innerhalb der relevanten Feature- oder Domain-Dateien — nicht in separaten Strukturen.

---

## Wann wird `docs/specifications/` aktualisiert?

- **Pflicht** bei jedem `req/`-PR: Mindestens eine Spec-Datei muss hinzugefügt oder geändert werden. CI erzwingt dies.
- **Optional** außerhalb von Code-PRs: Korrekturen, Klarstellungen oder Erweiterungen können jederzeit als eigenständiger PR (`docs/`-Branch) eingebracht werden.

---

## Dateistruktur

Eine Datei pro Feature oder Domain. Kein Unterordner. Flach und durchsuchbar.

```
docs/specifications/
├── overview.md             # Gesamtüberblick der Anwendung (Pflicht in jedem Projekt)
├── authentication.md       # Auth-Flow, Rollenmodell, ADR zur Auth-Bibliothek
├── user-management.md      # Nutzer-CRUD, Einladungen, Berechtigungen
├── invoice-download.md     # PDF-Generierung, Download-Flow, Fehlerfälle
├── infrastructure.md       # Deployment, CI/CD, System-Context-Diagramm
└── data-model.md           # Datenbankschema, Entitäten, Beziehungen
```

**Dateinamenskonvention:** Kleinbuchstaben, Bindestriche, keine Versionsnummern. Dateiname = Domain- oder Feature-Name.

---

## Spec-Frontmatter: maschinenlesbare Metadaten

Jede Spec-Datei trägt oben einen YAML-Frontmatter-Block mit den strukturierten Feldern (Name, Titel, Stand, verlinkte Tickets/PRs, Rollen, Abhängigkeiten). Der Body bleibt menschenlesbar — User Flows, Fehlerfälle, ADR-Notizen leben dort.

> **Frontmatter für abfragbare Daten, Body für Narrative.**

In den Frontmatter gehört nur, was man maschinell filtern, sortieren oder gaten will. Tabelleninhalte, ADR-Begründungen und Diagramme bleiben im Body — dort sind sie für Reviewer lesbar.

### Schema-Definition

Single source of truth für das Schema ist `templates/spec.schema.json` (JSON Schema 2020-12). Die Datei wird ins Ziel-Repo nach `docs/specifications/spec.schema.json` kopiert und ist Pflicht-Referenz für jede Spec via Modeline:

```yaml
---
# yaml-language-server: $schema=./spec.schema.json
name: authentication
…
```

Mit dieser Modeline liefern VSCode (Red Hat YAML Extension) und JetBrains automatisch Autocomplete, Hover-Doku aus den `description`-Feldern und Inline-Validierung — ohne zusätzliche Plugins oder Build-Schritt.

### Schema-Übersicht

```yaml
---
name: authentication              # Pflicht, regex: ^[a-z0-9]+(-[a-z0-9]+)*$ — muss zum Dateinamen passen
title: Authentifizierung & Login  # Pflicht
updated: 2026-04-30               # Pflicht, ISO date — ersetzt **Letzte Änderung:**
tasks:                            # Optional, Slugs aus docs/tasks/archived/
  - user-authentication
  - password-reset
prs: [42, 58]                     # Optional, PR-Nummern im selben Repo
roles:                            # Optional, spiegelt Berechtigungen-&-Rollen-Tabelle
  - anbieter-admin
  - anbieter-user
depends_on: [user-management]     # Optional, andere Spec-Dateien (per name)
tags: [pii, customer-facing]      # Optional, freie Tags zum Gruppieren
---
```

### Konventionen

- **`name`** muss zum Dateinamen passen (`authentication.md` → `name: authentication`).
- **`updated`** ersetzt die frühere Inline-Zeile `**Letzte Änderung:**` im Body — Single Source of Truth ist die Frontmatter.
- **`tasks` / `prs`** ersetzen `**Zugehörige Tickets:**` als Linkliste. Wer Markdown-Links im Body möchte, baut sie aus diesen Feldern; doppelte Pflege vermeiden.
- **`roles`** sollten mit der Tabelle „Berechtigungen & Rollen" im Body konsistent sein — die Tabelle bleibt Pflicht für die Detail-Semantik (Kann / Kann nicht).
- **`depends_on`** referenziert andere Spec-Dateien per `name`; nützlich für Abhängigkeitsanalysen und Onboarding-Reihenfolge.

---

## Spec-Datei-Template

Vollständiges Template: `templates/SPEC-template.md` (in diesem Skill, copy-pasteable nach `docs/specifications/`). Kurzform:

```markdown
---
# yaml-language-server: $schema=./spec.schema.json
name: <feature-or-domain-slug>
title: <Feature- oder Domain-Name>
updated: YYYY-MM-DD
tasks: []
prs: []
roles: []
depends_on: []
tags: []
---

# <Feature- oder Domain-Name>

## Overview
<Was tut dieses Feature / diese Domain? — 3–5 Sätze aus Nutzerperspektive.
Kein Implementierungsdetail, keine Datenbankbegriffe.>

## User Flows

### <Flow 1: Name>
1. Nutzer <Aktion>
2. System <Reaktion>
3. Nutzer <Folgaktion>

## Berechtigungen & Rollen
| Rolle | Kann | Kann nicht |
|---|---|---|
| <Rolle 1> | <Aktion A, Aktion B> | <Aktion C> |

## Fehlerfälle & Edge Cases
- **<Fehlerfall>:** <Wie verhält sich das System?>

## Architecture Decision
<Nur wenn es eine nicht-triviale Entscheidung gab.>

**Entscheidung:** <Was wurde entschieden>
**Begründung:** <Warum>
**Alternativen verworfen:** <Was wurde verworfen und warum>

## Diagramme
```mermaid
<Diagramm>
```

## Operations
<Runbook-Inhalte, falls relevant.>
```

### Wann Frontmatter mitschreiben

- Beim Erstellen einer neuen Spec **immer** Frontmatter mitschreiben — niemals nur den Markdown-Body.
- Bestehende Specs ohne Frontmatter migrieren: YAML-Block oben einfügen, Inline-Metadaten (Datum, Ticket-Links) übernehmen, dann aus dem Body entfernen.
- IDE mit YAML-Schema-Support nutzen — die Modeline aktiviert Autocomplete und Inline-Validierung gegen `spec.schema.json`.

---

## `overview.md` — Pflichtdatei in jedem Projekt

Jedes Projekt muss eine `docs/specifications/overview.md` haben. Sie ist der Einstiegspunkt für neue Devs und AI-Agenten.

```markdown
# {Projektname} — Overview

**Zuletzt aktualisiert:** {YYYY-MM-DD}

## Was ist diese Anwendung?
{2–4 Sätze: Welches Problem löst sie, für wen, in welchem Kontext?}

## Nutzerrollen
- **{Rolle 1}:** {Kurzbeschreibung}
- **{Rolle 2}:** {Kurzbeschreibung}

## Kernfunktionen
- {Feature A} — siehe `specifications/feature-a.md`
- {Feature B} — siehe `specifications/feature-b.md`
- ...

## Tech Stack
| Bereich | Technologie |
|---|---|
| Framework | Next.js (App Router) |
| Auth | better-auth |
| Datenbank | PostgreSQL 17 + Drizzle ORM |
| UI | Tailwind 4 + shadcn/ui |

## System Context

```mermaid
graph TD
    User([Endnutzer]) --> App[{Projektname}]
    Admin([Admin]) --> App
    App --> DB[(PostgreSQL)]
    App --> Auth[better-auth]
```

## Verwandte Ressourcen
- Tickets (offen): `docs/tasks/todo/`
- Tickets (erledigt): `docs/tasks/archived/`
- Changelog: `docs/CHANGELOG.md`
```

---

## CHANGELOG.md — Format und Konvention

`docs/CHANGELOG.md` folgt dem [Keep a Changelog](https://keepachangelog.com/)-Format.

### Datei-Template

```markdown
# Changelog

Alle wesentlichen Änderungen an diesem Projekt werden hier dokumentiert.

Format: [Keep a Changelog](https://keepachangelog.com/)

## [Unreleased]

## [1.2.0] — 2026-04-15

### Added
- User authentication with email/password (→ [#42](../../pull/42))
- Password reset flow

### Changed
- Invoice PDF now includes VAT breakdown

### Fixed
- Redirect loop on logout for users with expired sessions

## [1.1.0] — 2026-03-20

### Added
- Invoice download as PDF

### Removed
- Legacy CSV export
```

### Regeln

- **`[Unreleased]`-Sektion** ist immer vorhanden und enthält Änderungen seit dem letzten Release.
- **Kategorien:** `Added`, `Changed`, `Fixed`, `Removed`, `Deprecated`, `Security`
- **Granularität:** Eine Zeile pro wesentliche Nutzer-sichtbare Änderung — keine Code-Refactorings, keine Chore-Updates.
- **Link zum PR:** Am Ende jedes Eintrags als Markdown-Link in Klammern, wenn ein PR existiert.
- **Versionsnummern:** Semantisches Versionierung (Major.Minor.Patch) — neue Sektion bei jedem Release.

---

## Pflegeprozess

### Wer pflegt Specs?

- **Implementierungs-Agent (`req/`-PR):** Legt neue Spec-Datei an oder ergänzt bestehende nach Feature-Implementierung.
- **Internes Team:** Reviewed Spec-Änderungen im PR-Review — fachliche Korrektheit, Vollständigkeit aus Nutzerperspektive.
- **Externe Devs:** Können Spec-Updates vorschlagen, aber nicht allein approven.

### Was gehört nicht in Specs?

- Implementierungsdetails (Funktionsnamen, SQL-Queries, Klassenhierarchien) — die gehören in den Code.
- Offene Fragen / TODO-Items — die gehören ins Ticket (`docs/tasks/todo/`).
- Veraltete Information — lieber löschen als stehen lassen.

### AI-Agent-Kontext

Wenn ein AI-Agent ein neues Projekt untersucht, liest er in dieser Reihenfolge:
1. `docs/specifications/overview.md` — Was ist die Anwendung?
2. `docs/tasks/todo/` — Was soll als nächstes gebaut werden?
3. `docs/specifications/{domain}.md` — Details zur relevanten Domain
4. `docs/CHANGELOG.md` — Was hat sich zuletzt geändert?

Spec-Dateien müssen so geschrieben sein, dass ein Agent nach dem Lesen von `overview.md` + der relevanten Domain-Datei in der Lage ist, ein Ticket eigenständig zu implementieren — ohne Rückfragen zu stellen.
