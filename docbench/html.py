"""Turn an invented record into an HTML page in one of four layouts of our own design.

The layouts copy no real form. Every page carries three specimen marks that cannot be cropped away without
cutting the content: a band across the top, a repeated diagonal watermark through the body, and a boxed
SPECIMEN stamp beside the title.
"""
import html as _html
import os

from .invent import OA_ISSUER, UTILITY_ISSUER
from .schema import DOC_TYPES, kind, label, title

MONTHS_EN = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
             "November", "December"]
MONTHS_AR = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس", "سبتمبر", "أكتوبر",
             "نوفمبر", "ديسمبر"]
INDIC = str.maketrans("0123456789,.", "٠١٢٣٤٥٦٧٨٩٬٫")

CLAUSES = [
    ("The tenant shall use the premises for residential purposes only.",
     "يستعمل المستأجر العين المؤجرة للسكن فقط."),
    ("The rent is paid by the cheques agreed in this contract, each on its date.",
     "تُدفع الأجرة بالشيكات المتفق عليها في هذا العقد، كلٌّ في موعده."),
    ("The security deposit is returned when the premises are handed back in good condition.",
     "يُرد مبلغ التأمين عند تسليم العين المؤجرة بحالة جيدة."),
    ("The tenant shall not sublet the premises without the landlord's written consent.",
     "لا يجوز للمستأجر تأجير العين من الباطن دون موافقة خطية من المؤجر."),
    ("The landlord carries out major maintenance; the tenant carries out minor repairs.",
     "يلتزم المؤجر بالصيانة الرئيسية ويلتزم المستأجر بالإصلاحات البسيطة."),
    ("A party that does not wish to renew gives the other ninety days' written notice before the term ends.",
     "على الطرف الذي لا يرغب في التجديد إخطار الطرف الآخر كتابةً قبل تسعين يوماً من نهاية المدة."),
]

SECTIONS = {
    "tenancy_contract": {
        "meta": ["contract_number", "issue_date"],
        "parts": [(("Parties", "الأطراف"), ["landlord_name", "tenant_name"]),
                  (("Property", "العقار"), ["building_name", "unit_number", "area_name", "property_type"]),
                  (("Term and Rent", "المدة والإيجار"), ["start_date", "end_date", "annual_rent",
                                                           "security_deposit", "number_of_cheques"])],
        "words": True, "clauses": True,
        "sign": [("Landlord's signature", "توقيع المؤجر"), ("Tenant's signature", "توقيع المستأجر")],
    },
    "rent_receipt": {
        "meta": ["receipt_number", "issue_date"],
        "parts": [(("Payment", "الدفعة"), ["payer_name", "payee_name", "amount", "payment_method",
                                            "cheque_number"]),
                  (("Rent Period", "فترة الإيجار"), ["period_start", "period_end", "unit_number",
                                                      "building_name"])],
        "words": True, "sign": [("Receiver's signature", "توقيع المستلم")],
    },
    "utility_bill": {
        "issuer": UTILITY_ISSUER,
        "meta": ["account_number", "bill_number", "issue_date", "due_date"],
        "parts": [(("Customer", "العميل"), ["customer_name", "unit_number", "building_name"]),
                  (("Consumption", "الاستهلاك"), ["electricity_kwh", "water_gallons"]),
                  (("Charges", "الرسوم"), ["electricity_amount", "water_amount", "sewerage_amount",
                                           "housing_fee", "vat_amount"])],
        "total": "total_due", "history": True,
        "note": ("Tariffs and amounts on this page are invented for the specimen.",
                 "التعرفة والمبالغ في هذه الصفحة مختلقة لأغراض النموذج."),
    },
    "service_charge_notice": {
        "issuer": OA_ISSUER,
        "meta": ["notice_number", "issue_date", "due_date"],
        "parts": [(("Unit", "الوحدة"), ["owner_name", "unit_number", "building_name"]),
                  (("Calculation", "الاحتساب"), ["unit_area_sqft", "rate_per_sqft", "period_start",
                                                 "period_end", "service_charge_amount", "previous_balance"])],
        "total": "total_due",
        "note": ("Service charges cover the upkeep of the shared parts of the building for the period shown.",
                 "تغطي رسوم الخدمات صيانة الأجزاء المشتركة في المبنى عن الفترة المبينة."),
    },
}


def esc(s):
    return _html.escape(str(s), quote=True)


