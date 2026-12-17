from tobacco_a import *
from mylib import write

header_fields = [
fd(V, "supplier_name", "Supplier (manufacturer / CFA / distributor)", "string", ["seller", "distributor", "stockist", "agency"], required=True),
fd(V, "supplier_gstin", "Supplier GSTIN", "code", ["GSTIN"], validation="15-char GSTIN; tobacco/pan masala manufacturers under special procedure"),
fd(V, "excise_registration_no", "Central excise registration no. (tobacco manufacturers, from 2026)", "code", ["excise reg no", "ECC", "CE registration"], validation="Format per CBIC central excise registration — verify"),
fd(V, "srm_machine_ref", "Packing-machine registration reference (GST SRM)", "code", ["SRM-I", "machine registration", "machine no"], validation="Pan masala/tobacco special procedure under s.148 — verify form names"),
fd(V, "fssai_licence_no", "FSSAI licence no. (pan masala)", "code", ["FSSAI", "FSSAI lic no"], validation="14 digits; pan masala is a food product"),
fd(V, "distributor_code", "Distributor / DB code", "code", ["DB code", "dist code", "party code"]),
fd(V, "beat_route", "Beat / route", "string", {"en": ["beat", "route", "line"], "hi_latn": ["line", "beat", "route"], "bn_latn": ["line"]}),
fd(V, "salesman", "Salesman / van-sales person", "string", ["salesman", "DSR", "van"]),
fd(V, "retailer_name", "Retailer / outlet name", "string", {"en": ["outlet", "retailer", "shop"], "hi_latn": ["paan bhandar", "paan ki dukaan", "gumti", "kiosk", "khokha"], "te_latn": ["killi shop", "paan shop"], "bn_latn": ["paan dokan", "gumti"], "ml_latn": ["murukkan kada"], "ta_latn": ["petti kadai"], "kn_latn": ["petty shop", "beeda angadi"]}),
fd(V, "outlet_type", "Outlet type", "enum", ["channel", "outlet type"], enum=["paan shop / gumti", "kirana", "wholesaler", "modern trade", "HoReCa", "CSD", "duty free"]),
fd(V, "retailer_gstin", "Retailer GSTIN (if registered)", "code", ["GSTIN", "unregistered"]),
fd(V, "invoice_date", "Invoice date", "date", ["date", "dinank"], required=True, validation="Determines regime: ≤ 31 Jan 2026 = 28% + comp cess; ≥ 1 Feb 2026 = 40% on RSP + excise/HSNS cess outside GST; bidis 18% from 22 Sep 2025"),
fd(V, "place_of_supply", "Place of supply", "string", ["POS", "state code"]),
fd(V, "auction_platform", "Tobacco Board platform / tendu unit", "string", ["platform", "auction centre", "lot unit", "tendu unit"], examples=["Ongole-I", "Periyapatna", "South Seoni tendu unit"]),
fd(V, "eway_bill_no", "E-way bill no.", "code", ["EWB"], validation="Required > ₹50,000 inter-state; high-value demerit goods frequently checked"),
]

line_item_fields = [
fd(V, "sku", "SKU / brand variant", "string", ["SKU", "brand", "variant", "item"], required=True, examples=["KS Filter 20s", "Regular 10s", "Pan masala ₹10 pouch", "Zarda 5g", "Bidi 25s bundle"]),
fd(V, "hsn", "HSN", "code", ["HSN"], required=True, examples=["2402 20", "2403 99", "2106 90 20", "2403 19", "1404 90 60", "2401"]),
fd(V, "product_class", "Product class", "enum", ["category"], enum=["cigarette", "cigar/cheroot", "bidi", "chewing tobacco", "zarda/scented", "khaini", "gutkha", "pan masala", "hookah tobacco", "snuff", "tobacco leaf", "tendu leaf", "paan", "supari", "accessory"], required=True),
fd(V, "stick_length_mm", "Cigarette length (mm)", "number", ["length", "mm", "KS", "regular"], validation="Slabs typically ≤65, 65–70, 70–75, >75 mm (verify current excise slabs)", examples=["69", "84 (KS)"]),
fd(V, "filter_type", "Filter / non-filter", "enum", ["filter", "plain"], enum=["filter", "non-filter"]),
fd(V, "sticks_per_pack", "Sticks per pack", "number", ["sticks", "10s", "20s"], enum=None, examples=["10", "20"]),
fd(V, "packs_per_outer", "Packs per outer / carton", "number", ["outer", "carton", "dabba", "ladi"], examples=["10", "20"]),
fd(V, "qty_packs", "Quantity (packs / pouches / bundles)", "quantity", {"en": ["qty", "packs", "pouches", "bundles"], "hi_latn": ["packet", "pudiya", "bandal", "ladi", "nag"], "bn_latn": ["packet", "bundil"]}, unit="unit.pack", required=True),
fd(V, "qty_sticks", "Quantity (sticks)", "quantity", ["sticks", "per thousand", "mille"], unit="unit.piece", validation="qty_packs × sticks_per_pack"),
fd(V, "bidis_per_bundle", "Bidis per bundle", "number", {"en": ["bundle", "per bundle"], "hi_latn": ["bandal", "gaddi", "muttha"], "bn_latn": ["bundil", "tara"], "te_latn": ["kattalu"]}, examples=["25", "20", "16"]),
fd(V, "pouch_weight_g", "Pouch / tin net weight (g)", "number", ["net wt", "g", "gm"], unit="unit.gram"),
fd(V, "pouches_per_string", "Pouches per string / ladi", "number", {"en": ["string", "strip"], "hi_latn": ["ladi", "lari", "maala"], "gu_latn": ["lar"]}),
fd(V, "rsp_per_pack", "RSP per pack/pouch", "money", ["RSP", "MRP"], required=True),
fd(V, "rsp_per_stick", "RSP per stick", "money", ["per stick", "loose price"], validation="rsp_per_pack / sticks_per_pack"),
fd(V, "deemed_value_per_unit", "RSP-based taxable value per unit", "money", ["taxable value/unit", "assessable value"], validation="RSP × 100/140 (assumed — verify)"),
fd(V, "trade_rate", "Trade rate (excl. tax) per unit", "money", ["rate", "TP", "DP"]),
fd(V, "taxable_value", "Taxable value", "money", ["taxable value", "AV"], required=True),
fd(V, "gst_rate_pct", "GST rate %", "percent", ["GST %"], enum=None, validation="40 (notified tobacco/pan masala ≥ 1 Feb 2026), 18 bidis (≥ 22 Sep 2025), 28 (legacy)"),
fd(V, "cgst", "CGST", "money", ["CGST"]),
fd(V, "sgst", "SGST/UTGST", "money", ["SGST", "UTGST"]),
fd(V, "igst", "IGST", "money", ["IGST"]),
fd(V, "comp_cess_legacy", "Compensation cess (legacy)", "money", ["cess", "comp cess"], validation="Must be 0 for invoices dated ≥ 1 Feb 2026"),
fd(V, "excise_rate_per_1000", "Excise duty rate per 1,000 sticks", "money", ["excise/1000", "rate per mille"]),
fd(V, "excise_amount", "Central excise amount", "money", ["excise", "CED"], validation="qty_sticks/1000 × excise_rate_per_1000"),
fd(V, "batch_mfg_date", "Batch / manufacturing date", "string", ["batch", "mfd", "packed on"]),
fd(V, "health_warning_ok", "Statutory pictorial warning present (85%)", "boolean", ["warning", "pictorial warning"], validation="COTPA packaging rules — warning on 85% of principal display area (verify current image set)"),
fd(V, "leaf_grade", "Tobacco leaf grade", "string", ["grade", "bright", "medium", "low"], examples=["L1", "M2", "X3"]),
fd(V, "bale_no", "Bale no.", "code", ["bale", "bale no"]),
fd(V, "weight_kg", "Net weight (kg)", "quantity", ["kg", "net kg"], unit="unit.kilogram"),
fd(V, "standard_bags", "Tendu standard bags", "quantity", {"en": ["standard bag", "SB"], "hi_latn": ["manak bora", "standard bora"], "or_latn": ["standard bag"]}, unit="unit.bag", validation="1 standard bag = 1,000 bundles × 50 leaves"),
]

