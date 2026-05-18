# Phase 2: Architektur & Design

## Wer macht was

| Akteur | Aufgabe |
|---|---|
| Intern | Architekturentscheidungen treffen, Tech Radar pflegen, NFRs definieren |
| Claude | ADRs und Arch-Docs draften, Tech-Stack-Vergleiche, API-Design-Vorschläge |
| Externe Devs | Implementierungs-Feedback, Edge Cases und Constraints einbringen |
| Git | Alle Architektur-Artefakte als Code im Repo — Mermaid, ADRs, Tech Specs |

---

## Architecture-as-Code

Architekturdiagramme gehören ins Repo, nicht in Confluence oder draw.io. Wir nutzen **Mermaid** — Diagramme als Textdateien, versionierbar, diff-bar, von GitHub direkt gerendert.

ADRs und Diagramme leben **nicht** in separaten Ordnern, sondern als Abschnitte innerhalb der relevanten `docs/specifications/`-Dateien. Jede Spec-Datei beschreibt ein Feature oder eine Domain aus Nutzerperspektive und enthält die zugehörigen Architekturentscheidungen und Diagramme direkt.

```
docs/
├── tasks/
│   ├── todo/               # Offene Anforderungs-Tickets (aus Phase 1)
│   └── archived/           # Abgeschlossene Tickets
├── specifications/         # ADRs, Diagramme und Feature-Docs — alles an einem Ort
│   ├── authentication.md   # Beispiel: enthält ADR + Mermaid-Diagramm + User Flows
│   ├── data-model.md
│   └── infrastructure.md   # Infra-ADRs, Deployment-Diagramme
└── CHANGELOG.md
```

---

## Projekt-Template-Repository

Alle neuen Projekte starten vom zentralen **Projekt-Template-Repo** — einem separaten Git-Repository, das ein leeres, aber vollständig konfiguriertes Projekt enthält. Kein Projekt fängt auf der grünen Wiese an.

Das Template enthält:
- Verzeichnisstruktur (`src/`, `tests/`, `docs/`, `.github/`)
- CI-Workflow-Grundgerüst (GitHub Actions)
- Playwright-Grundkonfiguration
- Linting- und Formatter-Config (ESLint, Prettier o.ä.)
- `Dockerfile` und `docker-compose.yml` für lokale Dev-Umgebung
- Spec-Template in `docs/specifications/`
- PR-Template (`.github/PULL_REQUEST_TEMPLATE.md`)
- Verweis auf übergreifende ADRs (s.u.)

Neues Projekt starten:
```bash
gh repo create org/my-new-app --template org/project-template
```

Das Template wird wie ein normales Repo gepflegt — PRs, Reviews, Versionierung. Änderungen am Template werden nicht automatisch in bestehende Projekte propagiert, aber als Referenz kommuniziert.

---

## Architecture Decision Records (ADRs)

### Zwei Ebenen von ADRs

ADRs existieren auf zwei Ebenen — projektübergreifend und projektspezifisch:

**Übergreifende ADRs** betreffen Entscheidungen, die sich auf alle oder mehrere Projekte auswirken — z.B. Wahl des GitOps-Tools, Kubernetes-Version, Auth-Strategie, Logging-Standard. Sie leben im **`architecture-decisions`-Repo** und sind verbindlich für alle Projekte.

Die zentrale Architekturvorgabe besteht aus drei Teilen:

| Artefakt | Ort | Zweck |
|---|---|---|
| Übergreifende ADRs | `architecture-decisions`-Repo | Verbindliche Entscheidungen für alle Projekte |
| Tech Radar | `architecture-decisions/tech-radar.md` | Erlaubte und empfohlene Technologien |
| Projekt-Template | `project-template`-Repo | Leeres Startprojekt mit allen Standards verdrahtet |

```
architecture-decisions/          ← Eigenes Repo
├── tech-radar.md                 # Projektübergreifender Tech Radar
├── ADR-001-gitops-tool.md        # ArgoCD als Standard
├── ADR-002-iac-tooling.md        # Terraform als IaC-Standard
├── ADR-003-auth-strategy.md      # OIDC-Pflicht für alle Services
└── ADR-004-logging-standard.md   # Strukturiertes JSON-Logging
```

**Projektspezifische ADRs** betreffen Entscheidungen innerhalb eines einzelnen Projekts — z.B. Datenbankschema, Framework-Wahl, API-Design. Sie werden als `## Architecture Decision` Abschnitt in der jeweiligen `docs/specifications/{domain}.md`-Datei dokumentiert — nicht in einem separaten `docs/adr/`-Ordner.

### Wann welche Ebene?

| Frage | Ebene |
|---|---|
| Betrifft die Entscheidung mehr als ein Projekt? | Übergreifendes ADR-Repo |
| Muss ein anderes Team die Entscheidung kennen? | Übergreifendes ADR-Repo |
| Widerspricht die Entscheidung einem übergreifenden ADR? | Erst übergreifendes ADR updaten |
| Rein internes Implementierungsdetail des Projekts? | Abschnitt in `docs/specifications/{domain}.md` |