def indic(doc):
    return doc["language"] == "ar" and doc["layout"] in ("B", "D")


def fmt_date(d, doc, lang):
    lay = doc["layout"]
    if lang == "ar":
        s = "%d %s %d" % (d.day, MONTHS_AR[d.month - 1], d.year) if lay in ("B", "C") else d.strftime("%d/%m/%Y")
        return s.translate(INDIC) if indic(doc) else s
    if lay == "A":
        return d.strftime("%d/%m/%Y")
    if lay == "B":
        return "%d %s %d" % (d.day, MONTHS_EN[d.month - 1], d.year)
    if lay == "C":
        return d.isoformat()
    return "%02d-%s-%d" % (d.day, MONTHS_EN[d.month - 1][:3], d.year)


def fmt_money(fils, doc, lang):
    n = "{:,}.{:02d}".format(fils // 100, fils % 100)
    lay = doc["layout"]
    if lang == "ar":
        return (n.translate(INDIC) if indic(doc) else n) + " درهم"
    return {"A": "AED " + n, "B": n + " AED", "C": "AED " + n, "D": n + " Dirhams"}[lay]


def fmt_number(v, doc, lang):
    n = "{:,}".format(v)
    return n.translate(INDIC) if lang == "ar" and indic(doc) else n


def shown(key, value, doc):
    """The spans that show a field's value: one per language where the value has two spellings."""
    lang = doc["language"]
    main = "ar" if lang == "ar" else "en"
    k = kind(key)
    if k == "date":
        parts = [(main, fmt_date(value, doc, main))]
    elif k == "amount":
        parts = [(main, fmt_money(value, doc, main))]
    elif k in ("number", "int"):
        parts = [(main, fmt_number(value, doc, main))]
    elif k == "id":
        parts = [("en", value)]
    else:
        parts = [(x, value[x]) for x in (("en", "ar") if lang == "bi" else (lang,))]
    return "".join('<span class="v %s" data-f="%s" lang="%s" dir="%s">%s</span>' % (
        x, key, x, "rtl" if x == "ar" else "ltr", esc(text)) for x, text in parts)


def labels(pairs, doc, cls="lab"):
    en, ar = pairs
    lang = doc["language"]
    out = ""
    if lang in ("bi", "en"):
        out += '<span class="%s en" lang="en" dir="ltr">%s</span>' % (cls, esc(en))
    if lang in ("bi", "ar"):
        out += '<span class="%s ar" lang="ar" dir="rtl">%s</span>' % (cls, esc(ar))
    return out


def field(key, doc, extra=""):
    if key not in doc["values"]:
        return ""
    pairs = tuple(label(key, doc["layout"], x, doc["doc_type"]) for x in ("en", "ar"))
    return '<div class="f k-%s %s">%s<span class="val">%s</span></div>' % (
        kind(key), extra, labels(pairs, doc), shown(key, doc["values"][key], doc))


def history(doc):
    """Six earlier months of consumption: distractor numbers that are not ground-truth fields."""
    import random
    rng = random.Random("hist:" + doc["id"])
    d = doc["values"]["issue_date"]
    base = doc["values"]["electricity_kwh"]
    cells = ""
    for back in range(6, 0, -1):
        m = (d.month - 1 - back) % 12
        v = max(60, round(base * rng.uniform(0.6, 1.3)))
        name = MONTHS_AR[m] if doc["language"] == "ar" else MONTHS_EN[m][:3]
        cells += '<div class="bar"><i style="height:%dpx"></i><b>%s</b><em>%s</em></div>' % (
            8 + round(46 * v / (base * 1.3)), esc(fmt_number(v, doc, doc["language"] if doc["language"] != "bi" else "en")), esc(name))
    return '<div class="hist"><div class="hh">%s</div><div class="bars">%s</div></div>' % (
        labels(("Electricity in earlier months (kWh)", "الكهرباء في الأشهر السابقة (ك.و.س)"), doc, "st"), cells)


def specimen_marks():
    wm = "".join("<span>SPECIMEN · نموذج</span>" for _ in range(40))
    return ('<div class="band" data-skip="1">SPECIMEN · نموذج · synthetic document for testing software · not valid · '
            'غير صالح للاستعمال</div><div class="wm" data-skip="1" aria-hidden="true">%s</div>' % wm)


def form_page(doc):
    spec = SECTIONS[doc["doc_type"]]
    lay = doc["layout"]
    t = (title(doc["doc_type"], lay, "en"), title(doc["doc_type"], lay, "ar"))
    out = [specimen_marks(), '<header><div class="titles">%s<span class="stamp" data-skip="1">SPECIMEN</span></div>'
           % labels(t, doc, "title")]
    if spec.get("issuer"):
        out.append('<div class="issuer">%s</div>' % labels(spec["issuer"], doc, "iss"))
    out.append('<div class="meta">%s</div></header>' % "".join(field(k, doc) for k in spec["meta"]))
    for names, keys in spec["parts"]:
        body = "".join(field(k, doc) for k in keys)
        out.append('<section><h2>%s</h2><div class="grid">%s</div></section>' % (labels(names, doc, "st"), body))
    if spec.get("total"):
        out.append('<div class="total">%s</div>' % field(spec["total"], doc, "big"))
    if spec.get("words"):
        out.append('<div class="words">%s</div>' % field("amount_in_words", doc))
    if spec.get("history"):
        out.append(history(doc))
    if spec.get("clauses"):
        num = (lambda i: str(i).translate(INDIC)) if indic(doc) else str
        items = "".join('<div class="cl-row">%s</div>' % labels(
            ("%d. %s" % (i, c[0]), "%s. %s" % (num(i), c[1])), doc, "cl") for i, c in enumerate(CLAUSES, 1))
        out.append('<section class="clauses"><h2>%s</h2>%s</section>' % (
            labels(("Terms", "الشروط"), doc, "st"), items))
    if spec.get("note"):
        out.append('<p class="note">%s</p>' % labels(spec["note"], doc, "nt"))
    if spec.get("sign"):
        out.append('<div class="signs">%s</div>' % "".join(
            '<div class="sign"><i></i>%s</div>' % labels(s, doc, "sg") for s in spec["sign"]))
    return "".join(out)


def cheque_page(doc):
    v = doc["values"]
    lay = doc["layout"]

    def lab(key):
        return labels(tuple(label(key, lay, x, doc["doc_type"]) for x in ("en", "ar")), doc)
    micr = "SP %s  :  SP %s  :  00" % (v["cheque_number"][-6:], v["account_number"][-10:])
    return "".join([
        specimen_marks(),
        '<div class="cq-top"><div class="bank">%s</div><span class="stamp" data-skip="1">SPECIMEN</span>'
        '<div class="cq-no">%s<span class="val">%s</span></div></div>' % (
            shown("bank_name", v["bank_name"], doc), lab("cheque_number"), shown("cheque_number", v["cheque_number"], doc)),
        '<div class="cq-date">%s<span class="val">%s</span></div>' % (lab("issue_date"), shown("issue_date", v["issue_date"], doc)),
        '<div class="cq-pay">%s<span class="val line">%s</span></div>' % (lab("pay_to"), shown("pay_to", v["pay_to"], doc)),
        '<div class="cq-mid"><div class="cq-words">%s<span class="val line">%s</span></div>'
        '<div class="cq-amt">%s<span class="val box">%s</span></div></div>' % (
            lab("amount_in_words"), shown("amount_in_words", v["amount_in_words"], doc),
            lab("amount"), shown("amount", v["amount"], doc)),
        '<div class="cq-bot"><div class="cq-acct"><div>%s<span class="val">%s</span></div><div>%s<span class="val">%s</span></div></div>'
        '<div class="sign"><i></i>%s</div></div>' % (
            lab("drawer_name"), shown("drawer_name", v["drawer_name"], doc),
            lab("account_number"), shown("account_number", v["account_number"], doc),
            labels(("Signature", "التوقيع"), doc, "sg")),
        '<div class="micr">%s</div>' % esc(micr),
    ])


def page(doc, fonts_url):
    """A complete HTML document for one record. fonts_url is the URL of the folder holding the fonts."""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "layouts.css"), encoding="utf-8") as f:
        css = f.read()
    body = cheque_page(doc) if doc["doc_type"] == "cheque" else form_page(doc)
    return ('<!doctype html><html lang="%s"><head><meta charset="utf-8"><style>%s</style></head><body>'
            '<div class="page L-%s p-%s t-%s lang-%s" dir="%s">%s</div></body></html>') % (
        "ar" if doc["language"] == "ar" else "en", css.replace("FONTS", fonts_url), doc["layout"],
        DOC_TYPES[doc["doc_type"]]["page"], doc["doc_type"], doc["language"],
        "rtl" if doc["language"] == "ar" else "ltr", body)
