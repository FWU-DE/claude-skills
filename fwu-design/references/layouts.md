# FWU-Template — Layout-Referenz

Das mitgelieferte Template `assets/template.pptx` enthält **8 Slide Masters** mit insgesamt **20 Layouts**. Master 0 enthält die generischen Layouts (Titel, Trenner, Inhalt, Abschluss). Master 1–7 enthalten je ein produktspezifisches Layout.

Folienformat: **13.33" × 7.5"** (16:9 Widescreen).

Schrift: **Rethink Sans** als Major und Minor Font im Theme.

## Master 0 — Generische Layouts

Adressierung: `prs.slide_layouts[i]`

### `[0]` Titelfolie orange — Cover (vollflächig orange)

| idx | Typ | Inhalt | Position (Inch) | Größe |
|---|---|---|---|---|
| 11 | BODY | Optionale Overhead-Zeile (1-zeilig) | 3.05, 2.82 | 5.22 × 0.40 |
| 12 | BODY | Haupttitel (max. 3 Zeilen) | 3.05, 3.40 | 7.72 × 2.19 |
| — | (Datumsfeld) | Aktuelles Datum (Auto-Update) | 11.53, 7.04 | 1.37 × 0.18 |

Ausstattung vom Master: Logo "FWU"-Lampe oben rechts, "Das Medieninstitut der Länder"-Text oben links, "75 JAHRE FWU"-Badge unten links, vollflächiger Orange-Hintergrund `#FE7235`.

**Typische Verwendung:** Deckblatt eines Statusberichts oder einer Hauptpräsentation.

---

### `[1]` Titelfolie nude — Cover/Sub-Brand-Trenner (Peach-Hintergrund)

Identisches Placeholder-Set wie Layout 0, aber Peach-Hintergrund (`#FEF3E9`/`#FFDCBD`) und Orange-Titeltext.

**Typische Verwendung im Original:** Sub-Brand-Trenner vor "telli", "Programmpläne" o.ä. — wird häufiger als Trenner als wie als Cover genutzt.

---

### `[2]` Kapiteltrennseite — Vollorange Trenner mit großer Kapitelnummer

| idx | Inhalt | Position |
|---|---|---|
| 20 | Kapitelnummer ("01") | 0.76, 0.61 |
| 12 | Kapiteltitel (groß, mehrzeilig möglich) | 0.76, 4.61 |
| 11 | Beschreibungstext rechts daneben | 4.96, 4.22 |

---

### `[3]` Kapiteltrennseite mit Bild

Wie `[2]`, plus PICTURE-Platzhalter `idx=21` für ein Hintergrund-/Akzentbild.

### `[4]` Kapiteltrennseite mit Bild nude

Peach-Variante von `[3]`.

---

### `[5]` Inhaltsverzeichnis

Tabellarisches Inhaltsverzeichnis mit bis zu 6 Zeilen.

| idx | Inhalt |
|---|---|
| 0 | Titel ("Inhaltsverzeichnis") |
| 22–27 | Linke Spalte (Kapiteltitel) |
| 28–33 | Rechte Spalte (Beschreibung/Foliennummer) |
| 21 | Kapiteltext oben |

---

### `[6]` Text Headline und Quellenangabe

Standard-Inhaltsfolie **mit drei Quellen-Boxen** rechts. Die Quellen sind im Layout als Textboxen mit Lorem-ipsum-Inhalt hinterlegt — **wenn nicht überschrieben, erscheint sichtbares Lorem ipsum auf der Folie.**

| idx | Inhalt | Position |
|---|---|---|
| 0 | Titel | (Master) |
| 11 | Footer ("Stg AIS, 20.2") | (Master) |
| 12 | Body (links) | 2.24, 1.91, 5.75 × 1.99 |
| 20 | Kapitelnummer ("01") | 0.19, 0.26 |
| 21 | Kapiteltext | 0.24, 1.06 |

⚠️ **Quellen-Boxen sind keine Platzhalter.** Sie müssen entweder:
- mit `add_textbox` an Position (11.63, 3.09 / 4.16 / 5.23) überlagert werden, oder
- per XML-Manipulation in der Slide-XML geändert werden.

**Empfehlung:** Wenn keine Quellen gebraucht werden, stattdessen Layout `[7]` benutzen.

---

### `[7]` Headline und Text oder Medien 2 — **Standard für Inhaltsfolien**

