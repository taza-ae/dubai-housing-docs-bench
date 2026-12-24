"""UAE dirham amounts in Arabic words, with the rule behind every word.

Amounts are whole fils (1 dirham = 100 fils), never floats. Every function
that writes words returns tokens: (word, rule ids). `text()` joins them.

The counted nouns here (درهم، فلس، ألف، مليون، مليار) are all masculine.
"""

import functools

from .rules import RULE_IDS

MAX_FILS = 999_999_999_999_99  # 999,999,999,999.99 dirhams

#: Options that change the wording without changing the grammar.
DEFAULTS = {
    "hundred": "مائة",      # or "مئة"
    "x01": "repeat",        # "repeat": مائة درهم ودرهم; "bare": مائة ودرهم; "wahid": مائة ودرهم واحد
    "billion": "مليار",     # or "بليون"
    "fils_plural": "فلوس",  # or "أفلس"
    "one": "wahid",         # "wahid": درهم واحد; "bare": درهم
    "two": "dual",          # "dual": درهمان; "ithnan": درهمان اثنان
    "scale": "joined",      # "joined": مائة وثلاثة آلاف; "split": مائة ألف وثلاثة آلاف
}
CHOICES = {
    "hundred": ("مائة", "مئة"),
    "x01": ("repeat", "bare", "wahid"),
    "billion": ("مليار", "بليون"),
    "fils_plural": ("فلوس", "أفلس"),
    "one": ("wahid", "bare"),
    "two": ("dual", "ithnan"),
    "scale": ("joined", "split"),
}


class AmountError(ValueError):
    """Raised for an amount that is out of range or not whole fils."""


def _tok(word, *rules):
    for r in rules:
        assert r in RULE_IDS, r
    return (word, tuple(rules))


def _waw(tokens):
    """Attach «و» to the first word of a part that follows another part."""
    word, rules = tokens[0]
    rules = rules if "R11" in rules else rules + ("R11",)
    return [("و" + word, rules)] + list(tokens[1:])


def _join(parts):
    out = []
    for i, part in enumerate(parts):
        out.extend(_waw(part) if i else part)
    return out


def _add(tokens, *rules):
    return [(w, r + tuple(x for x in rules if x not in r)) for w, r in tokens]


# ---------------------------------------------------------------------------
# Word tables
# ---------------------------------------------------------------------------

_UNITS = ["", "واحد", "اثنان", "ثلاثة", "أربعة", "خمسة", "ستة", "سبعة", "ثمانية", "تسعة", "عشرة"]
_TEEN_FIRST = ["", "أحد", "اثنا", "ثلاثة", "أربعة", "خمسة", "ستة", "سبعة", "ثمانية", "تسعة"]
_TENS = ["", "", "عشر", "ثلاث", "أربع", "خمس", "ست", "سبع", "ثمان", "تسع"]  # + ون / ين
_HUNDRED_HEADS = ["", "", "", "ثلاث", "أربع", "خمس", "ست", "سبع", "ثمان", "تسع"]

_NOUNS = {
    "dirham": {"sing": "درهم", "dual": "درهم", "plural": "دراهم", "acc": "درهماً"},
    "fils": {"sing": "فلس", "dual": "فلس", "plural": "فلوس", "acc": "فلساً"},
    "thousand": {"sing": "ألف", "dual": "ألف", "plural": "آلاف", "acc": "ألفاً"},
    "million": {"sing": "مليون", "dual": "مليون", "plural": "ملايين", "acc": "مليوناً"},
    "billion": {"sing": "مليار", "dual": "مليار", "plural": "مليارات", "acc": "ملياراً"},
}
_BILYUN = {"sing": "بليون", "dual": "بليون", "plural": "بلايين", "acc": "بليوناً"}
_SCALES = [(1_000_000_000, "billion"), (1_000_000, "million"), (1_000, "thousand")]


def _forms(noun, opts):
    if noun == "billion" and opts["billion"] == "بليون":
        return _BILYUN
    if noun == "fils" and opts["fils_plural"] == "أفلس":
        return dict(_NOUNS["fils"], plural="أفلس")
    return _NOUNS[noun]


def _dual(stem, case, construct):
    """Dual of a noun or of مائة: ـان / ـين, or ـا / ـي before its noun."""
    if stem.endswith("ة"):
        stem = stem[:-1] + "ت"
    if construct:
        return stem + ("ا" if case == "nom" else "ي")
    return stem + ("ان" if case == "nom" else "ين")


def _case_rule(case):
    return "R24" if case == "nom" else "R25"


