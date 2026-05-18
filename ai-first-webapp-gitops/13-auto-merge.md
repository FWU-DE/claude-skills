# Auto-Merge für sichere PRs

Dependency-Updates und Docs-PRs sollen nicht manuell reviewed werden müssen. Dieses Dokument beschreibt das Pattern für Renovate-basiertes Auto-Merge.

## Konzept

GitHub Rulesets können nicht nach PR-Inhaltstyp differenzieren — die Lösung ist zweigeteilt:

| PR-Typ | Strategie |
|---|---|
| Minor/Patch-Dependency-Updates | Renovate bündelt + auto-mergt via Bypass Actor |
| Major-Dependency-Updates | Separater PR, Label `dependencies:major`, manuelles Review |
| Docs-only | Label `docs-only` via labeler, schnelles Review erkennbar |
| Feature/Fix/Infra | Standard: 1 Approval required |

## Renovate-Setup

### 1. Renovate GitHub App installieren

Renovate muss auf der GitHub Organisation installiert sein: https://github.com/apps/renovate

Ohne Installation ist kein Bypass Actor im Ruleset möglich.

### 2. `renovate.json` im Projekt-Root

```json
{
  "$schema": "https://docs.renovatebot.com/renovate-schema.json",
  "extends": ["config:base"],
  "schedule": ["every weekend"],
  "packageRules": [
    {
      "matchUpdateTypes": ["minor", "patch"],
      "groupName": "minor & patch updates",
      "automerge": true
    },
    {
      "matchUpdateTypes": ["major"],
      "automerge": false,
      "labels": ["dependencies:major"]
    }
  ]
}
```

- `schedule`: Renovate öffnet gebündelte PRs nur am Wochenende → kein täglicher Interrupt
- `groupName`: Alle minor/patch in einem PR statt vieler einzelner
- `automerge: true`: Renovate merged selbst sobald CI grün

### 3. Bypass Actor im Ruleset setzen

Renovate benötigt Bypass-Rechte auf die `pull_request`-Regel, sonst blockiert das required-approval-Requirement das Auto-Merge.

**Voraussetzung:** Renovate App ID (Standard: `2740`) via `gh api /apps/renovate | jq .id` prüfen.

```bash
# Bestehende Ruleset-ID ermitteln
gh api repos/ORG/REPO/rulesets | jq '[.[] | {id, name}]'

# Bypass Actor hinzufügen (PUT ersetzt komplettes Ruleset)
gh api repos/ORG/REPO/rulesets/RULESET_ID \
  --method PUT \
  --input - <<'EOF'
{
  "name": "Protect main",
  "target": "branch",
  "enforcement": "active",
  "bypass_actors": [
    {
      "actor_id": 2740,
      "actor_type": "Integration",
      "bypass_mode": "always"
    }
  ],
  "conditions": {
    "ref_name": { "include": ["refs/heads/main"], "exclude": [] }
  },
  "rules": [
    {
      "type": "pull_request",
      "parameters": {
        "required_approving_review_count": 1,
        "dismiss_stale_reviews_on_push": true,
        "require_code_owner_review": false,
        "require_last_push_approval": false,
        "required_review_thread_resolution": false
      }
    },
    {
      "type": "required_status_checks",
      "parameters": {
        "required_status_checks": [{ "context": "checks" }],
        "strict_required_status_checks_policy": false
      }
    },
    { "type": "deletion" },
    { "type": "non_fast_forward" }
  ]
}
EOF
```

**Fehler `Actor must be part of the owner organization`:** Renovate ist noch nicht in der Org installiert — erst installieren, dann erneut versuchen.

## Docs-Only PRs (ohne PAT)

`GITHUB_TOKEN` kann keine PRs approven — für echtes Auto-Merge von Docs-PRs wäre ein PAT nötig. Pragmatische Alternative: Label `docs-only` via `labeler.yml` signalisiert dem Reviewer sofort geringen Aufwand.

```yaml
# .github/labeler.yml
docs-only:
  - docs/**
  - '**/*.md'
  - .github/PULL_REQUEST_TEMPLATE.md
```

Sobald ein PAT verfügbar ist, kann `hmarr/auto-approve-action` für `docs-only`-gelabelte PRs ergänzt werden.

## Warum nicht GITHUB_TOKEN für Auto-Approve?

GitHub blockiert `GITHUB_TOKEN` absichtlich am Self-Approval, um zu verhindern dass CI-Bots ihren eigenen Code in protected Branches pushen. Optionen ohne PAT:
- Renovate Bypass Actor (empfohlen für Dep-Updates)
- GitHub Environments mit `required_reviewers: []` für spezifische Workflows (nur für deployment gates, nicht PR-Approvals)
