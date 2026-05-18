# Phase 0: Tech-Basis — FWU Next.js Template

## Zweck

Neue Web-Apps werden auf Basis des **FWU Next.js Templates** bootstrapped. Das Template ist nicht „eine Option unter vielen" — es ist der Startpunkt. Abweichungen brauchen einen ADR.

**Repo:** https://github.com/FWU-DE/nextjs-template
**Default-Branch:** `master` (im FWU-Prozess auf `main` umbenennen — siehe „Anpassungen nach dem Bootstrap")

---

## Wer macht was

| Akteur | Aufgabe |
|---|---|
| Intern | Template-Entscheidungen treffen, Versions-Bumps koordinieren, Abweichungen per ADR genehmigen |
| Claude | Bootstrap-Schritte ausführen, Schema-/Auth-/i18n-Skeleton draften, Migrations generieren |
| Externe Devs | Template wie vorgegeben nutzen, keine eigenmächtigen Stack-Änderungen |
| Git | Template als Single Source of Truth — Forks landen im Tech Radar als Trial, bis Adopt entschieden |

---

## Tech-Stack (Stand des Templates)

| Bereich | Technologie | Version |
|---|---|---|
| Runtime / Framework | Next.js (App Router, `src/`-Layout) | 16.2 |
| Sprache | TypeScript (strict, `noUncheckedIndexedAccess`) | 5.9 |
| UI | React | 19.2 |
| Styling | Tailwind CSS 4 (oklch-Tokens) | 4.2 |
| Komponenten | shadcn/ui (New York Style), Radix UI | shadcn 4.6 |
| Theming | next-themes (Class-Strategie) | 0.4 |
| i18n | next-intl | 4.11 |
| Auth | better-auth (E-Mail/Passwort, E-Mail-Verifikation) | 1.6 |
| ORM | Drizzle ORM (`snake_case`-Casing) | 0.45 |
| Datenbank | PostgreSQL 17 mit `pgvector` (lokal via Docker Compose) | pgvector 0.8.2-pg17 |
| Env-Validierung | `@t3-oss/env-nextjs` + Zod | 0.13 / 4.x |
| Forms | react-hook-form + Zod | 7.x / 4.x |
| HTTP | `@better-fetch/fetch` | 1.1 |
| Linting / Format | ESLint 9, Prettier (`@deutschlandgpt/prettier-config`) | 9.39 / 1.0 |
| Package Manager | pnpm (über Corepack) | 9.15.9 |
| Node | gepinnt via `.nvmrc` (lokal mit `fnm`) | 24.x |
| Container | Multi-Stage Dockerfile, `output: 'standalone'`, Port 3000, User `nextjs:1001` | Node 24-slim |
| CI | GitHub Actions: `format:check` → `lint` → `types` → `audit --audit-level=critical` | — |

> Diese Tabelle ist die **kanonische Eintragung im Tech Radar (Adopt)** für neue Next.js-Apps. Siehe `02-architecture.md` für den vollständigen Tech Radar.

---

## Verzeichnisstruktur des Templates

```
src/
├── app/
│   ├── (app)/              # geschützte Routen — Layout ruft getValidSession()
│   ├── (auth)/             # /login, /register (public), /logout (Session-Pflicht)
│   └── api/auth/[...all]/  # better-auth Catch-all-Handler
├── auth/
│   ├── index.ts            # `auth`-Instanz (Server)
│   ├── client.ts           # `authClient` (Browser)
│   └── utils.ts            # getMaybeSession, getValidSession, getUser
├── components/
│   └── ui/                 # shadcn/ui-Komponenten
├── db/
│   ├── drizzle.config.ts
│   ├── index.ts            # PG-Pool (max 12), global im Dev für HMR
│   ├── schema/
│   │   ├── auth.ts         # user_entity, session, account, verification
│   │   └── app.ts          # App-Tabellen hier
│   ├── functions/          # Query-Funktionen
│   └── migrations/         # Drizzle-Output (generiert)
├── env/index.ts            # @t3-oss/env-nextjs Schema
├── hooks/
└── utils/tailwind.ts       # cn() = clsx + tailwind-merge
```

**Path-Alias:** `@/*` → `./src/*`.

> Diese App-interne Struktur ergänzt die Repo-Struktur aus `00-overview.md` (`docs/`, `.github/`, etc.) — sie ersetzt sie nicht.

---

## Bootstrap eines neuen Projekts

```bash
# 1) Template als Basis klonen (kein Fork — sauberer Repo-Start)
gh repo create <kunden-org>/<projekt> --private --clone
cd <projekt>
git remote add template https://github.com/FWU-DE/nextjs-template.git
git fetch template
git merge template/master --allow-unrelated-histories
git remote remove template

# 2) Default-Branch auf main umbenennen (FWU-Prozess-Konvention)
git branch -m master main
git push -u origin main
gh repo edit --default-branch main
# CI-Workflow .github/workflows/static-checks.yml: branches [master] → [main]

# 3) Tooling vorbereiten
fnm use
corepack enable && corepack prepare
pnpm i

# 4) Lokales Postgres + Migrations
cp .env.example .env
docker compose up -d postgres
pnpm db:generate && pnpm db:migrate

# 5) Smoke-Test
pnpm dev
pnpm checks
```

---

## Anpassungen nach dem Bootstrap (immer)

Diese Schritte sind **nicht optional** — sie schließen die Lücken zwischen Template und FWU-Prozess:

1. **Branch-Schutz auf `main`** einrichten (siehe `06-external-devs.md`):
   - Required Reviews: ≥ 1 internal
   - Required Status Checks: `Checks` (CI-Workflow)
   - Linear-History, keine Force-Pushes
2. **`.github/PULL_REQUEST_TEMPLATE.md`** aus `03-dev-sprint.md` ergänzen.
3. **CI-Workflow erweitern** um Container-Build, SBOM und Trivy-Scan vor Registry-Push (siehe `05-gitops.md`).
4. **`docs/`-Ordner anlegen** — `specs/`, `adr/`, `diagrams/`, `runbooks/` (siehe `00-overview.md`).
5. **Test-Framework wählen und konfigurieren** — das Template liefert bewusst keines mit. Standard-Empfehlung: **Vitest** für Unit/Component, **Playwright** für E2E. Entscheidung als ADR festhalten.
6. **Renovate** aktivieren (siehe `07-monitoring.md`) — Template-Versionen veralten schnell, Auto-Updates sind Pflicht.
7. **Secrets in `.env.example`** auf konkrete Projekt-Werte prüfen — die Defaults im Template (`BETTER_AUTH_SECRET`, DB-Passwort) sind **niemals** in Prod zu übernehmen.
   - Lokal/Staging: Werte werden **nicht** in `.env` ausgeschrieben, sondern als `op://`-Referenzen hinterlegt und über `op run --env-file=.env -- <cmd>` injiziert. Details siehe `05-gitops.md → Secrets Management → Local Development & CI: 1Password Env Injection`.
   - `pnpm dev`, `pnpm db:migrate`, `pnpm test:integration` werden im `package.json` auf `op run --env-file=.env -- …` umgestellt.
8. **GitOps-Helm-Chart** im Config-Repo anlegen, das gegen das Standalone-Image fährt (Port 3000, Health-Probe auf `/`). Siehe `05-gitops.md`.
9. **DSGVO-Defaults prüfen** (siehe `10-datenschutz-compliance.md`):
   - better-auth Session-Cookies: `Secure`, `SameSite=Lax`, kurze Lifetime
   - E-Mail-Verifikation aktiviert (im Template Default ✓)
   - PII-Logging in der Drizzle-Pool-Config deaktiviert

---

## Coding-Standards aus dem Template (übernehmen)

- **Server Components by default**, Client-Components mit `'use client'`.
- **Keine Cascade-Deletes** auf DB-Ebene — stattdessen `db.transaction()` mit expliziten Queries (verhindert ungewollte Datenlöschung, ist auditierbar).
- **`next build` ignoriert TS-Fehler** absichtlich — Type-Errors bricht stattdessen `pnpm types` in der CI. Lokal vor jedem Commit `pnpm checks` laufen lassen.
- **`nextCookies()`-Plugin** muss in der better-auth-Plugin-Liste **immer als letztes** stehen.
- **Drizzle-Pool wird in Dev global gehalten** (`globalThis.__db`) — beim Anlegen weiterer DB-Module dieses Pattern beibehalten, sonst öffnen HMR-Reloads neue Pools bis zum Limit.
- **Forms: react-hook-form + Zod** — kein eigenes Validation-Layer einführen. Login/Register-Form als Referenz.

---

## Wann vom Template abweichen?

Abweichung erfordert immer einen ADR (Format siehe `02-architecture.md`). Typische Fälle:

| Situation | Erlaubte Abweichung | Voraussetzung |
|---|---|---|
| App braucht NoSQL | Postgres durch andere DB ersetzen | ADR + Datenmodell-Review intern |
| App ist nur eine Marketing-Site (kein Auth, kein DB) | better-auth + Drizzle entfernen | ADR — Aufwand vs. Nutzen abwägen |
| App braucht andere UI-Library | shadcn/ui durch Alternative ersetzen | ADR + Design-System-Abstimmung |
| App ist nicht in Next.js sinnvoll (z.B. reiner Worker) | Komplett anderer Stack | ADR — Tech Radar Eintrag |

**Nicht erlaubte Abweichungen ohne Diskussion:**
- Wechsel des Package Managers (pnpm bleibt)
- Wechsel des ORMs ohne ADR
- Eigene Auth-Implementierung statt better-auth
- JavaScript statt TypeScript

---

## Versions-Pflege

- Template-Updates fließen via **Renovate** in alle FWU-Apps zurück (siehe `07-monitoring.md`).
- Major-Bumps von Next.js / React / Drizzle / better-auth werden zuerst im Template eingespielt, dann von dort in die Apps gezogen.
- Apps, die mehr als zwei Major-Versionen hinter dem Template liegen, gelten als **Tech Debt** und werden im Quartals-Tech-Review priorisiert.

---

## Definition of Done für das Bootstrap

Eine neu aufgesetzte App ist erst „bereit für Phase 1 (Requirements)", wenn:

- [ ] Repo aus dem Template erzeugt, Default-Branch ist `main`
- [ ] `pnpm checks` und `pnpm dev` laufen lokal grün
- [ ] CI-Workflow ist auf `main` gepushed und grün
- [ ] Branch Protection ist aktiv
- [ ] `docs/`-Skelett ist angelegt
- [ ] Renovate ist aktiviert
- [ ] Test-Framework-ADR ist geschrieben und gemerged
- [ ] `.env.example` hat keine Template-Defaults für Secrets mehr
- [ ] `.env` enthält ausschließlich `op://`-Referenzen, keine Klartext-Secrets; `pnpm`-Scripts laufen über `op run`
- [ ] GitOps-Config-Repo-Eintrag existiert (auch wenn das Deployment selbst noch wartet)
