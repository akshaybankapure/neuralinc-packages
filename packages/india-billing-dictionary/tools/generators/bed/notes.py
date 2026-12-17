NOTES = []


def N(id, topic, detail, examples=None, regex=None, confidence="common_practice", **extra):
    d = {"id": id, "topic": topic, "detail": detail, "examples": examples or [], "regex": regex or [], "confidence": confidence}
    d.update(extra)
    NOTES.append(d)


N("number_grouping", "Indian digit grouping (lakh/crore)",
  "Indian system groups the last three digits, then pairs: 1,23,45,678.00 = 12.345678 million. Western grouping (12,345,678.00) also appears on ERP/export documents. Strip commas before parsing; a comma after 2 digits is NOT a decimal separator. Decimal separator is always '.'; paise to 2 places.",
  ["1,23,45,678.00", "12,34,567", "5,00,000/-", "12,345,678.00"], [r"^\d{1,2}(,\d{2})*(,\d{3})(\.\d{1,2})?$", r"^\d{1,3}(,\d{3})*(\.\d{1,2})?$"], "statutory")
N("lakh_crore_abbrev", "Lakh / crore abbreviations",
  "1 lakh (lac, L, Lk) = 1,00,000; 1 crore (Cr) = 1,00,00,000 = 100 lakh; 1 arab = 100 crore (rare). 'Rs 2.5 L' = 2,50,000; 'Rs 1.2 Cr' = 1,20,00,000. 'K' = thousand in modern usage. Beware 'Cr' also means Credit in ledgers — disambiguate by position (after amount in balance column = credit).",
  ["2.5 L", "1.2 Cr", "50K", "3 lac"], [r"(?i)\b(\d+(\.\d+)?)\s*(lakh|lac|lacs|lakhs|L)\b", r"(?i)\b(\d+(\.\d+)?)\s*(crore|cr)\b"])
N("currency_symbols", "Currency markers",
  "₹ (U+20B9), Rs, Rs., Rs.-, INR, रु., रू., ₹., ரூ (Tamil), রু (Bengali — also ৳ taka for Bangladesh), રૂ. (Gujarati), ರೂ (Kannada), రూ (Telugu), രൂ (Malayalam). OCR often reads ₹ as '?', 'Z', '2', 'R' or drops it — a leading '2' before an amount on a POS slip may be the rupee sign.",
  ["₹ 1,250.00", "Rs. 450/-", "INR 12,000", "रु. ५००", "ரூ. 200"], [r"(₹|\bRs\.?-?|\bINR\b|रु\.?|रू\.?|ரூ\.?|રૂ\.?|ರೂ\.?|రూ\.?|രൂ\.?)\s*([0-9][0-9,]*(\.[0-9]{1,2})?)"])
N("slash_dash_suffix", "'/-' suffix and 'only'",
  "'/-' after a rupee amount means 'no paise' (Rs 500/- = 500.00). '=/-' and '/=' variants occur. 'Only' ends amount-in-words. Do not read '/-' as a fraction or minus.",
  ["Rs. 500/-", "1250/=", "5000=/-"], [r"(\d[\d,]*)\s*(/-|/=|=/-)"])
N("negative_amounts", "Negative amounts",
  "Negatives appear as (1,234.00), -1,234.00, 1,234.00 Cr/Dr (ledger), 'Less:' prefix lines, or red ink on handwritten bills (lost in B/W scan). Round-off may be '(-)0.40' or '-0.40'. Credit notes may print positive values with title 'Credit Note' — sign comes from document type.",
  ["(1,234.00)", "Less: Discount 250.00", "1,200.00 Cr", "(-) 0.45"], [r"\(\s*[0-9][0-9,]*(\.[0-9]+)?\s*\)", r"(?i)\b(less|minus)\s*[:\-]", r"(?i)[0-9][0-9,]*(\.[0-9]+)?\s*(Cr|Dr)\b"])
