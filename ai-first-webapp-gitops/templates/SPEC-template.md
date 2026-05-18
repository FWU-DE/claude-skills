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

### <Flow 2: Name>

…

## Berechtigungen & Rollen

| Rolle | Kann | Kann nicht |
|---|---|---|
| <Rolle 1> | <Aktion A, Aktion B> | <Aktion C> |
| <Rolle 2> | <Aktion C> | <Aktion A> |

## Fehlerfälle & Edge Cases

- **<Fehlerfall>:** <Wie verhält sich das System?>
- **<Edge Case>:** <Wie wird er behandelt?>

## Architecture Decision

<Nur wenn es eine nicht-triviale Entscheidung gab — z.B. Bibliothekswahl, Datenhaltung, API-Design.
Kein ADR für Standard-Implementierungen.>

**Entscheidung:** <Was wurde entschieden>
**Begründung:** <Warum>
**Alternativen verworfen:** <Was wurde verworfen und warum>
**Übergreifendes ADR:** <Link wenn relevant: org/architecture-decisions/ADR-xxx>

## Diagramme

```mermaid
<Diagramm>
```

## Operations

<Runbook-Inhalte, falls für diese Domain relevant: Restart-Prozeduren, Known Issues,
Monitoring-Signale, Troubleshooting-Schritte.>
