# `bmi-reporting` MCP-Server — Tool-Referenz

Diese Referenz beschreibt die beiden Hauptwerkzeuge des `bmi-reporting`-MCP-Servers. Beide liefern Reporting-Daten zur VIDIS-/telli-Nutzung, typischerweise als Input für einen FWU-Statusbericht.

> ⚠️ **Wenn die Tools nicht verfügbar sind:** Der MCP-Server ist nicht verbunden. Claude Desktop neu starten, damit `get_kpi_summary` und `get_reporting_snapshot` in der Tool-Liste erscheinen.

## Gemeinsame Parameter (Pflicht)

Beide Tools haben dieselbe Pflicht-Parameter-Basis:

| Parameter | Typ | Format / Werte | Beschreibung |
|---|---|---|---|
| `startDate` | string | `YYYY-MM-DD` | Startdatum des Zeitfensters (z.B. `"2026-03-01"`) |
| `endDate`   | string | `YYYY-MM-DD` | Enddatum des Zeitfensters. **Pflicht und muss ein echter Datums-String sein — niemals `null`, niemals weglassen.** Sonst SQL-Fehler (`column "event_type" does not exist`) oder Server-Timeout von 20 Min. |
| `interval`  | string | `day` / `week` / `month` | Granularität der Zeitreihen |
| `role`      | string | `FWU` / `VERWALT` | Rollenperspektive (typisch: `FWU`) |
| `userState` | string | `all` oder Bundesland-Kürzel | `all` für alle Bundesländer |

### Optionale Parameter

| Parameter | Typ | Werte | Gültig für |
|---|---|---|---|
| `modules` | string | `vidis` / `telli` / `mundo` / `all` | beide Tools |
| `selectedState` | string | Bundesland-Kürzel | beide Tools |
| `schoolType` | string (max 80) | z.B. `Grundschule`, `Gymnasium`, `Berufsschule` | beide Tools — filtert auf eine Schulart |
| `focus` | string | `all` / `vidis` / `telli` | **nur `get_kpi_summary`** — NICHT in `get_reporting_snapshot` |

> 💡 `focus` existiert nur in `get_kpi_summary`. Bei `get_reporting_snapshot` diesen Parameter weglassen, sonst Schema-Fehler.

## `get_kpi_summary`

**Zweck:** Kompakte Headline-KPIs für eine Übersichtsfolie. Liefert Summen/Schnitte über den Zeitraum plus Vergleich zur Vorperiode.

**Beispiel-Aufruf:**

```python
get_kpi_summary(
    startDate="2026-03-01",
    endDate="2026-03-31",
    interval="day",
    role="FWU",
    userState="all",
    modules="vidis",
    focus="vidis",  # nur hier erlaubt
)
```

**Rückgabe (Auszug, VIDIS-Fokus):**

```json
{
  "focus": "vidis",
  "vidis": 918328,
  "schools": 11346,
  "topProducts": [
    {"product_name": "digitales-buecherregal", "login_count": 251307, "prev_login_count": 269443},
    ...
  ],
  "previousPeriodVidis": {"vidisLoginCount": 900883, "vidisSchoolCount": 10691}
}
```

## `get_reporting_snapshot`

**Zweck:** Vollständiger Snapshot mit Zeitreihen (`vidisLoginsByDay`, `vidisSchoolsByDay`, `vidisLoginsByDayByProduct`), Kalenderbändern für Ferien/Feiertage und vorberechneten Durchschnitten. Detaillierter und umfangreicher als `get_kpi_summary`.

**Beispiel-Aufruf:**

```python
get_reporting_snapshot(
    startDate="2026-03-01",
    endDate="2026-03-31",
    interval="day",
    role="FWU",
    userState="all",
    modules="vidis",
    # KEIN focus-Parameter!
)
```

**Wichtige Felder im Snapshot:**

