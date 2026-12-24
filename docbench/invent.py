"""Invented data for the documents. Nothing here comes from a register, a client paper or a real form.

People are random pairings of common given and family names; buildings, areas, companies and banks are made up,
and every organisation carries the word "Specimen". Identifiers start with SP so that none can be mistaken for a
real contract, account or cheque number. Tariffs on the bills are invented round figures, not anyone's price list.
"""
import datetime
import random

from .amounts import arabic, english
from .schema import DOC_TYPES, HELD_OUT_LAYOUT, TYPE_FIELDS, kind

SEED = 20261223
PER_TYPE = 120
HELD_OUT_PER_TYPE = 30

GIVEN = [("Ahmed", "أحمد"), ("Mohammed", "محمد"), ("Khalid", "خالد"), ("Omar", "عمر"), ("Yousef", "يوسف"),
         ("Saeed", "سعيد"), ("Rashid", "راشد"), ("Tariq", "طارق"), ("Hassan", "حسن"), ("Karim", "كريم"),
         ("Fatima", "فاطمة"), ("Mariam", "مريم"), ("Aisha", "عائشة"), ("Noura", "نورة"), ("Layla", "ليلى"),
         ("Huda", "هدى"), ("Sara", "سارة"), ("Nadia", "نادية"), ("Zainab", "زينب"), ("Dina", "دينا"),
         ("Rajesh", "راجيش"), ("Priya", "بريا"), ("Anil", "أنيل"), ("Deepa", "ديبا"), ("Imran", "عمران"),
         ("Sana", "سناء"), ("Daniel", "دانيال"), ("Olivia", "أوليفيا"), ("James", "جيمس"), ("Emma", "إيما"),
         ("Michael", "مايكل"), ("Sophie", "صوفي"), ("Ivan", "إيفان"), ("Elena", "إيلينا"), ("Carlos", "كارلوس"),
         ("Maria", "ماريا"), ("Farid", "فريد"), ("Lina", "لينا"), ("Samir", "سمير"), ("Rana", "رنا")]
FAMILY = [("Haddad", "حداد"), ("Khoury", "خوري"), ("Nasser", "ناصر"), ("Saleh", "صالح"), ("Rahman", "رحمن"),
          ("Sharma", "شارما"), ("Patel", "باتيل"), ("Khan", "خان"), ("Fernandes", "فرنانديز"), ("Smith", "سميث"),
          ("Brown", "براون"), ("Miller", "ميلر"), ("Petrov", "بتروف"), ("Wang", "وانغ"), ("Garcia", "غارسيا"),
          ("Silva", "سيلفا"), ("Aziz", "عزيز"), ("Karimi", "كريمي"), ("Darwish", "درويش"), ("Sabbagh", "صباغ"),
          ("Najjar", "نجار"), ("Hakim", "حكيم"), ("Mansour", "منصور"), ("Farouk", "فاروق"), ("Qasim", "قاسم"),
          ("Yilmaz", "يلماز"), ("Okafor", "أوكافور"), ("Mensah", "منساه"), ("Tanaka", "تاناكا"), ("Kim", "كيم"),
          ("Rossi", "روسي"), ("Dubois", "دوبوا"), ("Schmidt", "شميت"), ("Novak", "نوفاك"), ("Costa", "كوستا"),
          ("Bakr", "بكر"), ("Jaber", "جابر"), ("Salem", "سالم"), ("Hamdan", "حمدان"), ("Yousif", "يوسف")]
COMPANY = [("Saffron", "سافرون"), ("Tamarind", "تمارند"), ("Juniper", "جونيبر"), ("Lantern", "لانترن"),
           ("Pebble", "بيبل"), ("Marigold", "ماريغولد"), ("Cedarline", "سيدارلاين"), ("Kestrel", "كيستريل")]
