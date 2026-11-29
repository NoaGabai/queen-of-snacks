"""תחליף שנבנה מחדש ב-27.11 (הקובץ המקורי chars_mai.py לא נשמר ב-Project).
closet.py צריך את mai(variant, outline=False) – כלומר את מאי מ-chars.py *בלי* קו המתאר,
כדי להוסיף לה אביזרים ורק אז לצייר קו מתאר. כאן עוטפים את chars.mai ומדלגים על c.outline() פעם אחת."""
import chars
from chars import PANTS_M
from mai import Canvas


def mai(variant='idle', outline=True):
    if outline:
        return chars.mai(variant)
    orig = Canvas.outline
    Canvas.outline = lambda self, *a, **k: None
    try:
        return chars.mai(variant)
    finally:
        Canvas.outline = orig