| Feld | Typ | Nutzen für Folien |
|---|---|---|
| `vidisLoginCount` / `vidisSchoolCount` | int | Headline-KPIs |
| `previousPeriodKpis` | object | Vergleich zur Vorperiode |
| `vidisLoginsByDay` | array of `{date, login_count}` | Tägliche Linien-/Säulen-Diagramme |
| `vidisSchoolsByDay` | array of `{date, school_count}` | Schulen pro Tag |
| `vidisLoginsByProductCountKpi` | array | Top-Produkte Balkendiagramm (vollständig, ~60 Einträge) |
| `calendarBands` | array | Ferien- und Feiertags-Bänder pro Zeitraum (für Annotation auf Diagrammen) |
| `dayTypeStats` | object | **Vorberechnete Durchschnitte** `vidisAvgLoginsPerWorkday` / `vidisAvgLoginsPerNonWorkday`. Laut `_note`-Feld **müssen** diese Werte für Durchschnittsaussagen verwendet werden (nicht selbst berechnen). |

### Feld-Mapping: VIDIS-Felder vs. telli-Felder

Die Snapshot-Response enthält **immer beide Feldnamensräume** — VIDIS-Felder (beginnen mit `vidis…`) und telli-Felder (beginnen mit `telli…`). Nur die Felder des aktivierten Moduls sind befüllt. Beispiel bei `modules="telli"`:

| VIDIS-Feld | Entsprechendes telli-Feld | Was es enthält |
|---|---|---|
| `vidisLoginsByDay` → leer | `telliMessagesByPeriod` | Nachrichten pro Zeiteinheit |
| `vidisSchoolsByDay` → leer | — | — |
| `vidisLoginCount` → 0 | `telliUniqueMessagesKpi` | Gesamt-Aggregate |
| `vidisSchoolCount` → 0 | `telliSchoolCountKpi` | Anzahl Schulen |
| — | `telliUniqueUserCount` | Lehrkräfte + geteilte Chats pro Woche |
| — | `telliCostUsage` | Kosten pro Zeiteinheit |
| — | `telliPowerUserHistogram` | Nutzer-Verteilung nach Aktivität |
| — | `telliSchoolAdoptionBuckets` | Schulen nach Nachrichten/Woche |
| — | `telliUserRoleAggregation` | Rollen-Verteilung (anonymous/teacher/student) |
| — | `telliNewVsReturning` | Neuanmeldungen vs. wiederkehrend |

**Faustregel:** Bei `modules="telli"` die `vidis…`-Felder ignorieren, bei `modules="vidis"` die `telli…`-Felder. Bei `modules="all"` sind beide befüllt. Die `_note`-Metadaten am Ende der Antwort bestätigen das aktive Modul.

### Randwochen bei `interval="week"`

Die API liefert Wochen-Aggregate auf Basis kalendarischer Wochen (Montag–Sonntag). Bei Zeiträumen, die nicht auf Wochengrenzen liegen, kommen **Randwochen** zurück, deren Zeitraum teilweise außerhalb des angefragten Fensters liegt:

- `startDate="2026-01-01"` (Donnerstag) → erste zurückgegebene Woche startet `"2025-12-29"` (Montag davor)
- `endDate="2026-03-31"` (Dienstag) → letzte Woche startet `"2026-03-30"` (Montag)

**Konsequenz:** Die Randwochen enthalten oft nur 1–2 Tage Daten und liefern stark abweichende (kleinere) Werte. Im Zeitreihen-Diagramm führt das zu irreführenden Ausreißern am Rand.

**Empfehlung:** Randwochen wegfiltern, wenn ihr Datum außerhalb des `startDate`–`endDate`-Fensters liegt. Helper: `filter_range()` in `fwu-design/scripts/helpers.py`.

```python
startDate = "2026-01-01"
series = [p for p in snapshot["telliMessagesByPeriod"] if p["date"] >= startDate]
```

## Schulart-Filter