BUILDING = [("Saffron Court", "سافرون كورت"), ("Lantern Residence", "لانترن ريزيدنس"),
            ("Pebble Heights", "بيبل هايتس"), ("Quillstone Tower", "برج كويلستون"),
            ("Marigold House", "ماريغولد هاوس"), ("Tamarind Gardens", "تمارند غاردنز"),
            ("Juniper Point", "جونيبر بوينت"), ("Cedarline Tower", "برج سيدارلاين"),
            ("Kestrel Views", "كيستريل فيوز"), ("Opaline Residence", "أوبالين ريزيدنس"),
            ("Brindle Court", "بريندل كورت"), ("Larkspur Tower", "برج لاركسبر"),
            ("Thistledown House", "ثيسلداون هاوس"), ("Wrenfield Residence", "رينفيلد ريزيدنس")]
AREA = [("Wadi Al Zaafaran", "وادي الزعفران"), ("Marsa Al Fanar", "مرسى الفنار"), ("Tilal Al Nada", "تلال الندى"),
        ("Hadaeq Al Yasmin", "حدائق الياسمين"), ("Hay Al Qandeel", "حي القنديل"), ("Sahil Al Mahar", "ساحل المحار"),
        ("Rawdat Al Ghaf", "روضة الغاف"), ("Madinat Al Shorouq", "مدينة الشروق")]
BANK = [("First Specimen Bank", "بنك النموذج الأول"), ("Harbour Specimen Bank", "بنك الميناء النموذجي"),
        ("Palm Specimen Bank", "بنك النخيل النموذجي"), ("Gulfline Specimen Bank", "بنك خط الخليج النموذجي")]
PROPERTY_TYPE = [("Studio", "استوديو"), ("1 Bedroom Apartment", "شقة بغرفة نوم واحدة"),
                 ("2 Bedroom Apartment", "شقة بغرفتي نوم"), ("3 Bedroom Apartment", "شقة بثلاث غرف نوم"),
                 ("Townhouse", "تاون هاوس"), ("Villa", "فيلا")]
PAYMENT = [("Cash", "نقداً"), ("Cheque", "شيك"), ("Bank Transfer", "تحويل بنكي")]
UTILITY_ISSUER = ("Specimen Electricity and Water", "النموذجية للكهرباء والماء")
OA_ISSUER = ("Specimen Owners Association Management", "إدارة جمعية الملاك (نموذج)")


def person(rng):
    g, f = rng.choice(GIVEN), rng.choice(FAMILY)
    return {"en": g[0] + " " + f[0], "ar": g[1] + " " + f[1]}


def company(rng):
    c = rng.choice(COMPANY)
    return {"en": c[0] + " Properties LLC (Specimen)", "ar": c[1] + " للعقارات ذ.م.م (نموذج)"}


def pair(p):
    return {"en": p[0], "ar": p[1]}


def day(rng, first=datetime.date(2025, 1, 1), span=900):
    return first + datetime.timedelta(days=rng.randrange(span))


def add_months(d, months):
    y, m = divmod(d.month - 1 + months, 12)
    y, m = d.year + y, m + 1
    last = [31, 29 if y % 4 == 0 and (y % 100 or y % 400 == 0) else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][m - 1]
    return datetime.date(y, m, min(d.day, last))


def serial(rng, tag, digits=6):
    return "SP-%s-%s" % (tag, "".join(rng.choice("0123456789") for _ in range(digits)))


def unit(rng):
    floor = rng.randint(1, 48)
    return "%d%02d" % (floor, rng.randint(1, 12)) if rng.random() < 0.8 else "%s-%d%02d" % (
        rng.choice("ABCT"), floor, rng.randint(1, 9))


def rent(rng):
    return rng.choice([32, 38, 42, 45, 48, 52, 55, 60, 65, 68, 72, 75, 80, 85, 90, 95, 105, 110, 120, 135, 150,
                       165, 180, 210, 240, 280, 320]) * 1000 + rng.choice([0, 0, 0, 0, 500, 250, 750])