N("paise_rounding", "Paise and rounding",
  "Taxes computed to paise (2 dp); invoice total rounded to nearest rupee with a 'Round Off' line (|r| < 1). Some POS round to 50 paise or 1 rupee; fuel bills to paise. Legacy 'anna' (1/16 rupee) and 'pai' appear only in old bahis and Bengali jewellery 'ana' weights.",
  ["Total 1,234.56 Round off -0.56 Net 1,234.00"])
N("indic_digits", "Indic digit scripts",
  "Map to 0-9: Devanagari ०१२३४५६७८९ (Hindi/Marathi/Marwari/Nepali); Gujarati ૦૧૨૩૪૫૬૭૮૯; Gurmukhi ੦੧੨੩੪੫੬੭੮੯; Bengali/Assamese ০১২৩৪৫৬৭৮৯; Odia ୦୧୨୩୪୫୬୭୮୯; Telugu ౦౧౨౩౪౫౬౭౮౯; Kannada ೦೧೨೩೪೫೬೭೮೯; Malayalam ൦൧൨൩൪൫൬൭൮൯; Tamil ௦௧௨௩௪௫௬௭௮௯ (Tamil also has ௰=10, ௱=100, ௲=1000 in old ledgers); Urdu/Arabic-Indic ۰۱۲۳۴۵۶۷۸۹. Mahajani/Modi/Sarafi scripts in old bahis use their own numerals and fraction marks — flag for manual review.",
  ["२,५००", "૧૨૫૦", "১০০০", "௧௨௫"], [r"[०-९૦-૯੦-੯০-৯୦-୯౦-౯೦-೯൦-൯௦-௯۰-۹]+"], "statutory")
N("spoken_fractions", "Spoken fraction words on handwritten bills",
  "Hindi/Urdu/Gujarati/Marathi: sava = +1/4 (sava kilo = 1.25 kg), saadhe/sadde = +1/2 (saadhe teen = 3.5), paune/paune = -1/4 of next (paune do = 1.75), dedh/dodh = 1.5, dhai/adhi = 2.5, aadha = 0.5, pav/paav = 1/4, paun = 3/4. Gujarati: savaa, saadaa, paunaa, dodh, adhi. Symbols ½ ¼ ¾ and 1½ appear.",
  ["dedh kilo = 1.5 kg", "paune do sau = 175", "saadhe paanch hazar = 5,500", "1½ kg"], [r"(?i)\b(sava|saadhe|sadhe|sade|paune|dedh|dhai|adhai|aadha|adha|paav|pav|dodh|adhi)\b", r"[½¼¾]"], "regional_practice")
N("date_formats", "Dates on Indian bills",
  "Default DD/MM/YYYY; variants DD-MM-YY, DD.MM.YYYY, DD/MM/YY, D-MMM-YY (16-Dec-26), DD MMM YYYY, 'Dt. 16/12/26'. ISO YYYY-MM-DD in JSON/ERP exports; e-invoice JSON uses DD/MM/YYYY. MM/DD only on US/foreign documents (commercial invoices from US suppliers, some airline tickets) — when first part > 12 the order is unambiguous; otherwise prefer DD/MM. Hindi month names: जनवरी फरवरी मार्च अप्रैल मई जून जुलाई अगस्त सितंबर अक्टूबर नवंबर दिसंबर.",
  ["16/12/2026", "16-12-26", "16.12.2026", "16-Dec-2026", "2026-12-16", "16 दिसंबर 2026"], [r"\b(0?[1-9]|[12]\d|3[01])[/\-.](0?[1-9]|1[0-2])[/\-.](\d{2}|\d{4})\b", r"(?i)\b(0?[1-9]|[12]\d|3[01])[\s\-]?(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*[\s\-,]*(\d{2}|\d{4})\b"], "common_practice")
N("financial_year", "Indian financial year and assessment year",
  "FY runs 1 April - 31 March, written 2025-26, FY26, 25-26, 2526. GST invoice series unique per FY; credit-note cut-off 30 November after FY end. Assessment year (AY) = FY + 1 under the 1961 Act; the Income-tax Act 2025 (from 1 Apr 2026) uses 'tax year' instead of previous year/AY (verify terminology on forms).",
  ["FY 2025-26", "25-26", "AY 2026-27", "Tax Year 2026-27"], [r"\b(20)?\d{2}\s?[-/]\s?(20)?\d{2}\b"], "statutory")
