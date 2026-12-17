# Billing Enrichment Dictionary — schema and conventions

Every module is a JSON file under `modules/`. `build.py` validates them and merges them
into `billing_enrichment_dictionary.json`. This file is the contract every module follows.

## 1. Files

| File | Holds |
|---|---|
| `modules/_registry.json` | Every shared ID (roles, scales, docs, units, charges, taxes, verticals, states). A module may only reference IDs listed here or IDs it defines itself. |
| `modules/01_business_profile.json` | Scales, legal constitutions, GST registration types, trade roles, channels, customer types |
| `modules/02_tax_india.json` | GST, RCM, composition, e-invoice, e-way bill, TDS/TCS (1961 and 2025 Act), customs, non-GST levies, invoice rules |
| `modules/03_documents.json` | Every billing/transport/trade document and its fields |
| `modules/04_units_and_fields.json` | GST UQC + regional units with conversions; canonical header and line-item fields |
| `modules/05_universal_charges.json` | Charges, discounts, deductions, adjustments that appear across industries |
| `modules/06_states.json` | State/UT-wise everything: GST code, intra-state e-way bill limit, mandi fee, stamp duty, VAT on fuel/liquor, electricity duty, professional tax, road tax, languages, local billing terms |
| `modules/07_hsn_vertical_map.json` | HSN chapter / heading and SAC group → vertical(s) |
| `modules/08_regional_lexicon.json` | Multilingual billing vocabulary (bahi-khata, mandi, textile, transport slang) mapped to canonical IDs |
| `modules/09_combination_engine.json` | How profiles combine (mix and match), conflicts, archetypes, detection scoring |
| `modules/verticals/<vertical_id_without_prefix>.json` | One industry each |

## 2. IDs

- snake_case, dot-prefixed by type: `scale.`, `footprint.`, `const.`, `gstreg.`, `role.`, `chan.`,
  `cust.`, `doc.`, `unit.`, `fld.`, `chg.`, `tax.`, `vert.`, `state.`, `bm.` (billing model),
  `calc.` (calc method), `kind.`, `comp.` (compliance item), `rule.`, `arch.` (archetype), `term.` (lexicon term).
- Vertical-specific IDs nest under the vertical: `chg.jewellery_bullion.making_charge`,
  `fld.jewellery_bullion.net_weight`, `comp.jewellery_bullion.huid`, `rule.jewellery_bullion.net_wt_check`.
- States use the ISO 3166-2:IN suffix: `state.MH`, `state.GJ`, `state.DL`; plus `state.OT` (Other Territory, GST code 97) and `state.FX` (foreign, code 96).

## 3. Language keys (for `aliases`)

`en`, `hi`, `gu`, `mr`, `pa`, `bn`, `ta`, `te`, `kn`, `ml`, `or`, `as`, `ur`, `mwr` (Marwari), `sd` (Sindhi), `kok` (Konkani).
Put native script in `<lang>` and romanised spellings people actually type/print in `<lang>_latn`
(e.g. `"hi": ["घटत"], "hi_latn": ["ghatat", "ghatt", "ghat"]`). Include common OCR / misspelling variants in `_latn`.

## 4. Enumerations

- `kind`: `base_value`, `charge`, `discount`, `deduction`, `tax`, `tax_withholding`, `reimbursement`, `adjustment`, `advance`, `payment`, `deposit`, `informational`
- `calc` methods: see `_registry.json → calc_methods`
- `bm` billing models: see `_registry.json → billing_models`
- `severity`: `error`, `warn`, `info`
- `confidence` of a fact: `statutory` (law/notification), `common_practice`, `regional_practice`, `verify` (check before relying)

## 5. Charge element object (`charge_elements[]`, also used in 05_universal_charges)

