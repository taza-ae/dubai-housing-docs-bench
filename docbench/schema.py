"""Document types, their fields, and the label wordings of the four layouts.

Each field: key, kind, four English labels (layouts A, B, C, D), four Arabic labels.
Layout D is used only in the test split, so its wordings are never seen in train or validation.

Kinds decide how the scorer compares values:
  id      letters and digits, case and separators ignored
  date    any common written form, compared as a calendar day
  amount  money in dirhams, compared to the fils
  number  a quantity, compared numerically
  int     a whole number
  name    a person or organisation; the English or the Arabic spelling on the document is accepted
  text    a short phrase; either language accepted
  words   an amount written in words; either language accepted
"""

LAYOUTS = ("A", "B", "C", "D")
HELD_OUT_LAYOUT = "D"
LANGUAGES = ("bi", "en", "ar")

DOC_TYPES = {
    "tenancy_contract": {
        "prefix": "tc",
        "title": (("Tenancy Contract", "Residential Lease Agreement", "Tenancy Agreement", "Contract of Lease"),
                  ("عقد إيجار", "اتفاقية إيجار سكني", "اتفاقية إيجار", "عقد إجارة")),
        "page": "a4",
    },
    "rent_receipt": {
        "prefix": "rr",
        "title": (("Rent Receipt", "Receipt Voucher", "Payment Receipt", "Acknowledgement of Rent Received"),
                  ("إيصال إيجار", "سند قبض", "إيصال دفع", "إقرار باستلام الإيجار")),
        "page": "a5",
    },
    "utility_bill": {
        "prefix": "ub",
        "title": (("Electricity and Water Bill", "Utility Bill", "Monthly Statement", "Consumption Invoice"),
                  ("فاتورة الكهرباء والماء", "فاتورة الخدمات", "كشف شهري", "فاتورة الاستهلاك")),
        "page": "a4",
    },
    "service_charge_notice": {
        "prefix": "sc",
        "title": (("Service Charge Notice", "Service Charge Invoice", "Owners Association Levy", "Notice of Service Fees Due"),
                  ("إشعار رسوم الخدمات", "فاتورة رسوم الخدمات", "اشتراك جمعية الملاك", "إشعار استحقاق رسوم الخدمات")),
        "page": "a4",
    },
    "cheque": {
        "prefix": "ch",
        "title": (("Cheque", "Cheque", "Cheque", "Cheque"), ("شيك", "شيك", "شيك", "شيك")),
        "page": "slip",
    },
}