uses_universal = ["chg.mrp", "chg.trade_discount", "chg.scheme_discount", "chg.cash_discount", "chg.free_goods", "chg.rate_difference", "chg.freight_outward", "chg.round_off",
  "chg.credit_note_adjusted", "chg.damage_deduction", "chg.cgst", "chg.sgst", "chg.utgst", "chg.igst", "chg.compensation_cess_legacy", "chg.tcs_income_tax", "chg.tds_income_tax", "chg.tax_inclusive_adjustment"]

computation_order = [
 {"step": 1, "name": "Regime by date", "formula": "if date ≥ 2026-02-01 → 40% on RSP-based value, no comp cess; elif date ≥ 2025-09-22 → tobacco/pan masala 28% + comp cess, bidis 18%; else 28% + cess (bidis 28%, no cess)", "output": "regime"},
 {"step": 2, "name": "Quantity normalisation", "formula": "sticks = packs × sticks_per_pack;  pouches = strings × pouches_per_string;  bidis = bundles × bidis_per_bundle", "output": "qty"},
 {"step": 3, "name": "RSP-based taxable value (notified goods)", "formula": "taxable = qty × RSP × 100/(100+40)  (verify notified method)", "output": "taxable_value"},
 {"step": 4, "name": "Transaction value (bidis, leaf, accessories)", "formula": "taxable = qty × rate − discounts (+ freight/packing if charged)", "output": "taxable_value"},
 {"step": 5, "name": "Commercial amount", "formula": "amount = qty × trade_rate_excl_tax − schemes − cash discount  (does not change taxable value of RSP goods)", "output": "amount"},
 {"step": 6, "name": "GST", "formula": "CGST = SGST = taxable × 20% (or IGST 40%);  bidis 9%+9% / 18%", "output": "gst"},
 {"step": 7, "name": "Central excise (manufacturer invoice only)", "formula": "excise = sticks/1000 × rate(length, filter)  (tobacco) — included in transaction value; embedded in RSP downstream", "output": "excise"},
 {"step": 8, "name": "Legacy cess (pre-Feb 2026 only)", "formula": "cigarettes: taxable × ad_val% + sticks/1000 × specific;  pan masala/tobacco: qty × factor × RSP", "output": "comp_cess"},
 {"step": 9, "name": "Invoice total", "formula": "total = amount + gst (+ legacy cess) ± round_off", "output": "invoice_total"},
 {"step": 10, "name": "TCS/TDS", "formula": "tendu leaves: TCS 5% (s.206C / s.394);  194Q 0.1% by large buyers", "output": "withholding"},
]

documents = [
 {"doc": "doc.tax_invoice", "when": "every B2B sale by registered manufacturer/CFA/distributor", "mandatory": True},
 {"doc": "doc.e_invoice_irn", "when": "AATO > ₹5 cr (most brand owners and large distributors)", "mandatory": False},
 {"doc": "doc.e_way_bill", "when": "consignment > ₹50,000 (state intra limits vary)", "mandatory": False},
 {"doc": "doc.cash_memo", "when": "paan shop / kirana sale to consumer (registered retailer: tax invoice or B2C simplified invoice)", "mandatory": False},
 {"doc": "doc.estimate_kacha_bill", "when": "informal paan shop parchi / wholesale kacha bill", "mandatory": False},
 {"doc": "doc.delivery_challan", "when": "stock transfer to CFA / job-work movement of tendu/tobacco to contractors", "mandatory": False},
 {"doc": "doc.job_work_challan", "when": "tendu + tobacco sent to bidi contractors/home-workers", "mandatory": False},
 {"doc": "doc.self_invoice_rcm", "when": "tendu leaves or tobacco leaves bought from unregistered/agriculturist", "mandatory": True},
 {"doc": "doc.tcs_certificate", "when": "TCS on tendu leaves", "mandatory": True},
 {"doc": "doc.credit_note", "when": "goods returns (with GST reversal) / schemes (financial)", "mandatory": False},
 {"doc": "doc.transit_pass", "when": "tendu leaves movement under state forest produce transit rules", "mandatory": True},
 {"doc": "doc.bill_of_entry", "when": "imported cigarettes/cigars/tobacco", "mandatory": True},
 {"doc": "doc.excise_permit", "when": "central excise clearance documents for tobacco manufacturers (2026 regime — verify)", "mandatory": False},
]

taxes = [
 {"tax": "tax.gst.cgst", "when": "intra-state: 20% (tobacco/pan masala ≥ 1 Feb 2026); 9% bidis", "notes": "Value on RSP for notified goods."},
 {"tax": "tax.gst.sgst", "when": "with CGST", "notes": ""},
 {"tax": "tax.gst.igst", "when": "inter-state: 40% / 18%", "notes": ""},
 {"tax": "tax.excise.central_tobacco", "when": "manufacture/clearance of tobacco products from 1 Feb 2026", "notes": "Rates/slabs verify."},
 {"tax": "tax.cess.health_security_pan_masala", "when": "pan masala manufacture from 1 Feb 2026", "notes": "Capacity-based — verify."},
 {"tax": "tax.gst.compensation_cess", "when": "legacy invoices up to 31 Jan 2026", "notes": "Abolished from 1 Feb 2026."},
 {"tax": "tax.gst.rcm", "when": "tendu (bidi wrapper) leaves, tobacco leaves from agriculturist/unregistered", "notes": "Verify RCM goods list."},
 {"tax": "tax.it.tcs", "when": "sale of tendu leaves (5%)", "notes": "it_1961 206C(1); it_2025 s.394 table (verify sl. no.)."},
 {"tax": "tax.it.tds", "when": "194Q purchases; 194C bidi contractors", "notes": "it_2025 s.393 tables (verify)."},
 {"tax": "tax.customs.bcd", "when": "imports", "notes": ""},
 {"tax": "tax.customs.igst_import", "when": "imports at 40%", "notes": ""},
 {"tax": "tax.forest.transit_fee", "when": "tendu leaf transit passes", "notes": "State forest rules."},
]

