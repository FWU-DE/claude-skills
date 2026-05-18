---
name: Skills Repo als Single Source of Truth für Workflows
description: Der FWU-DE/skills-Repo ist die SSOT für alle GitHub Actions Workflow-Templates und CI/CD-Muster — neue Projekte kopieren von dort
type: feedback
---

Skills-Repo ist SSOT für alle Workflows und CI/CD-Muster. Neue Patterns, Workflows oder Pipeline-Änderungen immer zuerst in `FWU-DE/skills` dokumentieren und von dort in Projekte übernehmen.

**Why:** Konsistenz über alle FWU-Projekte, einfaches Onboarding, kein Drift zwischen Repos.

**How to apply:** Wenn ein neues Workflow-Pattern oder eine CI/CD-Änderung implementiert wird, immer parallel `FWU-DE/skills` aktualisieren — typischerweise in `ai-first-webapp-gitops/05-gitops.md` oder einem passenden Skill-File.
