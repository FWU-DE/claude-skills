# Sprint Ceremonies

Sprint-Länge: **2 Wochen**. Alle Ceremonies sind verpflichtend — keine optionalen Meetings.

---

## Sprint Planning

**Rhythmus:** Zu Beginn jedes Sprints  
**Dauer:** 90 min  
**Teilnehmer:** Internes Team + externe Devs  
**Vorbereitung:** Backlog ist priorisiert und Stories sind "ready" (Akzeptanzkriterien vollständig, keine offenen Klärungsfragen)

**Ablauf:**
```
1. Sprint-Ziel definieren — ein Satz, der den Sprint zusammenfasst   (10 min)
2. Stories aus Backlog ziehen und committen                          (50 min)
   - Nur Stories mit vollständigen Akzeptanzkriterien kommen rein
   - Externe Devs schätzen mit, entscheiden nicht über Prio
3. Abhängigkeiten und Risiken benennen                               (20 min)
4. Capacity-Check — Urlaub, Feiertage, andere Termine                (10 min)
```

**Output:** Sprint-Backlog committed (Tickets in "In Sprint" verschoben), Sprint-Ziel dokumentiert.

**Häufige Fehler:**
- Stories ohne fertige Akzeptanzkriterien in den Sprint ziehen — Abbruch, Story kommt zurück ins Backlog.
- Externe Devs schätzen Stories, die sie nicht implementieren werden — unnötig, weglassen.

---

## Daily Standup

**Rhythmus:** Täglich, gleiche Uhrzeit  
**Dauer:** 15 min — hart limitiert  
**Teilnehmer:** Internes Team + externe Devs  
**Format:** Jeder beantwortet drei Fragen:

1. Was habe ich seit gestern fertiggestellt?
2. Was mache ich heute?
3. Gibt es Blockaden?

**Regeln:**
- Kein Statusbericht an die Führung — das Daily ist für das Team.
- Probleme werden **benannt**, nicht gelöst. Lösung: separater Call nach dem Daily mit den Betroffenen.
- Wer keine Blockaden hat und im Plan ist: 30 Sekunden reichen.

**Was nicht ins Daily gehört:**
- Technische Diskussionen ("wie implementieren wir das genau?")
- Review-Feedback besprechen
- Architektur-Fragen

---

## Sprint Review

**Rhythmus:** Zum Ende jedes Sprints  
**Dauer:** 60 min  
**Teilnehmer:** Internes Team + externe Devs  

**Zweck:** Fertige Stories gegen Akzeptanzkriterien demonstrieren. Kein Slideshow-Meeting — es wird live in Staging gezeigt.

**Ablauf:**
```
1. Sprint-Ziel: erreicht oder nicht?                                 (5 min)
2. Demo jeder fertigen Story (live in Staging)                       (40 min)
   - Wer die Story implementiert hat, zeigt sie
   - Akzeptanzkriterien werden explizit abgehakt
   - Nicht fertige Stories kommen zurück ins Backlog — kein "90% fertig"
3. Backlog-Ausblick: Was kommt im nächsten Sprint?                   (10 min)
4. Offene Punkte und Feedback                                        (5 min)
```

**Definition von "fertig":** Eine Story gilt als fertig, wenn alle Akzeptanzkriterien in Staging demonstriert wurden. CI-grün und Code-merged ist Voraussetzung, keine Leistung.

---

## Retrospektive

**Rhythmus:** Zum Ende jedes Sprints, nach dem Review  
**Dauer:** 45 min  
**Teilnehmer:** Internes Team + externe Devs  
**Moderation:** Rotiert im Team

**Format (Start-Stop-Continue):**
```
1. Was sollten wir anfangen zu tun?          (10 min, stille Sammlung)
2. Was sollten wir aufhören zu tun?          (10 min, stille Sammlung)
3. Was sollten wir weiter so machen?         (5 min, stille Sammlung)
4. Themen gruppieren und 1–2 konkrete        (20 min)
   Maßnahmen für nächsten Sprint ableiten
```

**Output:** Maximal 2 Maßnahmen mit konkretem Owner und Zeitpunkt. Mehr als 2 werden nicht umgesetzt — Fokus ist wichtiger als Vollständigkeit.

Maßnahmen aus der letzten Retro werden zu Beginn kurz reviewed: umgesetzt oder nicht?