```json
{
  "id": "chg.jewellery_bullion.making_charge",
  "name": "Making charges",
  "kind": "charge",
  "description": "Labour/manufacturing cost of turning metal into the article.",
  "aliases": { "en": ["making", "MC", "labour", "mkg chg"], "hi": ["घड़ाई", "मजदूरी"], "hi_latn": ["ghadai", "ghadaai", "majduri"], "gu_latn": ["ghadamani", "majuri"], "ta_latn": ["sei kuli", "seikooli"] },
  "detect": {
    "keywords": ["making", "mc/gm", "labour"],
    "regex": ["(?i)\\bm\\.?c\\.?\\b", "(?i)making\\s*(chg|charges?)"],
    "co_occurs_with": ["fld.jewellery_bullion.net_weight", "chg.jewellery_bullion.metal_value"],
    "negative_keywords": ["making machine"]
  },
  "calc": {
    "methods": ["calc.per_weight", "calc.percent_of_base", "calc.per_piece", "calc.flat"],
    "basis": "fld.jewellery_bullion.net_weight",
    "formula": "net_weight_g * mc_rate_per_g  |  metal_value * mc_pct/100  |  pieces * mc_per_piece",
    "typical_range": { "INR_per_g": [150, 1500], "pct_of_metal_value": [3, 25] },
    "rounding": "paise"
  },
  "tax_treatment": {
    "in_taxable_value": true,
    "gst": "follows_principal",
    "rate_pct": 3,
    "hsn_sac": "7113",
    "itc": "available",
    "notes": "Part of composite supply of jewellery (sec 15 value). Standalone job work of making on customer's metal: 5% (SAC 9988).",
    "confidence": "statutory"
  },
  "applies_to": { "roles": ["role.retailer", "role.manufacturer"], "scales": ["scale.nano", "scale.micro"], "states": "all" },
  "accounting": { "ledger_group": "Sales / Direct Income", "side": "cr" },
  "printed_as": ["separate line", "merged into rate", "hidden in VA%"],
  "edge_cases": ["Some shops quote 'MC included' rate per gram; split for GST value check."]
}
```

Required on every charge element: `id`, `name`, `kind`, `aliases.en`, `detect.keywords`, `calc.methods`, `tax_treatment.in_taxable_value`, `tax_treatment.gst`.
`tax_treatment.gst` is one of: `follows_principal`, `own_rate`, `exempt`, `nil`, `non_gst`, `outside_scope`, `rcm`, `not_applicable`.

## 6. Field object (`line_item_fields[]`, `header_fields[]`)

```json
{ "id": "fld.jewellery_bullion.purity", "name": "Purity / karat", "type": "enum|number|string|date|money|percent|quantity|code|boolean",
  "unit": "unit.karat", "enum": ["24K","22K","18K","14K","916","750","585"], "required": true,
  "aliases": { "en": ["KT", "carat", "touch", "fineness"], "hi_latn": ["tunch", "touch"] },
  "validation": "22K ≡ 916 ≡ 91.6%", "examples": ["22K", "916"] }
```

## 7. Vertical file (`modules/verticals/<name>.json`)