Projektspezifische ADRs verweisen bei Bedarf auf übergreifende ADRs: `Siehe auch: org/architecture-decisions/ADR-003`.

---

Jede nicht-triviale Architekturentscheidung bekommt einen ADR. Ein ADR ist kein Essay — er ist eine Entscheidungs-Dokumentation: Was haben wir entschieden, warum, und welche Alternativen haben wir verworfen?

### ADR mit Claude erstellen

```
Wir müssen eine Architekturentscheidung treffen: [THEMA].

Kontext:
- [Relevante Randbedingungen, z.B. bestehende Systeme]
- [Team-Constraints, z.B. Kenntnisse, Budget]
- [NFRs, die diese Entscheidung beeinflussen]

Optionen, die wir erwägen:
- [Option A]
- [Option B]
- [Option C, falls vorhanden]

Unsere Tendenz ist [Option X], weil [Begründung].

Erstelle daraus einen ADR im Standard-Format. Sei direkt bei den 
Trade-offs — beschönige keine Nachteile der gewählten Option.
```

### ADR-Template

```markdown
# ADR-{id}: {Titel der Entscheidung}

**Status:** Proposed | Accepted | Deprecated | Superseded by ADR-{id}  
**Datum:** {Datum}  
**Entscheider:** {Namen}

## Kontext
{Warum musste diese Entscheidung getroffen werden? Welche Kräfte wirken?}

## Entscheidung
{Was wurde entschieden — klar und direkt, ein Satz wenn möglich.}

## Begründung
{Warum diese Option? Was sind die überzeugenden Argumente?}

## Alternativen verworfen

### {Option A}
**Warum nicht:** {Konkreter Grund}

### {Option B}
**Warum nicht:** {Konkreter Grund}

## Konsequenzen

**Positiv:**
- {Vorteil 1}
- {Vorteil 2}

**Negativ / Trade-offs:**
- {Nachteil 1 — honest}
- {Nachteil 2}

## Review-Datum
{Wann schauen wir, ob die Entscheidung noch gilt? z.B. nach 6 Monaten oder nach Feature X}
```

---

## Mermaid-Diagramme im Repo

Diagramme werden als Mermaid-Codeblöcke direkt in den relevanten `docs/specifications/{domain}.md`-Dateien gespeichert — kein separater `docs/diagrams/`-Ordner. GitHub rendert Mermaid-Blöcke direkt in Markdown-Dateien.

### System-Context-Diagram (Beispiel, in `docs/specifications/infrastructure.md`)

```mermaid
graph TD
    User([Endnutzer]) --> App[Web App]
    Admin([Admin]) --> App
    App --> DB[(PostgreSQL)]
    App --> Auth[Auth Service]
    App --> Mail[E-Mail Service]
    App --> S3[(Object Storage)]
```

### Claude für Diagramme nutzen

```
Wir bauen [SYSTEM-BESCHREIBUNG]. Erstelle ein Mermaid-Diagramm, das 
[system context / component overview / data flow / sequence] zeigt.

Bekannte Komponenten: [LISTE]
Wichtige Datenflüsse: [BESCHREIBUNG]

Halte das Diagramm auf dem Abstraktionsniveau, das für 
[neue Devs / Architektur-Review / Stakeholder] am nützlichsten ist.
```

---

## Tech Radar

Der Tech Radar ist **projektübergreifend** und Teil der zentralen Architekturvorgabe — er lebt im `architecture-decisions`-Repo neben den übergreifenden ADRs, nicht im einzelnen Projekt-Repo.

```
architecture-decisions/
├── tech-radar.md             ← Hier, nicht in docs/tech-radar.md des Projekts
├── ADR-001-gitops-tool.md
└── ...
```

Projekte referenzieren den Tech Radar, pflegen ihn aber nicht selbst. Änderungen am Tech Radar laufen wie ADR-Änderungen: PR im `architecture-decisions`-Repo, Review durch das interne Architektur-Team, dann verbindlich für alle neuen Projekte. Das Template-Repo verweist im README auf den aktuellen Tech Radar.

Wir pflegen den Tech Radar als Markdown-Tabelle. Vier Quadranten, vier Ringe.

| Ring | Bedeutung |
|---|---|
| **Adopt** | Nutzen wir, empfehlen wir — gilt als Standard |
| **Trial** | In Pilotprojekten erproben, noch kein Standard |
| **Assess** | Beobachten, noch nicht einsetzen |
| **Hold** | Nicht mehr neu einsetzen, bestehende Nutzung toleriert |

### Tech Radar Template

