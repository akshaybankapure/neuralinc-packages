"""Writes modules/02_tax_india.json — every tax/levy that shows up on Indian bills.

python3 tools/make_tax_india.py
Facts as of 16 Dec 2026. 'verify' = check the current notification before relying on it.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
S, CP, RP, V = "statutory", "common_practice", "regional_practice", "verify"

gst_components = [
    {"id": "tax.gst.cgst", "name": "Central GST", "when": "intra-state supply (supplier state = place of supply)", "share": "half of rate",
     "aliases": {"en": ["CGST", "Central Tax", "C.G.S.T."], "hi": ["केंद्रीय कर"], "hi_latn": ["kendriya kar"]},
     "invoice_line": "chg.cgst", "confidence": S},
    {"id": "tax.gst.sgst", "name": "State GST", "when": "intra-state supply in a state or UT with legislature (Delhi, Puducherry, J&K)", "share": "half of rate",
     "aliases": {"en": ["SGST", "State Tax", "S.G.S.T."], "hi_latn": ["rajya kar"]}, "invoice_line": "chg.sgst", "confidence": S},
    {"id": "tax.gst.utgst", "name": "Union Territory GST", "when": "intra-state supply in UT without legislature (Chandigarh, Ladakh, Lakshadweep, A&N, DNH&DD)", "share": "half of rate",
     "aliases": {"en": ["UTGST", "UT Tax"]}, "invoice_line": "chg.utgst", "confidence": S},
    {"id": "tax.gst.igst", "name": "Integrated GST", "when": "inter-state supply; imports; exports with payment; supplies to/from SEZ; place of supply outside India", "share": "full rate",
     "aliases": {"en": ["IGST", "Integrated Tax", "I.G.S.T."]}, "invoice_line": "chg.igst", "confidence": S},
    {"id": "tax.gst.compensation_cess", "name": "GST Compensation Cess (abolished)", "when": "Historic bills only. Removed from most goods 22 Sep 2025 and from all goods (tobacco, pan masala) 1 Feb 2026.",
     "historic_rates": [
         {"goods": "aerated waters", "rate": "12%", "till": "2025-09-21"},
         {"goods": "motor cars (by length/engine)", "rate": "1%–22%", "till": "2025-09-21"},
         {"goods": "coal, lignite, peat", "rate": "₹400/tonne", "till": "2025-09-21"},
         {"goods": "pan masala", "rate": "60%", "till": "2026-01-31"},
         {"goods": "cigarettes", "rate": "5%/36% + specific per 1000 sticks", "till": "2026-01-31"},
         {"goods": "chewing tobacco, gutkha", "rate": "160%/204% (verify)", "till": "2026-01-31"},
     ],
     "aliases": {"en": ["Cess", "Comp Cess", "Compensation Cess", "GST Cess"]}, "invoice_line": "chg.compensation_cess_legacy", "confidence": S},
]

place_of_supply = {
    "goods": [
        {"case": "movement of goods", "pos": "where movement terminates for delivery to recipient", "ref": "IGST Act sec 10(1)(a)"},
        {"case": "bill-to ship-to (goods delivered to third person on direction of buyer)", "pos": "principal place of business of the person on whose direction goods are delivered (the bill-to party)", "ref": "sec 10(1)(b)"},
        {"case": "no movement (over-the-counter, goods at site)", "pos": "location of goods at time of delivery", "ref": "sec 10(1)(c)"},
        {"case": "assembled/installed at site", "pos": "place of installation", "ref": "sec 10(1)(d)"},
        {"case": "on board conveyance", "pos": "place where goods taken on board", "ref": "sec 10(1)(e)"},
        {"case": "imports", "pos": "location of importer", "ref": "sec 11"},
        {"case": "exports", "pos": "outside India", "ref": "sec 11"},
    ],
    "services_domestic": [
        {"case": "general (B2B)", "pos": "location of registered recipient", "ref": "sec 12(2)(a)"},
        {"case": "general (B2C)", "pos": "recipient's address on record, else supplier location", "ref": "sec 12(2)(b)"},
        {"case": "immovable property, hotels, lodging, events at property", "pos": "location of the property", "ref": "sec 12(3)"},
        {"case": "restaurant, catering, personal grooming, fitness, beauty, health", "pos": "where services actually performed", "ref": "sec 12(4)"},
        {"case": "training & performance appraisal", "pos": "registered recipient's location; B2C: where performed", "ref": "sec 12(5)"},
        {"case": "admission to events/amusement parks", "pos": "where event held / park located", "ref": "sec 12(6)"},
        {"case": "transport of goods (incl. mail/courier)", "pos": "registered recipient's location; B2C: where goods handed over for transport", "ref": "sec 12(8)"},
        {"case": "passenger transport", "pos": "registered recipient's location; B2C: where passenger embarks", "ref": "sec 12(9)"},
        {"case": "telecom / DTH / broadband", "pos": "fixed line: installation address; postpaid mobile: billing address; prepaid: where recharge sold", "ref": "sec 12(11)"},
        {"case": "banking & financial", "pos": "recipient's location on record, else supplier location", "ref": "sec 12(12)"},
        {"case": "insurance", "pos": "registered recipient location; B2C: recipient address on record", "ref": "sec 12(13)"},
        {"case": "advertisement to Government", "pos": "apportioned across states where ads disseminated", "ref": "sec 12(14)"},
    ],
    "services_cross_border": [
        {"case": "general", "pos": "location of recipient", "ref": "sec 13(2)"},
        {"case": "intermediary services", "pos": "location of supplier (so Indian intermediaries for foreign clients pay IGST) — amended for some cases (verify)", "ref": "sec 13(8)(b)"},
        {"case": "services on goods physically present / in person", "pos": "where performed", "ref": "sec 13(3)"},
        {"case": "immovable property", "pos": "where property located", "ref": "sec 13(4)"},
        {"case": "transport of goods other than mail/courier", "pos": "destination of goods (amended — verify)", "ref": "sec 13(9)"},
        {"case": "OIDAR to non-taxable online recipient", "pos": "location of recipient", "ref": "sec 13(12)"},
    ],
    "intra_vs_inter_rule": "Compare supplier's state (from GSTIN first 2 digits / location of supplier) with place of supply state code. Same → CGST+SGST/UTGST. Different, or SEZ, or import/export → IGST. Wrong type paid → pay correct one and claim refund of wrong one (sec 77 CGST / sec 19 IGST); no interest.",
}

rate_slabs = [
    {"rate_pct": 0, "label": "Nil / exempt", "examples": [
        "fresh fruits, vegetables, unbranded cereals, pulses, flour (loose)", "fresh milk, UHT milk, curd, lassi, buttermilk (loose — verify packaged status)",
        "pre-packaged & labelled paneer/chhena (from 22 Sep 2025)", "roti, chapati, paratha, khakhra, pizza bread", "eggs, fresh meat & fish (not frozen/packaged)",
        "printed books, newspapers, maps", "salt", "contraceptives, human blood", "notified life-saving drugs (list expanded 22 Sep 2025 — verify)",
        "erasers, pencils, sharpeners, notebooks/exercise books (22 Sep 2025 — verify)", "maps/charts/globes",
        "SERVICES: healthcare by clinical establishments, education by schools, individual life & health insurance (22 Sep 2025), residential rent (subject to RCM case), agricultural services, transport of passengers by non-AC bus/metro/railway sleeper, funeral services, public libraries"],
     "confidence": S},
    {"rate_pct": 0.25, "label": "Precious stones", "examples": ["rough/uncut diamonds", "precious & semi-precious stones (rough)", "cut & polished diamonds (verify — some sources show 0.25%)"], "hsn": ["7102", "7103", "7104"], "confidence": V},
    {"rate_pct": 1.5, "label": "Diamond job work", "examples": ["job work on diamonds (from 22 Sep 2025)"], "sac": ["9988"], "confidence": S},
    {"rate_pct": 3, "label": "Precious metals & jewellery", "examples": ["gold, silver, platinum (bars, coins, articles)", "jewellery, pearls", "making charges when part of jewellery sale"], "hsn": ["7106", "7108", "7110", "7113", "7114", "7118"], "confidence": S},
    {"rate_pct": 5, "label": "Merit rate", "examples": [
        "packaged food: butter, ghee, cheese, namkeen, bhujia, biscuits, chocolates, cornflakes, jams, sauces, ice cream, pasta, noodles, sweets/mithai, dry fruits",
        "edible oils, sugar, tea, coffee", "medicines & most medical devices/diagnostic kits", "tractors, agricultural machinery, drip/sprinkler irrigation", "fertilisers, bio-pesticides",
        "apparel and footwear ≤ ₹2,500 per piece", "handicrafts, handloom, marble/granite blocks (verify)", "solar devices, renewable-energy equipment",
        "hair oil, shampoo, toothpaste, soap (22 Sep 2025)", "bicycles", "SERVICES (no ITC unless stated): restaurants (stand-alone & in hotels with tariff ≤ ₹7,500), hotel rooms ≤ ₹7,500/night, salons/beauty/gyms/yoga, GTA (5% w/o ITC under RCM or forward charge), economy air travel, tour operators, job work for textiles/food/leather/printing/handicrafts, transport of passengers by AC bus/radio taxi, multimodal (verify)"],
     "confidence": S},
    {"rate_pct": 18, "label": "Standard rate", "examples": [
        "cement, ACs, TVs (all sizes), dishwashers, washing machines (verify), refrigerators", "small cars (≤ 1200 cc petrol / ≤ 1500 cc diesel and ≤ 4 m), two-wheelers ≤ 350 cc, buses, trucks, auto parts",
        "apparel/footwear > ₹2,500 per piece", "most FMCG non-food (detergents, cosmetics)", "furniture, mattresses (verify)", "paints, tiles, sanitaryware, plywood, steel, chemicals, plastics",
        "electronics & mobiles, computers", "bidis (from 1 Feb 2026)",
        "SERVICES: IT, professional, consultancy, courier, telecom, banking fees, commercial rent, works contract (default), security, manpower, advertising, coaching, repair/AMC, rental of goods, GTA with ITC option, hotels > ₹7,500/night (with ITC), restaurants in such hotels, outdoor catering (verify), business-class air"],
     "confidence": S},
    {"rate_pct": 40, "label": "Demerit / luxury", "examples": [
        "pan masala, gutkha, cigarettes, cigars, chewing tobacco, unmanufactured tobacco (from 1 Feb 2026; RSP-based valuation)", "aerated waters, sugar-added/flavoured beverages, caffeinated beverages, carbonated fruit drinks",
        "cars > 1200 cc petrol or > 1500 cc diesel or > 4 m; SUVs", "motorcycles > 350 cc", "yachts, personal aircraft", "betting, casinos, gambling, horse racing, lottery, online money gaming"],
     "confidence": S},
]
removed_slabs = {"12": "merged into 5% or 18% on 22 Sep 2025", "28": "merged into 18% or 40% on 22 Sep 2025", "note": "Bills dated before 22 Sep 2025 may legitimately show 12%/28% (and cess). Validate rate against invoice date."}

rate_change_timeline = [
    {"date": "2017-07-01", "event": "GST launched: slabs 0/5/12/18/28 + cess"},
    {"date": "2019-04-01", "event": "Real estate: 1% affordable / 5% other residential without ITC"},
    {"date": "2022-07-18", "event": "Pre-packaged & labelled food items (cereals, curd, paneer, etc.) brought to 5% (verify list)"},
    {"date": "2023-10-01", "event": "Online gaming, casinos, horse racing at 28% on full face value"},
    {"date": "2024-07-10", "event": "GST TCS by ECO reduced from 1% to 0.5%"},
    {"date": "2024-10-10", "event": "RCM on commercial rent from unregistered landlord; GST TDS 2% on B2B metal scrap"},
    {"date": "2025-04-01", "event": "ISD mandatory for common input services; e-invoice 30-day reporting for AATO ≥ ₹10 cr"},
    {"date": "2025-09-22", "event": "GST 2.0: 12% and 28% slabs removed; 5/18/40 structure; compensation cess removed except tobacco & pan masala; insurance for individuals exempt"},
    {"date": "2026-02-01", "event": "Tobacco & pan masala to 40% on RSP; compensation cess abolished entirely; central excise on tobacco; Health Security se National Security Cess on pan masala"},
]

rcm = {
    "description": "Recipient pays tax instead of supplier (sec 9(3)/9(4) CGST, 5(3)/5(4) IGST). Supplier's invoice says 'Tax payable on reverse charge: Yes' and shows no tax. Recipient issues self-invoice if supplier unregistered, and a payment voucher.",
    "services_9_3": [
        {"service": "Goods transport agency (GTA) when GTA has not opted forward charge", "recipient": "factory, society, co-op, registered person, body corporate, partnership/AOP, casual taxable person", "rate_pct": 5, "confidence": S},
        {"service": "Legal services by advocate/firm of advocates/senior advocate", "recipient": "business entity (turnover above threshold)", "rate_pct": 18, "confidence": S},
        {"service": "Arbitral tribunal services", "recipient": "business entity", "rate_pct": 18, "confidence": S},
        {"service": "Sponsorship", "recipient": "body corporate or partnership firm", "rate_pct": 18, "confidence": S},
        {"service": "Services by Government/local authority (except renting of immovable property, postal, transport, etc.)", "recipient": "business entity", "rate_pct": 18, "confidence": S},
        {"service": "Director's services to company", "recipient": "company/body corporate", "rate_pct": 18, "confidence": S},
        {"service": "Insurance agent's services", "recipient": "insurer", "rate_pct": 18, "confidence": S},
        {"service": "Recovery agent's services", "recipient": "bank/NBFC", "rate_pct": 18, "confidence": S},
        {"service": "Transfer of copyright by author/music composer/photographer/artist", "recipient": "publisher/music company/producer", "rate_pct": 18, "confidence": S},
        {"service": "Security services (supply of security personnel) by person other than body corporate", "recipient": "registered person (except composition / TDS-only registrants)", "rate_pct": 18, "confidence": S},
        {"service": "Renting of motor vehicle designed to carry passengers (cost of fuel included) by non-body-corporate", "recipient": "body corporate", "rate_pct": "5 (verify)", "confidence": V},
        {"service": "Renting of residential dwelling", "recipient": "registered person", "rate_pct": 18, "confidence": S},
        {"service": "Renting of immovable property (other than residential) by unregistered person", "recipient": "registered person (except composition)", "rate_pct": 18, "since": "2024-10-10", "confidence": S},
        {"service": "Lending of securities (SLBS)", "recipient": "borrower", "rate_pct": 18, "confidence": S},
        {"service": "Services by members of overseeing committee to RBI", "recipient": "RBI", "rate_pct": 18, "confidence": S},
        {"service": "Import of services", "recipient": "any business recipient in India", "rate_pct": "applicable rate", "confidence": S},
        {"service": "Ocean freight on imports on CIF basis", "recipient": "importer — struck down by SC (Mohit Minerals, 2022); notification omitted (verify)", "rate_pct": 0, "confidence": V},
    ],
    "goods_9_3": [
        {"goods": "Cashew nuts, not shelled or peeled", "supplier": "agriculturist", "confidence": S},
        {"goods": "Bidi wrapper leaves (tendu)", "supplier": "agriculturist", "confidence": S},
        {"goods": "Tobacco leaves", "supplier": "agriculturist", "confidence": S},
        {"goods": "Silk yarn", "supplier": "manufacturer of silk yarn from raw silk/cocoons", "confidence": S},
        {"goods": "Raw cotton", "supplier": "agriculturist", "confidence": S},
        {"goods": "Supply of lottery", "supplier": "state govt/local authority", "confidence": S},
        {"goods": "Used vehicles, seized & confiscated goods, old & used goods, waste & scrap", "supplier": "Central/State Govt, UT, local authority", "confidence": S},
        {"goods": "Priority sector lending certificates", "supplier": "registered person", "confidence": S},
        {"goods": "Metal scrap (chapters 72–81)", "supplier": "unregistered person to registered person (from 10 Oct 2024)", "confidence": S},
    ],
    "sec_9_4": "RCM on purchases from unregistered persons only for notified classes: promoters of real estate buying inputs/capital goods (cement purchased from unregistered → RCM; shortfall of 80% registered purchases → RCM at 18%) (verify current).",
    "invoice_requirements": ["Supplier's invoice: 'Whether tax is payable on reverse charge basis: Yes'", "Recipient: self-invoice (if supplier unregistered) + payment voucher", "RCM tax paid only in cash (electronic cash ledger); ITC then available"],
}

eco_9_5 = {
    "description": "E-commerce operator pays tax as if it were the supplier for notified services.",
    "services": ["passenger transport by radio taxi/motor cab/maxi cab/motorcycle/omnibus", "accommodation in hotels/inns/guest houses/clubs/campsites (unless supplier is registered — verify)",
                 "housekeeping (plumbing, carpentry) unless supplier registered", "restaurant services (from 1 Jan 2022) except at specified premises (hotels with tariff > ₹7,500)", "local delivery services (from 22 Sep 2025 — verify)"],
    "confidence": S,
}

composition = {
    "eligibility": "Aggregate turnover ≤ ₹1.5 cr (₹75 L in special-category states) for goods/restaurants; ≤ ₹50 L for services under sec 10(2A).",
    "rates": [
        {"category": "manufacturer (other than notified)", "rate_pct": 1, "split": "0.5 CGST + 0.5 SGST"},
        {"category": "trader", "rate_pct": 1, "basis": "turnover of taxable supplies"},
        {"category": "restaurant (not serving alcohol — verify)", "rate_pct": 5},
        {"category": "service provider / mixed (10(2A))", "rate_pct": 6},
    ],
    "restrictions": ["no inter-state outward supply", "no tax collection from customers", "no ITC", "bill of supply only", "cannot supply notified goods (ice cream, pan masala, tobacco, aerated water — verify list) as manufacturer",
                     "cannot be casual/NRTP", "all registrations under same PAN must opt together", "intra-state supply via ECO allowed from 1 Oct 2023 for goods (verify conditions)"],
    "bill_legend": "composition taxable person, not eligible to collect tax on supplies",
    "rcm_still_applies": True,
    "detection": ["legend text", "no tax columns", "title 'Bill of Supply'", "GSTIN present but no tax"],
    "confidence": S,
}

registration_thresholds = {
    "goods_normal": "₹40 L (states that opted) / ₹20 L",
    "goods_special_category": "₹20 L (Manipur, Mizoram, Nagaland, Tripura: ₹10 L for services; Arunachal, Assam, HP, Meghalaya, Sikkim, Uttarakhand, J&K, Puducherry, Telangana opted for ₹20 L goods — verify per state; see 06_states)",
    "services_normal": "₹20 L",
    "services_special_category": "₹10 L (Manipur, Mizoram, Nagaland, Tripura)",
    "mandatory_regardless": ["inter-state taxable supply of goods (services: exempt up to threshold)", "casual taxable person", "RCM-liable recipients", "persons supplying through ECO liable to TCS (goods; services exempt up to threshold)", "TDS/TCS deductors", "NRTP", "ISD", "agents supplying on behalf of others", "OIDAR from outside India"],
    "confidence": V,
}

invoice_rules = {
    "tax_invoice_rule_46_fields": [
        "supplier name, address, GSTIN", "consecutive serial number ≤ 16 chars (letters, digits, '-' and '/'), unique per FY", "date of issue",
        "recipient name, address, GSTIN/UIN if registered", "for unregistered recipient with value ≥ ₹50,000: name, address, delivery address with state (verify threshold)",
        "HSN (goods)/SAC (services): 4 digits if AATO ≤ ₹5 cr (mandatory for B2B, optional B2C), 6 digits if AATO > ₹5 cr (all)",
        "description", "quantity & UQC", "total value", "taxable value after discounts", "rate and amount of CGST/SGST/UTGST/IGST/cess",
        "place of supply with state name (for inter-state)", "delivery address if different from place of supply", "whether tax payable on reverse charge",
        "signature/digital signature of supplier or authorised representative (not needed for e-invoices with IRN)",
        "QR code for B2C invoices if AATO > ₹500 cr", "IRN + signed QR for e-invoices",
    ],
    "copies": {"goods": "Original for recipient, Duplicate for transporter, Triplicate for supplier", "services": "Original for recipient, Duplicate for supplier"},
    "time_of_issue": {"goods": "before or at time of removal/delivery", "services": "within 30 days of supply (45 days for banks/insurers/NBFCs)", "continuous_supply_goods": "on or before issuing statement/receiving payment", "goods_on_approval": "on acceptance or 6 months from removal, whichever earlier"},
    "small_value_b2c": "Supplier may skip individual invoice if value < ₹200 and recipient unregistered and doesn't ask — but must issue consolidated invoice daily.",
    "bill_of_supply_rule_49": "For exempt supplies or composition dealers; no tax; HSN/SAC rules same.",
    "invoice_cum_bill_of_supply": "When a registered person supplies taxable + exempt goods to unregistered person, one document allowed.",
    "receipt_voucher_rule_50": "On advance receipt; tax payable on advances for services (goods advances exempt from tax since Nov 2017).",
    "refund_voucher_rule_51": "When advance refunded without supply.",
    "payment_voucher_rule_52": "When recipient pays supplier under RCM.",
    "credit_debit_note_rule_53": "Reference original invoice(s) — or multiple invoices for a period (allowed); credit note time limit: earlier of 30 Nov following FY or annual return filing.",
    "delivery_challan_rule_55": "Supply of liquid gas where quantity unknown, transport for job work, transport other than by supply (exhibition, own use), supply on approval, SKD/CKD in lots (invoice before first lot), goods sent for sale on approval.",
    "revised_invoice": "Fresh invoices after registration for period between effective date and registration certificate — within 1 month.",
    "e_invoice": {
        "applicability": "AATO > ₹5 cr in any FY from 2017-18 (from 1 Aug 2023)",
        "documents": ["B2B tax invoices", "credit/debit notes (B2B)", "exports", "SEZ supplies", "deemed exports", "RCM supplies to registered persons"],
        "not_for": ["B2C invoices", "SEZ units (exempt as suppliers)", "insurance, banking, NBFC", "GTA", "passenger transport", "multiplex cinema admission", "Government departments, local authorities"],
        "time_limit": "AATO ≥ ₹10 cr: report to IRP within 30 days of invoice date (from 1 Apr 2025)",
        "outputs": ["IRN (64-char SHA-256 hash)", "Ack No. & Date", "signed QR (contains supplier & buyer GSTIN, invoice no/date, value, item count, main HSN, IRN, IRN date)"],
        "cancellation": "within 24 hours on IRP; no partial cancellation",
        "confidence": S,
    },
    "b2c_dynamic_qr": "AATO > ₹500 cr: B2C invoices carry dynamic QR with UPI payment details.",
    "gstr1_hsn_summary": "Table 12 split into B2B and B2C (from 2025); HSN from a drop-down; validates against rate.",
    "rounding": "Tax computed per line to paise; invoice total commonly rounded to nearest rupee with a round-off line; portal tolerance ±₹1 on tax.",
}

eway_bill = {
    "rule": "Rule 138 CGST Rules",
    "trigger": "Movement of goods with consignment value > ₹50,000 (inter-state). Intra-state limit set by each state (see 06_states). Value = taxable value + tax, excluding exempt goods on same invoice.",
    "always_required_regardless_of_value": ["inter-state job work movement by principal/registered job worker", "inter-state handicraft goods by persons exempt from registration"],
    "parts": {"part_a": "GSTIN of supplier & recipient, place of delivery (PIN), document number & date, value, HSN, reason for transport, transport document number (LR/RR/AWB/BL)",
              "part_b": "vehicle number (road) or transport document number (rail/air/ship)"},
    "validity": {"normal": "1 day up to 200 km, +1 day per additional 200 km", "odc": "1 day up to 20 km, +1 day per 20 km", "day_ends": "midnight of the day"},
    "extension": "within 8 hours before/after expiry; total life capped at 360 days from generation (from 2025 — verify)",
    "document_age_limit": "EWB can be generated only for documents dated within 180 days (from 1 Jan 2025 — verify)",
    "part_a_only_exemption": "Distance ≤ 50 km within the same state from consignor to transporter's place (Part B not needed — verify).",
    "cancellation": "within 24 hours if not verified in transit",
    "exempt_goods_examples": ["Chapter 71 jewellery, goldsmiths' and silversmiths' wares, precious stones (Annexure to Rule 138(14))", "currency", "used personal & household effects", "LPG for household & NDEC customers", "kerosene under PDS", "postal baggage", "coral, unworked", "goods being transported by non-motorised conveyance", "goods from port/airport/ICD to ICD/CFS for customs clearance", "empty cargo containers", "alcoholic liquor, petroleum products not under GST (state rules may require transit passes instead)"],
    "number_format": "12 digits",
    "auto_generation": "From e-invoice IRN if transporter details supplied",
    "multi_vehicle": "Allowed for one consignment split across vehicles (Form EWB-01 multi-vehicle)",
    "confidence": S,
}

gst_tds_tcs = [
    {"id": "tax.gst.tds_sec51", "who_deducts": "Central/State govt departments, local authorities, govt agencies, PSUs (notified), societies set up by govt", "rate_pct": 2, "split": "1 CGST + 1 SGST or 2 IGST",
     "threshold": "contract value > ₹2.5 L (excluding tax)", "base": "taxable value (excluding GST)", "not_when": ["supplier location & PoS in different state from recipient (verify)", "exempt supplies", "supplies between govt departments"],
     "also": "B2B supplies of metal scrap (chapters 72–81) by registered supplier to registered buyer: 2% TDS from 10 Oct 2024 (threshold ₹2.5 L — verify)", "certificate": "GSTR-7A", "confidence": S},
    {"id": "tax.gst.tcs_sec52", "who_collects": "E-commerce operator", "rate_pct": 0.5, "since": "2024-07-10", "previous_rate_pct": 1, "base": "net value of taxable supplies through the ECO (excluding sec 9(5) services)",
     "split": "0.25 CGST + 0.25 SGST or 0.5 IGST", "certificate": "GSTR-8 credit flows to seller's cash ledger", "confidence": S},
]

it_tds = {
    "law_change": "Income-tax Act, 2025 replaced the Income-tax Act, 1961 from 1 Apr 2026 (tax year concept replaces previous year/assessment year). TDS consolidated in section 393 (tables by payee type/payment), TCS in section 394. Rates largely carried over. Quote new section/table references for transactions on/after 1 Apr 2026; old section numbers for earlier ones.",
    "items": [
        {"id": "tds.contractor", "it_1961": "194C", "it_2025": "393(1) Table — payments to contractors (sl. no. 6(i) per some sources — verify)", "rate": {"individual_huf": 1, "others": 2}, "threshold": "₹30,000 single / ₹1,00,000 aggregate in year", "notes": "Includes transport, advertising, catering, manufacturing to specification with material from customer. Transporter owning ≤ 10 goods carriages furnishing PAN & declaration: nil (194C(6) — verify new-Act equivalent).", "confidence": V},
        {"id": "tds.professional", "it_1961": "194J(b)", "it_2025": "393(1) Table — fees for professional services (verify sl. no.)", "rate": 10, "threshold": "₹50,000 per year (from FY 2025-26)", "notes": "Director fees: no threshold.", "confidence": V},
        {"id": "tds.technical", "it_1961": "194J(a)", "it_2025": "393(1) Table — fees for technical services (verify sl. no.)", "rate": 2, "threshold": "₹50,000", "notes": "Also call-centre and royalty for sale/distribution of films.", "confidence": V},
        {"id": "tds.commission", "it_1961": "194H", "it_2025": "393(1) Table — commission/brokerage (verify)", "rate": 2, "threshold": "₹20,000 (from FY 2025-26)", "notes": "Insurance commission 194D 2% (individuals) — verify.", "confidence": V},
        {"id": "tds.rent", "it_1961": "194I", "it_2025": "393(1) Table — rent (verify)", "rate": {"plant_machinery_equipment": 2, "land_building_furniture": 10}, "threshold": "₹50,000 per month or part of month (from FY 2025-26)", "confidence": V},
        {"id": "tds.rent_individual", "it_1961": "194-IB", "it_2025": "393 (verify)", "rate": 2, "threshold": "rent > ₹50,000 per month by individuals/HUF not under audit", "confidence": V},
        {"id": "tds.purchase_of_goods", "it_1961": "194Q", "it_2025": "393(1) Table — purchase of goods (verify sl. no.)", "rate": 0.1, "threshold": "purchases from a seller > ₹50 L in year; buyer turnover > ₹10 cr in previous year", "notes": "On amount exceeding ₹50 L; 5% if seller has no PAN; excludes GST if charged separately at time of credit (CBDT circular — verify).", "confidence": V},
        {"id": "tds.ecommerce", "it_1961": "194-O", "it_2025": "393 (verify)", "rate": 0.1, "since": "2024-10-01 (earlier 1%)", "threshold": "₹5 L for individual/HUF sellers with PAN", "confidence": V},
        {"id": "tds.interest", "it_1961": "194A", "it_2025": "393 (verify)", "rate": 10, "threshold": "₹10,000 (banks: ₹50,000 / seniors ₹1 L — FY 2025-26)", "confidence": V},
        {"id": "tds.immovable_property", "it_1961": "194-IA", "it_2025": "393 (verify)", "rate": 1, "threshold": "consideration ≥ ₹50 L", "confidence": V},
        {"id": "tds.partner_payments", "it_1961": "194T", "it_2025": "393 (verify)", "rate": 10, "threshold": "₹20,000", "since": "2025-04-01", "confidence": V},
        {"id": "tds.perquisite_business", "it_1961": "194R", "it_2025": "393 (verify)", "rate": 10, "threshold": "₹20,000", "notes": "Free goods/benefits to dealers, doctors, influencers.", "confidence": V},
        {"id": "tds.jda", "it_1961": "194-IC", "it_2025": "393 (verify)", "rate": 10, "threshold": "none", "notes": "Monetary consideration under joint development agreement.", "confidence": V},
        {"id": "tds.lottery_gaming", "it_1961": "194B/194BA", "it_2025": "393 (verify)", "rate": 30, "threshold": "₹10,000 per transaction (194B)", "confidence": V},
        {"id": "tds.non_resident", "it_1961": "195", "it_2025": "393(2) (verify)", "rate": "rates in force / DTAA", "threshold": "none", "confidence": V},
    ],
    "invoice_treatment": "TDS is not part of the invoice value. Buyer pays invoice total less TDS and issues certificate; supplier shows 'TDS receivable'. Some bills print 'Less: TDS @2% (memo)' for net payable — treat as chg.tds_income_tax memo, not as a discount.",
    "gst_base_interaction": "TDS on invoices is computed on value excluding GST when GST is shown separately (CBDT Circular 23/2017 — verify new-Act guidance).",
}

it_tcs = {
    "items": [
        {"id": "tcs.alcoholic_liquor", "it_1961": "206C(1)", "it_2025": "394 (verify)", "rate": 1, "confidence": V},
        {"id": "tcs.tendu_leaves", "it_1961": "206C(1)", "it_2025": "394 (verify)", "rate": 5, "confidence": V},
        {"id": "tcs.timber_forest_lease", "it_1961": "206C(1)", "it_2025": "394 (verify)", "rate": 2.5, "notes": "timber obtained under forest lease / any other mode; other forest produce (not timber/tendu) 2.5%", "confidence": V},
        {"id": "tcs.scrap", "it_1961": "206C(1)", "it_2025": "394 (verify)", "rate": 1, "notes": "Scrap = waste from manufacture/mechanical working of materials, not usable as such.", "confidence": V},
        {"id": "tcs.minerals", "it_1961": "206C(1)", "it_2025": "394 (verify)", "rate": 1, "notes": "coal, lignite, iron ore", "confidence": V},
        {"id": "tcs.parking_toll_mining_lease", "it_1961": "206C(1C)", "it_2025": "394 (verify)", "rate": 2, "notes": "licence/lease of parking lot, toll plaza, mine/quarry", "confidence": V},
        {"id": "tcs.motor_vehicle", "it_1961": "206C(1F)", "it_2025": "394 (verify)", "rate": 1, "threshold": "sale consideration > ₹10 L per vehicle", "confidence": V},
        {"id": "tcs.luxury_goods", "it_1961": "206C(1F) (notified goods)", "it_2025": "394 (verify)", "rate": 1, "threshold": "> ₹10 L per item", "since": "2025-04-22",
         "goods": ["wrist watch", "art pieces (antiques, paintings, sculptures)", "collectibles (coins, stamps)", "yacht, rowing boat, canoe, helicopter", "sunglasses", "handbag, purse", "shoes", "sportswear & equipment (golf kit, ski-wear)", "home theatre system", "horses for racing/polo"], "confidence": V},
        {"id": "tcs.overseas_tour_package", "it_1961": "206C(1G)", "it_2025": "394 (verify)", "rate": "5% up to ₹10 L, 20% above (FY 2025-26); Budget 2026-27 proposed rationalisation — verify current", "confidence": V},
        {"id": "tcs.lrs_remittance", "it_1961": "206C(1G)", "it_2025": "394 (verify)", "rate": "20% above ₹10 L (education/medical lower) — verify", "confidence": V},
    ],
    "omitted": {"206C(1H)": "TCS 0.1% on sale of goods > ₹50 L — omitted from 1 Apr 2025", "206C(1D)": "cash sale of jewellery/bullion — omitted 2017"},
    "invoice_treatment": "TCS is collected on the invoice (shown after GST, before round-off) and is NOT part of GST value. Base = sale consideration incl. GST (CBDT Circular 17/2020 for 206C(1H) — historic; verify for others).",
    "cash_rules": {"269ST_1961": "No person shall receive ₹2 L or more in cash from a person in a day / for a transaction / for an event — penalty 100%. 2025 Act equivalent (verify section).", "pan_rule_114B": "PAN mandatory for purchase/sale of goods/services > ₹2 L per transaction (any mode — verify)."},
}

customs = {
    "duties": [
        {"id": "tax.customs.bcd", "name": "Basic customs duty", "basis": "assessable value (CIF; transaction value per Customs Valuation Rules 2007)", "rates": "per First Schedule to Customs Tariff Act; FTA concessional rates with certificate of origin", "confidence": S},
        {"id": "tax.customs.sws", "name": "Social welfare surcharge", "basis": "10% of aggregate customs duties (BCD) — exempt on some goods (gold/silver — verify)", "confidence": S},
        {"id": "tax.customs.aidc", "name": "Agriculture Infrastructure & Development Cess", "basis": "specified goods (gold, silver, some edible oils, etc.) — verify current", "confidence": V},
        {"id": "tax.customs.igst_import", "name": "IGST on imports", "basis": "assessable value + BCD + SWS + other duties (+ cess historically)", "confidence": S},
        {"id": "tax.customs.anti_dumping", "name": "Anti-dumping duty", "basis": "notified per product/country/exporter; per unit or % — on top of BCD; not included in SWS base (verify)", "confidence": S},
        {"id": "tax.customs.safeguard", "name": "Safeguard duty", "basis": "notified products (e.g. certain steel — verify)", "confidence": V},
        {"id": "tax.customs.cvd", "name": "Countervailing duty (anti-subsidy)", "basis": "notified", "confidence": S},
        {"id": "tax.customs.export_duty", "name": "Export duty", "basis": "notified goods (e.g. some ores, rice — varies)", "confidence": V},
    ],
    "computation_example": {"assessable_value": 100000, "bcd_pct": 10, "bcd": 10000, "sws_10pct_of_bcd": 1000, "igst_base": 111000, "igst_18pct": 19980, "total_duty": 30980},
    "exchange_rate": "CBIC notifies import/export exchange rates fortnightly (1st and 3rd Thursday); used on bill of entry/shipping bill. Not the RBI reference rate.",
    "landing_charges": "1% loading/handling addition to CIF removed from 2017 (Customs Valuation amendment) — verify.",
    "export_incentives": ["Duty drawback (All Industry Rates)", "RoDTEP (remission of duties on export products)", "RoSCTL (apparel/made-ups)", "Advance authorisation", "EPCG"],
    "documents": ["doc.bill_of_entry", "doc.shipping_bill", "doc.commercial_invoice", "doc.packing_list", "doc.certificate_of_origin", "doc.delivery_order"],
}

non_gst_levies = [
    {"id": "tax.excise.central_petroleum", "on": "petrol, diesel, ATF, natural gas, crude", "type": "specific ₹/litre (BED + SAED + RIC/AIDC on fuel)", "on_bill": "Included in pump price; not shown separately at retail", "confidence": S},
    {"id": "tax.vat.state_petroleum", "on": "petrol, diesel, ATF, natural gas", "type": "state VAT % and/or ₹/litre + cesses", "on_bill": "Embedded in pump price; tax invoice to B2B fleet shows 'VAT included' (state forms)", "state_wise": "06_states → petroleum_vat", "confidence": S},
    {"id": "tax.excise.state_liquor", "on": "alcoholic liquor for human consumption", "type": "state excise duty, licence fees, label fees, permit fees", "on_bill": "Embedded in MRP; excise pass numbers", "state_wise": "06_states → liquor", "confidence": S},
    {"id": "tax.vat.state_liquor", "on": "alcoholic liquor", "type": "VAT/sales tax %", "on_bill": "Bar bills show 'VAT on liquor' separately from GST on food", "confidence": S},
    {"id": "tax.excise.central_tobacco", "on": "cigarettes, chewing tobacco, etc.", "type": "central excise duty (from 1 Feb 2026, replacing compensation cess)", "on_bill": "Embedded; GST 40% on RSP", "confidence": V},
    {"id": "tax.cess.health_security_pan_masala", "on": "pan masala manufacture", "type": "Health Security se National Security Cess (capacity/machine-based — verify)", "on_bill": "Embedded in price", "confidence": V},
    {"id": "tax.state.electricity_duty", "on": "electricity consumption/sale", "type": "% of energy charges or paise per unit", "on_bill": "Separate line on DISCOM bill", "state_wise": "06_states → electricity_duty", "confidence": S},
    {"id": "tax.state.stamp_duty", "on": "instruments: conveyance, lease, agreements, receipts, insurance policies, share transfers", "type": "% or fixed; e-stamp", "on_bill": "Property: separate; securities: in contract notes; receipts > ₹5,000 revenue stamp (verify state)", "state_wise": "06_states → stamp_duty_registration", "confidence": S},
    {"id": "tax.state.registration_fee", "on": "property documents", "type": "% (often 1%) with caps", "confidence": S},
    {"id": "tax.state.mandi_fee", "on": "notified agricultural produce traded in APMC markets", "type": "% of sale value (0.5%–3%+)", "on_bill": "Mandi sale bill / J-form / purchaser's bill", "state_wise": "06_states → apmc_mandi", "confidence": S},
    {"id": "tax.state.rural_development_fee", "on": "agri produce (Punjab RDF, others)", "type": "%", "confidence": RP},
    {"id": "tax.state.road_tax", "on": "motor vehicle registration", "type": "% of ex-showroom or slab; lifetime/periodic", "on_bill": "On-road price breakup", "state_wise": "06_states → road_tax_vehicle", "confidence": S},
    {"id": "tax.state.professional_tax", "on": "salaries/professions", "type": "slabs, max ₹2,500/yr", "on_bill": "Not on invoices; payroll", "confidence": S},
    {"id": "tax.state.entertainment_local", "on": "entertainment by local bodies (subsumed largely; some local bodies levy on cable/events)", "type": "%/fixed", "confidence": V},
    {"id": "tax.state.green_tax", "on": "old vehicles, entry of commercial vehicles (e.g. Delhi ECC), tourist areas", "type": "fixed", "confidence": RP},
    {"id": "tax.state.tourism_levy", "on": "tourist entry/eco fees (Sikkim, Ladakh, HP, Andaman)", "type": "fixed per person/vehicle", "confidence": RP},
    {"id": "tax.state.water_cess", "on": "water use", "type": "per KL", "confidence": RP},
    {"id": "tax.local.property_tax", "on": "property", "type": "annual", "on_bill": "Pass-through in rent/CAM", "confidence": S},
    {"id": "tax.local.trade_licence", "on": "shops/establishments", "type": "annual fee", "confidence": S},
    {"id": "tax.cess.bocw", "on": "construction cost (employer)", "type": "1% of construction cost (BOCW Welfare Cess Act 1996)", "on_bill": "Deducted from contractor RA bills by govt/clients", "confidence": S},
    {"id": "tax.mining.royalty", "on": "minerals extracted", "type": "% of average sale price or ₹/tonne (major minerals central; minor minerals state)", "on_bill": "Separate line on mineral invoices; GST on royalty under RCM — SC 2024 (Mineral Area Development Authority) on states' power; GST position — verify", "confidence": V},
    {"id": "tax.mining.dmf", "on": "major minerals", "type": "30% of royalty (pre-2015 leases) / 10% (auctioned leases)", "confidence": S},
    {"id": "tax.mining.nmet", "on": "major minerals", "type": "2% of royalty", "confidence": S},
    {"id": "tax.forest.transit_fee", "on": "forest produce movement", "type": "per unit / fixed", "confidence": RP},
    {"id": "tax.foreign.vat", "on": "invoices from foreign suppliers", "type": "VAT/GST of that country (UAE 5%, UK 20%, EU varies, Singapore 9%, Saudi 15%, US state sales tax)", "on_bill": "Shown on import-of-service invoices; Indian RCM applies separately", "confidence": CP},
]

msme_rules = {
    "udyam_criteria": {"micro": {"investment": "≤ ₹2.5 cr", "turnover": "≤ ₹10 cr"}, "small": {"investment": "≤ ₹25 cr", "turnover": "≤ ₹100 cr"}, "medium": {"investment": "≤ ₹125 cr", "turnover": "≤ ₹500 cr"}, "since": "2025-04-01"},
    "payment_terms": "Buyer must pay micro/small supplier within agreed period, max 45 days (15 days if no agreement); compound interest at 3× RBI bank rate with monthly rests on delay (MSMED Act sec 15–16).",
    "tax_disallowance": "Unpaid MSE dues beyond the limit disallowed as expense for buyer (sec 43B(h) 1961 Act, from FY 2023-24; 2025 Act equivalent — verify). Applies to micro & small manufacturers/service providers, not traders.",
    "invoice_signal": "Udyam number printed (UDYAM-XX-00-0000000) and '45 days' clause.",
    "confidence": S,
}

validation_rules = [
    {"id": "rule.tax.intra_inter", "check": "If supplier state code == PoS code → CGST+SGST/UTGST with equal halves; else IGST only. SEZ recipient → IGST always.", "severity": "error"},
    {"id": "rule.tax.rate_by_date", "check": "Rate must be valid for invoice date: 12%/28% allowed only before 2025-09-22; compensation cess only before 2026-02-01 (tobacco/pan masala) or 2025-09-22 (others).", "severity": "error"},
    {"id": "rule.tax.utgst_states", "check": "UTGST only for state codes 04, 26, 31, 35, 38.", "severity": "error"},
    {"id": "rule.tax.composition_no_tax", "check": "Bill of supply from composition dealer must not show tax; legend present.", "severity": "error"},
    {"id": "rule.tax.composition_inter_state", "check": "Composition dealer invoice with PoS in another state is invalid (except notified).", "severity": "error"},
    {"id": "rule.tax.unregistered_charging_tax", "check": "Invoice without GSTIN must not collect GST.", "severity": "error"},
    {"id": "rule.tax.hsn_digits", "check": "HSN length ≥ 4 (AATO ≤ ₹5 cr) or ≥ 6 (AATO > ₹5 cr / e-invoice); e-invoice requires valid HSN from master.", "severity": "warn"},
    {"id": "rule.tax.tax_amount", "check": "Tax = taxable value × rate / 100 per line, tolerance ±₹1 per invoice (rounding).", "severity": "error"},
    {"id": "rule.tax.rcm_flag", "check": "RCM-notified supply (e.g. GTA at 5% RCM, advocate) must have RCM = Yes and no tax charged.", "severity": "warn"},
    {"id": "rule.tax.einvoice_required", "check": "If supplier AATO > ₹5 cr and B2B → IRN expected.", "severity": "warn"},
    {"id": "rule.tax.ewb_required", "check": "Goods invoice > ₹50,000 inter-state (or state intra limit) with transport → EWB expected unless exempt goods.", "severity": "warn"},
    {"id": "rule.tax.invoice_no_format", "check": "Invoice number ≤ 16 chars, only A–Z, 0–9, '/', '-'.", "severity": "warn"},
    {"id": "rule.tax.tcs_after_gst", "check": "TCS (income-tax) appears after GST and is excluded from GST base.", "severity": "warn"},
    {"id": "rule.tax.tds_not_discount", "check": "'Less TDS' must not reduce taxable value.", "severity": "error"},
    {"id": "rule.tax.gstin_checksum", "check": "GSTIN 15 chars, state code 01–38/97, chars 3–12 valid PAN, 13th entity number, 14th 'Z' (or 'C' for TDS/TCS), 15th checksum (mod-36 Luhn variant).", "severity": "error"},
    {"id": "rule.tax.b2cl", "check": "Inter-state B2C invoice > ₹1 L must carry recipient address & state (B2CL).", "severity": "warn"},
    {"id": "rule.tax.cash_limit", "check": "Cash receipt ≥ ₹2 L from one person in a day → flag (269ST).", "severity": "warn"},
]

out = {
    "module": "tax_india",
    "version": "1.0.0",
    "as_of": "2026-12-16",
    "disclaimer": "Built for parsing/validation, not tax advice. Items marked 'verify' change often — check the current CBIC/CBDT notification before relying on them for filing.",
    "gst": {
        "components": gst_components,
        "place_of_supply": place_of_supply,
        "rate_slabs": rate_slabs,
        "removed_slabs": removed_slabs,
        "rate_change_timeline": rate_change_timeline,
        "valuation": {
            "sec_15_includes": ["taxes other than GST (e.g. excise, mandi fee charged by supplier — verify per levy)", "amounts paid by recipient that supplier was liable to pay", "incidental expenses: commission, packing, freight charged by supplier", "interest/late fee/penalty for delayed payment", "subsidies linked to price (except govt subsidies)"],
            "sec_15_excludes": ["discounts on invoice", "post-supply discounts agreed before supply and linked to specific invoices, with ITC reversed by recipient (credit note)"],
            "pure_agent_rule_33": "Excluded from value if: supplier acts as pure agent under contract, recipient receives/uses the supply, payment authorised by recipient, separately shown on invoice at actuals, and supplier procures in addition to own supply.",
            "related_party_rule_28": "Open market value; or 90% of price charged by recipient to unrelated customers if recipient resells; ITC-eligible recipient → invoice value deemed OMV.",
            "margin_scheme_rule_32_5": "Second-hand goods dealer (no ITC taken): GST on (sale price − purchase price); negative margin ignored.",
            "money_changer_rule_32_2": "Value of currency exchange: 1% of gross amount (min ₹250) up to ₹1 L; ₹1,000 + 0.5% to ₹10 L; ₹5,500 + 0.1% above (max ₹60,000).",
            "air_travel_agent_rule_32_3": "5% of basic fare (domestic) / 10% (international) as value, if agent opts.",
            "lottery_and_gaming": "Online money gaming / casinos: full face value of deposits (from 1 Oct 2023).",
            "tobacco_rsp": "From 1 Feb 2026: value of notified tobacco & pan masala = retail sale price declared on package (abated? — verify).",
        },
        "composite_vs_mixed": {
            "composite": "Naturally bundled with a principal supply → whole taxed at principal supply's rate (e.g. goods + freight + insurance by supplier; hotel room + breakfast).",
            "mixed": "Not naturally bundled, single price → highest rate applies (e.g. gift hamper of sweets + dry fruits + aerated drink).",
            "ref": "CGST sec 2(30), 2(74), sec 8",
        },
        "rcm": rcm,
        "eco_sec_9_5": eco_9_5,
        "composition": composition,
        "registration_thresholds": registration_thresholds,
        "invoice_rules": invoice_rules,
        "e_way_bill": eway_bill,
        "tds_tcs": gst_tds_tcs,
        "itc_blocked_sec_17_5": ["motor vehicles for passengers ≤ 13 seats (except for further supply, transport of passengers, training, insurance)", "food & beverages, outdoor catering, beauty treatment, health services, cosmetic surgery (except same-line outward supply)", "membership of club, health & fitness centre", "rent-a-cab, life & health insurance (except when mandated by law)", "travel benefits to employees on vacation", "works contract for immovable property (except plant & machinery)", "goods/services for construction of immovable property on own account", "composition tax paid", "goods lost, stolen, destroyed, written off, gifts, free samples", "tax paid due to fraud demands"],
        "time_limits": {"itc_claim": "earlier of 30 Nov following FY or annual return", "credit_note": "earlier of 30 Nov following FY or annual return", "invoice_retention": "72 months from due date of annual return (sec 36)"},
        "interest_late_fee": {"interest_late_payment": "18% p.a. on net cash liability (sec 50(1)); 24% on excess ITC claimed & utilised (verify current 18%)", "late_fee_gstr3b": "₹50/day (₹20 nil) capped by turnover slab"},
    },
    "income_tax": {"tds": it_tds, "tcs": it_tcs},
    "customs": customs,
    "non_gst_levies": non_gst_levies,
    "msme": msme_rules,
    "validation_rules": validation_rules,
    "sources_to_verify": ["CBIC Notifications 09/2025–17/2025 Central Tax (Rate), 17 Sep 2025", "Notification 19/2025-CT(R), 31 Dec 2025 (tobacco 40% — reported)", "Income-tax Act 2025 sections 393/394 and CBDT mapping", "CGST Rules 46–55, 138", "IGST Act sec 10–13", "MSMED Act sec 15–16"],
}

path = ROOT / "modules" / "02_tax_india.json"
path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(path)
