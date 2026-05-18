# Architecture Board

## Zweck

Das Architecture Board ist das produktübergreifende Governance-Gremium. Es verantwortet die zentrale Architekturvorgabe: übergreifende ADRs, Tech Radar und Projekt-Template. Entscheidungen des Boards sind verbindlich für alle Produkte.

Kein Produkt-Team entscheidet allein über Dinge, die andere Teams betreffen — das geht durch das Board.

---

## Zusammensetzung

| Rolle | Teilnahme |
|---|---|
| Architektur-Lead (intern) | Pflicht, Moderation |
| Tech Lead pro Produkt | Pflicht |
| Externe Devs | Nicht eingeladen |

Kleine Teams (< 3 Produkte): Board kann identisch mit dem internen Team sein.

---

## Wiederkehrende Formate

### Monatliches Board-Meeting

**Rhythmus:** Monatlich, fester Termin  
**Dauer:** 60–90 min  
**Vorbereitung:** Jeder Tech Lead bringt offene Architektur-Fragen aus seinem Produkt mit — mindestens 48h vorher als Issue im `architecture-decisions`-Repo eintragen.

**Agenda-Struktur:**
```
1. Offene ADR-Entwürfe reviewen und entscheiden       (30 min)
2. Produktübergreifende Probleme und Inkonsistenzen    (20 min)
3. Template-Updates besprechen                         (15 min)
4. Parking Lot / Sonstiges                             (10 min)
```

**Output:** Jede Entscheidung landet als Commit im `architecture-decisions`-Repo noch am selben Tag. Kein "wir schauen das nochmal an" ohne konkreten Zeitpunkt.

---

### Quartalsweiser Tech Radar Review

**Rhythmus:** Quartalsweise (im ersten Board-Meeting des Quartals)  
**Dauer:** +60 min auf das reguläre Board-Meeting  
**Vorbereitung:** Jeder Tech Lead prüft im Vorfeld, welche Technologien in seinem Produkt vom aktuellen Radar abweichen oder Kandidaten für Ringwechsel sind.

**Agenda-Ergänzung:**
```
5. Tech Radar Review                                   (60 min)
   - Neue Technologien auf Assess/Trial setzen
   - Adopt-Kandidaten bestätigen
   - Hold-Kandidaten identifizieren und begründen
   - Template auf neuen Radar-Stand bringen (als Follow-up-PR)
```

**Output:** Aktualisiertes `tech-radar.md` im `architecture-decisions`-Repo als PR, reviewed und gemergt bis zum nächsten Board-Meeting.

---

## Eskalationspfad

Ein produktspezifischer ADR-Entwurf **muss** zum Board, wenn:

- Er einer bestehenden übergreifenden Entscheidung widerspricht
- Er eine Technologie einführt, die nicht im Tech Radar steht
- Er Auswirkungen auf andere Produkte hat (geteilte Services, Datenbanken, Auth)

In diesen Fällen wird das Board-Meeting **nicht** abgewartet — ein außerordentliches kurzes Board-Sync (30 min) wird angesetzt.

---

## Entscheidungsprotokoll

Jede Board-Entscheidung wird als ADR oder als Update eines bestehenden ADRs committed. Format:

```markdown
## Board-Entscheidung {Datum}

**Anwesend:** {Namen}  
**Entscheidung:** {Was wurde entschieden}  
**Begründung:** {Warum}  
**Betroffene Produkte:** {Liste}  
**Nächste Schritte:** {Wer macht was bis wann}
```

Kein separates Meeting-Protokoll — die Entscheidung ist der Commit.