compliance = [
 {"id": "comp.tobacco_pan_masala.special_procedure", "name": "GST special procedure for pan masala / tobacco manufacturers (packing-machine registration & monthly statements)", "applies_when": "manufacturers of pan masala, chewing tobacco, gutkha, zarda etc.", "detail": "Register each packing machine (Form GST SRM-I), file monthly inputs/outputs statement (SRM-II) — effective 2024 under s.148 special procedure; penalty under s.122A for non-registration (verify notification and forms).", "confidence": "verify"},
 {"id": "comp.tobacco_pan_masala.excise_registration", "name": "Central excise registration and returns (tobacco)", "applies_when": "tobacco product manufacturers from 1 Feb 2026", "detail": "Revived excise compliance post comp-cess abolition; returns and payment per Central Excise rules — verify.", "confidence": "verify"},
 {"id": "comp.tobacco_pan_masala.hsns_cess", "name": "Health Security se National Security Cess registration/payment", "applies_when": "pan masala manufacturers", "detail": "Capacity declaration and monthly payment per machine — verify.", "confidence": "verify"},
 {"id": "comp.tobacco_pan_masala.cotpa_packaging", "name": "COTPA 2003 — pictorial warnings, no sale to minors, no sale within 100 yards of educational institutions, display restrictions", "applies_when": "all tobacco products and sellers", "detail": "Packaging & labelling rules (85% warning); s.6 sale bans; s.4 smoking in public places; s.5 advertising ban. Karnataka raised minimum age to 21 via 2024 amendment (verify).", "confidence": "statutory"},
 {"id": "comp.tobacco_pan_masala.fss_gutkha_ban", "name": "FSS regulations — tobacco/nicotine prohibited in food (gutkha/pan masala with tobacco)", "applies_when": "all states; annual state food-safety commissioner bans on gutkha, scented tobacco (some include flavoured supari)", "detail": "Twin-pack evasion (pan masala + zarda separately) targeted by some states.", "confidence": "statutory"},
 {"id": "comp.tobacco_pan_masala.peca", "name": "Prohibition of Electronic Cigarettes Act 2019", "applies_when": "any e-cigarette / heat-not-burn device", "detail": "Manufacture, import, sale, storage, advertisement banned — any invoice line is illegal.", "confidence": "statutory"},
 {"id": "comp.tobacco_pan_masala.legal_metrology", "name": "Legal Metrology — RSP declaration and revision on tax change", "applies_when": "all packaged tobacco/pan masala", "detail": "RSP printed; after 1 Feb 2026 change, revised price declaration on old stock per government permission window — verify.", "confidence": "verify"},
 {"id": "comp.tobacco_pan_masala.fssai_licence", "name": "FSSAI licence for pan masala manufacturers and distributors", "applies_when": "pan masala (food) business", "detail": "Central/state licence by turnover; magnesium carbonate and other additive restrictions.", "confidence": "verify"},
 {"id": "comp.tobacco_pan_masala.tobacco_board", "name": "Tobacco Board registration (growers, buyers, exporters of FCV)", "applies_when": "FCV tobacco trade in AP/KA", "detail": "Buyers/exporters registered with Board; growers' barn licences; auction on board platforms.", "confidence": "statutory"},
 {"id": "comp.tobacco_pan_masala.tendu_rules", "name": "State tendu leaf (trade regulation) acts — state monopoly purchase and transit passes", "applies_when": "MP, CG, OD, JH, MH, TS, AP, GJ, RJ, UP, BR", "detail": "State agencies/federations purchase from collectors and sell by auction/tender; transit permits mandatory.", "confidence": "statutory"},
 {"id": "comp.tobacco_pan_masala.bidi_workers", "name": "Beedi & Cigar Workers (Conditions of Employment) Act 1966 / labour codes; state minimum wages per 1,000 bidis", "applies_when": "bidi manufacturers & contractors", "detail": "Licences for industrial premises, wage cards, welfare via labour welfare organisation (post-2017 funding from budget — verify).", "confidence": "verify"},
 {"id": "comp.tobacco_pan_masala.state_hookah_bans", "name": "State hookah bar bans / COTPA state amendments", "applies_when": "GJ, MH, PB, HP, RJ, KA, TS, UP etc. (verify list)", "detail": "Restaurants/bars cannot serve hookah; affects HoReCa invoices.", "confidence": "verify"},
]

scale_variations = {
 "scale.nano": "Paan gumti/khokha/petty shop: unregistered, cash/UPI, no bills — at most a parchi for party orders (e.g. 100 meetha paan for a wedding); buys cigarettes/pan masala on cash from van salesman; sells loose sticks where tolerated; also sells supari, matches, chocolates, recharge. Home bidi roller: wage card per 1,000 bidis.",
 "scale.micro": "Kirana-cum-paan wholesaler in a mandi area or bidi contractor (munshi): may be registered; buys from distributor with tax invoice at 40%; sells to gumtis by kacha bill; bidi contractor keeps tendu/tobacco issue register and roller wage book.",
 "scale.small": "Sub-distributor / small bidi or zarda brand: tax invoices, e-way bills, special-procedure machine registration (if manufacturer), FSSAI licence for pan masala, RSP-based value columns in Busy/Tally/Marg.",
 "scale.medium": "Authorised distributor of ITC/GPI/VST cigarettes or a regional pan masala brand: DMS from company, beat-wise van sales, e-invoice, scheme credit notes, 194Q TDS, stock-norm claims; regional bidi manufacturer (Sagar, Murshidabad, Mangaluru, Nizamabad) with thousands of home rollers.",
 "scale.large": "Large pan masala/chewing tobacco manufacturers and CFAs: multiple packing machines registered under special procedure, HSNS cess and excise compliance, SAP, inter-state stock transfers, national distribution, Legal Metrology RSP revision exercises.",
 "scale.enterprise_listed": "Listed cigarette majors (ITC, Godfrey Phillips, VST): leaf buying at Tobacco Board auctions, excise per 1,000 sticks by length slab at factory gate, RSP-based GST, nationwide CFA/distributor network with DMS, export of leaf; disclosures of excise/GST changes and price increases.",
}

role_variations = {
 "role.manufacturer": "Pays central excise (tobacco) / HSNS cess (pan masala) and GST at 40% on RSP-based value; registers packing machines; buys leaf/tendu under RCM; issues e-invoices.",
 "role.brand_owner": "May use contract manufacturers; both must comply with machine registration and excise.",
 "role.c_and_f_agent": "Receives stock transfers; charges C&F commission (18% service); invoices distributors on behalf of brand (if consignment model).",
 "role.super_stockist": "Bulk buyer in rural/regional markets; invoices distributors/wholesalers at 40% with RSP-based value.",
 "role.distributor": "Van-sales to paan shops/kiranas; tax computed on RSP-based value although trade price lower; schemes as financial credit notes.",
 "role.wholesaler": "Cash-and-carry in mandis (e.g. Sadar Bazar, Burrabazar) selling outers to retailers; often supply to unregistered gumtis.",
 "role.retailer": "Paan shop/kirana; mostly unregistered; registered retailers charge 40% on RSP-based value (selling at RSP).",
 "role.farmer_producer": "Tobacco grower selling at board auction (FCV) or to traders (bidi/chewing tobacco); tendu collectors paid per standard bag.",
 "role.job_worker": "Bidi rollers/contractors working on manufacturer's tendu and tobacco.",
 "role.importer": "Imported cigarettes/cigars: BCD + IGST 40%; pictorial warnings required before sale.",
 "role.exporter": "Leaf/cigarette/bidi exporters — zero-rated with LUT; leaf exports from AP/KA/GJ.",
}