```json
{
  "id": "vert.jewellery_bullion",
  "name": "Jewellery, bullion and gems",
  "sector": "trading|manufacturing|services|mixed",
  "summary": "…",
  "subsegments": [ { "id": "vert.jewellery_bullion.gold_jewellery_retail", "name": "…", "notes": "…", "billing_specifics": ["…"] } ],
  "typical_roles": ["role.manufacturer", "role.wholesaler", "role.retailer", "role.job_worker"],
  "typical_channels": ["chan.walk_in_counter", "chan.approval_sale"],
  "hsn_sac": [ { "code": "7113", "description": "Articles of jewellery", "gst_rate_pct": 3, "notes": "", "confidence": "statutory" } ],
  "billing_models": ["bm.weight_based", "bm.per_piece"],
  "header_fields": [ /* field objects specific to the vertical */ ],
  "line_item_fields": [ /* field objects */ ],
  "charge_elements": [ /* charge element objects, incl. deductions & adjustments */ ],
  "uses_universal_charges": ["chg.cash_discount", "chg.round_off"],
  "computation_order": [
    { "step": 1, "name": "Metal value", "formula": "net_weight_g * rate_per_g(purity)", "output": "metal_value" }
  ],
  "documents": [ { "doc": "doc.tax_invoice", "when": "every sale to customer", "mandatory": true } ],
  "taxes": [ { "tax": "tax.gst.cgst", "when": "intra-state", "notes": "" } ],
  "compliance": [ { "id": "comp.jewellery_bullion.huid", "name": "BIS hallmark / HUID", "applies_when": "gold jewellery ≥2g, 288 notified districts (verify current list)", "detail": "…", "confidence": "statutory" } ],
  "scale_variations": {
    "scale.nano": "…how a one-room shop does it (kacha estimate, no HUID scanner, manual rates)…",
    "scale.micro": "…", "scale.small": "…", "scale.medium": "…", "scale.large": "…", "scale.enterprise_listed": "…"
  },
  "role_variations": { "role.wholesaler": "…", "role.retailer": "…" },
  "state_variations": [ { "state": "state.TN", "detail": "…", "terms": ["sei kuli"], "confidence": "regional_practice" } ],
  "regional_terms": [ { "term": "ghatt", "lang": "hi_latn", "means": "chg.jewellery_bullion.wastage" } ],
  "detection_signals": {
    "strong": ["HUID", "916", "making charges", "net wt + gross wt + stone wt"],
    "medium": ["rate/10g", "karat"],
    "weak": ["gm"],
    "hsn_prefixes": ["7106", "7108", "7113", "7114", "7117", "7102"],
    "units": ["unit.gram", "unit.carat", "unit.tola"],
    "negative": ["fabric", "per bag"]
  },
  "validation_rules": [ { "id": "rule.jewellery_bullion.net_wt", "check": "net_weight = gross_weight - stone_weight - other_less_weight (±0.005 g)", "severity": "error" } ],
  "example_invoices": [ { "title": "22K necklace, Mumbai retail", "scale": "scale.small", "state": "state.MH", "header": {}, "lines": [], "totals": {}, "notes": "" } ],
  "edge_cases": ["…"],
  "related_verticals": ["vert.import_export_trade"],
  "sources_to_verify": ["CBIC rate notification 09/2025-CTR", "BIS hallmarking order"]
}
```

Depth expectation: a vertical must be usable for a one-counter shop and for a listed chain.
Aim for 25–60 charge elements, 15–40 line-item fields, 3+ example invoices (different scales/states), and every state variation you know.

## 8. Tax facts every module must agree with (as of 16 Dec 2026)

Mark anything you are unsure of `"confidence": "verify"`. Do not invent notification numbers.

**GST rate structure (GST 2.0, effective 22 Sep 2025; Notifications 09–17/2025-CTR):**
slabs 0 / 5 / 18 / 40, plus special rates 0.25 (rough/uncut precious & semi-precious stones; cut & polished diamonds — verify), 1.5 (job work on diamonds), 3 (gold, silver, platinum, bullion, jewellery, pearls). The old 12% and 28% slabs are gone.
- 40% "demerit": pan masala, gutkha, cigarettes, chewing/unmanufactured tobacco (from **1 Feb 2026**, valued on retail sale price; bidis 18%), aerated/sugared/caffeinated beverages, cars > 1200 cc petrol / > 1500 cc diesel or > 4 m, motorcycles > 350 cc, yachts, personal aircraft, betting/casinos/online money gaming/lottery, race clubs.
- 18%: small cars & 2-wheelers ≤ 350 cc, auto parts, cement, ACs, TVs, dishwashers, most services (standard), courier, works contract (default), commercial rent, IT/professional services, apparel & footwear > ₹2,500 per piece. Tax-inclusive prices of ₹2,625.01–₹2,950 per piece/pair default to 18% (policy; the rate is circular in that band).
- 5%: most packaged food (butter, ghee, cheese, namkeen, biscuits, chocolates, ice cream, sweets), most medicines, tractors & farm machinery, fertilisers, handicrafts, apparel & footwear ≤ ₹2,500 per piece, textiles/food/printing job work (no ITC), hotels ≤ ₹7,500/night (no ITC), restaurants (no ITC; 18% with ITC inside hotels with room tariff > ₹7,500), salons/gyms/yoga (no ITC), GTA (no ITC, RCM or forward charge) — GTA may opt 18% with ITC, economy air travel, solar devices.
- 0%: fresh produce, unbranded cereals, milk, UHT milk, pre-packaged paneer, roti/chapati/khakhra/pizza bread, individual life & health insurance, notified life-saving drugs, education, healthcare services (hospital room rent > ₹5,000 non-ICU: 5% no ITC — verify).
- Compensation cess: **abolished for all goods from 1 Feb 2026** (most goods already lost it on 22 Sep 2025). Tobacco now carries central excise duty and pan masala a Health Security se National Security Cess — both outside GST.
- Outside GST: petrol, diesel, ATF, natural gas, crude (central excise + state VAT); alcohol for human consumption (state excise + VAT); electricity (state electricity duty); stamp duty; land.