Der Parameter `schoolType` ist ein **Filter**, kein Breakdown-Parameter. Das bedeutet: ein einzelner Aufruf liefert nur die Daten für genau eine Schulart. Um alle Schularten zu vergleichen, muss pro Schulart ein eigener Aufruf abgesetzt werden.

### Bekannte Schulart-Werte

```
Grundschule, Hauptschule, Realschule, Gymnasium,
Gesamtschule, Berufsschule, Förderschule
```

> ⚠️ Der Parameter verwendet **exakte String-Matches**. Tippfehler (z.B. `"Gymnasien"` statt `"Gymnasium"`) liefern leere Ergebnisse ohne Fehlermeldung. Schreibweise mit dem Reporting-Team abstimmen.

### Workflow: Vergleichsfolie „Nutzung nach Schulart"

```python
from concurrent.futures import ThreadPoolExecutor

SCHULARTEN = [
    "Grundschule",
    "Hauptschule",
    "Realschule",
    "Gymnasium",
    "Gesamtschule",
    "Berufsschule",
    "Förderschule",
]

FILTER = dict(
    startDate="2026-04-01",
    endDate="2026-04-23",
    interval="day",
    role="FWU",
    userState="DE",
)

def holen(st):
    return st, get_kpi_summary(**FILTER, schoolType=st)

# Parallel holen, um die Latenz im Griff zu halten
with ThreadPoolExecutor(max_workers=4) as ex:
    per_schulart = dict(ex.map(holen, SCHULARTEN))

# Zusätzlich Gesamtwert ohne Filter (für „nicht zugeordnet"-Rest)
gesamt = get_kpi_summary(**FILTER)

# Daten für horizontales Balkendiagramm aufbereiten (absteigend sortiert)
rows = sorted(
    [(st, daten["vidis"]) for st, daten in per_schulart.items()],
    key=lambda r: r[1],
    reverse=True,
)
```

> 💡 Der Gesamtwert (`gesamt["vidis"]`) ist in der Regel größer als die Summe aller Schulart-Werte, weil nicht alle Nutzenden einer Schulart zugeordnet sind. Diese Differenz als „Nicht zugeordnet" ausweisen oder im Folie-Footer vermerken.

## Fehlerdiagnose

| Symptom | Ursache | Fix |
|---|---|---|
| SQL-Fehler `column "event_type" does not exist` | `endDate` wurde als `null` oder leer gesendet | `endDate` als echten Datums-String setzen |
| Tool timed-out nach ~20 Min | Vorheriger kaputter Aufruf hat den Server blockiert | Warten oder User bitten, Claude Desktop neu zu starten |
| `Invalid arguments: endDate expected string, received null` | Wie oben, mit korrekter Schema-Validierung | Echtes Datum setzen |
| `Unknown parameter focus` bei `get_reporting_snapshot` | `focus` existiert nur in `get_kpi_summary` | Parameter weglassen |

## Balkendiagramm-Farben für Vorperioden-Vergleiche

Bei Balkendiagrammen mit Vorperiode und aktuellem Zeitraum:

| Reihe | Farbe | Hex |
|---|---|---|
| Vorperiode | Grau | `#D8D8D8` |
| Aktueller Zeitraum | FWU-Orange | `#FE7235` |

**Nicht** zwei Orange-Töne verwenden — in der Legende sind `#FE7235` und z.B. `#FFDCBD` schwer auseinanderzuhalten. Grau für die Vorperiode macht den Unterschied sofort lesbar.

## Workflow-Empfehlung für Deck-Erstellung

```
1. get_kpi_summary(…) → Headline-Zahlen für Übersichtsfolie
2. get_reporting_snapshot(…) → Zeitreihen, calendarBands, dayTypeStats
3. Für Durchschnittsaussagen: IMMER dayTypeStats nutzen (nicht selbst aggregieren)
4. Für Produktnamen: Slugs via `product_names.md` in Display-Namen übersetzen
5. Deck via fwu-design-Skill bauen, Datenstand in Footer vermerken
```