def sv(st, detail, terms, conf="verify"):
    return {"state": st, "detail": detail, "terms": terms, "confidence": conf}

state_variations = [
 sv("state.AP", "FCV tobacco: Tobacco Board auction platforms in Prakasam, Nellore, Guntur (Ongole, Kandukur, Tangutur…); Guntur is a hub of leaf processing and exporters; bidi tobacco; 'killi' paan shops.", ["pogaku", "bale", "platform", "killi", "beedi aaku"]),
 sv("state.KA", "FCV tobacco auctions at Mysuru/Periyapatna/Hunsur/HD Kote; Mangaluru-Udupi bidi industry (Ganesh, Bharath Beedi) with home rollers; COTPA (Karnataka Amendment) 2024 — age 21, hookah bar ban, sale near schools stricter (verify).", ["hogesoppu", "beeda", "petty shop", "beedi"]),
 sv("state.GJ", "Kheda/Anand bidi & chewing tobacco cultivation (non-auction, trader-based); 'mava/maava' culture (supari + tobacco + lime mixed at paan shop) — gutkha ban workaround; hookah bars banned (2017 — verify).", ["mava", "maava", "masalo", "tamaku", "lar"]),
 sv("state.UP", "Farrukhabad, Mainpuri, Rampur chewing tobacco ('Mainpuri tobacco', 'dohra'); Kanpur pan masala hub (large manufacturers); Varanasi/Lucknow paan culture (banarasi/maghai); gutkha ban since 2013 with twin packs common.", ["mainpuri", "dohra", "banarasi paan", "gilori", "pudiya", "zarda"]),
 sv("state.BR", "Samastipur/Vaishali khaini tobacco; khaini-chuna culture; banned several pan masala brands in 2019 for magnesium carbonate (verify).", ["khaini", "chuna", "maghai paan", "pudiya"]),
 sv("state.WB", "Murshidabad (Jangipur/Aurangabad/Dhulian) — India's largest bidi belt, home-based women rollers via munshis/mahajans; Cooch Behar motihari tobacco; jorda/dokta; Kolkata paan (Calcutta paan).", ["bidi bandha", "munshi", "jorda", "khili", "dokta"]),
 sv("state.MP", "Sagar, Jabalpur, Damoh bidi industry; largest tendu (tendupatta) state via MP State Minor Forest Produce Federation — collection rate per standard bag + bonus to pluckers; transit passes.", ["tendupatta", "manak bora", "bidi majduri", "sattedar"]),
 sv("state.CG", "Major tendu producer through CG Rajya Laghu Vanopaj Sangh; collection rate per standard bag; gudakhu use.", ["tendupatta", "gudakhu", "manak bora"]),
 sv("state.OD", "Kendu leaf is a state monopoly via OFDC/Kendu Leaf organisation; gudakhu (tobacco paste) common; kendu GST/RCM disputes in the past.", ["kendu patra", "gudakhu", "gundi"]),
 sv("state.JH", "Kendu/tendu collection and bidi rolling; Pakur/Sahibganj bidi linked with Murshidabad.", ["kendu", "bidi"]),
 sv("state.MH", "Gutkha + scented tobacco + flavoured supari ban (since 2012 — verify current); Gondia/Bhandara bidi; Sinnar; Vidarbha 'kharra' (supari + tobacco mix) seized frequently; 'mishri' roasted tobacco; hookah parlour ban (2018 amendment — verify).", ["kharra", "mishri", "vida", "supari ban"]),
 sv("state.TS", "Nizamabad/Karimnagar/Jagtial bidi belt (home rollers, 'veyyi ki' wage per 1,000); tendu collection; 'killi' paan shops in Hyderabad; hookah bar ban (2021 — verify).", ["beedi kooli", "killi", "tuniki aaku"]),
 sv("state.TN", "Vellore/Tirunelveli/Tiruchi bidi; Dindigul chewing tobacco; Tiruchi cheroot; gutkha ban since 2013 with seizures of 'Hans'/'cool lip'; petty shops.", ["beedi", "pugaiyilai", "petti kadai", "charuttu", "Hans"]),
 sv("state.KL", "Dinesh Beedi (cooperative) in Kannur; 'murukkan' (betel quid) shops; strict tobacco enforcement near schools (Operation Yellow — verify).", ["murukkan", "vettila", "beedi"]),
 sv("state.PB", "Low tobacco use culturally (Sikh community); hookah bar ban; COTPA enforcement drives; loose tobacco sale restrictions (verify).", ["hukka"]),
 sv("state.HR", "Hookah widespread rurally (hukka for jaggery tobacco 'gudaku'); hookah bars in cities restricted (verify).", ["hukka", "gudaku"]),
 sv("state.RJ", "Gudaku/hookah tobacco use; tendu collection in south RJ; ban on e-cigarettes earlier than PECA; gutkha ban.", ["gudaku", "zarda", "tendu"]),
 sv("state.DL", "Ban on chewable tobacco including twin packs and unpackaged products (2015 notifications — verify current); wholesale hub Chandni Chowk/Sadar Bazar for pan masala/cigarettes.", ["twin pack", "pudiya", "paan"]),
 sv("state.AS", "'Tamul-paan' (raw areca + betel leaf) culture; tamul is exempt fresh produce when raw; Assam Health (Prohibition of manufacture… of gutkha, pan masala containing tobacco) Act 2013 (verify status).", ["tamul", "paan", "kwai"]),
 sv("state.ML", "'Kwai' (betel nut + leaf + lime) shops everywhere — mostly unregistered, exempt fresh produce.", ["kwai"]),
 sv("state.MZ", "'Tuibur' (tobacco smoke water) and local tobacco; Mizoram Tobacco Control measures (verify).", ["tuibur", "meizial"]),
 sv("state.NL", "Local tobacco ('ganja-free' enforcement aside) and areca; minimal formal distribution (verify).", ["kwai"]),
 sv("state.MN", "Manipur — 'kwa' (areca) culture; ban on tobacco near schools; (verify).", ["kwa"]),
 sv("state.JK", "Naswar (snuff) and hookah; imported tobacco via Punjab distributors (verify).", ["naswar", "hukka"]),
 sv("state.HP", "Tobacco-free campaigns; ban on gutkha and hookah bars; sale near educational institutions policed.", []),
 sv("state.UK", "Gutkha ban; tourist-area enforcement (verify).", []),
 sv("state.GA", "Gutkha ban (2005, among earliest — verify); tourism-driven cigarette retail.", []),
 sv("state.CH", "Tobacco-free city initiatives; COTPA challans common.", []),
 sv("state.SK", "Sikkim — strict COTPA enforcement, smoke-free state campaigns (verify).", []),
 sv("state.TR", "Bidi and areca consumption; tobacco leaf traded from Assam/Bangladesh border areas (verify).", []),
 sv("state.PY", "Lower VAT history made Puducherry a cigarette arbitrage destination pre-GST; GST unified rates removed arbitrage.", []),
 sv("state.LD", "Restricted; no manufacturing (verify).", []),
]