F = {
    # shared
    "issue_date": ("date", ("Date", "Issue Date", "Dated", "Issued On"),
                   ("التاريخ", "تاريخ الإصدار", "بتاريخ", "صدر في")),
    "due_date": ("date", ("Due Date", "Pay By", "Payment Due", "Last Day to Pay"),
                 ("تاريخ الاستحقاق", "يسدد قبل", "استحقاق السداد", "آخر موعد للسداد")),
    "building_name": ("text", ("Building", "Building Name", "Property", "Premises"),
                      ("المبنى", "اسم المبنى", "العقار", "العين")),
    "unit_number": ("id", ("Unit No.", "Apartment No.", "Unit", "Flat Number"),
                    ("رقم الوحدة", "رقم الشقة", "الوحدة", "رقم المسكن")),
    "area_name": ("text", ("Area", "Location", "District", "Community"),
                  ("المنطقة", "الموقع", "الحي", "المجمع")),
    # tenancy contract
    "contract_number": ("id", ("Contract No.", "Agreement Number", "Contract Ref.", "Tenancy Reference"),
                        ("رقم العقد", "رقم الاتفاقية", "مرجع العقد", "مرجع الإيجار")),
    "landlord_name": ("name", ("Landlord", "Lessor", "Owner / Landlord", "First Party (Lessor)"),
                      ("المؤجر", "المؤجر", "المالك / المؤجر", "الطرف الأول (المؤجر)")),
    "tenant_name": ("name", ("Tenant", "Lessee", "Tenant Name", "Second Party (Lessee)"),
                    ("المستأجر", "المستأجر", "اسم المستأجر", "الطرف الثاني (المستأجر)")),
    "property_type": ("text", ("Property Type", "Unit Type", "Type", "Description"),
                      ("نوع العقار", "نوع الوحدة", "النوع", "الوصف")),
    "start_date": ("date", ("From", "Start Date", "Commencement", "Tenancy Starts"),
                   ("من", "تاريخ البدء", "بداية العقد", "يبدأ الإيجار في")),
    "end_date": ("date", ("To", "End Date", "Expiry", "Tenancy Ends"),
                 ("إلى", "تاريخ الانتهاء", "نهاية العقد", "ينتهي الإيجار في")),
    "annual_rent": ("amount", ("Annual Rent", "Yearly Rent", "Rent per Year", "Contract Value"),
                    ("الإيجار السنوي", "الأجرة السنوية", "بدل الإيجار السنوي", "قيمة العقد")),
    "security_deposit": ("amount", ("Security Deposit", "Deposit", "Refundable Deposit", "Security Amount"),
                         ("مبلغ التأمين", "التأمين", "تأمين مسترد", "قيمة التأمين")),
    "number_of_cheques": ("int", ("No. of Cheques", "Payments", "Number of Instalments", "Cheques"),
                          ("عدد الشيكات", "عدد الدفعات", "عدد الأقساط", "الشيكات")),
    "amount_in_words": ("words", ("Amount in Words", "In Words", "The Sum of", "Written Amount"),
                        ("المبلغ بالحروف", "كتابةً", "مبلغ وقدره", "المبلغ كتابةً")),
    # rent receipt
    "receipt_number": ("id", ("Receipt No.", "Voucher No.", "Receipt Ref.", "Acknowledgement No."),
                       ("رقم الإيصال", "رقم السند", "مرجع الإيصال", "رقم الإقرار")),
    "payer_name": ("name", ("Received From", "Received with thanks from", "Payer", "Paid By"),
                   ("استلمنا من", "استلمنا مع الشكر من", "الدافع", "المدفوع من")),
    "payee_name": ("name", ("Received By", "On Behalf Of", "Landlord", "Beneficiary"),
                   ("المستلم", "بالنيابة عن", "المؤجر", "المستفيد")),
    "amount": ("amount", ("Amount", "Amount Received", "Sum", "Value"),
               ("المبلغ", "المبلغ المستلم", "المبلغ", "القيمة")),
    "payment_method": ("text", ("Payment Method", "Paid By Means Of", "Mode of Payment", "Settled Via"),
                       ("طريقة الدفع", "وسيلة الدفع", "طريقة السداد", "تم السداد عبر")),
    "cheque_number": ("id", ("Cheque No.", "Cheque Number", "Chq. No.", "Cheque Serial"),
                      ("رقم الشيك", "رقم الشيك", "رقم الشيك", "الرقم التسلسلي للشيك")),
    "period_start": ("date", ("Period From", "For the Period From", "Covers From", "Rent Period Begins"),
                     ("الفترة من", "عن الفترة من", "يغطي من", "تبدأ فترة الإيجار")),
    "period_end": ("date", ("Period To", "Until", "Covers To", "Rent Period Ends"),
                   ("الفترة إلى", "حتى", "يغطي إلى", "تنتهي فترة الإيجار")),
    # utility bill
    "account_number": ("id", ("Account No.", "Account Number", "Customer Account", "Service Account"),
                       ("رقم الحساب", "رقم الحساب", "حساب العميل", "حساب الخدمة")),
    "bill_number": ("id", ("Bill No.", "Invoice Number", "Statement No.", "Invoice Ref."),
                    ("رقم الفاتورة", "رقم الفاتورة", "رقم الكشف", "مرجع الفاتورة")),
    "customer_name": ("name", ("Customer", "Customer Name", "Account Holder", "Billed To"),
                      ("العميل", "اسم العميل", "صاحب الحساب", "الفاتورة باسم")),
    "electricity_kwh": ("number", ("Electricity (kWh)", "Electricity Used (kWh)", "kWh Consumed", "Power Consumption (kWh)"),
                        ("الكهرباء (ك.و.س)", "استهلاك الكهرباء (ك.و.س)", "الاستهلاك (ك.و.س)", "استهلاك الطاقة (ك.و.س)")),
    "water_gallons": ("number", ("Water (IG)", "Water Used (IG)", "Gallons Consumed", "Water Consumption (IG)"),
                      ("الماء (غالون)", "استهلاك الماء (غالون)", "الغالونات المستهلكة", "استهلاك المياه (غالون)")),
    "electricity_amount": ("amount", ("Electricity", "Electricity Charges", "Electricity Amount", "Power Charge"),
                           ("الكهرباء", "رسوم الكهرباء", "مبلغ الكهرباء", "رسم الطاقة")),
    "water_amount": ("amount", ("Water", "Water Charges", "Water Amount", "Water Charge"),
                     ("الماء", "رسوم الماء", "مبلغ الماء", "رسم المياه")),
    "sewerage_amount": ("amount", ("Sewerage", "Sewerage Fee", "Sewerage Amount", "Drainage Charge"),
                        ("الصرف الصحي", "رسم الصرف الصحي", "مبلغ الصرف الصحي", "رسم التصريف")),
    "housing_fee": ("amount", ("Housing Fee", "Municipality Housing Fee", "Housing Fee Amount", "Residence Fee"),
                    ("رسم السكن", "رسم السكن للبلدية", "مبلغ رسم السكن", "رسم الإقامة السكنية")),
    "vat_amount": ("amount", ("VAT 5%", "Value Added Tax (5%)", "VAT", "Tax (5%)"),
                   ("ضريبة القيمة المضافة 5%", "ضريبة القيمة المضافة (5%)", "الضريبة", "الضريبة (5%)")),
    "total_due": ("amount", ("Total Due", "Amount Payable", "Total", "Balance to Pay"),
                  ("الإجمالي المستحق", "المبلغ الواجب دفعه", "الإجمالي", "الرصيد المطلوب")),
    # service charge notice
    "notice_number": ("id", ("Notice No.", "Invoice No.", "Levy Ref.", "Notice Reference"),
                      ("رقم الإشعار", "رقم الفاتورة", "مرجع الاشتراك", "مرجع الإشعار")),
    "owner_name": ("name", ("Owner", "Unit Owner", "Owner Name", "Registered Owner"),
                   ("المالك", "مالك الوحدة", "اسم المالك", "المالك المسجل")),
    "unit_area_sqft": ("number", ("Area (sq ft)", "Unit Size (sq ft)", "Sq Ft", "Chargeable Area (sq ft)"),
                       ("المساحة (قدم مربع)", "مساحة الوحدة (قدم مربع)", "قدم مربع", "المساحة المحتسبة (قدم مربع)")),
    "rate_per_sqft": ("amount", ("Rate per sq ft", "Yearly Rate per sq ft", "Rate", "Annual Charge per sq ft"),
                      ("السعر للقدم المربع", "السعر السنوي للقدم المربع", "السعر", "الرسم السنوي للقدم المربع")),
    "service_charge_amount": ("amount", ("Service Charge", "Charge for the Period", "Levy Amount", "Fees for This Quarter"),
                              ("رسوم الخدمات", "رسوم الفترة", "مبلغ الاشتراك", "رسوم هذا الربع")),
    "previous_balance": ("amount", ("Previous Balance", "Brought Forward", "Arrears", "Carried Over"),
                         ("الرصيد السابق", "المرحّل", "المتأخرات", "المبلغ المرحّل")),
    # cheque
    "bank_name": ("name", ("Bank", "Bank", "Bank", "Bank"), ("البنك", "البنك", "البنك", "البنك")),
    "drawer_name": ("name", ("Account Name", "Account Holder", "Drawer", "Name"),
                    ("اسم الحساب", "صاحب الحساب", "الساحب", "الاسم")),
    "pay_to": ("name", ("Pay", "Pay to the order of", "Pay to", "To"),
               ("ادفعوا لأمر", "ادفعوا لأمر", "ادفعوا إلى", "إلى")),
}