N("diwali_year", "Diwali-to-Diwali accounting year (traditional traders)",
  "Gujarati, Marwari and some Maharashtrian/Sindhi trading families keep bahis from the day after Diwali (Kartik Sud 1, Gujarati new year / Labh Pancham for opening) to Diwali — 'Samvat' year. Bengal traders open 'haalkhata' on Poila Baishakh (~14/15 April). For income-tax the previous year must be the FY (since AY 1989-90), so these bahis are reconciled to FY separately; bills may still show Samvat dates.",
  ["Samvat 2083 (from ~10 Nov 2026 — verify Diwali date)", "Labh Pancham"], [r"(?i)\b(samvat|sanvat|sam\.)\s*20[6-9]\d\b"], "regional_practice")
N("vikram_samvat", "Vikram Samvat and Hindu lunisolar dates",
  "VS year = CE + 57 (until VS new year) / + 56 after. Months (amanta/purnimanta differ by region): Chaitra, Vaishakh, Jyeshtha, Ashadh, Shravan, Bhadrapad (Bhado), Ashwin (Aso/Kunwar), Kartik, Margashirsha (Agahan/Magsar), Paush (Pos), Magh, Phalgun (Fagan). Fortnights: Shukla/Sudi/Sud (waxing) and Krishna/Badi/Vad (waning), tithi 1-15 (Purnima/Poonam = full moon, Amavasya/Amas = new moon). Example 'Kartik Sud 1 Samvat 2083'. Conversion needs a panchang table — store original text and flag.",
  ["का. सु. १ सं. २०८३", "Magsar Vad 5", "Bhado Badi 3"], [r"(?i)\b(chaitra|vaishakh|baisakh|jyeshtha|jeth|ashadh|asadh|shravan|sawan|bhadrapad|bhado|ashwin|aso|kartik|katak|margashirsha|magsar|agahan|paush|pos|magh|phalgun|fagan)\b", r"(?i)\b(sud|sudi|vad|badi|shukla|krishna)\s*\d{1,2}\b"], "regional_practice")
N("other_calendars", "Other Indian calendars on bills",
  "Saka (national) calendar: Saka year = CE - 78 (Chaitra 1 = 22 March, 21 March in leap years) — on government gazettes/cheques rarely. Bengali Bangabda: CE - 593 (after Poila Baishakh ~14 Apr) / - 594 before; months Boishakh, Joishtho, Asharh, Shrabon, Bhadro, Ashshin, Kartik, Ogrohayon, Poush, Magh, Falgun, Choitro. Tamil: Chithirai (mid-Apr) ... Panguni (Chithirai, Vaikasi, Aani, Aadi, Avani, Purattasi, Aippasi, Karthigai, Margazhi, Thai, Maasi, Panguni); 60-year cycle names. Malayalam Kollam Era (ME) = CE - 825 (from Chingam ~17 Aug) / - 824; months Chingam ... Karkidakam. Hijri dates on some Urdu/Muslim-trade receipts. Nanakshahi (Punjab, rare).",
  ["1433 Bangabda", "Kollavarsham 1202", "Saka 1948"], [], "common_practice")
N("weight_notation_decimal", "Weight notation (decimal)",
  "Jewellery: grams to 3 decimals (10.250 g = 10 g 250 mg); 'gms', 'gm', 'g'. Kirana/wholesale: kg to 3 decimals (2.500 kg = 2 kg 500 g), sometimes written '2/500', '2-500' or '2 kg 500 gm'. Large: quintal to 2 dp ('12.45 qtl' = 1,245 kg), MT to 3 dp. Mandi notation 'Qtl-Kg' e.g. '45-20' = 45 qtl 20 kg (verify per bill). Weighbridges print integer kg.",
  ["10.250 g", "10 gm 250 mg", "2.500 kg", "2/500", "12.45 Qtl", "45-20"], [r"(?i)\b\d+(\.\d{1,3})?\s*(g|gm|gms|grm|kg|kgs|qtl|mt)\b", r"(?i)\b(\d+)\s*(kg|gm|g)\s*(\d+)\s*(gm|g|mg)\b"], "common_practice")
