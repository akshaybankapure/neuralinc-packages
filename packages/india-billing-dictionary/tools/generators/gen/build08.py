import json, re, sys
from pathlib import Path
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from l08_phrases import PHRASES
from l08_abbr import ABBR_TXT

ROOT = Path(str(__import__("pathlib").Path(__file__).resolve().parents[3]))
reg = json.loads((ROOT / "modules/_registry.json").read_text())
REG_IDS = set()
for k, v in reg.items():
    if isinstance(v, dict):
        REG_IDS.update(v.keys())
NESTED = ["chg.jewellery_bullion.making_charge", "chg.jewellery_bullion.wastage", "chg.agri_mandi_apmc.arhat_commission",
          "chg.agri_mandi_apmc.market_fee", "chg.textiles_apparel.dalali"]
ADDED05 = {"chg.payment_received": "kind.payment", "chg.sales_return_adjusted": "doc.credit_note", "chg.voucher_redemption": "kind.payment",
           "chg.cancellation_fee": "kind.charge", "chg.price_escalation": "kind.charge", "chg.savings_display": "kind.informational",
           "chg.octroi_lbt_legacy": "kind.tax", "chg.pre_gst_tax_legacy": "kind.tax", "chg.kerala_flood_cess_legacy": "kind.tax"}


def resolve(x):
    """Return (registry-safe id, 05-added pointer or None)."""
    if x in ADDED05:
        return ADDED05[x], "05_universal_charges:" + x
    return x, None


ALL_STATES = [s for s in reg["states"] if s not in ("state.OT", "state.FX")]
RG = {
    "HI": ["state.UP", "state.MP", "state.RJ", "state.BR", "state.DL", "state.HR", "state.UK", "state.JH", "state.CG", "state.HP", "state.CH"],
    "GJ": ["state.GJ", "state.DH"], "MH": ["state.MH", "state.GA"], "RJ": ["state.RJ"],
    "MWR": ["state.RJ", "state.WB", "state.MH", "state.AS", "state.GJ", "state.KA", "state.TN", "state.TS"],
    "PB": ["state.PB", "state.HR", "state.CH", "state.DL"], "WB": ["state.WB", "state.TR", "state.AN"],
    "TN": ["state.TN", "state.PY"], "AP": ["state.AP", "state.TS"], "KA": ["state.KA"], "KL": ["state.KL", "state.LD"],
    "OD": ["state.OD"], "AS": ["state.AS"], "UR": ["state.UP", "state.TS", "state.JK", "state.BR", "state.DL", "state.MH", "state.KA", "state.AP"],
    "SD": ["state.GJ", "state.MH", "state.RJ", "state.MP", "state.DL"], "ALL": ALL_STATES,
}
DOMAINS = {"accounting", "mandi", "textile", "jewellery", "transport", "construction", "retail", "pharma", "general"}
LANGS = set(reg["languages"].keys())