TYPE_FIELDS = {
    "tenancy_contract": ["contract_number", "issue_date", "landlord_name", "tenant_name", "building_name",
                         "unit_number", "area_name", "property_type", "start_date", "end_date", "annual_rent",
                         "amount_in_words", "security_deposit", "number_of_cheques"],
    "rent_receipt": ["receipt_number", "issue_date", "payer_name", "payee_name", "amount", "amount_in_words",
                     "payment_method", "cheque_number", "period_start", "period_end", "unit_number",
                     "building_name"],
    "utility_bill": ["account_number", "bill_number", "issue_date", "due_date", "customer_name", "unit_number",
                     "building_name", "electricity_kwh", "water_gallons", "electricity_amount", "water_amount",
                     "sewerage_amount", "housing_fee", "vat_amount", "total_due"],
    "service_charge_notice": ["notice_number", "issue_date", "due_date", "owner_name", "unit_number",
                              "building_name", "unit_area_sqft", "rate_per_sqft", "period_start", "period_end",
                              "service_charge_amount", "previous_balance", "total_due"],
    "cheque": ["cheque_number", "issue_date", "pay_to", "amount", "amount_in_words", "drawer_name",
               "account_number", "bank_name"],
}


def kind(key):
    return F[key][0]


# Where one word cannot serve two papers: a "service account" belongs on a utility bill, not on a cheque.
OWN_LABEL = {
    ("cheque", "account_number", "D"): ("Drawer's Account", "حساب الساحب"),
}


def label(key, layout, lang, doc_type=None):
    """The label of a field in one layout: lang is 'en' or 'ar'."""
    own = OWN_LABEL.get((doc_type, key, layout))
    if own:
        return own[0 if lang == "en" else 1]
    i = LAYOUTS.index(layout)
    return F[key][1][i] if lang == "en" else F[key][2][i]


def title(doc_type, layout, lang):
    i = LAYOUTS.index(layout)
    return DOC_TYPES[doc_type]["title"][0 if lang == "en" else 1][i]