N("tola_masha_ratti", "Tola-masha-ratti strings",
  "Traditional jewellers write weight as T-M-R: '1-2-4' = 1 tola 2 masha 4 ratti = 11.6638 + 2 x 0.97198 + 4 x 0.12150 = 14.0938 g. Conversions: 1 tola = 12 masha = 96 ratti = 11.6638 g; 1 masha = 8 ratti = 0.97198 g; 1 ratti = 0.12150 g. Bengal: bhori-ana-rati (1 bhori = 16 ana = 11.664 g; 1 ana = 6 rati? verify). Silver often in tola or kg. Formula g = T x 11.6638038 + M x 0.97198365 + R x 0.12149796.",
  ["1-2-4 = 14.094 g", "0-8-0 = 7.776 g", "5 tola = 58.319 g"], [r"\b(\d{1,3})\s*-\s*(\d{1,2})\s*-\s*(\d{1,2})\b"], "regional_practice")
N("seer_maund_strings", "Maund-seer-chhatak strings",
  "Grain/traditional: 'M-S' or 'M-S-C' e.g. '5-20' = 5 maund 20 seer (= 5.5 maund); '2-4' (seer-chhatak) = 2 seer 4 chhatak. Value of maund depends on market: standard 37.3242 kg, metric-rounded 40 kg, Gujarat 'man' 20 kg — resolve from mandi/state context (see unit.maund).",
  ["5-20 man", "2 ser 4 chhatak"], [r"(?i)\b(\d+)\s*-\s*(\d{1,2})\s*(man|mann|maund|md)\b"], "regional_practice")
N("rate_basis_conventions", "Rate basis conventions by trade",
  "Gold rate per 10 g (also per gram on retail bills); silver per kg; diamonds per carat; mandi per quintal (Punjab/MP/UP), per 20 kg 'man' (Gujarat), per maund (Bengal/Bihar older); cotton per candy (356 kg) for lint, per quintal / 20 kg for kapas; steel per MT (PMT); scrap per kg; bricks per 1000; sand per brass/cft/tonne/trip; timber per cft or hoppus cft; fabric per metre; tiles per sqft/box; electricity per unit (kWh); fuel per litre; LPG per cylinder (14.2 kg domestic, 19 kg commercial); eggs per tray (30) or 100; bananas per dozen; flowers per kg/garland/'mala'; paan per 'dholi' (200 leaves — verify).",
  ["Gold 22K ₹ 72,500/10g", "Wheat ₹ 2,425/qtl", "Cotton ₹ 55,000/candy", "TMT ₹ 52,000 PMT"], [r"(?i)/\s*(10\s?g|10\s?gm|kg|qtl|mt|candy|cft|sqft|brass|1000|100)\b", r"(?i)\bPMT\b"], "regional_practice")
N("dimension_notations", "Dimension and area notations",
  "Feet-inch: 10' 6\" = 10.5 ft; 10'x12' = 120 sqft; 'L x B' in feet for flooring; tiles 600x600 mm (= 0.36 sqm, 3.875 sqft per tile); plywood 8'x4' (32 sqft); timber cft = L(ft) x W(in) x T(in) / 144; round logs hoppus cft = (girth in inches / 4)^2 x length(ft) / 144; steel bar kg/m ~ D^2/162 (D in mm); sheet kg = L(m) x W(m) x T(mm) x 7.85.",
  ["10'6\" x 12'", "600x600", "8x4x18mm", "12mm TMT 0.888 kg/m"], [r"\b\d+\s*'\s*(\d+\s*\")?\s*[x×]\s*\d+\s*'", r"\b\d{3,4}\s*[x×]\s*\d{3,4}(\s*[x×]\s*\d{1,2}(\.\d+)?)?\b"], "common_practice")