def words(fils):
    return {"en": english.words(fils, only=True), "ar": arabic.words(fils, frame=True)}


def wrong_words(rng, fils):
    """An amount in words that disagrees with the figures: a slip of the kind a clerk makes."""
    dirhams = fils // 100
    slips = [dirhams * 10, dirhams + 1000, dirhams - 100 if dirhams > 1000 else dirhams + 100]
    s = str(dirhams)
    if len(s) > 2 and s[0] != s[1]:
        slips.append(int(s[1] + s[0] + s[2:]))
    other = rng.choice([x for x in slips if x != dirhams and x > 0])
    return words(other * 100 + fils % 100), other * 100 + fils % 100


def tenancy_contract(rng):
    start = day(rng)
    annual = rent(rng) * 100
    return {
        "contract_number": serial(rng, "TC"),
        "issue_date": start - datetime.timedelta(days=rng.randint(3, 30)),
        "landlord_name": company(rng) if rng.random() < 0.4 else person(rng),
        "tenant_name": person(rng),
        "building_name": pair(rng.choice(BUILDING)), "unit_number": unit(rng), "area_name": pair(rng.choice(AREA)),
        "property_type": pair(rng.choice(PROPERTY_TYPE)),
        "start_date": start, "end_date": add_months(start, 12) - datetime.timedelta(days=1),
        "annual_rent": annual, "amount_in_words": words(annual),
        "security_deposit": annual // 100 // 20 * 100,
        "number_of_cheques": rng.choice([1, 2, 3, 4, 4, 6, 12]),
    }


def rent_receipt(rng):
    amount = rent(rng) // rng.choice([1, 2, 3, 4, 4, 6, 12]) * 100 + rng.choice([0, 0, 0, 50, 25])
    start = day(rng)
    method = rng.choice(PAYMENT)
    out = {
        "receipt_number": serial(rng, "RC"), "issue_date": start - datetime.timedelta(days=rng.randint(0, 10)),
        "payer_name": person(rng), "payee_name": company(rng) if rng.random() < 0.5 else person(rng),
        "amount": amount, "amount_in_words": words(amount), "payment_method": pair(method),
        "period_start": start, "period_end": add_months(start, rng.choice([1, 3, 4, 6, 12])) - datetime.timedelta(days=1),
        "unit_number": unit(rng), "building_name": pair(rng.choice(BUILDING)),
    }
    if method[0] == "Cheque":
        out["cheque_number"] = serial(rng, "CQ")
    return out


def utility_bill(rng):
    issue = day(rng)
    kwh, gallons = rng.randint(180, 4200), rng.randint(900, 16000)
    elec = round(kwh * rng.choice([23, 28, 32, 38]) + kwh * 6.5)          # fils; invented tariff
    water = round(gallons * rng.choice([3.5, 4.0, 4.6]) + gallons * 0.6)
    sewer = round(gallons * 1.5)
    housing = rng.choice([32, 42, 48, 55, 65, 75, 90, 120]) * 1000 * 100 * 5 // 100 // 12
    vat = round((elec + water + sewer) * 0.05)
    return {
        "account_number": serial(rng, "AC", 9), "bill_number": serial(rng, "UB", 8),
        "issue_date": issue, "due_date": issue + datetime.timedelta(days=14),
        "customer_name": person(rng), "unit_number": unit(rng), "building_name": pair(rng.choice(BUILDING)),
        "electricity_kwh": kwh, "water_gallons": gallons,
        "electricity_amount": elec, "water_amount": water, "sewerage_amount": sewer, "housing_fee": housing,
        "vat_amount": vat, "total_due": elec + water + sewer + housing + vat,
    }