regional_terms = [
 {"term": "pudiya", "lang": "hi_latn", "means": C("pan_masala_value")}, {"term": "ladi", "lang": "hi_latn", "means": F("pouches_per_string")},
 {"term": "zarda", "lang": "hi_latn", "means": C("chewing_tobacco_value")}, {"term": "khaini", "lang": "hi_latn", "means": C("chewing_tobacco_value")},
 {"term": "mava", "lang": "gu_latn", "means": C("chewing_tobacco_value")}, {"term": "kharra", "lang": "mr_latn", "means": C("chewing_tobacco_value")},
 {"term": "gudakhu", "lang": "or_latn", "means": C("chewing_tobacco_value")}, {"term": "jorda", "lang": "bn_latn", "means": C("chewing_tobacco_value")},
 {"term": "naswar", "lang": "ur_latn", "means": C("chewing_tobacco_value")}, {"term": "mainpuri", "lang": "hi_latn", "means": C("chewing_tobacco_value")},
 {"term": "gilori", "lang": "hi_latn", "means": C("paan_value")}, {"term": "killi", "lang": "te_latn", "means": C("paan_value")}, {"term": "beeda", "lang": "kn_latn", "means": C("paan_value")},
 {"term": "murukkan", "lang": "ml_latn", "means": C("paan_value")}, {"term": "khili", "lang": "bn_latn", "means": C("paan_value")}, {"term": "vida", "lang": "mr_latn", "means": C("paan_value")},
 {"term": "tamul", "lang": "as_latn", "means": C("supari_mouth_freshener")}, {"term": "sopari", "lang": "gu_latn", "means": C("supari_mouth_freshener")}, {"term": "adike", "lang": "kn_latn", "means": C("supari_mouth_freshener")},
 {"term": "sutta", "lang": "hi_latn", "means": C("loose_stick_sale")}, {"term": "khula", "lang": "hi_latn", "means": C("loose_stick_sale")},
 {"term": "dabba", "lang": "hi_latn", "means": F("qty_packs")}, {"term": "bandal", "lang": "hi_latn", "means": F("bidis_per_bundle")}, {"term": "gaddi", "lang": "hi_latn", "means": F("bidis_per_bundle")},
 {"term": "tendupatta", "lang": "hi_latn", "means": C("tendu_leaf_value")}, {"term": "kendu patra", "lang": "or_latn", "means": C("tendu_leaf_value")}, {"term": "tuniki aaku", "lang": "te_latn", "means": C("tendu_leaf_value")}, {"term": "tembhurni", "lang": "mr_latn", "means": C("tendu_leaf_value")},
 {"term": "manak bora", "lang": "hi_latn", "means": F("standard_bags")},
 {"term": "bidi majduri", "lang": "hi_latn", "means": C("bidi_rolling_wage")}, {"term": "veyyi ki", "lang": "te_latn", "means": C("bidi_rolling_wage")}, {"term": "bidi bandha", "lang": "bn_latn", "means": C("bidi_rolling_wage")},
 {"term": "sattedar", "lang": "hi_latn", "means": C("bidi_contractor_commission")}, {"term": "munshi", "lang": "bn_latn", "means": C("bidi_contractor_commission")},
 {"term": "chhantai", "lang": "hi_latn", "means": C("bidi_rejection_deduction")}, {"term": "chhat", "lang": "bn_latn", "means": C("bidi_rejection_deduction")},
 {"term": "pogaku", "lang": "te_latn", "means": C("tobacco_leaf_value")}, {"term": "hogesoppu", "lang": "kn_latn", "means": C("tobacco_leaf_value")},
 {"term": "machis", "lang": "hi_latn", "means": C("accessories_value")}, {"term": "gudaku", "lang": "hi_latn", "means": C("hookah_tobacco_value")},
 {"term": "chhapa rate", "lang": "hi_latn", "means": C("rsp")}, {"term": "landing rate", "lang": "hi_latn", "means": C("trade_price")},
 {"term": "comp cess", "lang": "en", "means": C("compensation_cess_legacy")},
]

detection_signals = {
 "strong": ["HSN 2402 / 2403 / 2106 90 20", "CGST 20% + SGST 20% with RSP column", "excise per 1000 sticks", "sticks / KS / 20s / 10s", "pan masala", "zarda / khaini / gutkha", "bidi per 1000 / bundle", "tendu standard bag", "Tobacco Board platform / bale", "comp cess per 1000 sticks (legacy)", "SRM machine registration"],
 "medium": ["RSP", "outer / carton", "ladi / pudiya", "paan / beeda / killi", "supari", "beat / van sales", "statutory warning"],
 "weak": ["MRP", "pack", "scheme", "matches"],
 "hsn_prefixes": ["2401", "2402", "2403", "2404", "210690", "140490", "080280", "3605", "9613", "4813"],
 "units": ["unit.pack", "unit.piece", "unit.thousand", "unit.bundle", "unit.carton", "unit.case", "unit.kilogram", "unit.gram", "unit.bag", "unit.bale"],
 "negative": ["aerated beverage 40% (different vertical)", "car > 1200cc 40%", "e-cigarette (illegal — separate compliance flag)", "cumin/spices supari only (agri)", "liquor VAT bill"],
}

validation_rules = [
 {"id": "rule.tobacco_pan_masala.rate_by_date", "check": "tobacco products & pan masala: date ≥ 2026-02-01 → GST 40% and comp cess 0; 2017-07-01…2026-01-31 → 28% + comp cess; bidis: ≥ 2025-09-22 → 18%, earlier 28% (no cess)", "severity": "error"},
 {"id": "rule.tobacco_pan_masala.no_cess_after_feb_2026", "check": "compensation cess line on invoice dated ≥ 1 Feb 2026 → error", "severity": "error"},
 {"id": "rule.tobacco_pan_masala.rsp_value", "check": "taxable_value = qty × RSP × 100/140 (±₹0.01 per unit) for notified goods (assumed method — verify); taxable value must not fall when trade schemes increase", "severity": "warn"},
 {"id": "rule.tobacco_pan_masala.gst_math", "check": "CGST = SGST = 20% × taxable (±₹1) or IGST = 40% × taxable; bidis 9/9 or 18", "severity": "error"},
 {"id": "rule.tobacco_pan_masala.sticks", "check": "qty_sticks = qty_packs × sticks_per_pack; rsp_per_stick × sticks_per_pack = rsp_per_pack (±₹0.05)", "severity": "error"},
 {"id": "rule.tobacco_pan_masala.excise_math", "check": "excise_amount = qty_sticks/1000 × excise_rate_per_1000 (±₹1); length slab consistent with stick_length_mm", "severity": "warn"},
 {"id": "rule.tobacco_pan_masala.ecig", "check": "any e-cigarette / heated tobacco device line → error (PECA 2019)", "severity": "error"},
 {"id": "rule.tobacco_pan_masala.gutkha", "check": "single product combining pan masala + tobacco (gutkha) → flag (FSS prohibition in most states)", "severity": "warn"},
 {"id": "rule.tobacco_pan_masala.tendu_tcs", "check": "tendu leaf sale: TCS 5% present (±₹1) and transit pass ref", "severity": "warn"},
 {"id": "rule.tobacco_pan_masala.rcm_leaf", "check": "tendu/tobacco leaf purchase from unregistered/agriculturist → RCM self-invoice expected", "severity": "warn"},
 {"id": "rule.tobacco_pan_masala.mixed_paan", "check": "paan with zarda billed under a single non-tobacco rate → flag mixed supply (highest rate applies, s.8(b))", "severity": "info"},
 {"id": "rule.tobacco_pan_masala.invoice_total", "check": "invoice_total = Σ amount (trade) + Σ GST (+ legacy cess) ± round_off (±₹1)", "severity": "error"},
 {"id": "rule.tobacco_pan_masala.bidi_bundle", "check": "bidis = bundles × bidis_per_bundle; price per 1000 = bundle_price × 1000/bidis_per_bundle", "severity": "info"},
]

