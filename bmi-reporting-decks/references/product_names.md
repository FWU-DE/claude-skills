# VIDIS-Produktnamen: Slug → Display-Name

Die VIDIS-API liefert Produktnamen als technische Slugs (`digitales-buecherregal`). In Folien und Charts sollten immer die Display-Namen verwendet werden. Bei neuen Produkten, die nicht in dieser Liste stehen, den Slug mit Underscores/Bindestrichen zu Wörtern auflösen und Title-Case verwenden — oder den User kurz fragen.

## Mapping

| API-Slug | Display-Name |
|---|---|
| `digitales-buecherregal` | Digitales Bücherregal |
| `bildungslogin` | Bildungslogin |
| `bettermarks` | bettermarks |
| `telli` | telli |
| `mathegym` | mathegym |
| `VIDIS Service Portal` | VIDIS Service Portal |
| `fobizz` | fobizz |
| `schulverwalter` | schulverwalter |
| `deutschfuchs` | Deutschfuchs |
| `navigium` | Navigium |
| `bilo-medienregal` | BiLo Medienregal |
| `schulmanager-online` | Schulmanager Online |
| `taskcards` | TaskCards |
| `taskcards-broker` | TaskCards (Broker) |
| `mathe-sicher-koennen` | Mathe sicher können |
| `brockhaus` | Brockhaus |
| `mathemagazin` | Mathemagazin |
| `fwu-mediathek` | FWU-Mediathek |
| `quamath` | QuaMath |
| `ebook` | eBook |
| `mastertool` | MasterTool |
| `binogi` | Binogi |
| `ctf-schule` | CTF-Schule |
| `fieteai` | Fiete.ai |
| `phase-6` | phase-6 |
| `schulki` | schulKI |
| `lehrer-online-eduversum` | Lehrer-Online / Eduversum |
| `hubbs` | HubbS |
| `dpa` | dpa |
| `wwu-muenster` | WWU Münster |
| `onilo` | Onilo |
| `divomath` | divomath |
| `colors` | Colors |
| `sodix-editor` | SODIX Editor |
| `sodix-editor-stage` | SODIX Editor (Stage) |
| `schuelerhilfe` | Schülerhilfe |
| `webuntis` | WebUntis |
| `meistercody` | Meistercody |
| `123chemie` | 123Chemie |
| `bmi-reporting` | BMI Reporting |
| `leichteliste` | Leichte Liste |
| `edumaps` | EduMaps |
| `digitale-lernwelten` | Digitale Lernwelten |
| `actionbound` | Actionbound |
| `serlo` | Serlo |
| `account-console` | Account Console |
| `histomania` | Histomania |
| `cornelsen-bibliothek` | Cornelsen Bibliothek |
| `smarttech` | SMART Technologies |
| `splint` | Splint |
| `readspeaker` | ReadSpeaker |
| `lesson-organizer` | Lesson Organizer |
| `coderoom` | CodeRoom |
| `polylino` | Polylino |
| `chancencampus` | ChancenCampus |
| `eduplaces` | eduPlaces |
| `dlgi-moodle` | DLGI Moodle |
| `diggies` | Diggies |
| `online-vertretungsstunden` | Online-Vertretungsstunden |
| `to-teach.ai` | to-teach.ai |

## Nutzung im Code

```python
DISPLAY = {  # aus product_names.md laden oder inline
    "digitales-buecherregal": "Digitales Bücherregal",
    "ctf-schule": "CTF-Schule",
    # ...
}

# Beim Befüllen von Chart-Kategorien
categories = [DISPLAY.get(p["product_name"], p["product_name"]) for p in top_products]
```
