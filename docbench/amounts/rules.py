"""The rules behind the Arabic and English amounts, each with its sources.

Every word the generator writes carries the ids of the rules that decided its
form. `status` says how firm a rule is:

  settled   the grammar references agree and UAE official usage matches
  usage     a convention of cheques and official texts, not a grammar rule
  choice    references or usage differ; we chose one form and accept others

Source keys (G1 ... ) are listed in SOURCES.md.
"""

RULES = [
    # id, short name, statement, example, sources, status
    ("R01", "one-after-noun",
     "One is not placed before the noun as a counting word. The noun stands in the singular; on a "
     "cheque «واحد» follows it as an adjective so that the amount is spelt out. The noun alone "
     "(درهم) is accepted.",
     "درهم واحد", "G1 G5 G6", "choice"),
    ("R02", "two-is-the-dual",
     "Two is expressed by the dual of the noun; «اثنان» is not placed before the noun. «اثنان» "
     "after the dual, for emphasis (درهمان اثنان), is accepted.",
     "درهمان، ألفان", "G1 G5 G6", "choice"),
    ("R03", "three-to-ten",
     "3 to 10 take the gender opposite to the singular of the noun (so ثلاثة، عشرة before masculine "
     "nouns) and the noun follows in the plural.",
     "ثلاثة دراهم، عشرة آلاف", "G2 G3 G5", "settled"),
    ("R04", "eleven-twelve",
     "11 and 12 agree with the noun in both parts (أحد عشر، اثنا عشر); the noun follows in the "
     "accusative singular.",
     "أحد عشر درهماً", "G2 G3 G5", "settled"),
    ("R05", "thirteen-to-nineteen",
     "In 13 to 19 the first part takes the opposite gender and «عشر» agrees with the noun; the noun "
     "follows in the accusative singular.",
     "ثلاثة عشر درهماً", "G2 G3 G5", "settled"),
    ("R06", "tens",
     "The tens 20 to 90 do not change for gender; the noun follows in the accusative singular.",
     "عشرون درهماً", "G2 G5", "settled"),
    ("R07", "units-before-tens",
     "From 21 to 99 the unit comes first and the ten follows after «و»; the unit keeps its own "
     "rule (واحد and اثنان agree, 3 to 9 take the opposite gender).",
     "خمسة وعشرون درهماً", "G2 G3 G5", "settled"),
    ("R08", "hundred-thousand-noun",
     "After a hundred, a thousand, a million or a billion the noun follows in the genitive singular.",
     "مائة درهم، ألف درهم", "G2 G5", "settled"),
    ("R09", "dual-in-construct",
     "A dual number word directly before its noun is in construct and loses its final ن.",
     "مائتا درهم، ألفا درهم", "G6 G7", "settled"),
    ("R10", "last-word-governs",
     "In a compound number the form of the noun follows the last number word.",
     "مائة وخمسة دراهم، ألف ومائتا درهم", "G4 G5", "settled"),
    ("R11", "order-and-waw",
     "The largest part comes first. Parts are joined by «و» written attached to the next word, "
     "with no space after it and no comma before it.",
     "ألف وخمسمائة", "G5 G6", "settled"),
    ("R12", "scale-word-is-a-noun",
     "ألف، مليون and مليار are themselves counted nouns and take the form their own count needs.",
     "ثلاثة آلاف، أحد عشر ألفاً، مائة ألف", "G2 G5 G6", "settled"),
    ("R13", "scale-word-before-currency",
     "A scale word counted by 11 to 99 is written «ألفاً» only when «و» follows; directly before "
     "the currency name it is in construct and has no tanween.",
     "أحد عشر ألف درهم؛ اثنا عشر ألفاً وخمسمائة درهم", "G6", "settled"),
    ("R14", "one-or-two-after-a-round-part",
     "When the amount ends in 01 or 02 after a round part, the round part takes the noun and the "
     "one or two dirhams are added after it. «مائة ودرهم» and «مائة ودرهم واحد» are accepted.",
     "مائة درهم ودرهم، ألف درهم ودرهمان", "G1 G6", "choice"),
    ("R15", "scale-counted-by-101",
     "A scale word counted by a number ending in 01 or 02 follows the round part and is repeated "
     "for the one or two, so that the words cannot be read as another number. Repeating it after "
     "any hundreds (مائة ألف وثلاثة آلاف for 103,000) is accepted.",
     "مائة ألف وألف (101,000)، مائة ألف وألفان (102,000)", "G6", "settled"),
    ("R16", "hundreds-in-one-word",
     "300 to 900 are written as one word.",
     "ثلاثمائة، ثمانمائة", "G8", "settled"),
    ("R17", "hundred-spelling",
     "«مائة» with the silent alif is the spelling of UAE federal legislation. «مئة», the spelling "
     "the language academies prefer, is accepted.",
     "مائة / مئة", "G7 G8", "choice"),
    ("R18", "fils-part",
     "Fils follow the dirhams after «و» and take their own agreement. An amount under one dirham "
     "is written in fils alone.",
     "ألف وخمسمائة درهم وخمسون فلساً", "G10 G12", "usage"),
    ("R19", "fils-plural",
     "The plural after 3 to 10 is «فلوس», as the Central Bank of the UAE writes it. The classical "
     "plural of paucity «أفلس» is accepted.",
     "خمسة فلوس", "G10 G13", "choice"),
    ("R20", "cheque-frame",
     "On a cheque the amount opens with «فقط» and closes with «لا غير», so nothing can be added "
     "before or after it.",
     "فقط ألف درهم لا غير", "G11 G12", "usage"),
    ("R21", "zero",
     "Zero is written «صفر درهم».",
     "صفر درهم", "G6", "choice"),
    ("R22", "tanween-alif",
     "The accusative singular of the noun is written with its alif. The tanween mark may sit on "
     "the alif (درهماً, as on Central Bank pages), before it (درهمًا) or be left out (درهما); a "
     "noun without the alif (درهم) is wrong after 11 to 99.",
     "درهماً / درهمًا / درهما", "G10 G2", "settled"),
    ("R23", "billion-word",
     "10⁹ is «مليار». «بليون», which some UAE texts use, is accepted.",
     "مليار درهم", "G6", "choice"),
    ("R24", "nominative-on-cheques",
     "After «فقط» on a cheque, and where the amount is the subject or predicate of its sentence, "
     "number words that show case are nominative.",
     "عشرون، مائتان، اثنا عشر، ألفان", "G6 G2", "usage"),
    ("R25", "genitive-in-a-sentence",
     "After a preposition or as the second term of a construct (بمبلغ …, قيمة …), number words "
     "that show case are genitive: the tens end in ـين, duals in ـين (ـي in construct) and 12 is "
     "«اثني عشر». 11 and 13 to 19 do not change.",
     "بمبلغ عشرين ألف درهم؛ بمبلغ ألفي درهم", "G2 G3 G5", "settled"),
    ("R26", "hamzat-wasl",
     "«اثنان» and «اثنا عشر» begin with a connecting alif, written without a hamza.",
     "اثنان (not إثنان)", "G14", "settled"),
    # English
    ("E01", "hyphenated-tens",
     "Compound numbers from twenty-one to ninety-nine are hyphenated.",
     "twenty-five", "G16", "settled"),
    ("E02", "british-and",
     "British style puts \"and\" after hundred and before a last part under 100. The American "
     "style without it is accepted.",
     "one thousand five hundred and one", "G15", "choice"),
    ("E03", "dirham-plural",
     "One dirham, two dirhams; \"fils\" is the same in singular and plural.",
     "one dirham and one fils", "G10", "settled"),
    ("E04", "only",
     "On a cheque the English amount closes with \"only\".",
     "Five thousand dirhams only", "G12", "usage"),
]

RULE_IDS = [r[0] for r in RULES]
BY_ID = {r[0]: dict(zip(("id", "name", "statement", "example", "sources", "status"), r)) for r in RULES}
