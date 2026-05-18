# GitHub AI Features in CI/CD

Dieses Dokument beschreibt, wann und wie GitHub-eigene KI-Features in FWU-Projekten eingesetzt werden.

## Kernentscheidung: Welches AI-Tool für welchen Kontext

| Kontext | Tooling |
|---|---|
| App-Runtime (user-facing, latenz-sensitiv, domänenspezifisch) | Anthropic SDK (`@anthropic-ai/sdk`) — bleibt ausschließlich App-Runtime |
| CI/CD-Automation (PR-Review, Compliance-Checks) | GitHub Models — `GITHUB_TOKEN` ist in jedem Workflow vorhanden, kein separates Secret |
| **Automatische Spec-Implementierung** | **GitHub Copilot Coding Agent** — kein ANTHROPIC_API_KEY, GitHub-native |

## GitHub Copilot Coding Agent (Spec-Implementierung)

Der GitHub Copilot Coding Agent implementiert Tickets aus `docs/tasks/todo/` eigenständig und öffnet einen Draft-PR.

### Wie es funktioniert

```
task/-PR merge → docs/tasks/todo/{slug}.md auf main
    ↓ task-to-issue.yml
GitHub Issue erstellt (Spec-Inhalt als Body, Label: copilot-implement)
    ↓ assign-copilot.yml
Copilot wird dem Issue zugewiesen
    ↓ GitHub Copilot Coding Agent
Branch req/{slug} erstellt, Implementierung, Draft-PR
```

### Konfigurationsdateien

| Datei | Zweck |
|---|---|
| `AGENTS.md` (Repo-Root) | Anweisungen für Copilot: Branch-Naming, Commit-Konvention, Pflichten, Verbote |
| `.github/workflows/task-to-issue.yml` | Spec-Datei → GitHub Issue Bridge |
| `.github/workflows/assign-copilot.yml` | Auto-Assign Copilot bei Label `copilot-implement` |

### Einmalige Einrichtung

1. Templates in `.github/workflows/` kopieren (aus `skills/ai-first-webapp-gitops/templates/`)
2. `AGENTS.md` aus Template anpassen und im Repo-Root ablegen
3. Label `copilot-implement` im Repo anlegen: GitHub → Settings → Labels → New label

### Kein zusätzliches Secret erforderlich

Beide Workflows nutzen ausschließlich `GITHUB_TOKEN` — kein `ANTHROPIC_API_KEY`, keine Kosten pro CI-Push.

### Voraussetzung

GitHub Copilot Coding Agent ist ein GitHub-Feature, das über GitHub Copilot Business/Enterprise aktiviert wird. Ohne aktive Copilot-Lizenz funktioniert die Zuweisung nicht.

---

**Warum nicht Anthropic API in CI?**
- `ANTHROPIC_API_KEY` als CI-Secret: erhöht die Secret-Exposure-Fläche
- Kosten per-PR-push akkumulieren bei aktivem Development schnell
- `GITHUB_TOKEN` ist native, kostenlos im Rate-Limit-Rahmen, und wird automatisch rotiert

## GitHub Models Inference-Endpunkt

```
POST https://models.inference.ai.azure.com/chat/completions
Authorization: Bearer $GITHUB_TOKEN
Content-Type: application/json
```

OpenAI-kompatibles API-Format. Kein zusätzliches Secret nötig.

### Verfügbare Modelle

| Modell | Einsatz |
|---|---|
| `gpt-4o-mini` | PR-Review, einfache Code-Analyse — schnell, rate-limit-freundlich, 128k Context |
| `gpt-4o` | Komplexes Reasoning (VIDIS-Compliance, Security-Analyse) — höhere Qualität, langsamer |

**Faustregel:** `gpt-4o-mini` für alles was auf einem Diff läuft. `gpt-4o` wenn Domänenwissen oder mehrstufiges Reasoning nötig ist.

## Rate Limits

