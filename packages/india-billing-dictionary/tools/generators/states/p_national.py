from h import AS

SPECIAL_279A = ["state.AR", "state.AS", "state.JK", "state.MN", "state.ML", "state.MZ", "state.NL", "state.SK", "state.TR", "state.HP", "state.UK"]

NATIONAL_RULES = {
    "as_of": AS,
    "gst_tax_type_determination": {
        "summary": "Compare the supplier's location (first two digits of supplier GSTIN / registered place) with the place of supply (IGST Act sec 10–13). Same state/UT → intra-state: CGST + SGST (states and UTs with legislature) or CGST + UTGST (UTs without legislature). Different → inter-state: IGST. Exports, imports and supplies to/by SEZ units/developers are always inter-state (IGST).",
        "steps": [
            "1. Supplier state = GSTIN[0:2] (cross-check against address PIN code → state).",
            "2. Place of supply (POS): goods — sec 10 (movement terminates at; bill-to-ship-to → state of the person on whose order goods are shipped; no movement → location of goods; installation → site; on conveyance → place taken on board). Services — sec 12 (domestic) / 13 (cross-border).",
            "3. If recipient is SEZ unit/developer (cust.sez) or POS outside India (state.FX, code 96) or supplier outside India → IGST (zero-rated for exports/SEZ, LUT or IGST-paid).",
            "4. If POS state == supplier state → intra-state. Tax heads: tax.gst.cgst + tax.gst.sgst for states and for UTs with legislature (Delhi 07, Puducherry 34, J&K 01); tax.gst.cgst + tax.gst.utgst for Chandigarh 04, DNH&DD 26, Lakshadweep 31, Andaman & Nicobar 35, Ladakh 38.",
            "5. Else → tax.gst.igst at the full rate (= CGST rate + SGST rate).",
            "6. Territorial waters (≤12 nautical miles): supplier/POS deemed in the nearest coastal state (IGST Act sec 9). Beyond (continental shelf/EEZ) → 'Other Territory' code 97 (state.OT).",
            "7. Wrong head charged (IGST instead of CGST+SGST or vice versa) → pay the correct tax and claim refund of the wrong one (CGST sec 77 / IGST sec 19); no interest. Flag as error, not a rate error."
        ],
        "ut_with_legislature_use_sgst": ["state.DL", "state.PY", "state.JK"],
        "ut_without_legislature_use_utgst": ["state.CH", "state.DH", "state.LD", "state.AN", "state.LA"],
        "confidence": "statutory"
    },
    "registration_thresholds": {
        "goods_only_default_inr": 4000000,
        "services_or_mixed_default_inr": 2000000,
        "goods_20_lakh_states": ["state.AR", "state.MN", "state.ML", "state.MZ", "state.NL", "state.PY", "state.SK", "state.TS", "state.TR", "state.UK"],
        "sec22_special_category_10_lakh_states": ["state.MN", "state.MZ", "state.NL", "state.TR"],
        "notes": "Goods ₹40 L via Notification 10/2019-Central Tax (w.e.f. 1 Apr 2019) except the listed states (₹20 L). Services ₹20 L, ₹10 L in Manipur, Mizoram, Nagaland, Tripura (sec 22 'special category' definition excludes J&K, Arunachal, Assam, HP, Meghalaya, Sikkim, Uttarakhand). Strictly, MN/MZ/NL/TR are also outside the ₹40 L goods notification so their goods threshold may be ₹10 L (sec 22 first proviso) — many references print ₹20 L; verify. Compulsory registration regardless of turnover: inter-state taxable supply of goods (sec 24), casual taxable persons, RCM recipients, e-commerce sellers (with 2023 relaxations), ISD, TDS/TCS deductors, NRTP, OIDAR. Telangana's later adoption of ₹40 L is reported by some sources — verify.",
        "confidence": "verify",
        "sources": ["https://pib.gov.in/PressReleasePage.aspx?PRID=1567975", "https://taxguru.in/goods-and-service-tax/threshold-limits-regular-composition-registration-gst-law.html"]
    },
    "composition_scheme": {
        "limit_default_inr": 15000000,
        "limit_75_lakh_states": ["state.AR", "state.MN", "state.ML", "state.MZ", "state.NL", "state.SK", "state.TR", "state.HP"],
        "disputed_75_lakh_membership": ["state.UK", "state.AS"],
        "services_10_2A_limit_inr": 5000000,
        "rates": {"manufacturer_trader_pct": 1, "restaurant_pct": 5, "services_10_2A_pct": 6},
        "restrictions": ["No inter-state outward supply (sec 10(2)(c)/ 10(2A))", "Issues doc.bill_of_supply with legend 'composition taxable person, not eligible to collect tax on supplies'", "Cannot supply through ECO except intra-state goods under the 2023 relaxation (verify)", "Not for ice cream, pan masala, tobacco manufacturers etc."],
        "notes": "Notification 14/2019-Central Tax (w.e.f. 1 Apr 2019). Sources differ on whether Uttarakhand/ Assam are in the ₹75 L list; HP generally listed.",
        "confidence": "verify"
    },
    "special_category_states_art_279A": {"list": SPECIAL_279A, "notes": "Art. 279A(4)(g): Arunachal Pradesh, Assam, Jammu & Kashmir, Manipur, Meghalaya, Mizoram, Nagaland, Sikkim, Tripura, Himachal Pradesh, Uttarakhand. Ladakh inherited J&K's status (verify).", "confidence": "statutory"},
    "eway_bill_defaults": {
        "inter_state_threshold_inr": 50000,
        "value_basis": "Consignment value = invoice/ challan value including CGST/SGST/IGST/cess, excluding value of exempt supplies in the same invoice.",
        "validity": {"regular_cargo": "1 day per 200 km or part", "over_dimensional_cargo": "1 day per 20 km or part", "day_definition": "expires at midnight of the day following the generation time-period", "extension": "within 8 hours before/after expiry; total life capped at 360 days from generation (from 1 Jan 2025)"},
        "document_age_limit": "EWB cannot be generated for documents older than 180 days (from 1 Jan 2025).",
        "part_b_exemption": "Part B (vehicle) not required where goods move ≤ 50 km within the same state between consignor and transporter's place (rule 138(3) proviso).",
        "value_irrespective_mandatory": ["Inter-state movement of goods to/from job worker by principal or registered job worker", "Inter-state movement of handicraft goods by persons exempt from registration"],
        "rule_138_14_exemptions_summary": ["Goods in Annexure: LPG for household/ NDEC, kerosene under PDS, postal baggage, natural/cultured pearls & precious/semi-precious stones, jewellery & goldsmiths'/silversmiths' wares (Ch. 71 items 7113/7114 etc.), currency, used personal & household effects, coral", "Non-motorised conveyance", "Goods from port/airport/air-cargo complex/LCS to ICD/CFS for customs clearance; goods under customs bond/ seal", "Transit cargo to/from Nepal or Bhutan", "Ministry of Defence goods (consignor/ consignee)", "Empty cargo containers; empty pallets/ returnable packaging used for transport", "Non-GST goods: alcoholic liquor for human consumption, petroleum crude, petrol, HSD, natural gas, ATF", "Exempt (nil-rated) goods under the exemption notification (fresh produce etc.) except de-oiled cake", "Schedule III transactions (no supply)", "Movement to weighbridge ≤ 20 km and back with delivery challan", "Goods (other than Annexure) by rail where consignor is Government", "State-specific: intra-state exemptions notified under rule 138(14)(d) — see each state's eway_bill block"],
        "documents": ["doc.e_way_bill", "doc.tax_invoice", "doc.delivery_challan", "doc.job_work_challan", "doc.lorry_receipt"],
        "confidence": "statutory"
    },
    "e_invoice_defaults": {"aato_threshold_inr": 50000000, "upload_time_limit": "AATO ≥ ₹10 cr: report within 30 days of invoice date", "state_fields": ["Supplier GSTIN state code", "Buyer state code (Pos)", "DispDtls (dispatch-from state)", "ShipDtls (ship-to state)", "96 for exports"], "confidence": "statutory"},
    "gst_state_code_table": [],
    "gst_state_code_extras": [
        {"code": "25", "name": "Daman and Diu (legacy — merged into 26 from 26 Jan 2020)", "state": "state.DH"},
        {"code": "28", "name": "Andhra Pradesh (before bifurcation, legacy)", "state": "state.AP"},
        {"code": "96", "name": "Foreign Country (e-invoice/EWB master)", "state": "state.FX"},
        {"code": "97", "name": "Other Territory", "state": "state.OT"},
        {"code": "99", "name": "Centre Jurisdiction (GSTN internal; not a place of supply)", "state": None}
    ],
    "gstin_structure": {"format": "2-digit state code + 10-char PAN + entity number (1–9, A–Z) + 'Z' (default) + checksum", "regex": "^(0[1-9]|[1-3][0-9]|9[67])[A-Z]{5}[0-9]{4}[A-Z][1-9A-Z]Z[0-9A-Z]$", "notes": "UIN/ NRTP/ OIDAR/ TDS formats differ (e.g. 9917xxxxxxxUNx for UN bodies, 99 for OIDAR). TDS deductors have 'D' at position 14 and TCS ECOs 'C' (verify).", "confidence": "common_practice"},
    "petroleum_and_liquor": {"petroleum": "Petrol, diesel, ATF, natural gas, crude are outside GST: tax.excise.central_petroleum + tax.vat.state_petroleum (state VAT often charged on value including central excise and dealer commission). Fuel bills from pumps carry no GST except on lubricants.", "liquor": "Alcohol for human consumption outside GST: tax.excise.state_liquor + tax.vat.state_liquor; TCS 1% on liquor (IT 206C / 2025 Act sec 394). Prohibition states: Gujarat, Bihar, Nagaland, Mizoram, Lakshadweep (except resort); partial: Manipur.", "confidence": "statutory"},
    "electricity": {"default": "Electricity supply is exempt from GST; state electricity duty (tax.state.electricity_duty) appears on utility bills; ancillary services (meter rent, connection charges) — GST exemption per CBIC circular for services by discoms (verify).", "confidence": "verify"},
    "stamp_duty_defaults": {"revenue_stamp_receipts": "₹1 revenue stamp on receipts for money or property > ₹5,000 (Indian Stamp Act art. 53 Sch. I / state equivalents)", "securities": "Stamp duty on securities transfer uniform across India since 1 Jul 2020 (Indian Stamp Act amendment; collected via exchanges/ depositories)", "property": "Stamp duty + registration fee on conveyance per state (see each state); based on higher of consideration or circle/ guidance/ ready-reckoner value", "confidence": "statutory"},
    "professional_tax_defaults": {"constitutional_cap_inr_per_year": 2500, "basis": "Art. 276(2)", "states_without_pt": ["state.DL", "state.HR", "state.UP", "state.UK", "state.RJ", "state.HP", "state.AR", "state.CH", "state.LA", "state.LD", "state.AN", "state.DH", "state.JK"], "notes": "Punjab levies a ₹200/month State Development Tax instead (functionally PT). Kerala, Tamil Nadu, Puducherry collect half-yearly through local bodies. J&K/ DNH&DD — verify.", "confidence": "verify"},
    "apmc_defaults": {"no_apmc_or_repealed": ["state.KL", "state.BR", "state.LD", "state.AN", "state.DH", "state.LA"], "notes": "Kerala never had an APMC Act; Bihar repealed in 2006; island UTs and DNH&DD have no regulated markets. Central farm laws of 2020 were repealed in Dec 2021; NPFAM draft (2024) pending. Mandi fees are not GST (fresh produce is exempt); arhtiya/ commission agent services to farmers are exempt from GST (agricultural produce support services) — verify for non-agricultural produce.", "confidence": "verify"},
    "road_tax_defaults": {"notes": "Private vehicles pay one-time (lifetime, usually 15 years) road tax on registration; BH-series (Bharat) registration allows 2-year periodic tax for transferable employees (8% / 10% of invoice by price + 2% diesel − 2% EV, per MoRTH BH rules — verify). Re-registration in another state requires paying that state's tax with pro-rata refund in the old state.", "confidence": "verify"},
    "financial_year_and_calendars": {"gst_fy": "1 April – 31 March (invoice series unique per FY per GSTIN)", "traditional": ["Gujarat/ Rajasthan/ Marwari: Vikram Samvat Diwali-to-Diwali bahi year", "Bengal/ Tripura: Bangabda, Poila Baisakh haal khata (mid-April)", "Tamil Nadu: Chithirai (mid-April) new year", "Kerala: Kollavarsham (Chingam, Aug–Sep)", "Andhra/ Telangana/ Karnataka/ Maharashtra: Ugadi/ Gudi Padwa (Mar–Apr)", "Odisha: Pana Sankranti / Akshaya Tritiya halkhata", "Assam: Bohag Bihu (mid-April)"], "confidence": "regional_practice"},
    "validation_rules": [
        {"id": "rule.states.gstin_code_matches_address", "check": "Supplier GSTIN[0:2] must equal the gst_state_code of the state in the supplier address (PIN code → state). Same for buyer GSTIN vs billing address.", "severity": "error"},
        {"id": "rule.states.tax_head_vs_pos", "check": "If supplier state == POS state and buyer is not SEZ and not export → CGST + SGST/UTGST; else IGST. Any other combination is an error.", "severity": "error"},
        {"id": "rule.states.utgst_vs_sgst", "check": "Supplier codes 04, 26, 31, 35, 38 must print UTGST (not SGST); codes 07, 34, 01 print SGST.", "severity": "warn"},
        {"id": "rule.states.legacy_code", "check": "Code 25 on an invoice dated after the 2020 DNH&DD migration, code 28 on any GST-era invoice, or Ladakh address with code 01 after 31 Dec 2019 → flag.", "severity": "warn"},
        {"id": "rule.states.composition_interstate", "check": "Bill of supply from a composition dealer (gstreg.composition_goods / gstreg.composition_services / gstreg.composition_restaurant) with POS in another state → error (sec 10(2)(c)).", "severity": "error"},
        {"id": "rule.states.eway_threshold", "check": "Consignment value > state intra-state threshold (or ₹50,000 inter-state) and goods not exempt and EWB number absent → warn; respect state-specific intra-city/ specified-goods rules.", "severity": "warn"},
        {"id": "rule.states.cgst_equals_sgst", "check": "CGST amount = SGST/UTGST amount (±₹0.01) and each = half of the applicable rate.", "severity": "error"},
        {"id": "rule.states.prohibition_liquor", "check": "Liquor sale invoice with consignee in a prohibition state (state.GJ, state.BR, state.NL, state.MZ, state.LD) and no permit reference → flag.", "severity": "warn"},
        {"id": "rule.states.pt_cap", "check": "Professional tax deducted for an employee across a year must not exceed ₹2,500.", "severity": "error"}
    ]
}
