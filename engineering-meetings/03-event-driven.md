# Anlassbezogene Meetings

Diese Meetings werden nicht geplant, sondern durch konkrete Ereignisse ausgelöst. Kein Auslöser — kein Meeting.

---

## Requirements Workshop

**Auslöser:** Neuer Epic soll in den nächsten Sprint oder in die Architektur-Phase  
**Dauer:** 2–3 h (kann auf zwei kürzere Sessions aufgeteilt werden)  
**Teilnehmer:** Internes Team (externe Devs nur auf explizite Einladung für technisches Machbarkeits-Feedback)

**Vorbereitung:**
- Interner Fachverantwortlicher bereitet Rohstoff vor: Ziel, betroffene Nutzer, grober Ablauf, bekannte Constraints
- Claude-Session vor dem Meeting: Rohstoff zu einem Epic-Entwurf strukturieren, Lücken identifizieren

**Ablauf:**
```
1. Ziel und Kontext des Epics klären                                 (20 min)
2. Claude-generierten Epic-Entwurf reviewen und anpassen             (60 min)
   - User Stories durchgehen
   - Akzeptanzkriterien schärfen
   - Offene Fragen schließen
3. NFRs für den Epic-Scope definieren                                (30 min)
4. Abhängigkeiten zu anderen Epics / Systemen identifizieren         (20 min)
5. Spec-Doc committen (oder als Follow-up-Aufgabe vergeben)          (10 min)
```

**Output:** Epic mit vollständigen User Stories und Akzeptanzkriterien als PR in `docs/specs/`. Kein Merge ohne Review durch den Fachverantwortlichen.

---

## ADR Decision Session

**Auslöser:** Eine Architekturentscheidung kann nicht async im PR-Kommentar getroffen werden — zu viel Kontext, zu viele Trade-offs, oder Auswirkung auf mehrere Produkte (→ dann Architecture Board)  
**Dauer:** 60 min  
**Teilnehmer:** Internes Team (die Entscheider), keine externen Devs

**Vorbereitung (Pflicht):**
- ADR-Entwurf liegt als PR-Draft im `docs/adr/` (projektspezifisch) oder `architecture-decisions/` (übergreifend) vor
- Alle Teilnehmer haben den Entwurf gelesen
- Alternativen sind im ADR-Entwurf bereits dokumentiert

**Ablauf:**
```
1. Kontext kurz rekapitulieren — nicht neu erarbeiten                (10 min)
2. Trade-offs der Optionen durchsprechen                             (30 min)
3. Entscheidung treffen und im ADR festhalten                        (10 min)
4. Konsequenzen und nächste Schritte klären                          (10 min)
```

**Output:** ADR wird im Meeting final geschrieben (nicht danach), PR-Draft wird zum Review freigegeben, Merge noch am selben Tag.

---

## Prod Release Approval

**Auslöser:** CI ist grün, Staging-Akzeptanztest ist bestanden, Release soll in Prod  
**Dauer:** 15–30 min  
**Teilnehmer:** Interner Maintainer (1–2 Personen reichen)

Kein großes Meeting — kurzes, strukturiertes Checkpoint-Gespräch oder Slack-Huddle.

**Checkliste vor Freigabe:**
```
- [ ] CI auf main: grün
- [ ] Playwright E2E-Tests: grün
- [ ] Staging-Akzeptanztest durch internen Tester: bestanden
- [ ] Keine offenen kritischen Bugs für diesen Release
- [ ] DB-Migrationen (falls vorhanden): Expand-Contract-Pattern eingehalten
- [ ] Rollback-Plan bekannt (git revert + ArgoCD-Sync)
- [ ] Deployment-Zeitfenster sinnvoll (kein Freitag 17 Uhr)
```

**Output:** Prod Approval in GitHub Environments erteilt → ArgoCD/Flux synct automatisch.

---

## Post-Mortem

**Auslöser:** Incident Severity 1 oder 2 (siehe `09-incident-management.md`), spätestens 48h nach Incident-Close  
**Dauer:** 60 min  
**Teilnehmer:** Internes Team + externe Devs, falls am Incident beteiligt  
**Moderation:** Nicht die Person, die den Incident verursacht hat

**Grundsatz: Blameless.** Es gibt keine Schuldfragen. Es gibt Systemfehler und Prozesslücken.

**Ablauf:**
```
1. Timeline rekonstruieren (gemeinsam, nicht vorher allein)          (20 min)
   - Was ist wann passiert? Was wurde wann erkannt?
2. Ursachenanalyse (5-Why oder Fishbone)                             (20 min)
   - Symptom vs. Ursache vs. Grundursache unterscheiden
3. Maßnahmen ableiten                                                (15 min)
   - Kurzfristig (diese Woche): Hotfix, Config-Änderung
   - Mittelfristig (nächster Sprint): Monitoring, Tests, Prozess
4. Owner und Deadlines für jede Maßnahme festlegen                   (5 min)
```

**Output:** Post-Mortem-Dokument als PR in `docs/runbooks/postmortems/YYYY-MM-DD-{titel}.md`, gemergt vor nächstem Sprint Planning. Maßnahmen als Tickets im Backlog mit Priorität.

---

## Onboarding externe Devs

**Auslöser:** Neuer externer Dev oder neue Agentur startet  
**Dauer:** 90 min  
**Teilnehmer:** Interner Tech Lead + neuer externer Dev  
**Voraussetzung:** Zugang-Checkliste aus `06-external-devs.md` ist bereits abgearbeitet

**Ablauf:**
```
1. Prozess und Prinzipien erklären                                   (20 min)
   - GitOps, Branch-Strategie, PR-Regeln
   - AI-Nutzungspflicht (Claude Code / Cursor)
   - Was externe Devs entscheiden dürfen (nichts Architekturelles)
2. Repos und Struktur walkthrough                                    (30 min)
   - App-Repo, Config-Repo (nur lesen), architecture-decisions
   - docs/specs/, docs/adr/ — wie man sie liest
3. Erster kleiner Testlauf                                           (30 min)
   - Branch erstellen, kleinen Fix oder Stub committen, PR öffnen
   - PR-Template ausfüllen, CI beobachten
4. Offene Fragen                                                     (10 min)
```

**Output:** Externer Dev hat seinen ersten PR geöffnet (wird nicht gemergt — nur als Verifikation, dass der Prozess funktioniert). Interne Checkliste in `06-external-devs.md` abgehakt.
