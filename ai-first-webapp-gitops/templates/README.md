# GitHub Actions Workflow Templates

Diese Verzeichnis enthält die verbindlichen Workflow-Templates für alle FWU Web-Apps.

**Regel:** Neue Apps starten mit diesen Templates — keine eigenen Workflows erfinden.
Anpassungen (z.B. andere pnpm-Version, zusätzliche Steps) sind erlaubt, die Grundstruktur nicht.

| Datei | Verwendung |
|---|---|
| `static-checks.yml` | Pflicht-Checks auf PRs und main-Pushes |
| `deploy.yml` | Build + Deploy für Single-Repo-Apps (Code und Infra im selben Repo) |
| `deploy-subdir.yml` | Build + Deploy für Apps in einem Unterverzeichnis; ArgoCD-Values in einem anderen Repo |
| `classify-pr.yml` | Auto-Labels via `actions/labeler` + destruktive-Migration-Erkennung |
| `ai-pr-review.yml` | AI-Code-Review via GitHub Models (GPT-4o-mini) — System-Prompt anpassen |
| `vidis-compliance-pr.yml` | VIDIS-Kriterien-Check auf Diff-Basis (GPT-4o) — nur für VIDIS-pflichtige Projekte |
| `claude-agent.yml` | Interaktiver Claude-Agent auf `@claude`-Mentions — `ANTHROPIC_API_KEY` erforderlich |
| `task-to-issue.yml` | **Empfohlen:** Neue Spec-Datei → GitHub Issue mit Label `copilot-implement` — kein ANTHROPIC_API_KEY |
| `assign-copilot.yml` | **Empfohlen:** Weist Copilot zu wenn Label `copilot-implement` gesetzt wird — kein ANTHROPIC_API_KEY |
| `AGENTS.md.template` | Anweisungsdatei für den GitHub Copilot Coding Agent — anpassen und als `AGENTS.md` ablegen |
| `task-auto-implement.yml` | Claude Code Agent: neue Task-Datei → Issue erstellen + Implementierung automatisch starten — `ANTHROPIC_API_KEY` erforderlich |
| `approve-spec.yml` | UI-Aktivierung: Status-Änderung in Spec-Dateien via `workflow_dispatch` + History-Eintrag |