**GST mechanics:** CGST+SGST/UTGST intra-state, IGST inter-state, imports, SEZ supplies. Registration threshold goods ₹40 L (₹20 L special-category states), services ₹20 L (₹10 L Manipur, Mizoram, Nagaland, Tripura). Composition: ≤ ₹1.5 cr (₹75 L special category); manufacturer/trader 1%, restaurant 5%, services (10(2A)) 6% up to ₹50 L; no inter-state outward supply, issues bill of supply with the legend "composition taxable person, not eligible to collect tax on supplies". HSN on invoices: 4 digits if AATO ≤ ₹5 cr, 6 digits above. Invoice number ≤ 16 chars, unique per FY. E-invoice (IRN) mandatory AATO > ₹5 cr; AATO ≥ ₹10 cr must report within 30 days. E-way bill when consignment > ₹50,000 inter-state (intra-state limits vary by state — see 06_states), validity 1 day per 200 km (20 km for ODC); chapter 71 jewellery and some others exempt. Credit notes by 30 Nov of next FY. GST TDS 2% (sec 51) by govt/PSU on contracts > ₹2.5 L and on B2B metal scrap (from 10 Oct 2024). GST TCS by e-commerce operator 0.5% (sec 52, from 10 Jul 2024). B2C inter-state invoice > ₹1 L reported as B2CL. Rounding: tax to paise; invoice total rounded to rupee via round-off.

**RCM (notified):** GTA (if 5% RCM option), advocate/legal, security services by non-body-corporate, sponsorship, director's services, insurance agent, recovery agent, renting of motor vehicle (non-body-corporate → body corporate), residential dwelling rented to registered person, commercial property rented by unregistered landlord to registered person (from 10 Oct 2024), import of services, purchase of specified goods (cashew nuts raw, bidi leaves, tobacco leaves, silk yarn, raw cotton from agriculturist, used vehicles/seized goods by govt, etc. — verify list).

**Income-tax TDS/TCS:** The Income-tax Act, 2025 replaced the 1961 Act from **1 Apr 2026**. TDS sits in section 393 (tables), TCS in section 394. Always give both: `"it_1961": "194C", "it_2025": "393(1) Table — contractor payments (verify sl. no.)"`. Rates largely unchanged:
194C contractor 1% individual/HUF, 2% others (₹30k single / ₹1 L aggregate); 194J professional 10%, technical/royalty-for-film 2% (₹50k); 194H commission 2% (₹20k); 194I rent 2% plant/machinery, 10% land/building (₹50k per month); 194Q purchase of goods 0.1% above ₹50 L (buyer turnover > ₹10 cr); 194O e-commerce 0.1%; 194A interest 10%; 194IA property ≥ ₹50 L 1%; 194T partner remuneration 10%.
TCS (206C → 394): scrap 1%, timber/forest produce 2.5%, tendu leaves 5%, coal/lignite/iron ore 1%, liquor 1%, motor vehicle > ₹10 L 1%, notified luxury goods > ₹10 L 1% (from 22 Apr 2025), overseas tour package (rate changed by Budget 2026-27 — verify). 206C(1H) sale-of-goods TCS was omitted from 1 Apr 2025. Cash receipt ≥ ₹2 L from one person prohibited (269ST in 1961 Act); PAN required for sale > ₹2 L.

**MSME:** Udyam criteria (from 1 Apr 2025): micro investment ≤ ₹2.5 cr & turnover ≤ ₹10 cr; small ≤ ₹25 cr & ≤ ₹100 cr; medium ≤ ₹125 cr & ≤ ₹500 cr. Buyers must pay MSEs within 45 days (MSMED Act sec 15; interest 3× RBI bank rate; IT disallowance 43B(h)).

## 9. Style

- JSON only, UTF-8, 2-space indent, no comments, no trailing commas.
- Facts over fluff. Every charge says how it is computed and how GST treats it.
- Prefer many precise entries over a few vague ones. Small-shop practice matters as much as enterprise practice.
