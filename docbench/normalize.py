"""Bring written values to a form in which two spellings of the same thing compare equal."""
import re
import unicodedata

DIGITS = {ord(a): str(i) for i, a in enumerate("٠١٢٣٤٥٦٧٨٩")}
DIGITS.update({ord(a): str(i) for i, a in enumerate("۰۱۲۳۴۵۶۷۸۹")})
DIGITS.update({ord("٫"): ".", ord("٬"): ",", ord("،"): ","})
MONTHS = {}
for _i, _names in enumerate([
        ("january", "jan", "يناير"), ("february", "feb", "فبراير"), ("march", "mar", "مارس"),
        ("april", "apr", "أبريل", "ابريل"), ("may", "مايو"), ("june", "jun", "يونيو"), ("july", "jul", "يوليو"),
        ("august", "aug", "أغسطس", "اغسطس"), ("september", "sep", "sept", "سبتمبر"),
        ("october", "oct", "أكتوبر", "اكتوبر"), ("november", "nov", "نوفمبر"), ("december", "dec", "ديسمبر")]):
    for _n in _names:
        MONTHS[_n] = _i + 1
_MARKS = re.compile("[\u064b-\u065f\u0670\u0640]")   # Arabic vowel marks and tatweel
_CURRENCY = re.compile(r"(aed|dhs?\.?|dirhams?|د\.إ\.?|درهم(ا|اً)?|دراهم)", re.I)


def digits(text):
    return str(text).translate(DIGITS)


def text(value):
    """Case, spacing, punctuation, Arabic vowel marks and alef/hamza spellings do not count."""
    s = unicodedata.normalize("NFKC", digits(value)).casefold()
    s = _MARKS.sub("", s)
    s = s.translate({ord("أ"): "ا", ord("إ"): "ا", ord("آ"): "ا", ord("ٱ"): "ا", ord("ى"): "ي"})
    s = re.sub(r"[^\w\s]", " ", s, flags=re.U)
    return " ".join(s.split())


def ident(value):
    return re.sub(r"[^0-9A-Z]", "", digits(value).upper())


def date(value):
    """ISO date from 2026-03-15, 15/03/2026, 15-03-2026, 15 March 2026, 15-Mar-2026, 15 مارس 2026; else None."""
    s = digits(value).strip().casefold()
    m = re.search(r"(\d{4})-(\d{1,2})-(\d{1,2})", s)
    if m:
        y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
    else:
        m = re.search(r"(\d{1,2})\s*[/.\-]\s*(\d{1,2})\s*[/.\-]\s*(\d{4})", s)
        if m:
            d, mo, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
        else:
            m = re.search(r"(\d{1,2})[\s\-]*([^\W\d_]+)[\s\-,]*(\d{4})", s, flags=re.U)
            if not m or m.group(2) not in MONTHS:
                return None
            d, mo, y = int(m.group(1)), MONTHS[m.group(2)], int(m.group(3))
    if not (1 <= mo <= 12 and 1 <= d <= 31):
        return None
    return "%04d-%02d-%02d" % (y, mo, d)


def number(value):
    """A number as a canonical string; None when there is no number."""
    s = _CURRENCY.sub(" ", digits(value))
    s = s.replace(",", "").replace(" ", "")
    m = re.search(r"-?\d+(\.\d+)?", s)
    if not m:
        return None
    whole, _, frac = m.group(0).partition(".")
    frac = frac.rstrip("0")
    return str(int(whole)) + ("." + frac if frac else "")


def amount(value):
    """Money to the fils, as '85000.00'; None when there is no number."""
    n = number(value)
    if n is None:
        return None
    whole, _, frac = n.partition(".")
    if len(frac) > 2:
        return None
    return "%s.%s" % (whole, (frac + "00")[:2])


def value(kind, raw):
    """The comparable form of a value of the given kind."""
    if raw is None:
        return None
    if kind == "id":
        return ident(raw) or None
    if kind == "date":
        return date(raw)
    if kind == "amount":
        return amount(raw)
    if kind in ("number", "int"):
        return number(raw)
    return text(raw) or None


def words_latin(s):
    return re.findall(r"[a-z0-9]+", text(s))


def words_arabic(s):
    return re.findall(r"[\u0621-\u064a]+", text(s))