# ---------------- examples ----------------
examples = []
# Ex1 Distributor -> retailer, Lucknow, post Feb 2026
items = [("Cigarette KS Filter 20s (84 mm)", "2402 20", 20, 20, 340.0, 0.06),
         ("Cigarette Regular Filter 10s (69 mm)", "2402 20", 50, 10, 110.0, 0.06),
         ("Pan masala ₹10 pouch (string of 12)", "2106 90 20", 480, None, 10.0, 0.10),
         ("Zarda ₹5 pouch", "2403 99", 240, None, 5.0, 0.10)]
lines = []; ttv = 0; tamt = 0; tgst = 0
for name, hsn, qty, sticks, rsp, mg in items:
    dv = rsp * 100 / 140; gst_u = dv * 0.40; landing = rsp * (1 - mg); tp = landing - gst_u
    tv = r2(qty * dv); amt = r2(qty * tp); g = r2(2 * r2(tv * 0.20))
    ttv += tv; tamt += amt; tgst += g
    ln = {"sku": name, "hsn": hsn, "qty": qty, "rsp": rsp, "deemed_value_per_unit": r2(dv), "trade_rate_excl_tax": r2(tp), "amount": amt, "taxable_value": tv, "cgst_20": r2(g / 2), "sgst_20": r2(g / 2)}
    if sticks: ln["sticks"] = qty * sticks
    lines.append(ln)
# bidi line at transaction value 18%
bq = 100; brate = 17.80; bamt = r2(bq * brate); bg = r2(bamt * 0.18)
lines.append({"sku": "Bidi 25s bundle (RSP ₹25)", "hsn": "2403 19", "qty": bq, "trade_rate_excl_tax": brate, "amount": bamt, "taxable_value": bamt, "cgst_9": r2(bg / 2), "sgst_9": r2(bg / 2)})
ttv = r2(ttv + bamt); tamt = r2(tamt + bamt); tgst_all = r2(tgst + bg)
tot = r2(tamt + tgst_all)
examples.append({"title": "Cigarette/pan masala distributor van-sales invoice to registered paan wholesaler (Lucknow, post 1 Feb 2026)", "scale": "scale.medium", "state": "state.UP",
 "document": "doc.tax_invoice",
 "header": {"supplier": "Authorised distributor, Aminabad, Lucknow (GSTIN 09XXXXXXXXXX1Z2)", "buyer": "Paan wholesaler, Chowk (GSTIN 09XXXXXXXXXX1Z7)", "invoice_no": "LKO/26-27/8812", "date": "2026-11-21", "beat": "Chowk-2"},
 "lines": lines,
 "totals": {"taxable_value_RSP_based_plus_bidi": ttv, "commercial_amount_excl_tax": tamt, "gst_40pct_on_RSP_goods": r2(tgst), "gst_18pct_bidi": bg, "total_gst": tgst_all, "invoice_total": tot, "rounded": round(tot)},
 "notes": "GST on cigarettes/pan masala/zarda computed on RSP × 100/140 (assumed — verify notified method), not on trade price; margins (6% cigarettes, 10% pan masala/zarda) illustrative. Central excise/HSNS cess are embedded in RSP. Bidis at transaction value 18%."})

# Ex2 Nano paan shop parchi Varanasi
pl = [("Meetha paan (gulkand, elaichi)", 60, 25.0), ("Banarasi saada paan (no tobacco)", 40, 20.0), ("Supari packet ₹5", 50, 5.0), ("Mukhwas small dabba", 10, 20.0)]
lines2 = [{"item": n, "qty": q, "rate": r, "amount": q * r} for n, q, r in pl]
t2 = sum(l["amount"] for l in lines2); adv = 500.0
examples.append({"title": "Paan bhandar parchi for a wedding order (Varanasi gumti, unregistered)", "scale": "scale.nano", "state": "state.UP",
 "document": "doc.estimate_kacha_bill",
 "header": {"shop": "Shiv Paan Bhandar, Lanka (unregistered)", "customer": "Gupta ji (shaadi order)", "date": "2026-12-05"},
 "lines": lines2,
 "totals": {"total": t2, "advance_received": adv, "balance": t2 - adv, "gst": 0},
 "notes": "No GST: turnover below ₹40 L. Tobacco paan deliberately excluded from party order; zarda paan sold over counter would contain a 40% tobacco product (bought tax-paid). No sale to minors / near schools (COTPA)."})

# Ex3 Bidi manufacturer inter-state invoice MP -> UP
bidis = 200000; per1000 = 420.0; val = r2(bidis / 1000 * per1000); frt = 1800.0
tv3 = r2(val + frt); ig = r2(tv3 * 0.18); t3 = r2(tv3 + ig)
examples.append({"title": "Bidi manufacturer tax invoice to wholesaler (Sagar MP → Jhansi UP, IGST 18%)", "scale": "scale.small", "state": "state.MP",
 "document": "doc.tax_invoice",
 "header": {"supplier": "Bidi manufacturer, Sagar (GSTIN 23XXXXXXXXXX1Z4)", "buyer": "Wholesaler, Jhansi (GSTIN 09XXXXXXXXXX1Z1)", "invoice_no": "SB/26-27/311", "date": "2026-10-03", "e_way_bill": "yes"},
 "lines": [{"sku": "Brand X bidi, 25 per bundle, 8,000 bundles", "hsn": "2403 19", "qty_bidis": bidis, "rate_per_1000": per1000, "amount": val},
           {"item": "Freight to Jhansi", "amount": frt}],
 "totals": {"taxable_value": tv3, "igst_18pct": ig, "invoice_total": t3, "rounded": round(t3)},
 "notes": "Bidis 18% under GST 2.0 (verify entry); freight charged on invoice forms part of value. Rollers' wages (per 1,000) and sattedar commission are costs outside this invoice."})

# Ex4 Tendu leaves purchase with TCS
sb = 500; rate_sb = 9000.0; v4 = r2(sb * rate_sb); g4r = 0.18; g4 = r2(v4 * g4r); tcs = r2(v4 * 0.05); t4 = r2(v4 + g4 + tcs)
examples.append({"title": "Tendu leaf lot purchase from state federation auction with TCS 5% (Madhya Pradesh)", "scale": "scale.medium", "state": "state.MP",
 "document": "doc.tax_invoice",
 "header": {"seller": "State minor forest produce federation / district union (registered)", "buyer": "Bidi manufacturer, Jabalpur", "lot": "Unit: South Seoni (illustrative)", "date": "2026-06-20", "transit_pass": "required"},
 "lines": [{"item": "Tendu leaves (bidi wrapper), 2026 season", "hsn": "1404 90 60", "standard_bags": sb, "rate_per_standard_bag": rate_sb, "amount": v4}],
 "totals": {"taxable_value": v4, "gst_18pct_assumed": g4, "tcs_5pct_income_tax": tcs, "total_payable": t4},
 "notes": "GST rate on tendu leaves taken as 18% — GST 2.0 may have reduced it to 5%; verify. TCS computed on value excluding GST (verify base). Forward charge as seller is registered; RCM only when bought from unregistered collectors/traders."})