- GitHub Models hat eigene Rate Limits (Requests/Minute, Tokens/Tag)
- Workflows mit `paths:` Filter triggern nur bei relevanten Änderungen — minimiert unnötige API-Calls
- Für den Notfall: Workflow `if:` Condition oder `workflow_dispatch` als Fallback

## Idempotentes Kommentar-Muster

Bot-Kommentare sollen bei erneutem Push aktualisiert werden, nicht angehäuft. Muster:

```bash
MARKER="<!-- bot-name -->"
# Alten Kommentar finden
EXISTING_ID=$(gh api "repos/$REPO/issues/$PR/comments" \
  --jq ".[] | select(.body | startswith(\"$MARKER\")) | .id" | head -1)
# Löschen falls vorhanden
[ -n "$EXISTING_ID" ] && gh api -X DELETE "repos/$REPO/issues/comments/$EXISTING_ID"
# Neuen Kommentar posten
gh pr comment "$PR" --body "$MARKER\n$CONTENT"
```

## Template: AI PR Review Workflow

Generischer Workflow für FWU-Projekte:

```yaml
name: AI PR Review
on:
  pull_request:
    branches: [main]
    types: [opened, synchronize, reopened, ready_for_review]
permissions:
  contents: read
  pull-requests: write
jobs:
  review:
    if: github.event.pull_request.draft == false
    runs-on: ubuntu-latest
    timeout-minutes: 5
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0
      - name: Get PR diff
        id: diff
        env:
          GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
        run: |
          DIFF=$(gh pr diff ${{ github.event.pull_request.number }} --patch | head -c 12000)
          { echo "diff<<DIFF_EOF"; echo "$DIFF"; echo "DIFF_EOF"; } >> $GITHUB_OUTPUT
      - name: Call GitHub Models
        id: review
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
        run: |
          PAYLOAD=$(jq -n \
            --arg system "[PROJEKT-SPEZIFISCHER SYSTEM-PROMPT]" \
            --arg user "Review diesen Diff:\n\`\`\`diff\n${{ steps.diff.outputs.diff }}\n\`\`\`" \
            '{"model":"gpt-4o-mini","messages":[{"role":"system","content":$system},{"role":"user","content":$user}],"max_tokens":1024,"temperature":0.2}')
          RESPONSE=$(curl -s -X POST "https://models.inference.ai.azure.com/chat/completions" \
            -H "Content-Type: application/json" -H "Authorization: Bearer $GITHUB_TOKEN" -d "$PAYLOAD")
          { echo "text<<EOF"; echo "$RESPONSE" | jq -r '.choices[0].message.content'; echo "EOF"; } >> $GITHUB_OUTPUT
      - name: Post comment
        env:
          GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
        run: |
          # [Idempotentes Kommentar-Muster von oben]
```

## Template: VIDIS Compliance Workflow

Für FWU-Projekte mit VIDIS-Relevanz. Trigger auf `src/**` und `package.json` Änderungen.
System-Prompt basiert auf den Code-detektierbaren Kriterien aus `skills/vidis-check/SKILL.md`.
Modell: `gpt-4o` (VIDIS-Kriterien-Mapping erfordert mehr Reasoning).

Referenz-Implementierung: `medienanbieter-portal/.github/workflows/vidis-compliance-pr.yml`

## Nicht-blockende CI-Konvention

Alle AI-Review-Workflows müssen mit `exit 0` enden — sie sind informativ, kein CI-Gate.
`continue-on-error: true` oder explizites `exit 0` am Ende der Steps.

## Was NICHT zu tun

- `ANTHROPIC_API_KEY` in GitHub Actions Secrets für CI-Workflows
- `@anthropic-ai/sdk` in Workflow-Bash-Scripts
- CI auf AI-Kommentar-Inhalt blockieren (false positives würden Deployments stoppen)
- GitHub Models für user-facing Features mit Latenz-/Qualitätsanforderungen