N("quantity_pack_notation", "Pack and quantity notations",
  "'1x10' (one strip of 10), '10's', '24x200g' (case of 24 packs), '2 Ctn x 12', '5+1' or '10+1' (scheme free), '1 Doz', '1 Gr' (gross), 'nag' (pieces/parcels), 'peti' (case), 'katta/bori' (bag). Pharma rate per strip; loose = rate / pack.",
  ["1x10", "24x200g", "10+1", "5 nag"], [r"(?i)\b\d+\s*[x×]\s*\d+(\.\d+)?\s*(g|gm|kg|ml|l|ltr|tab|cap)?\b", r"\b\d+\s*\+\s*\d+\b"], "common_practice")
N("tax_notation", "Tax notations",
  "'CGST @ 9%', 'SGST 9%', 'IGST @18%', 'GST 18% incl.', 'Incl. of all taxes' (MRP), 'GST extra', 'Tax Inv', 'C/S/IGST'. Legacy (pre-22 Sep 2025) bills show 12%/28% slabs and comp cess; pre-GST (before 1 Jul 2017) show VAT/CST/excise/service tax — treat as historic. 'Tax included' on POS: back-calculate.",
  ["CGST@2.5% 12.50", "IGST 18% 1,800.00", "GST Extra @18%"], [r"(?i)\b(c|s|i|ut)gst\s*@?\s*(\d{1,2}(\.\d{1,3})?)\s*%", r"(?i)incl(usive|\.)?\s+of\s+all\s+taxes", r"(?i)\b(vat|cst|service\s+tax|excise)\b"], "statutory")
N("uqc_mapping_rules", "Mapping printed units to GST UQC",
  "1) Normalise the printed unit (case, punctuation, OCR variants) and match unit.* aliases. 2) If unit has a direct UQC, use it. 3) Regional mass/area/volume units: convert to the base unit and report in KGS/QTL/MTS/GMS, SQM/SQF/SQY, LTR/KLR/CBM. 4) Package units (bag, katta, peti, dabba) keep BAG/BOX/CAN or convert to weight if the line is priced by weight. 5) Services: UQC not mandatory; use OTH/UNT if a system demands it. 6) Never convert bigha/maund/seer without state context.",
  ["40 man (Gujarat) -> 800 KGS", "5 brass -> 14.158 CBM", "2 bigha (WB) -> 28,800 SQF"], [], "common_practice")
N("ocr_common_confusions", "Common OCR confusions on Indian bills",
  "0/O/D, 1/I/l/7, 5/S, 8/B, 2/Z, 6/G, 9/g/q; '₹' -> 'R'/'Z'/'2'/'?'; 'Rs.' -> 'Rs,'; 'kg' -> 'k9'/'kq'; 'gm' -> '9m'; 'Qtl' -> 'Qt1'; 'Nos' -> 'N0s'; thermal fade drops decimal points (12.50 -> 1250) — verify with qty x rate and totals; carbon copies smear handwritten digits; Devanagari '१' (1) vs '९' (9), Gujarati '૧' vs '૯'. GSTIN position 14 is always 'Z' (OCR '2' -> 'Z').",
  ["27AAPFU0939F1Z V -> 27AAPFU0939F1ZV", "1O.25O -> 10.250"], [], "common_practice")
N("weight_units_base", "Exact base conversions used in this module",
  "1 tola = 11.6638038 g; 1 masha = 0.97198365 g; 1 ratti = 0.12149796 g; 1 seer (80 tola) = 933.104304 g; 1 maund (40 seer) = 37.32417216 kg; 1 chhatak = 58.319 g; 1 pao = 233.276 g (shops: 250 g); 1 candy = 355.61641808 kg; 1 carat = 0.2 g; 1 cft = 28.316846592 L; 1 brass = 2.8316846592 m3; 1 hoppus cft = 1.2732395 cft; 1 sqft = 0.09290304 sqm; 1 sq yd = 0.83612736 sqm; 1 acre = 4046.8564224 sqm = 43,560 sqft; 1 guntha = 1089 sqft; 1 cent/decimal = 435.6 sqft; 1 ground = 2400 sqft; 1 kanal = 5445 sqft; 1 marla = 272.25 sqft; 1 MMBtu = 293.07107 kWh; 1 barrel = 158.987294928 L.",
  [], [], "statutory")