def _below_100(n, case):
    """1..99 as a counting number before a masculine noun."""
    c = _case_rule(case)
    if n == 1:
        return [_tok("واحد", "R07")]
    if n == 2:
        return [_tok("اثنان" if case == "nom" else "اثنين", "R07", "R26", c)]
    if n <= 10:
        return [_tok(_UNITS[n], "R03")]
    if n == 11:
        return [_tok("أحد", "R04"), _tok("عشر", "R04")]
    if n == 12:
        return [_tok("اثنا" if case == "nom" else "اثني", "R04", "R26", c), _tok("عشر", "R04")]
    if n < 20:
        return [_tok(_TEEN_FIRST[n - 10], "R05"), _tok("عشر", "R05")]
    tens, ones = divmod(n, 10)
    ten = _tok(_TENS[tens] + ("ون" if case == "nom" else "ين"), "R06", c)
    if not ones:
        return [ten]
    if ones == 1:
        unit = _tok("واحد", "R07")
    elif ones == 2:
        unit = _tok("اثنان" if case == "nom" else "اثنين", "R07", "R26", c)
    else:
        unit = _tok(_UNITS[ones], "R07", "R03")
    return [unit] + _waw([(ten[0], ten[1] + ("R07",))])


def _hundreds(h, case, construct, opts):
    word = opts["hundred"]
    if h == 1:
        return [_tok(word, "R17")]
    if h == 2:
        if construct:
            return [_tok(_dual(word, case, True), "R09", "R17", _case_rule(case))]
        return [_tok(_dual(word, case, False), "R02", "R17", _case_rule(case))]
    return [_tok(_HUNDRED_HEADS[h] + word, "R16", "R17")]


def _below_1000(n, case, construct, opts):
    """1..999 as a counting number. construct=True when its noun follows a round hundred."""
    h, rest = divmod(n, 100)
    parts = []
    if h:
        parts.append(_hundreds(h, case, construct and not rest, opts))
    if rest:
        parts.append(_below_100(rest, case))
    return _join(parts)


def _counted_scale(count, noun, case, followed, opts):
    """`count` (1..999) of a scale word: ثلاثة آلاف، أحد عشر ألفاً، مائة ألف، ألفان.

    followed=True when the currency name comes straight after the scale word.
    """
    forms = _forms(noun, opts)
    c = _case_rule(case)
    extra = ("R23",) if noun == "billion" else ()
    if count == 1:
        return [_tok(forms["sing"], "R12", "R01", *extra)]
    if count == 2:
        if followed:
            return [_tok(_dual(forms["dual"], case, True), "R12", "R09", c, *extra)]
        return [_tok(_dual(forms["dual"], case, False), "R12", "R02", c, *extra)]
    rest = count % 100
    if rest == 0:
        return _below_1000(count, case, True, opts) + [_tok(forms["sing"], "R12", "R08", *extra)]
    if rest <= 2:
        head = _below_1000(count - rest, case, True, opts) + [_tok(forms["sing"], "R12", "R08", "R15", *extra)]
        if rest == 1:
            tail = [_tok(forms["sing"], "R12", "R15", *extra)]
        elif followed:
            tail = [_tok(_dual(forms["dual"], case, True), "R12", "R15", "R09", c, *extra)]
        else:
            tail = [_tok(_dual(forms["dual"], case, False), "R12", "R15", c, *extra)]
        return head + _waw(tail)
    if opts["scale"] == "split" and count > 100 and rest <= 10:
        # the fully spelt-out form: the scale word after the hundreds and again after 3 to 10
        head = _below_1000(count - rest, case, True, opts) + [_tok(forms["sing"], "R12", "R08", "R15", *extra)]
        return head + _waw(_counted_scale(rest, noun, case, followed, opts))
    number = _below_1000(count, case, False, opts)
    if rest <= 10:
        return number + [_tok(forms["plural"], "R12", "R03", *extra)]
    if followed:
        return number + [_tok(forms["sing"], "R12", "R13", *extra)]
    return number + [_tok(forms["acc"], "R12", "R13", "R22", *extra)]


def _groups(n):
    out = []
    rest = n
    for size, name in _SCALES:
        count, rest = divmod(rest, size)
        if count:
            out.append((count, name))
    return out, rest


def number_tokens(n, case="nom", **options):
    """Whole number 0..999,999,999,999 as a counting number with no noun after it."""
    opts = _options(options)
    _check_int(n)
    _check_case(case)
    if n == 0:
        return [_tok("صفر", "R21")]
    groups, rest = _groups(n)
    parts = [_counted_scale(count, name, case, False, opts) for count, name in groups]
    if rest:
        parts.append(_below_1000(rest, case, False, opts))
    return _join(parts)


def _noun_after(rest, forms, compound):
    """The currency noun after a number whose last two digits are `rest` (3..99)."""
    more = ("R10",) if compound else ()
    if rest <= 10:
        return _tok(forms["plural"], "R03", *more)
    rule = "R04" if rest <= 12 else "R05" if rest < 20 else "R06"
    return _tok(forms["acc"], rule, "R22", *more)