# Ex5 Legacy pan masala invoice Jan 2026
q5 = 4800; rsp5 = 10.0; tp5 = 6.10; v5 = r2(q5 * tp5); g5 = r2(v5 * 0.28); cess_f = 0.32; cess5 = r2(q5 * cess_f * rsp5); t5 = r2(v5 + g5 + cess5)
examples.append({"title": "Historical pan masala distributor invoice with GST 28% + compensation cess (Kanpur, Jan 2026)", "scale": "scale.small", "state": "state.UP",
 "document": "doc.tax_invoice",
 "header": {"supplier": "Pan masala distributor, Kanpur", "buyer": "Wholesaler, Unnao", "invoice_no": "KNP/25-26/9931", "date": "2026-01-24"},
 "lines": [{"sku": "Pan masala ₹10 pouch, 400 strings × 12", "hsn": "2106 90 20", "qty": q5, "rsp": rsp5, "rate_excl_tax": tp5, "amount": v5}],
 "totals": {"taxable_value": v5, "cgst_14": r2(g5 / 2), "sgst_14": r2(g5 / 2), "comp_cess_0.32xRSP_per_pouch": cess5, "invoice_total": t5, "rounded": round(t5)},
 "notes": "Pre-1 Feb 2026 regime: GST 28% on transaction value + compensation cess at an RSP-linked specific rate (factor 0.32 × RSP for pan masala assumed — verify). Same invoice dated on/after 1 Feb 2026 must be 40% on RSP-based value with no cess."})

# Ex6 FCV tobacco auction grower sale (AP)
bales = [("L2", 4, 138.0, 295.0), ("M3", 5, 131.0, 262.0), ("X4", 3, 126.0, 198.0)]
l6 = []; g6 = 0; kg6 = 0
for gr, n, kgb, pr in bales:
    kg = r2(n * kgb); amt = r2(kg * pr); g6 += amt; kg6 += kg
    l6.append({"grade": gr, "bales": n, "avg_kg_per_bale": kgb, "kg": kg, "price_per_kg": pr, "amount": amt})
g6 = r2(g6); sc = r2(g6 * 0.01); net6 = r2(g6 - sc)
examples.append({"title": "FCV tobacco grower sale at Tobacco Board auction platform (Ongole, Andhra Pradesh)", "scale": "scale.micro", "state": "state.AP",
 "document": "doc.statement_of_account",
 "header": {"platform": "Tobacco Board auction platform, Ongole (illustrative)", "grower": "Registered grower, barn licence no. (masked)", "buyer": "Registered leaf buyer/exporter", "date": "2026-05-12"},
 "lines": l6,
 "totals": {"gross_value": g6, "total_kg": r2(kg6), "less_board_service_charge_1pct_assumed": sc, "net_to_grower": net6, "gst_by_grower": 0, "buyer_rcm_note": "buyer pays GST on tobacco leaves under RCM (rate post 1 Feb 2026 — verify)"},
 "notes": "Grower is an agriculturist — no GST registration; buyer discharges RCM. Service-charge % assumed; verify Tobacco Board rates."})

edge_cases = [
 "Invoice with trade price below RSP-based taxable value — correct under RSP valuation; do not 'fix' taxable value to trade price.",
 "Stock invoiced before 1 Feb 2026 at 28% + cess and returned after — reverse old taxes via credit note; resale at 40% on RSP.",
 "Distributor with mixed bill (cigarettes 40%, bidis 18%, matches/lighters, chocolates 5%) — each line on own rate; RSP valuation only for notified goods.",
 "Twin pack: pan masala and zarda sold together but packed separately to dodge gutkha ban — classify each separately (both 40%); flag regulatory risk.",
 "Paan shop selling zarda paan: mixed supply → highest rate (40%) if registered; most are unregistered so no GST but input already taxed.",
 "Loose cigarettes: per-stick pricing can exceed pro-rata RSP — overcharging above RSP violates Legal Metrology; flag if rsp_per_stick × sticks > pack RSP.",
 "Free packs under trade scheme still bear GST on RSP-based value (verify) — 'free' line with zero amount but positive taxable value.",
 "Central excise on cigarettes depends on length slab — a KS (84 mm) pack billed under ≤65 mm slab is a mismatch.",
 "Pan masala manufacturer's invoice may show no HSNS cess line because the cess is capacity-based and paid monthly — absence is not an error.",
 "Tendu leaf GST rate uncertainty (18% vs 5% under GST 2.0) — validate against the notification for the invoice date.",
 "Tobacco leaf (2401) bought from grower: RCM; same leaf bought from registered trader: forward charge — rate depends on whether 'tobacco leaves' entry differs from 'unmanufactured tobacco' (verify).",
 "E-cigarettes, vapes, heat-not-burn devices appearing on bills (often disguised as 'electronic accessories') — illegal under PECA 2019.",
 "Hookah lounges billing 'herbal hookah' at restaurant 5% while serving tobacco shisha — state bans and 40% goods rate conflict.",
]

related_verticals = ["vert.agri_mandi_apmc", "vert.kirana_general_retail", "vert.fmcg_distribution", "vert.timber_forest_produce", "vert.food_beverage_restaurants", "vert.import_export_trade", "vert.manufacturing_job_work"]

sources_to_verify = [
 "CBIC GST rate notifications for tobacco & pan masala effective 1 Feb 2026 and RSP valuation rule (method: RSP less tax or abatement)",
 "GST 2.0 rate notifications (22 Sep 2025) — bidis 18%, tendu leaves rate",
 "Central Excise (Amendment) Act 2025 / Central Excise Tariff for tobacco — rates per 1,000 sticks by length and for other tobacco products",
 "Health Security se National Security Cess Act 2025 and rules — capacity-based levy on pan masala machines",
 "Compensation cess rate notifications (incl. 2023 RSP-linked specific rates for pan masala/tobacco) — for legacy bills",
 "CGST special procedure for pan masala & tobacco manufacturers (machine registration forms, s.122A penalty)",
 "RCM goods notification (tobacco leaves, bidi wrapper leaves)",
 "Income-tax Act 2025 s.394 TCS table (tendu leaves 5%) and s.393 TDS tables (194Q/194C equivalents)",
 "COTPA 2003 and Packaging & Labelling Rules (current warning set); state COTPA amendments (Karnataka 2024 etc.)",
 "FSS (Prohibition and Restrictions on Sales) Regulations 2011 reg. 2.3.4 and state annual gutkha ban orders",
 "Tobacco Board auction service charge rates; state tendu collection rates per standard bag",
 "Legal Metrology permission for revised MRP declaration after Feb 2026 tax change",
]

