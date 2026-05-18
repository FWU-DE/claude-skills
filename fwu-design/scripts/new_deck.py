"""new_deck.py — Lege ein leeres PowerPoint-Deck mit dem FWU-Master-Template an.

Das mitgelieferte Template (`assets/template.pptx`) enthält 40 Beispielfolien aus dem
Original-Statusbericht. Dieses Script kopiert das Template und entfernt alle Folien
sauber (inkl. Relationships), sodass nur Master, Layouts, Theme und Medien
übrigbleiben — als Basis für ein frisches Deck.

Wichtig: Folien-Löschung muss BEIDES tun:
  1. Eintrag aus <p:sldIdLst> entfernen
  2. Die zugehörige Relationship aus dem Package droppen (`prs.part.drop_rel(rId)`)
Sonst entstehen beim nächsten Speichern "Duplicate name"-Fehler im ZIP-Container.

Aufruf:
    python new_deck.py <output.pptx> [--template <pfad>]

Wenn --template nicht gesetzt ist, wird `../assets/template.pptx` relativ zu diesem
Script verwendet (d.h. die im Skill mitgelieferte Vorlage).
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

try:
    from pptx import Presentation
except ImportError:
    sys.exit("python-pptx ist nicht installiert. `pip install python-pptx --break-system-packages` ausführen.")


def delete_all_slides(prs) -> int:
    """Entferne alle Folien aus einer Präsentation. Liefert die Anzahl entfernter Folien."""
    sld_id_lst = prs.slides._sldIdLst
    count = 0
    for sld_id in list(sld_id_lst):
        rId = sld_id.get(
            "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
        )
        if rId:
            prs.part.drop_rel(rId)
        sld_id_lst.remove(sld_id)
        count += 1
    return count


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("output", type=Path, help="Zieldatei (.pptx)")
    parser.add_argument(
        "--template",
        type=Path,
        default=None,
        help="Pfad zum Template (Default: ../assets/template.pptx neben diesem Script)",
    )
    args = parser.parse_args()

    template = args.template or (Path(__file__).resolve().parent.parent / "assets" / "template.pptx")
    if not template.exists():
        sys.exit(f"Template nicht gefunden: {template}")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(template, args.output)

    prs = Presentation(args.output)
    removed = delete_all_slides(prs)
    prs.save(args.output)

    print(f"Leeres Deck angelegt: {args.output}")
    print(f"  Template:        {template}")
    print(f"  Folien entfernt: {removed}")
    print(f"  Layouts (Master 0): {len(prs.slide_masters[0].slide_layouts)}")
    print(f"  Slide Masters insgesamt: {len(prs.slide_masters)}")


if __name__ == "__main__":
    main()
