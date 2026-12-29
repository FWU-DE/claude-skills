# FWU Claude Skills

Claude Code Skills für das FWU (Medieninstitut der Länder) und seine Bildungsprodukte.

## Installation

In der **PAI Pulse App**: Skills → Repos → "+ Add Repo", dann:
- **Owner:** `FWU-DE`
- **Repo:** `claude-skills`
- **Branch:** `main`

Oder manuell: Skill-Ordner nach `~/.claude/skills/<name>/` kopieren.

## Skills

| Skill | Beschreibung | Version |
|-------|-------------|---------|
| [`bmi-reporting-decks`](bmi-reporting-decks/) | BMI-Reporting-Daten → FWU Slidedecks via MCP | 1.0.0 |
| [`vidis-check`](vidis-check/) | VIDIS Prüfkriterien V0.2 Compliance-Check | 0.1.0 |
| [`engineering-meetings`](engineering-meetings/) | Meeting-Struktur und Kadenz für Engineering-Teams | 1.0.0 |
| [`ai-first-webapp-gitops`](ai-first-webapp-gitops/) | Entwicklungs- und Betriebsprozess für KI-first Web-Apps | 1.0.0 |
| [`app-changelog`](app-changelog/) | CHANGELOG.md im Keep-a-Changelog-Format pflegen | 0.1.0 |

### FWU-Folien und `fwu-design`

Der Skill `fwu-design` und die PowerPoint-Vorlagen werden nur noch im internen Repository [`FWU-DE/skills`](https://github.com/FWU-DE/skills) gepflegt (Zugriff nur für FWU-Mitglieder). `bmi-reporting-decks` setzt diesen Skill voraus.

## Aufbau eines Skills

Jeder Skill-Ordner enthält mindestens:
- `SKILL.md` — Anweisungen + YAML-Frontmatter (`name`, `description`) für Claude Code Auto-Aktivierung
- Optionale Ressourcen (Templates, Scripts, Referenzdokumente)

## registry.json

Die Datei [`registry.json`](registry.json) im Repo-Root listet alle verfügbaren Skills im Format, das der **PAI Pulse Skill Manager** erwartet. Nach jedem Release aktualisieren.

## Lizenz

© FWU — Medieninstitut der Länder. Skills und Templates sind für den internen FWU-Gebrauch und für Partner bestimmt.