terms, seen, nested_used = [], set(), set()
for fn in ["l08_terms_a.txt", "l08_terms_b.txt", "l08_terms_c.txt"]:
    for ln, line in enumerate((HERE / fn).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip() or line.startswith("#"):
            continue
        parts = line.split("|")
        assert len(parts) == 9, (fn, ln, len(parts), line)
        slug, text, latn, lang, regions, domain, maps_to, meaning, example = [p.strip() for p in parts]
        assert re.fullmatch(r"[a-z0-9_]+", slug), slug
        assert slug not in seen, ("dup", slug)
        seen.add(slug)
        assert lang in LANGS, (slug, lang)
        assert domain in DOMAINS, (slug, domain)
        regs = []
        for r in regions.split("+"):
            if r.startswith("state."):
                assert r in reg["states"], r
                regs.append(r)
            elif r in RG:
                regs.extend(RG[r])
            else:
                assert f"state.{r}" in reg["states"], (slug, r)
                regs.append(f"state.{r}")
        regs = list(dict.fromkeys(regs))
        mt = None if maps_to == "-" else maps_to
        added = None
        if mt:
            mt, added = resolve(mt)
            assert mt in REG_IDS or mt in NESTED, (slug, mt)
            if mt in NESTED:
                nested_used.add(mt)
        conf = "common_practice"
        if meaning.endswith("[verify]"):
            meaning = meaning[: -len("[verify]")].strip()
            conf = "verify"
        elif lang not in ("hi", "en") and domain in ("mandi", "accounting") and regs != ALL_STATES:
            conf = "regional_practice"
        terms.append({"id": f"term.{slug}", "text": text, "latn": [x.strip() for x in latn.split(";") if x.strip()],
                      "lang": lang, "regions": regs, "domain": domain, "meaning": meaning, "maps_to": mt,
                      "example": example, "confidence": conf})
        if added:
            terms[-1]["universal_charge_ref"] = added

from collections import defaultdict
_tl = defaultdict(list)
for t in terms:
    _tl[(t["text"], t["lang"])].append(t["id"])
for t in terms:
    others = [i for i in _tl[(t["text"], t["lang"])] if i != t["id"]]
    if others:
        t["homograph_of"] = others

phrases = []
for i, (text, variants, cat, meaning, implies, info) in enumerate(PHRASES, 1):
    implies = [("05_universal_charges:" + x) if x in ADDED05 else x for x in implies]
    for x in implies:
        if re.fullmatch(r"(chg|doc|tax|kind|gstreg|cust|chan|role|bm|vert|unit|const)\.[a-z0-9_.]+", x):
            assert x in REG_IDS or x in NESTED, (text, x)
            if x in NESTED:
                nested_used.add(x)
    phrases.append({"text": text, "variants": variants, "category": cat, "meaning": meaning,
                    "implies": implies, "flag": "informational" if info else "actionable",
                    "money_effect": False})

abbrs = []
seen_ab = set()
for line in ABBR_TXT.strip().splitlines():
    a, exp, ctx, mt = [p.strip() for p in line.split("|")]
    assert a not in seen_ab, ("dup abbr", a)
    seen_ab.add(a)
    m = None if mt == "-" else mt
    added = None
    if m:
        m, added = resolve(m)
        assert m in REG_IDS or m in NESTED, (a, m)
        if m in NESTED:
            nested_used.add(m)
    abbrs.append({"abbr": a, "expansions": [e.strip() for e in exp.split(";")], "context": ctx, "maps_to": m})
    if added:
        abbrs[-1]["universal_charge_ref"] = added

DIG = lambda s: s.split()
script_notes = [
  {"topic": "digits", "script": "Devanagari (Hindi, Marathi, Marwari, Nepali, Konkani, Sindhi-Devanagari)", "digits_0_9": DIG("० १ २ ३ ४ ५ ६ ७ ८ ९"), "unicode": "U+0966–U+096F", "notes": "OCR confusions: ० vs Latin o/0; १ vs Latin 9/q; ९ vs Gujarati ૯; ७ vs Latin 6/v; ४ vs Latin 8/y.", "confidence": "statutory"},
  {"topic": "digits", "script": "Gujarati", "digits_0_9": DIG("૦ ૧ ૨ ૩ ૪ ૫ ૬ ૭ ૮ ૯"), "unicode": "U+0AE6–U+0AEF", "notes": "Common on Gujarati kacha bills and khata. ૫ (5) resembles Cyrillic 'ч'; ૪ (4) resembles Latin 'x'/8 in handwriting.", "confidence": "statutory"},
  {"topic": "digits", "script": "Gurmukhi (Punjabi)", "digits_0_9": DIG("੦ ੧ ੨ ੩ ੪ ੫ ੬ ੭ ੮ ੯"), "unicode": "U+0A66–U+0A6F", "notes": "Rare on printed bills; Punjabi bills normally use Latin digits.", "confidence": "statutory"},
  {"topic": "digits", "script": "Bengali-Assamese", "digits_0_9": DIG("০ ১ ২ ৩ ৪ ৫ ৬ ৭ ৮ ৯"), "unicode": "U+09E6–U+09EF", "notes": "Shared by Bengali and Assamese. ৪ is FOUR (looks like 8); ৭ is SEVEN (looks like 9); ০ zero vs ০/o. Major OCR trap.", "confidence": "statutory"},
  {"topic": "digits", "script": "Odia", "digits_0_9": DIG("୦ ୧ ୨ ୩ ୪ ୫ ୬ ୭ ୮ ୯"), "unicode": "U+0B66–U+0B6F", "notes": "୨ (2) resembles Latin 'g'/9; ୭ (7) resembles 'ง'.", "confidence": "statutory"},
  {"topic": "digits", "script": "Tamil", "digits_0_9": DIG("௦ ௧ ௨ ௩ ௪ ௫ ௬ ௭ ௮ ௯"), "unicode": "U+0BE6–U+0BEF", "notes": "Tamil digits are rarely used on modern bills (Latin digits dominate). Tamil also has ௰ (10), ௱ (100), ௲ (1000) and accounting signs ௳ day, ௴ month, ௵ year, ௶ debit, ௷ credit, ௸ 'as above', ௹ rupee, ௺ numeral sign — seen in old ledgers.", "confidence": "statutory"},
  {"topic": "digits", "script": "Telugu", "digits_0_9": DIG("౦ ౧ ౨ ౩ ౪ ౫ ౬ ౭ ౮ ౯"), "unicode": "U+0C66–U+0C6F", "notes": "Telugu fraction digits for quarters (౸–౾, U+0C78–U+0C7E) exist for traditional measures — verify usage.", "confidence": "verify"},
  {"topic": "digits", "script": "Kannada", "digits_0_9": DIG("೦ ೧ ೨ ೩ ೪ ೫ ೬ ೭ ೮ ೯"), "unicode": "U+0CE6–U+0CEF", "notes": "೦ zero vs Latin O; ೯ (9) resembles Telugu ౯.", "confidence": "statutory"},
  {"topic": "digits", "script": "Malayalam", "digits_0_9": DIG("൦ ൧ ൨ ൩ ൪ ൫ ൬ ൭ ൮ ൯"), "unicode": "U+0D66–U+0D6F", "notes": "Also ൰ (10), ൱ (100), ൲ (1000) and fractions ൳ ¼, ൴ ½, ൵ ¾ in old documents — verify.", "confidence": "verify"},
  {"topic": "digits", "script": "Perso-Arabic extended (Urdu, Kashmiri, Sindhi-Arabic)", "digits_0_9": DIG("۰ ۱ ۲ ۳ ۴ ۵ ۶ ۷ ۸ ۹"), "unicode": "U+06F0–U+06F9", "notes": "Urdu uses Eastern Arabic-Indic forms with distinct ۴ ۶ ۷; digits written left-to-right inside right-to-left text. Arabic-Indic ٠١٢٣٤٥٦٧٨٩ (U+0660–0669) also seen, e.g. '٧٨٦'.", "confidence": "statutory"},
  {"topic": "digits", "script": "Ol Chiki (Santali)", "digits_0_9": DIG("᱐ ᱑ ᱒ ᱓ ᱔ ᱕ ᱖ ᱗ ᱘ ᱙"), "unicode": "U+1C50–U+1C59", "notes": "Rare on bills (Jharkhand/Odisha/WB tribal areas).", "confidence": "verify"},
  {"topic": "digits", "script": "Meetei Mayek (Manipuri)", "digits_0_9": DIG("꯰ ꯱ ꯲ ꯳ ꯴ ꯵ ꯶ ꯷ ꯸ ꯹"), "unicode": "U+ABF0–U+ABF9", "notes": "Manipur official script; Bengali script digits also used there.", "confidence": "verify"},
  {"topic": "traditional_trader_scripts", "script": "Mahajani / Muriya / Sarrafi / Kaithi / Modi / Landa (Lande) / Khudawadi / Multani", "digits_0_9": None, "unicode": "Mahajani U+11150–1117F; Modi U+11600–1165F; Kaithi U+11080–110CF; Khudawadi U+112B0–112FF; Multani U+11280–112AF",
   "notes": "Old bahi and hundis of Marwari/Agarwal/Bania traders were written in Mahajani (also called Muriya/Modiya/Sarrafi — 'muriya' meaning shorthand without vowels) — a vowel-less shorthand of Devanagari. Modi (cursive Marathi) appears on Maharashtra records before 1950s; Kaithi on Bihar/UP records; Landa (Lande) and its derivatives Multani/Khudawadi (Sindhi) on Punjabi/Sindhi traders' books. Present only on legacy books; OCR support is negligible — route to human review.", "confidence": "verify"},
  {"topic": "fraction_signs", "script": "Common Indic number forms / Bengali currency numerators", "digits_0_9": None, "unicode": "Common Indic Number Forms U+A830–A839 (꠰ ꠱ ꠲ quarter/half/three-quarter, ꠳ ꠴ ꠵ sixteenths, ꠶ ꠷ rupee/bhagvat marks, ꠸ quarter rupee?, ꠹ quantity mark); Bengali ৴ ৵ ৶ ৷ ৸ ৹ (U+09F4–09F9) currency numerators, ৲ rupee mark, ৳ taka sign",
   "notes": "Used in old North Indian and Bengali accounts to write annas/pice fractions of a rupee. Exact meanings of each code point — verify against Unicode charts before decoding.", "confidence": "verify"},
  {"topic": "paise_fraction_notation", "script": "all", "digits_0_9": None, "unicode": None,
   "notes": "Paise sometimes printed as fractions: ½ = 50 p, ¼ = 25 p, ¾ = 75 p (e.g. 'Rs. 12½'). '/-' after amount = no paise. '12-50' or '12=50' on kacha bills = ₹12.50. Rates like '2450/-' per qtl.", "confidence": "common_practice"},
  {"topic": "aana_legacy", "script": "all", "digits_0_9": None, "unicode": None,
   "notes": "Pre-1957 money: 1 rupee = 16 annas = 64 pice = 192 pies. 'Aana' survives in speech: 'chaar aana' = 25 p, 'aath aana' = 50 p, 'baarah aana' = 75 p; 'solah aane sach' = 100%. In jewellery/purity speech gold purity is sometimes expressed in annas (e.g. '14 aana' ≈ 14/16 = 87.5%) and in agriculture crop condition as 'annewari' (anna-scale yield estimate) — verify regional use.", "confidence": "verify"},
  {"topic": "fraction_words", "script": "Hindi/Urdu", "digits_0_9": None, "unicode": None,
   "words": {"pav/paav (पाव)": "¼", "adha (आधा)": "½", "paun (पौन)": "¾", "savva/sava (सवा)": "1¼ (or +¼: 'sava sau' = 125)", "dedh (डेढ़)": "1½", "paune do (पौने दो)": "1¾ ('paune' = minus a quarter: 'paune teen' = 2¾)", "dhai/adhai (ढाई)": "2½", "sadhe (साढ़े)": "+½ for 3 and above ('sadhe teen' = 3½)"},
   "notes": "Speech-derived amounts on kacha bills: 'savva lakh' = 1,25,000; 'dedh hazaar' = 1,500; 'dhai sau' = 250; 'paune paanch' = 4.75.", "confidence": "statutory"},
  {"topic": "fraction_words", "script": "Gujarati", "digits_0_9": None, "unicode": None, "words": {"પા (pa)": "¼", "અડધું (adadhu)": "½", "પોણું (ponu)": "¾", "સવા (sava)": "1¼", "દોઢ (dodh)": "1½", "અઢી (adhi)": "2½", "પોણા (pona)": "minus ¼", "સાડા (sada)": "+½"}, "notes": "E.g. 'દોઢ લાખ' = 1,50,000.", "confidence": "common_practice"},
  {"topic": "fraction_words", "script": "Marathi", "digits_0_9": None, "unicode": None, "words": {"पाव (paav)": "¼", "अर्धा (ardha)": "½", "पाऊण (paaun)": "¾", "सव्वा (savva)": "1¼", "दीड (deed)": "1½", "अडीच (adich)": "2½", "पावणे (paavne)": "minus ¼", "साडे (saade)": "+½"}, "notes": "E.g. 'अडीच हजार' = 2,500.", "confidence": "common_practice"},
  {"topic": "fraction_words", "script": "Bengali", "digits_0_9": None, "unicode": None, "words": {"পোয়া (poa)": "¼", "আধা (adha)": "½", "পৌনে (poune)": "minus ¼", "সোয়া (soa)": "1¼ / +¼", "দেড় (der)": "1½", "আড়াই (arai)": "2½", "সাড়ে (sare)": "+½"}, "notes": "E.g. 'আড়াই হাজার' = 2,500.", "confidence": "common_practice"},
  {"topic": "fraction_words", "script": "Punjabi", "digits_0_9": None, "unicode": None, "words": {"ਸਵਾ (sava)": "1¼", "ਡੇਢ (dedh)": "1½", "ਢਾਈ (dhai)": "2½", "ਪੌਣੇ (paune)": "minus ¼", "ਸਾਢੇ (sadhe)": "+½"}, "notes": "", "confidence": "common_practice"},
  {"topic": "fraction_words", "script": "Tamil / Telugu / Kannada / Malayalam", "digits_0_9": None, "unicode": None,
   "words": {"ta கால் (kaal)": "¼", "ta அரை (arai)": "½", "ta முக்கால் (mukkaal)": "¾", "te పావు (paavu)": "¼", "te అర (ara)": "½", "te ముప్పావు (muppaavu)": "¾", "kn ಕಾಲು (kaalu)": "¼", "kn ಅರ್ಧ (ardha)": "½", "kn ಮುಕ್ಕಾಲು (mukkaalu)": "¾", "ml കാൽ (kaal)": "¼", "ml അര (ara)": "½", "ml മുക്കാൽ (mukkaal)": "¾"},
   "notes": "E.g. Tamil 'அரை கிலோ' = 500 g; Telugu 'పావు కిలో' = 250 g.", "confidence": "common_practice"},
  {"topic": "large_number_words", "script": "all", "digits_0_9": None, "unicode": None,
   "words": {
     "hi": {"hundred": "सौ", "thousand": "हज़ार", "lakh": "लाख", "crore": "करोड़", "arab (100 crore)": "अरब", "kharab (100 arab)": "खरब"},
     "mr": {"hundred": "शंभर", "thousand": "हजार", "lakh": "लाख", "crore": "कोटी"},
     "gu": {"hundred": "સો", "thousand": "હજાર", "lakh": "લાખ", "crore": "કરોડ"},
     "pa": {"hundred": "ਸੌ", "thousand": "ਹਜ਼ਾਰ", "lakh": "ਲੱਖ", "crore": "ਕਰੋੜ"},
     "bn": {"hundred": "শো / একশো", "thousand": "হাজার", "lakh": "লাখ / লক্ষ", "crore": "কোটি"},
     "as": {"hundred": "শ", "thousand": "হাজাৰ", "lakh": "লাখ", "crore": "কোটি"},
     "or": {"hundred": "ଶହେ", "thousand": "ହଜାର", "lakh": "ଲକ୍ଷ", "crore": "କୋଟି"},
     "ta": {"hundred": "நூறு", "thousand": "ஆயிரம்", "lakh": "லட்சம்", "crore": "கோடி"},
     "te": {"hundred": "వంద", "thousand": "వెయ్యి", "lakh": "లక్ష", "crore": "కోటి"},
     "kn": {"hundred": "ನೂರು", "thousand": "ಸಾವಿರ", "lakh": "ಲಕ್ಷ", "crore": "ಕೋಟಿ"},
     "ml": {"hundred": "നൂറ്", "thousand": "ആയിരം", "lakh": "ലക്ഷം", "crore": "കോടി"},
     "ur": {"hundred": "سو", "thousand": "ہزار", "lakh": "لاکھ", "crore": "کروڑ"},
     "sd": {"hundred": "سؤ", "thousand": "هزار", "lakh": "لک", "crore": "ڪروڙ"},
     "kok": {"hundred": "शंबर", "thousand": "हजार", "lakh": "लाख", "crore": "कोटी"}},
   "notes": "Indian grouping: 12,34,56,789 (2-digit groups after the first 3). 'Lac'/'Lakh'/'L', 'Cr' abbreviations; '1.25 Cr' = 1,25,00,000. Sindhi/Konkani forms — verify spelling.", "confidence": "common_practice"},
  {"topic": "amount_in_words_formula", "script": "all", "digits_0_9": None, "unicode": None,
   "words": {"en": "Rupees ... Only", "hi": "रुपये ... मात्र", "mr": "रुपये ... फक्त", "gu": "અંકે રૂપિયા ... પૂરા", "pa": "ਰੁਪਏ ... ਮਾਤਰ", "bn": "টাকা ... মাত্র", "as": "টকা ... মাত্ৰ", "or": "ଟଙ୍କା ... ମାତ୍ର", "ta": "ரூபாய் ... மட்டும்", "te": "రూపాయలు ... మాత్రమే", "kn": "ರೂಪಾಯಿಗಳು ... ಮಾತ್ರ", "ml": "രൂപ ... മാത്രം", "ur": "روپے ... صرف"},
   "notes": "Amount in words must match the grand total (paise as 'and ... paise'). Gujarati 'અંકે' precedes the amount.", "confidence": "common_practice"},
  {"topic": "currency_symbols", "script": "all", "digits_0_9": None, "unicode": "₹ U+20B9 (since 2010)",
   "notes": "Variants: Rs., Rs, INR, ₹, रु., रू., ரூ., రూ., ರೂ., രൂ., રૂ., ਰੁ., টাকা/৳ (৳ is Bangladeshi taka). Old fonts render ₹ as '`' (backtick) or 'R' — OCR fix-up needed.", "confidence": "common_practice"},
  {"topic": "calendars", "script": "all", "digits_0_9": None, "unicode": None,
   "notes": "Traditional bills/bahi may date in Vikram Samvat (≈ CE + 56/57; Gujarati year starts day after Diwali, North Indian year at Chaitra), Shaka Samvat (national calendar ≈ CE − 78), Bengali San (Bangabda ≈ CE − 593; 1433 began mid-April 2026), Malayalam/Kollam Era (≈ CE − 824/825; year starts in Chingam, Aug–Sep), Tamil 60-year cycle names, Hijri. Tithi notation 'सुदी/vad/वदी' (bright/dark fortnight). Convert before date validation.", "confidence": "verify"},
  {"topic": "ocr_confusables", "script": "mixed", "digits_0_9": None, "unicode": None,
   "notes": "Frequent mis-reads: Devanagari ढ/ध (ढुलाई carriage vs धुलाई washing); Gujarati ૦/o and ૨/ર; Bengali ৪/8 and ৭/9; Urdu digits reversed in RTL lines; '786' header read as invoice no.; '/-' read as '7'; 'Rs.' read as 'Bs.'; lakh separators '1,00,000' mis-grouped to '100,000'.", "confidence": "common_practice"},
]

out = {"module": "regional_lexicon", "version": "1.0.0", "as_of": "2026-12-16",
       "note": "universal_charge_ref points to charge IDs added in 05_universal_charges (added_ids) that are not yet in the registry; maps_to then carries the nearest registry ID. Multilingual billing vocabulary mapped to canonical IDs. 'confidence': common_practice (widely used), regional_practice (specific region/trade), verify (check before relying). latn lists include romanised and OCR/misspelt variants.",
       "nested_refs_used": sorted(nested_used),
       "terms": terms, "phrases": phrases, "abbreviations": abbrs, "script_and_numeral_notes": script_notes}
(ROOT / "modules/08_regional_lexicon.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
from collections import Counter
print("terms", len(terms), "phrases", len(phrases), "abbr", len(abbrs), "notes", len(script_notes))
print(Counter(t["lang"] for t in terms))
print(Counter(t["domain"] for t in terms))
print("verify terms", sum(t["confidence"] == "verify" for t in terms))