def service_charge_notice(rng):
    issue = day(rng)
    quarter = datetime.date(issue.year, 3 * ((issue.month - 1) // 3) + 1, 1)
    sqft = rng.choice([410, 465, 520, 688, 742, 815, 905, 1040, 1180, 1325, 1560, 1890, 2240])
    rate = rng.randint(900, 2600)                                         # fils per sq ft a year; invented
    charge = round(sqft * rate / 4)
    previous = rng.choice([0, 0, 0, charge, round(charge * 0.5)])
    return {
        "notice_number": serial(rng, "SC"), "issue_date": issue, "due_date": issue + datetime.timedelta(days=30),
        "owner_name": person(rng), "unit_number": unit(rng), "building_name": pair(rng.choice(BUILDING)),
        "unit_area_sqft": sqft, "rate_per_sqft": rate,
        "period_start": quarter, "period_end": add_months(quarter, 3) - datetime.timedelta(days=1),
        "service_charge_amount": charge, "previous_balance": previous, "total_due": charge + previous,
    }


def cheque(rng):
    amount = rent(rng) // rng.choice([1, 2, 3, 4, 4, 6, 12]) * 100
    return {
        "cheque_number": serial(rng, "CQ"), "issue_date": day(rng),
        "pay_to": company(rng) if rng.random() < 0.5 else person(rng),
        "amount": amount, "amount_in_words": words(amount), "drawer_name": person(rng),
        "account_number": serial(rng, "AC", 10), "bank_name": pair(rng.choice(BANK)),
    }


MAKERS = {"tenancy_contract": tenancy_contract, "rent_receipt": rent_receipt, "utility_bill": utility_bill,
          "service_charge_notice": service_charge_notice, "cheque": cheque}


def plan():
    """The fixed list of documents: id, type, layout, language, condition, split."""
    docs = []
    for doc_type, info in DOC_TYPES.items():
        seen = PER_TYPE - HELD_OUT_PER_TYPE
        order = list(range(seen))
        random.Random("%d:split:%s" % (SEED, doc_type)).shuffle(order)
        split_of = {}
        for rank, i in enumerate(order):
            split_of[i] = "train" if rank < 60 else "validation" if rank < 72 else "test"
        for i in range(PER_TYPE):
            rng = random.Random("%d:plan:%s:%d" % (SEED, doc_type, i))
            held = i >= seen
            docs.append({
                "id": "%s-%04d" % (info["prefix"], i + 1), "doc_type": doc_type,
                "layout": HELD_OUT_LAYOUT if held else "ABC"[i % 3],
                "language": ("bi", "en", "bi", "ar")[(i // 3 if not held else i) % 4],
                "condition": "photo" if rng.random() < 0.4 else "scan",
                "split": "test" if held else split_of[i],
            })
    return docs


def record(doc):
    """The invented content of one planned document."""
    rng = random.Random("%d:doc:%s" % (SEED, doc["id"]))
    values = MAKERS[doc["doc_type"]](rng)
    checks = {}
    if doc["doc_type"] in ("rent_receipt", "cheque"):
        slip = rng.random() < 0.08
        checks["words_agree_with_figures"] = not slip
        if slip:
            values["amount_in_words"], checks["words_say_fils"] = wrong_words(rng, values["amount"])
    out = dict(doc)
    out["values"] = {k: values[k] for k in TYPE_FIELDS[doc["doc_type"]] if k in values}
    out["checks"] = checks
    return out


def truth(rec):
    """Ground truth as the scorer reads it: a canonical value and the accepted spellings for each field."""
    lang = rec["language"]
    fields = {}
    for key, v in rec["values"].items():
        k = kind(key)
        if k == "date":
            fields[key] = {"kind": k, "value": v.isoformat()}
        elif k == "amount":
            fields[key] = {"kind": k, "value": "%d.%02d" % divmod(v, 100)}
        elif k in ("number", "int"):
            fields[key] = {"kind": k, "value": str(v)}
        elif k == "id":
            fields[key] = {"kind": k, "value": v}
        else:
            shown = [v[x] for x in (("en", "ar") if lang == "bi" else (lang,))]
            fields[key] = {"kind": k, "value": shown[0], "accept": shown}
    return fields