def _amount_part(n, noun, case, opts):
    """n (>= 1) dirhams or fils, the noun in the form the number needs."""
    forms = _forms(noun, opts)
    c = _case_rule(case)
    two = [_tok(_dual(forms["dual"], case, False), "R02", c)]
    if opts["two"] == "ithnan":
        two.append(_tok("اثنان" if case == "nom" else "اثنين", "R02", "R26", c))
    if n == 1:
        if opts["one"] == "bare":
            return [_tok(forms["sing"], "R01")]
        return [_tok(forms["sing"], "R01"), _tok("واحد", "R01")]
    if n == 2:
        return two
    rest = n % 100
    if rest == 0:
        groups, r = _groups(n)
        parts = []
        for i, (count, name) in enumerate(groups):
            final = i == len(groups) - 1 and r == 0
            parts.append(_counted_scale(count, name, case, final, opts))
        if r:
            parts.append(_below_1000(r, case, True, opts))
        compound = len(parts) > 1
        return _join(parts) + [_tok(forms["sing"], "R08", *(("R10",) if compound else ()))]
    if rest <= 2:
        style = opts["x01"]
        if style == "repeat":
            head = _amount_part(n - rest, noun, case, opts)
            tail = [_tok(forms["sing"], "R14")] if rest == 1 else _add(two, "R14")
            return head + _waw(tail)
        head = number_tokens(n - rest, case, **opts)
        if rest == 2:
            tail = _add(two, "R14")
        elif style == "wahid":
            tail = [_tok(forms["sing"], "R14", "R01"), _tok("واحد", "R14", "R01")]
        else:
            tail = [_tok(forms["sing"], "R14")]
        return head + _waw(tail)
    return number_tokens(n, case, **opts) + [_noun_after(rest, forms, n > 99)]


def amount_tokens(fils, case="nom", frame=False, **options):
    """Amount in Arabic words as (word, rules) tokens.

    case   "nom" for a cheque, "gen" inside a sentence after بمبلغ … / قيمة …
    frame  True adds «فقط» before and «لا غير» after, as on a cheque
    """
    opts = _options(options)
    _check_fils(fils)
    _check_case(case)
    dirhams, f = divmod(fils, 100)
    parts = []
    if dirhams:
        parts.append(_amount_part(dirhams, "dirham", case, opts))
    if f:
        fils_part = _add(_amount_part(f, "fils", case, opts), "R18")
        if f % 100 in range(3, 11):
            fils_part = fils_part[:-1] + _add(fils_part[-1:], "R19")
        parts.append(fils_part)
    tokens = _join(parts) if parts else [_tok("صفر", "R21"), _tok("درهم", "R21")]
    if frame:
        tokens = [_tok("فقط", "R20")] + tokens + [_tok("لا", "R20"), _tok("غير", "R20")]
    return tokens


def text(tokens):
    return " ".join(word for word, _ in tokens)


def words(fils, case="nom", frame=False, **options):
    """Amount in Arabic words.

    words(150050) -> 'ألف وخمسمائة درهم وخمسون فلساً'
    words(150050, frame=True) -> 'فقط ألف وخمسمائة درهم وخمسون فلساً لا غير'
    words(200000, case="gen") -> 'ألفي درهم'
    words(100, one="bare") -> 'درهم'
    """
    return text(amount_tokens(fils, case, frame, **options))


def number(n, case="nom", **options):
    """Whole number in Arabic words: number(2000) -> 'ألفان'."""
    return text(number_tokens(n, case, **options))


@functools.lru_cache(maxsize=4096)
def variants(fils, case="nom", frame=False):
    """Every accepted wording of an amount, the preferred one first.

    Returns a list of (options, tokens); wordings that come out the same are
    listed once. Treat the result as read-only: it is cached.
    """
    return _variants(lambda opts: amount_tokens(fils, case, frame, **opts))


@functools.lru_cache(maxsize=4096)
def number_variants(n, case="nom"):
    """Every accepted wording of a whole number, the preferred one first."""
    return _variants(lambda opts: number_tokens(n, case, **opts))


def _variants(write):
    preferred = write(DEFAULTS)
    base = text(preferred)
    # only the options that change this wording are worth combining
    active = [key for key in CHOICES
              if any(text(write(dict(DEFAULTS, **{key: value}))) != base for value in CHOICES[key][1:])]
    seen, out = {base}, [(dict(DEFAULTS), preferred)]

    def walk(i, current):
        if i == len(active):
            tokens = write(current)
            key = text(tokens)
            if key not in seen:
                seen.add(key)
                out.append((dict(current), tokens))
            return
        for value in CHOICES[active[i]]:
            walk(i + 1, dict(current, **{active[i]: value}))

    walk(0, dict(DEFAULTS))
    return out


def _options(options):
    opts = dict(DEFAULTS)
    for key, value in options.items():
        if key not in CHOICES:
            raise AmountError("unknown option: %s" % key)
        if value not in CHOICES[key]:
            raise AmountError("%s must be one of %s" % (key, ", ".join(CHOICES[key])))
        opts[key] = value
    return opts


def _check_case(case):
    if case not in ("nom", "gen"):
        raise AmountError("case must be 'nom' or 'gen'")


def _check_fils(fils):
    if isinstance(fils, bool) or not isinstance(fils, int):
        raise AmountError("fils must be an int")
    if fils < 0 or fils > MAX_FILS:
        raise AmountError("fils out of range")


def _check_int(n):
    if isinstance(n, bool) or not isinstance(n, int):
        raise AmountError("number must be an int")
    if n < 0 or n > 999_999_999_999:
        raise AmountError("number must be between 0 and 999,999,999,999")
