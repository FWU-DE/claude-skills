# Engineering Meeting-Struktur — Überblick

## Meeting-Landschaft

```
PRODUKTÜBERGREIFEND
┌─────────────────────────────────────────────────────────────┐
│  Architecture Board (monatlich)                             │
│  Tech Radar Review (quartalsweise)                          │
└─────────────────────────────────────────────────────────────┘

PRO PRODUKT / TEAM — WIEDERKEHREND
┌──────────────┐  ┌──────────────┐  ┌─────────────┐  ┌──────────────┐
│ Sprint       │  │ Daily        │  │ Sprint      │  │ Retro        │
│ Planning     │  │ Standup      │  │ Review      │  │              │
│ (2-wöchentl.)│  │ (täglich)    │  │ (2-wöchentl)│  │ (2-wöchentl.)│
└──────────────┘  └──────────────┘  └─────────────┘  └──────────────┘

ANLASSBEZOGEN (pro Produkt)
┌──────────────────┐  ┌──────────────────┐  ┌───────────────┐
│ Requirements     │  │ ADR Decision     │  │ Onboarding    │
│ Workshop         │  │ Session          │  │ externe Devs  │
└──────────────────┘  └──────────────────┘  └───────────────┘
┌──────────────────┐  ┌──────────────────┐
│ Prod Release     │  │ Post-Mortem      │
│ Approval         │  │                  │
└──────────────────┘  └──────────────────┘
```

---

## Prinzipien

**Async-first.** Alles, was als Kommentar im PR, als Slack-Nachricht oder als ADR geklärt werden kann, wird nicht zum Meeting. Meetings sind für Entscheidungen und Abstimmungen, die synchrone Anwesenheit tatsächlich brauchen.

**Kein Statusbericht.** Status lebt im Ticket-System und im PR. In Meetings wird entschieden, ungeblockt oder reviewed — nicht berichtet.

**Vorbereitung ist Pflicht.** Wer unvorbereitet kommt, verschwendet die Zeit aller anderen. Für jedes Meeting gibt es eine klare Erwartung, was Teilnehmer vorbereitet haben.

**Entscheidungen werden committed.** Ergebnisse von Architecture-Board-Meetings und ADR-Sessions landen als Commit im `architecture-decisions`-Repo — nicht als Confluence-Seite oder E-Mail.

**Externe Devs sind keine Meeting-Bürger erster Klasse.** Sie nehmen an Sprint-Ceremonies teil, nicht an Architektur- oder Governance-Meetings. Entscheidungen werden intern getroffen und dann kommuniziert.

---

## Was bewusst kein Meeting ist

| Thema | Stattdessen |
|---|---|
| PR-Review | Async im PR-Kommentar — kein Sync-Call |
| Deployment nach Staging | Vollautomatisch, kein Meeting |
| IaC-Änderungen | Normaler PR-Prozess |
| Projektspezifische ADRs | PR in `docs/adr/`, Review async |
| Bug-Triage (außer kritisch) | Issue im Tracker, Prio im nächsten Planning |
| "Kurzes Alignment" ohne Agenda | Slack-Nachricht oder kurze Spec-Doc |

---

## Zeitbudget-Richtwerte pro Sprint (2 Wochen)

| Meeting | Zeit |
|---|---|
| Sprint Planning | 90 min |
| Daily Standup (10 Tage) | 150 min (15 min × 10) |
| Sprint Review | 60 min |
| Retrospektive | 45 min |
| **Gesamt Ceremonies** | **~6 h** |

Architektur-Board und Tech Radar Review kommen quartalsweise/monatlich on top — verteilt über alle Produkte.