| idx | Inhalt | Position |
|---|---|---|
| 0 | Titel | (Master) |
| 11 | Footer | (Master) |
| 22 | OBJECT-Container (Text/Tabelle/Bild) | 2.24, 1.94, 7.13 × 4.52 |
| 20 | Kapitelnummer | 0.19, 0.26 |
| 21 | Kapiteltext | 0.24, 1.06 |

`idx=22` ist ein OBJECT-Platzhalter — kann reinen Text aufnehmen (`ph.text = "..."`), oder per `placeholder.insert_table()` / `insert_picture()` in Tabelle/Bild umgewandelt werden.

---

### `[8]` Textseite mit plakativem Fließtext

Wie `[7]`, aber mit groß gesetztem, prominenten Fließtext-Platzhalter `idx=12`.

---

### `[9]` Textseite Zweispaltig

| idx | Inhalt |
|---|---|
| 0 | Titel |
| 12 | Linke Spalte |
| 13 | Rechte Spalte |
| 20 | Kapitelnummer |
| 21 | Kapiteltext |

---

### `[10]` Text und Galerie

Bis zu 6 Bildkacheln (`idx=22`–`27`) plus Begleittext.

---

### `[11]` Benutzerdefiniertes Layout

Bild oben (`idx=12`, PICTURE), Text darunter (`idx=13`). Frei verwendbar.

---

### `[12]` Abschlussfolie — "Vielen Dank"

| idx | Inhalt |
|---|---|
| 12 | Schlusstitel ("Vielen Dank") |
| 13 | Untertitel ("Fragen?") |

Adresse + `fwu.de` rechts unten kommt vom Master und ist statisch eingebettet.

---

## Master 1–7 — Produktspezifische Layouts

Adressierung: `prs.slide_masters[N].slide_layouts[0]`

| Master | Layout-Name | Verwendung |
|---|---|---|
| 1 | Bildseite mit Textbox | Vollbild-Folie mit Text-Overlay |
| 2 | eduCheck | eduCheck-spezifisches Branding |
| 3 | VIDIS | VIDIS-spezifisches Branding |
| 4 | AIS | AIS-spezifisches Branding |
| 5 | HubbS | HubbS-spezifisches Branding |
| 6 | SODIX | SODIX-spezifisches Branding |
| 7 | MEM | MEM-spezifisches Branding |

Diese Layouts haben jeweils ihren eigenen Slide Master mit produktspezifischer Farbgebung. Wenn ein Deck mehrheitlich z.B. AIS-Inhalte enthält, lohnt sich die Verwendung des AIS-Masters. Für übergreifende Inhalte (wie das Statusbericht-Original) bleibt Master 0 die richtige Wahl.

---

## Theme-Farben (für eigene Shapes)

| Token | Hex | Verwendung |
|---|---|---|
| Accent 1 (Primär) | `#FE7235` | Orange — Headlines, Akzente, Status-OK |
| Background 2 | `#FEF3E9` | Peach hell — Card-Hintergrund |
| Akzent kräftig | `#FFDCBD` | Peach kräftig — Card-Header, Badges |
| Magenta | `#96375C` | Sekundär-Akzent |
| Magenta hell | `#ECB9CE` | Magenta-Hintergrund |
| Gelb 1 | `#F7B335` | Status-Warnung |
| Gelb 2 | `#FBD022` | Highlights |

## Stat-Callout Schriftgrößen — Daumenregel

Gilt für Cards ≤ 3.5" Breite (typische Statistik-Kachel im 3er-Grid). Schrift: **Rethink Sans Bold**.

| Zahlenlänge | Beispiel | Max. Schriftgröße |
|---|---|---|
| 2-stellig | "60" | 52 pt+ |
| 5-stellig | "36.831" | 42 pt |
| 6–7-stellig | "918.328" | **38 pt** |

Bei breiteren Cards (> 5") kann die Grenze 2–4 pt höher liegen. **Bei 6+ Ziffern immer mit 38 pt beginnen.** Die `stat_callout()`-Funktion in `scripts/helpers.py` wendet diese Regel automatisch an.

---

## Slide-Master-Bestandteile (vom Master geerbt — nicht manuell hinzufügen)

- FWU-Logo oben rechts (Lampe im Kreis)
- "Das Medieninstitut der Länder"-Text oben links (auf Titelfolien)
- "75 JAHRE FWU"-Badge unten links (auf Titelfolien)
- Foliennummer unten rechts (auf Inhaltsfolien)
- Footer-Pille unten rechts mit Statusbericht-Untertitel
- Punktlinien-Raster im Hintergrund
