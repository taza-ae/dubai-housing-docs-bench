"""UAE dirham amounts in English words, British style by default."""

from .arabic import AmountError, _check_fils, _check_int

_ONES = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
         "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
         "seventeen", "eighteen", "nineteen"]
_TENS = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]
_SCALES = [(1_000_000_000, "billion"), (1_000_000, "million"), (1_000, "thousand")]


def _below_100(n):
    if n < 20:
        return _ONES[n]
    tens, ones = divmod(n, 10)
    return _TENS[tens] + ("-" + _ONES[ones] if ones else "")


def _below_1000(n, use_and):
    hundreds, rest = divmod(n, 100)
    parts = []
    if hundreds:
        parts.append(_ONES[hundreds] + " hundred")
    if rest:
        if hundreds and use_and:
            parts.append("and")
        parts.append(_below_100(rest))
    return " ".join(parts)


def number(n, use_and=True):
    """Whole number in English words: number(1501) -> 'one thousand five hundred and one'."""
    _check_int(n)
    if n == 0:
        return "zero"
    parts = []
    rest = n
    for size, name in _SCALES:
        count, rest = divmod(rest, size)
        if count:
            parts.append(_below_1000(count, use_and) + " " + name)
    if rest:
        if parts and rest < 100 and use_and:
            parts.append("and")
        parts.append(_below_1000(rest, use_and))
    return " ".join(parts)


def words(fils, use_and=True, only=False, case="sentence"):
    """Amount in English words.

    words(150050) -> 'One thousand five hundred dirhams and fifty fils'
    words(150050, only=True) -> 'One thousand five hundred dirhams and fifty fils only'
    """
    _check_fils(fils)
    dirhams, f = divmod(fils, 100)
    parts = []
    if dirhams or not f:
        parts.append(number(dirhams, use_and) + (" dirham" if dirhams == 1 else " dirhams"))
    if f:
        if parts:
            parts.append("and")
        parts.append(number(f, use_and) + " fils")
    if only:
        parts.append("only")
    out = " ".join(parts)
    if case == "sentence":
        return out[:1].upper() + out[1:]
    if case == "lower":
        return out
    if case == "upper":
        return out.upper()
    if case == "title":
        return " ".join(w if w == "and" else "-".join(p[:1].upper() + p[1:] for p in w.split("-"))
                        for w in out.split(" "))
    raise AmountError("case must be 'sentence', 'lower', 'upper' or 'title'")


def rules(fils):
    """Ids of the English rules an amount exercises."""
    dirhams, f = divmod(fils, 100)
    out = ["E03"]
    if "-" in words(fils):
        out.append("E01")
    if number(dirhams) != number(dirhams, use_and=False):
        out.append("E02")
    return sorted(out)