obj = {
 "id": f"vert.{V}", "name": "Tobacco products, bidis, pan masala and paan", "sector": "mixed",
 "summary": "Cigarettes, cigars, bidis, chewing tobacco (zarda, khaini, kimam, gudakhu), pan masala, hookah tobacco, tobacco leaf and tendu leaf trade, down to the paan gumti. From 1 Feb 2026 tobacco products and pan masala carry GST 40% on RSP-based value with compensation cess abolished; central excise duty (tobacco) and the Health Security se National Security Cess (pan masala, capacity-based) sit outside GST. Bidis are 18% at transaction value. Billing is MRP/RSP-driven with trade margins, schemes and beat-wise van sales; manufacturers face packing-machine registration, excise compliance and COTPA/FSS bans; bidi manufacturing runs on tendu (TCS 5%, RCM) and per-1,000 piece-rate home rollers.",
 "subsegments": [
   {"id": f"vert.{V}.cigarettes", "name": "Cigarettes, cigars, cheroots", "notes": "Listed majors + CFAs + distributors.", "billing_specifics": ["RSP-based GST 40%", "excise per 1,000 sticks by length at factory", "packs/outers/cases", "trade schemes via credit notes"]},
   {"id": f"vert.{V}.bidis", "name": "Bidi manufacturing and trade", "notes": "Sagar/Jabalpur, Murshidabad, Mangaluru, Nizamabad, Vellore, Kannur.", "billing_specifics": ["18% GST at transaction value", "rate per 1,000 / bundle of 25", "home-roller wages per 1,000 with chhantai rejection", "tendu purchase with TCS 5% and RCM"]},
   {"id": f"vert.{V}.chewing_tobacco", "name": "Chewing tobacco, zarda, khaini, gudakhu, snuff", "notes": "UP/Bihar/GJ/OD/WB products.", "billing_specifics": ["40% on RSP-based value", "pouch/tin per RSP", "twin packs", "state gutkha bans"]},
   {"id": f"vert.{V}.pan_masala", "name": "Pan masala", "notes": "Kanpur/Delhi/Noida manufacturers; FSSAI.", "billing_specifics": ["40% on RSP", "HSNS cess capacity-based (manufacturer)", "machine registration under special procedure", "strings/ladi of pouches"]},
   {"id": f"vert.{V}.leaf", "name": "Tobacco leaf (FCV auctions, bidi/chewing leaf trade)", "notes": "Tobacco Board AP/KA; GJ/UP/BR traders.", "billing_specifics": ["per kg by grade, bales", "RCM on buyer", "board service charges"]},
   {"id": f"vert.{V}.tendu", "name": "Tendu / kendu leaf", "notes": "State monopolies; federation auctions.", "billing_specifics": ["per standard bag", "TCS 5% income tax", "transit pass", "GST rate verify (18%/5%)"]},
   {"id": f"vert.{V}.distribution", "name": "Distribution — super-stockist, distributor, wholesale, van sales", "notes": "DMS-driven beat billing.", "billing_specifics": ["taxable value column > amount column", "schemes, CD", "194Q TDS", "e-invoice/e-way bill"]},
   {"id": f"vert.{V}.paan_shop", "name": "Paan shop / gumti / petty shop (nano)", "notes": "Unregistered, cash/UPI, loose sales.", "billing_specifics": ["no bill or parchi", "paan per piece", "loose sticks", "mixed with kirana items"]},
 ],
 "typical_roles": ["role.manufacturer", "role.contract_manufacturer", "role.brand_owner", "role.c_and_f_agent", "role.super_stockist", "role.distributor", "role.wholesaler", "role.retailer", "role.job_worker", "role.contractor", "role.farmer_producer", "role.importer", "role.exporter"],
 "typical_channels": ["chan.general_trade", "chan.van_sales", "chan.dealer_network", "chan.walk_in_counter", "chan.b2b_credit", "chan.b2b_cash", "chan.auction", "chan.csd_canteen", "chan.export"],
 "hsn_sac": [
   {"code": "2402 20", "description": "Cigarettes containing tobacco", "gst_rate_pct": 40, "notes": "From 1 Feb 2026 on RSP-based value; earlier 28% + cess.", "confidence": "statutory"},
   {"code": "2402 10", "description": "Cigars, cheroots, cigarillos", "gst_rate_pct": 40, "notes": "", "confidence": "statutory"},
   {"code": "2403 99", "description": "Chewing tobacco, zarda, khaini, kimam, gutkha, snuff", "gst_rate_pct": 40, "notes": "", "confidence": "statutory"},
   {"code": "2403 11", "description": "Water-pipe (hookah) tobacco", "gst_rate_pct": 40, "notes": "", "confidence": "statutory"},
   {"code": "2403 19", "description": "Smoking tobacco incl. bidis (biris)", "gst_rate_pct": 18, "notes": "Bidis 18% under GST 2.0; other smoking tobacco 40% — verify split.", "confidence": "verify"},
   {"code": "2401", "description": "Unmanufactured tobacco; tobacco refuse; tobacco leaves", "gst_rate_pct": 40, "notes": "Tobacco leaves from agriculturist under RCM; leaf rate verify.", "confidence": "verify"},
   {"code": "2404", "description": "Products containing tobacco/nicotine for inhalation without combustion", "gst_rate_pct": 40, "notes": "E-cigarettes banned (PECA 2019); nicotine replacement therapy products medicinal — verify.", "confidence": "verify"},
   {"code": "2106 90 20", "description": "Pan masala", "gst_rate_pct": 40, "notes": "RSP-based; HSNS cess outside GST.", "confidence": "statutory"},
   {"code": "1404 90 60", "description": "Bidi wrapper (tendu) leaves", "gst_rate_pct": 18, "notes": "Possibly 5% under GST 2.0 — verify; RCM when from unregistered.", "confidence": "verify"},
   {"code": "1404 90 40", "description": "Betel leaves (fresh)", "gst_rate_pct": 0, "notes": "", "confidence": "statutory"},
   {"code": "0802 80", "description": "Areca nuts (supari)", "gst_rate_pct": 5, "notes": "", "confidence": "verify"},
   {"code": "2106 90", "description": "Mouth fresheners, sweet supari, mukhwas", "gst_rate_pct": 5, "notes": "Rate after GST 2.0 verify (earlier 18%).", "confidence": "verify"},
   {"code": "3605", "description": "Safety matches", "gst_rate_pct": 5, "notes": "verify", "confidence": "verify"},
   {"code": "9613", "description": "Lighters", "gst_rate_pct": 18, "notes": "verify", "confidence": "verify"},
   {"code": "4813", "description": "Cigarette (rolling) paper", "gst_rate_pct": 18, "notes": "verify GST 2.0", "confidence": "verify"},
 ],
 "billing_models": ["bm.mrp_based", "bm.per_piece", "bm.weight_based", "bm.auction", "bm.job_work_conversion", "bm.running_account"],
 "header_fields": header_fields, "line_item_fields": line_item_fields, "charge_elements": charges, "uses_universal_charges": uses_universal,
 "computation_order": computation_order, "documents": documents, "taxes": taxes, "compliance": compliance,
 "scale_variations": scale_variations, "role_variations": role_variations, "state_variations": state_variations, "regional_terms": regional_terms,
 "detection_signals": detection_signals, "validation_rules": validation_rules, "example_invoices": examples, "edge_cases": edge_cases,
 "related_verticals": related_verticals, "sources_to_verify": sources_to_verify,
}
write(obj)
print("charges", len(charges), "hdr", len(header_fields), "line", len(line_item_fields), "ex", len(examples))
