"""FWU-Design Helpers — Wiederverwendbare Bausteine für Deck-Aufbau.

Importiert werden:
  from pathlib import Path
  import sys
  sys.path.insert(0, "/mnt/skills/user/fwu-design/scripts")
  from helpers import (
      ORANGE, PEACH, MAGENTA, MAGENTA_LIGHT, DARK, GREY_LIGHT, GREY,
      set_ph, add_card, stat_callout, add_textbox,
  )
"""
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR


# --- FWU-Farben ---
ORANGE = RGBColor(0xFE, 0x72, 0x35)
PEACH = RGBColor(0xFE, 0xF3, 0xE9)
PEACH_STRONG = RGBColor(0xFF, 0xDC, 0xBD)
MAGENTA = RGBColor(0x96, 0x37, 0x5C)
MAGENTA_LIGHT = RGBColor(0xEC, 0xB9, 0xCE)
YELLOW_1 = RGBColor(0xF7, 0xB3, 0x35)
YELLOW_2 = RGBColor(0xFB, 0xD0, 0x22)
DARK = RGBColor(0x1A, 0x1A, 0x1A)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GREY_LIGHT = RGBColor(0xD8, 0xD8, 0xD8)
GREY = RGBColor(0x7A, 0x7A, 0x7A)
GREEN = RGBColor(0x2E, 0x8B, 0x3D)
RED = RGBColor(0xC0, 0x39, 0x2B)


def set_ph(slide, idx, text):
    """Setze Text in Platzhalter via placeholder_format.idx. Liefert ph oder None."""
    for ph in slide.placeholders:
        if ph.placeholder_format.idx == idx:
            ph.text = text
            return ph
    return None


def clear_non_placeholders(slide):
    """Entferne alle Shapes außer Platzhaltern (z.B. um eine Folie neu aufzubauen)."""
    to_remove = [sh for sh in slide.shapes if not sh.is_placeholder]
    for sh in to_remove:
        sh._element.getparent().remove(sh._element)


def add_card(slide, left, top, width, height, fill=None):
    """Rounded Rectangle als Card-Container. Liefert das Shape zurück.
    Text-Frame ist leer und mit sinnvollen Innenabständen vorbereitet."""
    if fill is None:
        fill = PEACH
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.fill.background()
    shape.shadow.inherit = False
    shape.adjustments[0] = 0.06
    shape.text_frame.word_wrap = True
    shape.text_frame.margin_left = Inches(0.22)
    shape.text_frame.margin_right = Inches(0.22)
    shape.text_frame.margin_top = Inches(0.22)
    shape.text_frame.margin_bottom = Inches(0.22)
    shape.text_frame.text = ""
    return shape


def stat_callout(slide, left, top, width, height, big, label, sub=None,
                 big_color=None, bg=None, big_size=None):
    """Stat-Callout mit großer Zahl, Label, optionalem Sub-Label.

    big_size: Wenn None, wird die Größe aus der Zeichenanzahl von `big` abgeleitet:
      1–2 Zeichen → 52pt, 3–4 Zeichen → 48pt, 5 Zeichen → 42pt,
      6 Zeichen → 40pt, 7 Zeichen → 38pt, 8+ Zeichen → 32pt.
      Bei Cards ≥ 4.5" Breite 1–2 Stufen größer möglich.
    """
    if big_color is None:
        big_color = ORANGE
    if bg is None:
        bg = PEACH

    if big_size is None:
        n = len(big.replace(".", "").replace(",", "").replace(" ", ""))
        big_size = {1: 56, 2: 52, 3: 50, 4: 48, 5: 42, 6: 40, 7: 38}.get(n, 32)

    card = add_card(slide, left, top, width, height, fill=bg)
    tf = card.text_frame
    tf.vertical_anchor = MSO_ANCHOR.TOP

    p1 = tf.paragraphs[0]
    p1.alignment = PP_ALIGN.LEFT
    r1 = p1.add_run()
    r1.text = big
    r1.font.size = Pt(big_size)
    r1.font.bold = True
    r1.font.color.rgb = big_color
    r1.font.name = "Rethink Sans"

    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.LEFT
    p2.space_before = Pt(6)
    r2 = p2.add_run()
    r2.text = label
    r2.font.size = Pt(13)
    r2.font.bold = True
    r2.font.color.rgb = DARK
    r2.font.name = "Rethink Sans"

    if sub:
        p3 = tf.add_paragraph()
        p3.alignment = PP_ALIGN.LEFT
        p3.space_before = Pt(2)
        r3 = p3.add_run()
        r3.text = sub
        r3.font.size = Pt(10)
        r3.font.color.rgb = DARK
        r3.font.name = "Rethink Sans"

    return card


def add_textbox(slide, left, top, width, height, text, size=14, bold=False,
                color=None, align=PP_ALIGN.LEFT):
    """Einfache Textbox mit Rethink Sans."""
    if color is None:
        color = DARK
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Emu(0)
    tf.margin_right = Emu(0)
    tf.margin_top = Emu(0)
    tf.margin_bottom = Emu(0)
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = "Rethink Sans"
    return tb


def scale_check(values, threshold=100):
    """Warnung, wenn Werte für einen gemeinsamen Chart zu unterschiedliche Skalen haben.

    Args:
        values: Iterable von Zahlen (nur positive, 0 wird ignoriert)
        threshold: max. Verhältnis max/min, das noch akzeptabel ist (Default 100)

    Returns:
        (ok: bool, ratio: float) — ok=False heißt: nicht in einem Chart zusammenlegen.

    Beispiel:
        >>> ok, ratio = scale_check([56, 2128296])
        >>> print(ok, f"{ratio:.0f}×")
        False 38005×

    Typische Nutzung vor add_chart():
        ok, ratio = scale_check([power_users, messages, schools, budget_days])
        if not ok:
            print(f"⚠ Skalen-Ratio {ratio:.0f}× — besser separate Cards als gemeinsamer Chart")
    """
    non_zero = [v for v in values if v and v > 0]
    if len(non_zero) < 2:
        return True, 1.0
    ratio = max(non_zero) / min(non_zero)
    return ratio <= threshold, ratio


def filter_range(series, start_date=None, end_date=None, date_key="date"):
    """Filtere eine Zeitreihe auf ein Datumsfenster.

    Nützlich, um Randwochen zu entfernen, die die API außerhalb des angefragten
    Zeitraums zurückgibt (typisch bei interval="week").

    Args:
        series: Liste von dicts mit Datum-Key (ISO-Format "YYYY-MM-DD")
        start_date: Untere Schranke als ISO-Datum oder None
        end_date: Obere Schranke als ISO-Datum oder None (inklusive)
        date_key: Schlüssel, unter dem das Datum im dict liegt

    Returns:
        Gefilterte Liste (neue Liste, Original bleibt unverändert)

    Beispiel:
        >>> data = [{"date": "2025-12-29", "v": 0}, {"date": "2026-01-05", "v": 100}]
        >>> filter_range(data, start_date="2026-01-01")
        [{"date": "2026-01-05", "v": 100}]
    """
    result = list(series)
    if start_date is not None:
        result = [x for x in result if x.get(date_key, "") >= start_date]
    if end_date is not None:
        result = [x for x in result if x.get(date_key, "") <= end_date]
    return result