```markdown
# Tech Radar

*Stand: {Datum} — Review-Rhythmus: quartalsweise*

## Sprachen & Frameworks

| Technologie | Ring | Notiz |
|---|---|---|
| TypeScript | Adopt | Pflicht für alle neuen Frontend-Projekte. Strict + `noUncheckedIndexedAccess` |
| Next.js (App Router) | Adopt | Standard-Framework für Web-Apps — siehe FWU Next.js Template (`11-nextjs-template.md`) |
| React 19 | Adopt | Über Next.js, Server Components by default |
| Python | Adopt | Backend-Services außerhalb von Next.js |
| PHP | Hold | Nur in Legacy-Projekten |

## Web-App-Stack (FWU Template-Default)

| Technologie | Ring | Notiz |
|---|---|---|
| FWU Next.js Template | Adopt | Bootstrap-Basis für jede neue Web-App |
| Tailwind CSS 4 | Adopt | oklch-Tokens, Dark Mode via next-themes |
| shadcn/ui (New York) | Adopt | Komponenten-Standard, Radix-basiert |
| next-intl | Adopt | i18n-Standard im Template |
| better-auth | Adopt | E-Mail/Passwort + Verifikation, FWU-Default |
| Drizzle ORM | Adopt | Mit `snake_case`-Casing, keine Cascade-Deletes |
| react-hook-form + Zod | Adopt | Form- und Validierungs-Standard |
| `@t3-oss/env-nextjs` | Adopt | Type-safe Env-Vars, im Template gesetzt |
| Prisma | Hold | Nicht für neue Projekte — Drizzle ist Standard |
| NextAuth / Auth.js | Hold | Durch better-auth abgelöst |

## Infrastruktur & Plattform

| Technologie | Ring | Notiz |
|---|---|---|
| Kubernetes | Adopt | |
| ArgoCD | Adopt | GitOps-Standard |
| Helm | Adopt | |
| Docker (Multi-Stage, `output: 'standalone'`) | Adopt | Aus dem Next.js Template übernehmen |
| Nomad | Hold | Abgelöst durch K8s |

## Datenbanken

| Technologie | Ring | Notiz |
|---|---|---|
| PostgreSQL 17 | Adopt | Primäre relationale DB — Template-Default mit pgvector |
| pgvector | Adopt | Embeddings/AI-Features ohne separate Vector-DB |
| Redis | Adopt | Cache & Sessions |
| MongoDB | Hold | Nicht für neue Projekte |

## Build & Tooling

| Technologie | Ring | Notiz |
|---|---|---|
| pnpm (über Corepack) | Adopt | Einziger Package Manager — npm/yarn nicht erlaubt |
| ESLint 9 + Prettier (`@deutschlandgpt/prettier-config`) | Adopt | Linting/Formatting-Standard |
| Vitest | Trial | Empfohlenes Test-Framework — im Template noch nicht enthalten |
| Playwright | Trial | Empfohlen für E2E |
| Renovate | Adopt | Pflicht in jedem Repo (siehe `07-monitoring.md`) |

## Tools & AI

| Technologie | Ring | Notiz |
|---|---|---|
| Claude Code | Adopt | Pflicht für alle Devs |
| Cursor | Adopt | Pflicht für alle Devs |
| GitHub Copilot | Trial | Optional neben Cursor |
```

---

## Nicht-Funktionale Anforderungen (NFRs)

NFRs werden in Phase 2 definiert und in `docs/specs/NFR-{projekt}.md` festgehalten. Claude kann bei der Vollständigkeit helfen:

```
Wir bauen [SYSTEM]. Welche nicht-funktionalen Anforderungen sollten 
wir für dieses System definieren? Kategorien: Performance, Skalierbarkeit, 
Sicherheit, Datenschutz (DSGVO), Verfügbarkeit, Wartbarkeit, Observability.

Gib für jede relevante Kategorie konkrete, messbare Kriterien vor,
keine allgemeinen Aussagen.
```

---

## Rollenteilung: Intern vs. Extern

**Intern entscheidet:**
- Technologie-Stack und Änderungen am Tech Radar
- Datenbankschema und Datenmodell
- Auth/Security-Architektur
- Schnittstellen zu Drittsystemen
- Einsatz von Cloud-Diensten (Kosten, Datenschutz)

**Extern kann Input geben:**
- Machbarkeit von Implementierungsansätzen
- Performance-Implikationen bestimmter Designs
- Edge Cases und Fehlerszenarien
- Erfahrungen aus ähnlichen Projekten

**Externe entscheiden nie** über Architektur — sie beraten.

---

## Definition of Ready für Phase 3

Eine Architektur gilt als bereit für den Dev Sprint, wenn:

- [ ] Projekt wurde vom Template-Repo gestartet (kein manuelles Setup)
- [ ] Übergreifende ADRs wurden geprüft — keine Konflikte mit projektspezifischen Entscheidungen
- [ ] Projektspezifische Architekturentscheidungen sind als Abschnitte in `docs/specifications/` dokumentiert
- [ ] System-Context-Diagramm ist als Mermaid-Block in `docs/specifications/infrastructure.md` aktuell
- [ ] NFRs für den Scope sind definiert
- [ ] API-Interfaces (Endpunkte, Request/Response-Struktur) sind dokumentiert
- [ ] Tech-Stack-Entscheidungen sind im Tech Radar oder in `docs/specifications/` festgehalten
- [ ] Externe Devs haben die Spec-Docs gelesen (Teil des Onboardings)
