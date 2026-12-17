import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[4] / "tools/generators/gen/cs"))
from cslib import *

V = "construction_contracting_real_estate"
F = lambda s: f"fld.{V}.{s}"
CH = lambda s: f"chg.{V}.{s}"
CONTR = ["role.contractor", "role.sub_contractor"]
DEV = ["role.service_provider", "role.landlord"]
ALLS = ["scale.nano", "scale.micro", "scale.small", "scale.medium", "scale.large", "scale.enterprise_listed"]
BIG = ["scale.small", "scale.medium", "scale.large", "scale.enterprise_listed", "scale.government"]

# ------------------------------------------------------------------ charges
C = []
add = C.append

# --- works contract / RA bill core
add(chg(V, "boq_item_value", "BOQ item value (quantity x BOQ rate)", "base_value",
        "Value of each Bill of Quantities item: measured quantity (from measurement book) x agreed BOQ/SOR rate. Basis of every RA bill.",
        A(["BOQ amount", "item amount", "amount as per BOQ", "value of work done", "work done amount", "schedule item"],
          hi=["कार्य की राशि", "बीओक्यू राशि"], hi_latn=["kaam ki rashi", "kaary rashi", "boq rashi"],
          mr_latn=["kamachi rakkam", "kaam rakkam"], gu_latn=["kam ni rakam"], ta_latn=["vellai mathippu"],
          te_latn=["pani viluva"], kn_latn=["kelasada mottha"]),
        ["boq", "item no", "qty", "rate", "amount", "schedule a", "sor item", "dsr item"],
        ["calc.per_unit", "calc.per_volume", "calc.per_area", "calc.per_length", "calc.per_weight"],
        "qty_cumulative * boq_rate  (per item); this-bill amount = (qty_cumulative - qty_upto_previous) * boq_rate",
        "follows_principal", True, rate=18, hsn="9954",
        rx=[r"(?i)\bboq\b", r"(?i)\b(dsr|ssr|sor|csr|bsr)\s*(item|no\.?)\s*\d"],
        co=[F("boq_item_no"), F("qty_upto_previous"), F("qty_this_bill")], basis=F("qty_cumulative"),
        tnotes="Composite works contract (sec 2(119)) = service, SAC 9954; default 18%. Govt / affordable / earthwork entries differ (see hsn_sac).",
        conf="statutory", roles=CONTR, scales=BIG, ledger="Contract revenue / Works contract receipts",
        printed=["abstract of cost", "RA bill abstract", "Schedule-B extract"]))

add(chg(V, "previous_bills_deduction", "Less: up to previous bill (gross)", "adjustment",
        "RA bills are cumulative: gross value of work done to date minus gross value certified in all previous RA bills gives this-bill value.",
        A(["less previous bill", "deduct previous", "upto previous bill", "already paid in previous RA", "since previous"],
          hi_latn=["pichhla bill kam", "pichle bill tak"], mr_latn=["magil bill vajaa", "magil dewak"],
          ta_latn=["munthaiya bill kazhivu"], te_latn=["mundu bill tagginchu"]),
        ["upto previous", "up to previous", "previous bill", "less previous", "since last bill"],
        ["calc.formula"], "this_bill_gross = cumulative_gross - previous_cumulative_gross",
        "not_applicable", False, rx=[r"(?i)up\s*to\s*prev(ious)?\.?\s*(bill|ra)", r"(?i)deduct\s+prev"],
        conf="common_practice", roles=CONTR, scales=BIG,
        edge=["Previous figure must equal 'cumulative' of the prior RA bill exactly; mismatches usually mean a rejected item or a rate revision."]))

add(chg(V, "tender_premium", "Tender premium / rebate (% above or below estimate)", "adjustment",
        "Contractor quotes X% above/below the SOR-based estimated cost; applied to the SOR value of all schedule items in each RA bill.",
        A(["tender premium", "% above", "% below", "above estimate", "below estimate", "tender rebate", "quoted percentage", "at par"],
          hi_latn=["upar pratishat", "neeche pratishat", "tender pratishat"], mr_latn=["jaast takke", "kami takke", "nividaa takke"],
          ta_latn=["tender thallupadi"], te_latn=["tender shatam"], kn_latn=["tender premium"]),
        ["above", "below", "tender premium", "tendered percentage", "at par", "excess"],
        ["calc.percent_of_subtotal"], "sor_value_this_bill * tender_pct/100 (positive if above, negative if below)",
        "follows_principal", True, rx=[r"(?i)\d+(\.\d+)?\s*%\s*(above|below|less|excess)", r"(?i)tender(ed)?\s*premium"],
        rng={"pct": [-30, 30]}, conf="common_practice", roles=CONTR, scales=BIG + ["scale.government"],
        edge=["Extra items at market/derived rates usually are NOT subjected to tender premium; check contract.",
              "Percentage-rate tenders (PWD) vs item-rate tenders (rate per item quoted, no premium line)."]))

add(chg(V, "extra_item", "Extra item / non-BOQ item", "charge",
        "Work not in the BOQ ordered by the engineer-in-charge; rate derived from SOR, market rate analysis or agreed. Numbered EI-1, EI-2...",
        A(["extra item", "EI", "non-tendered item", "non-schedule item", "NS item", "additional item", "AI"],
          hi=["अतिरिक्त मद"], hi_latn=["atirikt mad", "extra kaam"], mr_latn=["jadaa kaam", "atirikta baab"],
          gu_latn=["vadharanu kam"], ta_latn=["kooduthal vellai"], te_latn=["adanapu pani"], kn_latn=["hechhuvari kelasa"]),
        ["extra item", "non-schedule", "non tendered", "ei-", "ns item", "substituted item"],
        ["calc.per_unit", "calc.formula"], "qty * derived_rate (rate analysis: material + labour + T&P + 15% overhead & profit, CPWD style)",
        "follows_principal", True, rate=18, rx=[r"(?i)\bE\.?I\.?\s*[-/]?\s*\d+", r"(?i)extra\s+item", r"(?i)\bN\.?S\.?\s*item"],
        roles=CONTR, scales=BIG, edge=["Paid 'on account' at provisional rate till rate approved; later difference via supplementary bill."]))

add(chg(V, "deviation_quantity", "Deviation / excess quantity beyond limit", "adjustment",
        "Quantity executed beyond the deviation limit (CPWD: 25-30% for most items; foundations 100%) payable at revised/market rate.",
        A(["deviation", "excess quantity", "beyond deviation limit", "variation in quantity", "saving/excess statement"],
          hi_latn=["vichalan", "adhik matra"], mr_latn=["vichalan", "jaast parimaan"]),
        ["deviation", "excess over", "beyond deviation", "variation statement", "deviation statement"],
        ["calc.per_unit", "calc.formula"], "(qty_cum - boq_qty*(1+dev_limit)) * revised_rate + boq_qty*(1+dev_limit)*boq_rate",
        "follows_principal", True, rate=18, rng={"deviation_limit_pct": [10, 100]}, roles=CONTR, scales=BIG))

add(chg(V, "price_variation", "Escalation / price variation (PVC, clause 10CC)", "charge",
        "Index-linked price adjustment: V = W x 0.85 x (component%/100) x (Ii - Io)/Io for each component (cement, steel, bitumen, POL, labour, other materials). Indices: RBI/Office of Economic Adviser WPI, labour = minimum wages or CPI.",
        A(["escalation", "price variation", "PVC", "price adjustment", "clause 10CC", "10C", "10CA", "PV bill", "price escalation"],
          hi=["मूल्य वृद्धि"], hi_latn=["mulya vriddhi", "escalation", "daam badhotari"], mr_latn=["kimmat vaadh", "dar vaadh"],
          gu_latn=["bhav vadharo"], ta_latn=["vilai uyarvu"], te_latn=["dharala perugudala"], kn_latn=["bele erike"]),
        ["escalation", "price variation", "10cc", "10ca", "wpi", "base index", "current index", "pv clause"],
        ["calc.formula"], "sum_k W * 0.85 * pct_k/100 * (Index_k_current - Index_k_base)/Index_k_base ; may be negative (de-escalation)",
        "follows_principal", True, rate=18, rx=[r"(?i)clause\s*10\s*c{1,2}a?", r"(?i)price\s*(variation|adjustment|escalation)", r"(?i)\bP\.?V\.?C\.?\b"],
        tnotes="Additional consideration for the same works contract; GST at contract rate when billed/received (sec 15; debit note or fresh invoice).",
        conf="common_practice", roles=CONTR, scales=BIG + ["scale.government"],
        edge=["Negative escalation must be recovered (credit note / deduction).", "Material issued by department excluded from W.",
              "Steel and cement often under separate clause 10CA with own base price."]))

add(chg(V, "secured_advance", "Secured advance on materials at site", "advance",
        "Advance up to 75% (CPWD 75%, some states 90%) of value of imperishable materials brought to site but not yet incorporated, against indenture.",
        A(["secured advance", "material at site advance", "MAS", "advance on materials", "SA"],
          hi_latn=["saamagri peshgi", "secured advance"], mr_latn=["sahitya agrim"], ta_latn=["porul munpanam"]),
        ["secured advance", "material at site", "materials brought to site", "75% of value"],
        ["calc.percent_of_base"], "0.75 * (qty_at_site * issue/invoice rate)",
        "not_applicable", False, rng={"pct": [75, 90]},
        tnotes="Treated as advance against works contract. Whether GST is due on receipt (time of supply for services = advance) is contested; many contractors pay GST when the item is billed. Verify contract-specific practice.",
        conf="verify", roles=CONTR, scales=BIG + ["scale.government"], ledger="Secured advance (liability)", side="cr"))

add(chg(V, "secured_advance_recovery", "Recovery of secured advance", "deduction",
        "When materials covered by secured advance are incorporated in work, the advance is recovered from that RA bill.",
        A(["secured advance recovered", "less SA", "SA recovery", "recovery of secured advance"], hi_latn=["peshgi vasooli"], mr_latn=["agrim vasuli"]),
        ["secured advance recovered", "sa recovery", "recovery of secured"],
        ["calc.formula"], "advance_paid_on_material_consumed (by quantity incorporated)", "not_applicable", False,
        roles=CONTR, scales=BIG + ["scale.government"], ledger="Secured advance (liability)", side="dr"))

add(chg(V, "mobilisation_advance", "Mobilisation advance", "advance",
        "Interest-bearing (typically 10% p.a. simple) or interest-free advance up to 5-10% of contract value against bank guarantee, paid in instalments after start.",
        A(["mobilisation advance", "mobilization advance", "MA", "MOB ADV", "start-up advance"],
          hi_latn=["mobilisation peshgi", "agrim rashi"], mr_latn=["mobilisation agrim"], ta_latn=["thodakka munpanam"]),
        ["mobilisation advance", "mobilization advance", "mob adv", "against bank guarantee"],
        ["calc.percent_of_base"], "contract_value * ma_pct/100", "follows_principal", True, rate=18, rng={"pct_of_contract": [5, 10]},
        tnotes="Advance for supply of works-contract service: GST due on receipt (receipt voucher) unless treated as a loan; departments differ. Verify.",
        conf="verify", roles=CONTR, scales=["scale.medium", "scale.large", "scale.enterprise_listed", "scale.government"],
        ledger="Advance from customer", side="cr"))

add(chg(V, "mobilisation_advance_recovery", "Recovery of mobilisation advance", "deduction",
        "Recovered as a fixed % of each RA bill gross, typically starting when 10% of work is done and completing by 80% (CPWD) of contract value.",
        A(["MA recovery", "less mobilisation advance", "recovery of mob adv", "adv recovery"], hi_latn=["peshgi katauti", "agrim vasooli"],
          mr_latn=["agrim vasuli"], gu_latn=["upad vasuli"]),
        ["ma recovery", "mobilisation advance recovery", "mob. adv. rec", "advance recovery"],
        ["calc.percent_of_subtotal", "calc.formula"], "ma_total / ((0.80 - 0.10) * contract_value) * this_bill_gross  (pro-rata), capped at balance",
        "not_applicable", False, rx=[r"(?i)(mob(ili[sz]ation)?\.?\s*adv\.?|M\.?A\.?)\s*rec"],
        roles=CONTR, scales=["scale.medium", "scale.large", "scale.enterprise_listed", "scale.government"], ledger="Advance from customer", side="dr"))

add(chg(V, "advance_interest", "Interest on mobilisation / machinery advance", "deduction",
        "Simple interest at contract rate (often 10% p.a.) on outstanding advance, recovered with each RA bill or at the end.",
        A(["interest on MA", "interest on advance", "interest recovery"], hi_latn=["peshgi par byaj"], mr_latn=["agrim vyaj"]),
        ["interest on advance", "interest on mobilisation", "int. on ma"],
        ["calc.formula"], "outstanding_advance * rate_pct/100 * days/365", "outside_scope", False,
        tnotes="Interest charged by employer on advance is a deduction in the contractor's bill; generally treated as interest (exempt) / reduction, not a supply by the contractor. Verify.",
        conf="verify", roles=CONTR, scales=["scale.large", "scale.enterprise_listed", "scale.government"]))

add(chg(V, "plant_machinery_advance_recovery", "Recovery of plant & machinery advance", "deduction",
        "Advance against new plant/equipment hypothecated to employer, recovered in instalments.",
        A(["P&M advance recovery", "machinery advance recovery", "T&P advance"], hi_latn=["machine peshgi vasooli"]),
        ["machinery advance", "p&m advance", "plant advance"], ["calc.formula"], "advance / no_of_instalments", "not_applicable", False,
        roles=CONTR, scales=["scale.large", "scale.enterprise_listed", "scale.government"]))

add(chg(V, "retention_release", "Release of retention money", "adjustment",
        "Retention withheld (5-10%) released after defect liability period (DLP, 12-24 months) or against bank guarantee.",
        A(["retention release", "release of retention", "refund of retention", "DLP release", "SD refund"],
          hi_latn=["retention vapsi", "zamanat vapsi"], mr_latn=["anamat parat", "retention parat"], gu_latn=["anamat parat"]),
        ["release of retention", "retention released", "after dlp", "defect liability"],
        ["calc.flat"], "sum of retention withheld (net of any defect rectification recovery)", "not_applicable", False,
        tnotes="GST was charged on full invoice value when the bill was raised; release does not attract GST again.",
        conf="common_practice", roles=CONTR, scales=BIG))

add(chg(V, "withheld_amount", "Amount withheld (provisional)", "deduction",
        "Temporarily withheld for pending test reports, defects, as-built drawings, non-submission of labour compliance (PF/ESI), or disputed items.",
        A(["withheld", "WH", "with-held", "kept in abeyance", "hold amount", "provisional deduction"],
          hi_latn=["roki gayi rashi", "hold"], mr_latn=["rokleli rakkam"], ta_latn=["niruthi vaikkappattathu"]),
        ["withheld", "with held", "hold", "abeyance", "pending"],
        ["calc.flat", "calc.percent_of_subtotal"], "as decided by engineer-in-charge", "not_applicable", False,
        rx=[r"(?i)with[\s-]?held"], roles=CONTR, scales=BIG,
        edge=["Not a reduction of taxable value; GST already on full value. Released later without GST."]))

add(chg(V, "bocw_cess", "BOCW labour welfare cess (1%)", "deduction",
        "Building & Other Construction Workers Welfare Cess at 1% of cost of construction, deducted at source by govt / local bodies from contractor bills and remitted to state BOCW board.",
        A(["labour cess", "BOCW cess", "construction workers cess", "welfare cess", "1% cess", "LWC"],
          hi=["श्रम उपकर", "लेबर सेस"], hi_latn=["shram upkar", "labour ses", "labour cess"], mr_latn=["kamgar kalyan upkar", "bandhkam kamgar upkar"],
          gu_latn=["shram cess"], ta_latn=["kattumana thozhilalar cess"], te_latn=["bhavana nirmana karmika cess"], kn_latn=["karmika cess"]),
        ["labour cess", "bocw", "welfare cess", "1% cess", "construction cess"],
        ["calc.percent_of_subtotal"], "gross_bill_value_excl_gst * 1/100", "non_gst", False, rate=1,
        rx=[r"(?i)\bB\.?O\.?C\.?W\b", r"(?i)labou?r\s*(welfare\s*)?cess"], basis=F("gross_work_value"),
        tnotes="Levied under BOCW Welfare Cess Act 1996 (rate 1%, max 2%). Outside GST. Individual house construction cost below ₹10 lakh exempt (verify state notification).",
        conf="statutory", roles=CONTR, scales=BIG + ["scale.government"], ledger="Duties & taxes / Cess paid", side="dr"))

add(chg(V, "royalty_deduction", "Royalty on minor minerals used (deduction)", "deduction",
        "Department deducts royalty on sand, metal, murrum, stone used in work at state rates unless contractor produces paid royalty passes / e-TP from authorised quarries.",
        A(["royalty", "royalty deduction", "mineral royalty", "royalty on sand", "royalty recovery", "gaun khanij"],
          hi=["रॉयल्टी"], hi_latn=["royalty", "rayalti", "gaun khanij royalty"], mr_latn=["swamitva dhan", "royalty"],
          gu_latn=["royalty"], kn_latn=["rajadhana"], ta_latn=["urimai thogai"], te_latn=["seigniorage", "royalty"]),
        ["royalty", "seigniorage", "e-tp", "transit pass", "minor mineral"],
        ["calc.per_volume", "calc.per_weight"], "qty_mineral (brass/cum/MT, derived from consumption statement) * state_royalty_rate", "non_gst", False,
        rx=[r"(?i)royal(i)?ty", r"(?i)seigniorage"],
        tnotes="Royalty is a statutory levy to the state; GST on royalty (as consideration for mining rights) is a separate RCM issue for leaseholders, not for the contractor's deduction. State rates vary.",
        conf="regional_practice", roles=CONTR, scales=BIG + ["scale.government"],
        edge=["Andhra Pradesh/Telangana call it 'seigniorage charges'.", "Refunded if royalty passes are later produced."]))

add(chg(V, "water_charges_recovery", "Water charges recovery", "deduction",
        "Recovery for departmental/client water used in construction, typically 1% of bill value (CPWD) or at metered actuals.",
        A(["water charges", "water recovery", "1% water charges"], hi_latn=["paani kharcha", "pani charges"], mr_latn=["paani patti", "pani kharch"],
          ta_latn=["thanneer kattanam"], te_latn=["neeti charges"]),
        ["water charges", "water recovery", "1% water"],
        ["calc.percent_of_subtotal", "calc.metered"], "gross_bill * 1/100  |  kL * tariff", "follows_principal", False,
        tnotes="Recovery reduces payment, not the contractor's taxable value. If client supplies water as a separate supply, client may charge GST (verify).",
        conf="common_practice", roles=CONTR, scales=BIG))

add(chg(V, "electricity_recovery", "Electricity charges recovery", "deduction",
        "Recovery for power drawn from client/developer connection at site, at sub-meter readings x tariff.",
        A(["electricity recovery", "power charges", "light charges", "bijli"], hi_latn=["bijli kharcha", "light bill katauti"],
          mr_latn=["vij bill vasuli", "light bil"], ta_latn=["min kattanam"], kn_latn=["vidyut shulka"]),
        ["electricity", "power charges", "energy charges recovered", "sub meter"],
        ["calc.metered", "calc.actuals"], "units_consumed * tariff_per_kwh", "not_applicable", False,
        tnotes="Electricity is outside/exempt from GST; recovery at actuals as pass-through.", roles=CONTR, scales=BIG))

add(chg(V, "departmental_material_recovery", "Cost of departmental materials issued", "deduction",
        "Cement, steel or bitumen issued by department/client (free-issue on chargeable basis) recovered at issue rate; excess consumption over theoretical at penal rate.",
        A(["cost of material issued", "deptl material recovery", "cement recovery", "steel recovery", "free issue material recovery", "penal recovery"],
          hi_latn=["vibhagiya saamagri vasooli", "cement vasooli"], mr_latn=["vibhagiya maal vasuli"]),
        ["material issued", "issue rate", "cement recovery", "steel recovery", "penal rate", "theoretical consumption"],
        ["calc.per_weight", "calc.per_unit", "calc.formula"], "qty_issued * issue_rate + max(0, actual - theoretical*(1+tol)) * penal_rate",
        "follows_principal", True,
        tnotes="Chargeable free-issue material: value forms part of works contract consideration; free-of-cost supply by client is excluded from value (verify, contested — CBIC circular on FOC material).",
        conf="verify", roles=CONTR, scales=BIG + ["scale.government"],
        edge=["Cement consumption check: e.g. M25 ~ 8 bags/cum; variation allowed ±2-3%."]))

add(chg(V, "hire_charges_recovery", "Hire charges for department T&P / machinery", "deduction",
        "Recovery for tools & plant, shuttering, concrete mixer, roller etc. lent by department or main contractor.",
        A(["hire charges", "T&P hire", "machinery hire recovery", "shuttering hire recovery"], hi_latn=["kiraya katauti", "bhada"],
          mr_latn=["bhade vasuli"], ta_latn=["vaadagai"]),
        ["hire charges", "t&p", "machine hire", "recovery of hire"], ["calc.per_time"], "days * daily_hire_rate",
        "own_rate", False, rate=18, hsn="9973", tnotes="If main contractor hires out equipment to sub-contractor, that is a separate taxable service (18%) — invoice should be raised, not just a deduction.",
        conf="common_practice", roles=CONTR, scales=BIG))

add(chg(V, "testing_recovery", "Testing / quality control recovery", "deduction",
        "Cost of mandatory tests (cube tests, steel tensile, soil compaction) done by department labs or third party, recovered from contractor; also penalty for failed samples.",
        A(["testing charges", "QC charges", "cube test charges", "lab testing recovery", "third party inspection"],
          hi_latn=["janch shulk", "testing kharcha"], mr_latn=["chachni shulk"], ta_latn=["sothanai kattanam"]),
        ["testing", "cube test", "qc recovery", "third party quality", "tpqa"], ["calc.actuals", "calc.percent_of_subtotal"],
        "at actuals | % of bill (some states 0.5-1%)", "not_applicable", False, roles=CONTR, scales=BIG))

add(chg(V, "quality_penalty", "Reduced rate / quality penalty", "deduction",
        "Sub-standard work accepted at reduced rate (CPWD 'reduced rate items') or penalty for non-conformance.",
        A(["reduced rate", "RR item", "quality deduction", "penalty for poor workmanship"], hi_latn=["kam dar", "kharab kaam katauti"],
          mr_latn=["kami dar"]),
        ["reduced rate", "penalty", "sub-standard", "rectification"], ["calc.formula", "calc.flat"], "qty * (boq_rate - reduced_rate)",
        "follows_principal", True, tnotes="Reduced rate lowers taxable value of the item; penalty after invoicing is a deduction (no GST credit note unless value reduced).",
        conf="common_practice", roles=CONTR, scales=BIG))

add(chg(V, "site_insurance", "Contractor's all-risk (CAR) insurance / WC policy", "charge",
        "Cost of CAR/EAR policy and workmen's compensation policy; recovered by client if contractor fails to take it, or billed as BOQ item.",
        A(["CAR policy", "contractor all risk", "insurance recovery", "WC policy"], hi_latn=["bima kharcha"], mr_latn=["vima"]),
        ["car policy", "contractor all risk", "insurance", "workmen compensation"], ["calc.actuals", "calc.percent_of_base"],
        "premium at actuals | % of contract value", "follows_principal", True, roles=CONTR, scales=BIG))

add(chg(V, "labour_rate_sqft", "Labour rate per sq ft (thekedar / labour-only contract)", "base_value",
        "Civil labour contractor quotes all-in labour rate per sq ft of built-up area (e.g. ₹180-450/sqft for RCC framed structure), or per-item piece rates; owner supplies all material.",
        A(["labour rate", "labour contract", "per sq ft labour", "lumpsum labour", "theka", "labour charges"],
          hi=["ठेका", "मजदूरी दर", "लेबर रेट"], hi_latn=["theka", "thekedari", "labour rate", "majduri", "mazdoori", "theke ka rate"],
          mr_latn=["majuri dar", "mukadam", "kantraat", "ugadh theka"], gu_latn=["majuri", "kadiya majuri", "thekedar"],
          pa_latn=["theka", "mistri dihari"], ta_latn=["kooli", "maistry kooli", "sathura adi kooli"], te_latn=["mestri kooli", "kooli rate"],
          kn_latn=["mestri koolee", "kooli"], bn_latn=["rajmistri majuri", "theka"], ml_latn=["maistri kooli"]),
        ["labour rate", "per sq ft", "per sqft", "theka", "labour only", "lumpsum labour"],
        ["calc.per_area", "calc.flat"], "built_up_area_sqft * labour_rate_per_sqft  |  stage-wise % of lumpsum",
        "exempt", True, rx=[r"(?i)(labou?r|majduri|theka)\s*@?\s*(rs\.?|₹)?\s*\d+\s*/?\s*(sq\.?\s*ft|sft|sqft)"],
        rng={"INR_per_sqft": [150, 500]},
        tnotes="Pure labour contract for a single residential unit (not part of a residential complex) is exempt; other pure labour contracts 18% (SAC 9954). Most thekedars are below ₹20 L threshold and unregistered.",
        conf="statutory", roles=CONTR, scales=["scale.nano", "scale.micro", "scale.small"],
        printed=["kacha parchi", "hand-written labour bill", "notebook hisab"]))

add(chg(V, "piece_rate_item", "Piece-rate labour item (per sq ft / rft / brass / 1000 bricks)", "base_value",
        "Sub-contractor/labour gang rates per unit of item: brickwork per 1000 bricks or per sq ft, plaster per sq ft, tiling per sq ft, shuttering per sq ft, bar bending per kg/MT, excavation per brass/cum.",
        A(["piece rate", "item rate", "rate per sq ft", "per rft", "per brass", "per thousand bricks", "naap se"],
          hi_latn=["naap se", "naap ka rate", "inth chinai per hazaar", "plaster per foot", "palster", "pati ka rate"],
          mr_latn=["mapane", "brass bhav", "plaster sqft dar", "bandhkam dar"], gu_latn=["mapni", "kadiya kam bhav"],
          ta_latn=["sathura adi kanakku", "alavu kanakku"], te_latn=["kolatha", "sq ft rate"], kn_latn=["alate"]),
        ["per sqft", "per rft", "per brass", "per 1000", "per thousand", "per cum", "per kg", "naap"],
        ["calc.per_area", "calc.per_length", "calc.per_volume", "calc.per_weight", "calc.per_unit"],
        "measured_qty (naap) * piece_rate", "follows_principal", True,
        rx=[r"(?i)@\s*(rs\.?|₹)?\s*\d+(\.\d+)?\s*/?\s*(sft|sq\.?\s*ft|rft|r\.?ft|brass|cum|cft|kg|mt|1000)"],
        tnotes="Labour-only to builder/contractor: 18% if registered (SAC 9954); exempt only for single residential unit pure labour.",
        conf="common_practice", roles=["role.sub_contractor", "role.contractor"], scales=["scale.nano", "scale.micro", "scale.small"]))

add(chg(V, "material_supply_by_contractor", "Material component (labour + material contract)", "base_value",
        "In 'with material' rates the contractor supplies cement/steel/sand; often shown as separate material line in small contracts — still one composite works contract.",
        A(["material", "with material", "material + labour", "M+L", "maal sahit"], hi_latn=["maal sahit", "saman sahit", "material ke saath"],
          mr_latn=["maal sahit", "saahitya sah"], gu_latn=["maal saathe"], ta_latn=["porul serthu"]),
        ["with material", "material & labour", "m+l", "supply and fix", "supply & lay"], ["calc.per_unit", "calc.actuals"],
        "qty * material_rate", "follows_principal", True, rate=18,
        tnotes="Splitting into 'material bill' (goods rate) + 'labour bill' for an immovable-property works contract is not permitted; whole value at works-contract rate.",
        conf="statutory", roles=CONTR, scales=ALLS,
        edge=["Small contractors often raise two bills (material 18%/5% + labour unregistered) — flag as possible misclassification."]))

add(chg(V, "contractor_margin", "Contractor's fee / overhead & profit (cost-plus)", "charge",
        "Cost-plus / PMC contracts: actual cost of material & labour plus 10-20% contractor fee; also 15% overhead+profit in rate analysis.",
        A(["contractor margin", "O&P", "overhead and profit", "management fee", "cost plus fee", "supervision charges"],
          hi_latn=["thekedar ka munafa", "commission", "supervision"], mr_latn=["thekedar nafa", "dekhrekh kharch"]),
        ["cost plus", "overhead", "profit", "management fee", "supervision", "o&p"], ["calc.percent_of_subtotal"],
        "actual_cost * fee_pct/100", "follows_principal", True, rate=18, rng={"pct": [8, 20]}, roles=CONTR, scales=ALLS))

add(chg(V, "shuttering_scaffolding", "Shuttering / centering / scaffolding hire", "charge",
        "Centering-shuttering plates, props, scaffolding billed per sq ft of contact area, per day hire or per slab.",
        A(["shuttering", "centering", "formwork", "scaffolding", "props hire", "centring"],
          hi_latn=["shuttering", "centring", "palla", "balli bhada", "lenter ka shuttering"], mr_latn=["centring", "farma", "parancha"],
          gu_latn=["centring", "sentring"], ta_latn=["centring", "sarakku palagai"], te_latn=["centring"], kn_latn=["centring"]),
        ["shuttering", "centering", "centring", "formwork", "scaffolding", "props"], ["calc.per_area", "calc.per_time"],
        "contact_area_sqft * rate | plates * days * hire_rate", "follows_principal", True, rate=18,
        tnotes="Part of works contract when in BOQ; standalone hire of shuttering material = renting of goods, 18% (SAC 9973).",
        conf="common_practice", roles=CONTR + ["role.rental_provider"], scales=ALLS))

add(chg(V, "debris_removal", "Malba / debris removal and site clearance", "charge",
        "Carting away construction debris per trip/per tractor or lumpsum; also final site cleaning.",
        A(["debris removal", "malba", "rubbish removal", "site clearance", "carting away"], hi=["मलबा"], hi_latn=["malba", "malba uthai", "kachra"],
          mr_latn=["rada", "radarodi"], gu_latn=["kachro", "maalbo"], ta_latn=["kazhivu agatral"], te_latn=["sitthu"], kn_latn=["kasa"]),
        ["malba", "debris", "rubbish", "carting away", "site clearance"], ["calc.per_trip", "calc.flat"], "trips * rate_per_trip",
        "follows_principal", True, rate=18, roles=CONTR, scales=ALLS))

add(chg(V, "curing_water_tanker", "Water tanker for construction / curing", "charge",
        "Tanker water bought or arranged by contractor per tanker load (5,000-12,000 L).",
        A(["water tanker", "curing water", "tanker charges"], hi_latn=["tanker", "paani tanker", "taraai ka paani"], mr_latn=["tanker", "paani tanker"],
          ta_latn=["thanni lorry"], te_latn=["water tanker"], kn_latn=["neeru tanker"]),
        ["tanker", "curing", "water supply"], ["calc.per_trip"], "tankers * rate_per_tanker", "follows_principal", True,
        tnotes="Supply of water (non-packaged) by tanker owner is exempt; inside a works contract it follows the contract rate.",
        conf="common_practice", roles=CONTR, scales=["scale.nano", "scale.micro", "scale.small"]))

add(chg(V, "labour_camp_recovery", "Labour camp / accommodation / canteen recovery", "deduction",
        "Main contractor/developer recovers cost of labour hutments, canteen, PPE, safety violations from sub-contractor bills.",
        A(["labour camp recovery", "PPE recovery", "safety fine", "canteen recovery"], hi_latn=["jhopdi kharcha", "helmet katauti"], mr_latn=["kamgar chhavni vasuli"]),
        ["labour camp", "ppe", "safety fine", "canteen", "hutment"], ["calc.flat", "calc.actuals"], "as per actuals / per worker per month",
        "own_rate", False, rate=18, tnotes="If it is consideration for a service/goods supplied by main contractor (accommodation, PPE), main contractor should invoice with GST; pure penalty = no GST (post sec 7 amendment & circular on liquidated damages, verify).",
        conf="verify", roles=CONTR, scales=BIG))

add(chg(V, "wct_vat_legacy", "Works contract tax / VAT TDS (pre-GST legacy)", "tax_withholding",
        "Pre-July 2017 state VAT on works contracts (composition 4-8%) and WCT TDS by employer. Appears only on old contracts, arbitration and final bills of legacy works.",
        A(["WCT", "works contract tax", "VAT TDS", "WCT TDS", "VAT on works contract"], hi_latn=["vanijya kar katauti"]),
        ["wct", "works contract tax", "vat tds", "mvat", "kvat"], ["calc.percent_of_subtotal"], "bill * wct_rate/100 (legacy)",
        "not_applicable", False, conf="statutory", roles=CONTR, scales=BIG,
        edge=["Do not apply to post-1 Jul 2017 bills; flag if found on current invoice."]))

# --- real estate
add(chg(V, "basic_sale_price", "Basic sale price (BSP) / agreement value of unit", "base_value",
        "Per-sq-ft rate on carpet area (RERA requires carpet area) or legacy super/saleable area x area; or lumpsum agreement value.",
        A(["BSP", "basic sale price", "base price", "agreement value", "flat cost", "unit cost", "consideration"],
          hi_latn=["flat ki keemat", "mool keemat", "bhav per foot"], mr_latn=["sadanika kimmat", "karar mulya", "flat kimmat"],
          gu_latn=["flat ni kimmat", "dastavej kimmat"], ta_latn=["veedu vilai", "adippadai vilai"], te_latn=["flat dhara"], kn_latn=["mane bele"]),
        ["bsp", "basic sale price", "agreement value", "carpet area", "rate per sq ft", "consideration"],
        ["calc.per_area", "calc.flat"], "carpet_area_sqft * rate_per_sqft", "follows_principal", True, rate=5, hsn="9954",
        rx=[r"(?i)\bB\.?S\.?P\.?\b", r"(?i)agreement\s*value"],
        tnotes="Construction of residential apartment in RREP: 5% (non-affordable) / 1% (affordable) without ITC, with 1/3 deemed land deduction built into rate (effective 7.5%/1.5% on 2/3). Sale after completion certificate / first occupation: no GST.",
        conf="statutory", roles=DEV, scales=BIG, printed=["demand letter", "cost sheet", "allotment letter"]))

add(chg(V, "construction_linked_instalment", "Construction-linked instalment (CLP stage demand)", "base_value",
        "Demand raised on completion of a stage: booking 10%, agreement (≤30% cumulative incl. booking in MH model), plinth, each slab, brickwork, plaster, flooring, possession.",
        A(["CLP instalment", "stage payment", "demand", "construction linked plan", "slab demand", "milestone payment"],
          hi_latn=["kisht", "slab ki kisht", "dimand"], mr_latn=["hapta", "slab hapta", "magni patra"], gu_latn=["hapto", "slab hapto"],
          ta_latn=["thavanai", "slab thavanai"], te_latn=["vayida"], kn_latn=["kanthu"]),
        ["demand", "instalment", "installment", "slab", "plinth", "stage", "clp", "milestone"],
        ["calc.percent_of_base"], "agreement_value * stage_pct/100", "follows_principal", True, rate=5,
        rx=[r"(?i)(completion|casting)\s+of\s+\d+(st|nd|rd|th)\s+slab", r"(?i)\bC\.?L\.?P\.?\b", r"(?i)plinth"],
        tnotes="Time of supply = earlier of invoice/demand or receipt; GST at the rate applicable to the project category.",
        conf="statutory", roles=DEV, scales=BIG))

add(chg(V, "plc", "Preferential location charges (PLC)", "charge",
        "Extra per sq ft (or lumpsum) for park-facing, corner, sea/lake view, road-facing units.",
        A(["PLC", "preferential location charges", "location premium", "view premium", "corner charges"], hi_latn=["PLC", "park facing charge"],
          mr_latn=["sthan adhimulya"], ta_latn=["idam kooduthal"]),
        ["plc", "preferential location", "park facing", "corner", "sea view", "garden facing"], ["calc.per_area", "calc.flat"],
        "area_sqft * plc_rate | lumpsum", "follows_principal", True, rate=5, rx=[r"(?i)\bP\.?L\.?C\.?\b"],
        tnotes="Part of the composite supply of the apartment — same rate as BSP (5%/1%).", conf="statutory", roles=DEV, scales=BIG))

add(chg(V, "floor_rise", "Floor rise charges", "charge",
        "₹ per sq ft per floor above a base floor (e.g. ₹25-100/sqft per floor above 4th).",
        A(["floor rise", "FRC", "floor escalation", "higher floor charges"], hi_latn=["floor rise", "manzil charge"], mr_latn=["majla vaadh"]),
        ["floor rise", "frc", "per floor"], ["calc.formula"], "area_sqft * rate_per_floor * max(0, floor_no - base_floor)",
        "follows_principal", True, rate=5, conf="statutory", roles=DEV, scales=BIG))

add(chg(V, "car_parking", "Car parking (covered / stilt / mechanical)", "charge",
        "Allotted parking slot price. Under RERA, open parking cannot be sold in many states; covered/stilt/podium allotted for consideration.",
        A(["car parking", "covered parking", "stilt parking", "CP", "garage", "mechanical parking"], hi_latn=["parking"],
          mr_latn=["vahantal", "parking"], ta_latn=["vahana niruthum idam"]),
        ["car parking", "covered parking", "stilt", "podium parking", "garage"], ["calc.per_unit", "calc.flat"],
        "slots * price_per_slot", "follows_principal", True, rate=5,
        tnotes="Part of composite supply with the apartment; same rate. Separate sale of parking later (standalone) 18% (verify).",
        conf="verify", roles=DEV, scales=BIG))

add(chg(V, "clubhouse", "Club house membership / amenities charges", "charge",
        "One-time club membership or amenities charges collected with the unit price.",
        A(["club house", "club membership", "amenities charges", "recreational facility"], hi_latn=["club charge"], mr_latn=["club shulk"]),
        ["club house", "clubhouse", "club membership", "amenities"], ["calc.flat", "calc.per_area"], "lumpsum | area * rate",
        "follows_principal", True, rate=5,
        tnotes="If bundled in the agreement and naturally bundled with the apartment, same rate as apartment; separately contracted club membership 18% (verify).",
        conf="verify", roles=DEV, scales=BIG))

add(chg(V, "edc_idc", "External / infrastructure development charges (EDC, IDC)", "charge",
        "State development charges levied on developer (Haryana EDC/IDC, other states' development cess) and passed on to buyers.",
        A(["EDC", "IDC", "external development charges", "infrastructure development charges", "development charges"], hi_latn=["EDC IDC", "vikas shulk"]),
        ["edc", "idc", "external development", "infrastructure development"], ["calc.per_area"], "area_sqft * edc_rate + area_sqft * idc_rate",
        "follows_principal", True, rate=5,
        tnotes="Recovered as part of sale consideration; GST at apartment rate (not pure-agent since liability is developer's) — verify per AAR.",
        conf="verify", roles=DEV, scales=BIG, states=["state.HR"]))

add(chg(V, "ifms_maintenance_deposit", "IFMS / maintenance security deposit / sinking fund", "deposit",
        "Interest-free maintenance security (₹/sqft) held by developer and transferred to society/RWA; refundable/adjustable.",
        A(["IFMS", "interest free maintenance security", "maintenance deposit", "corpus fund", "sinking fund"],
          hi_latn=["corpus", "maintenance deposit"], mr_latn=["corpus nidhi", "devaghev"], ta_latn=["vaipu nidhi"]),
        ["ifms", "corpus", "sinking fund", "maintenance deposit", "maintenance security"], ["calc.per_area", "calc.flat"],
        "area_sqft * deposit_rate", "outside_scope", False,
        tnotes="Genuine refundable deposit/corpus held in trust is not consideration; GST arises if adjusted towards maintenance (verify; AARs differ).",
        conf="verify", roles=DEV, scales=BIG))

add(chg(V, "advance_maintenance", "Advance maintenance charges (12-24 months)", "charge",
        "Developer collects maintenance in advance at possession (₹/sqft/month x months).",
        A(["advance maintenance", "CAM advance", "maintenance charges", "society maintenance advance"], hi_latn=["maintenance agrim"],
          mr_latn=["deakhbhal agrim", "maintenance aadhi"]),
        ["advance maintenance", "maintenance for 12 months", "maintenance for 24 months", "cam"], ["calc.formula"],
        "area_sqft * rate_per_sqft_month * months", "own_rate", True, rate=18, hsn="9995",
        tnotes="Maintenance service by developer: 18% (₹7,500/month/member exemption applies only to RWA, not to builder).",
        conf="statutory", roles=DEV, scales=BIG))

add(chg(V, "legal_documentation", "Legal / documentation / agreement charges", "charge",
        "Developer's charges for drafting agreement, registration assistance, society formation, share money.",
        A(["legal charges", "documentation charges", "agreement charges", "society formation", "share money"], hi_latn=["kaanooni kharch"],
          mr_latn=["kaydeshir kharch", "sanstha sthapana kharch"]),
        ["legal charges", "documentation", "society formation", "share money", "registration assistance"], ["calc.flat"],
        "lumpsum", "own_rate", True, rate=18, tnotes="Separately charged service 18%; share money/entrance fee collected for society is pass-through (pure agent if conditions met).",
        conf="verify", roles=DEV, scales=BIG))

add(chg(V, "utility_connection", "Electricity / water / gas connection & meter charges", "charge",
        "Recovery of DISCOM meter deposit, transformer/substation share, water connection, piped gas connection.",
        A(["electricity connection", "meter deposit", "water connection", "transformer charges", "MSEB charges", "gas connection"],
          hi_latn=["bijli connection", "meter jama"], mr_latn=["MSEB meter", "vij jodani"], ta_latn=["EB deposit", "min inaippu"], kn_latn=["BESCOM deposit"]),
        ["electricity connection", "meter deposit", "transformer", "water connection", "eb deposit", "mseb"], ["calc.actuals", "calc.flat"],
        "at actuals (pure agent) | lumpsum infrastructure share", "follows_principal", True,
        tnotes="Actual deposits paid in buyer's name to utilities can be pure-agent reimbursement (no GST); lumpsum 'infrastructure' charges are part of consideration.",
        conf="verify", roles=DEV, scales=BIG))

add(chg(V, "land_value_deduction", "Deemed land value deduction (1/3)", "adjustment",
        "For construction of complex/apartment with land transfer, value of land deemed 1/3 of total amount; GST on remaining 2/3 (already embedded in 1%/5%/18%-on-2/3 rates).",
        A(["land abatement", "1/3 land deduction", "deemed land value", "abatement"], hi_latn=["zameen ki katauti"]),
        ["one third", "1/3", "land value", "abatement"], ["calc.percent_of_base"], "land_value = total_amount/3; taxable = total_amount * 2/3",
        "not_applicable", False, conf="statutory", roles=DEV, scales=BIG,
        edge=["Do not apply 1/3 deduction again when using the 1%/5% effective rates (rate already reflects it)."]))

add(chg(V, "jda_landowner_share", "JDA / landowner share (area sharing)", "informational",
        "Under joint development agreements, landowner gets X% of constructed area in exchange for development rights; developer pays GST on construction service to landowner (valued at similar flats' price) when completion certificate issued, and landowner pays GST on development rights (RCM by developer) — verify current mechanism.",
        A(["JDA", "joint development", "landowner share", "area sharing", "revenue sharing", "owner's share"],
          hi_latn=["zameen malik hissa"], mr_latn=["jaminmalak hissa", "vikas karar"], ta_latn=["nila urimaiyalar pangu"], te_latn=["development agreement vaata"]),
        ["jda", "joint development", "landowner", "area share", "development rights"], ["calc.formula"],
        "landowner_area_sqft * price_of_similar_flats", "rcm", False,
        tnotes="TDR/development rights: RCM by developer; exempt to the extent of flats sold before completion. Rules complex — verify.",
        conf="verify", roles=DEV, scales=BIG))

add(chg(V, "cancellation_charges", "Cancellation / forfeiture charges", "charge",
        "Amount forfeited from booking on cancellation by allottee (RERA model caps: e.g. 10% of booking / 2% of consideration in some states).",
        A(["cancellation charges", "forfeiture", "earnest money forfeited", "deduction on cancellation"], hi_latn=["radd shulk", "zabt rashi"],
          mr_latn=["rad shulk", "japti"]),
        ["cancellation", "forfeit", "earnest money", "deduction on cancellation"], ["calc.percent_of_base", "calc.flat"],
        "agreement_value * forfeiture_pct/100", "own_rate", True, rate=18, hsn="9997",
        tnotes="GST at 18% treated as consideration for tolerating an act (agreeing to cancel) per CBIC clarification on cancellation charges — verify (circular on liquidated damages narrowed scope).",
        conf="verify", roles=DEV, scales=BIG))

add(chg(V, "delay_interest_buyer", "Interest on delayed instalment payment", "charge",
        "RERA: interest at SBI highest MCLR + 2% (most states) charged to allottee for delayed payment; symmetrical interest payable by developer for delayed possession.",
        A(["interest on delayed payment", "delayed payment interest", "late payment interest", "holding charges"], hi_latn=["deri ka byaj"],
          mr_latn=["vilamb vyaj"], ta_latn=["thamadha vatti"]),
        ["interest", "delayed payment", "mclr", "late payment"], ["calc.formula"], "overdue_amount * (MCLR+2)%/100 * days/365",
        "follows_principal", True, rate=5,
        tnotes="Interest/late fee for delayed payment of consideration forms part of value (sec 15(2)(d)) — same rate as the apartment supply (verify).",
        conf="verify", roles=DEV, scales=BIG))

add(chg(V, "delayed_possession_compensation", "Compensation for delayed possession (RERA interest)", "adjustment",
        "Developer's interest/compensation to allottee for delay, often adjusted against final demand.",
        A(["delay compensation", "possession delay interest", "RERA interest", "compensation credit"], hi_latn=["deri muavza"], mr_latn=["vilamb bharpai"]),
        ["delay compensation", "delayed possession", "rera interest"], ["calc.formula"], "amount_paid * (MCLR+2)%/100 * months_delay/12",
        "outside_scope", False, tnotes="Compensation is not a reduction of the supply value under sec 15 unless agreed pre-supply; generally no GST credit note (verify).",
        conf="verify", roles=DEV, scales=BIG))

add(chg(V, "transfer_charges", "Transfer / NOC charges (resale before possession)", "charge",
        "Developer's fee for endorsing transfer of an allotted unit to a new buyer (₹/sqft or lumpsum).",
        A(["transfer charges", "NOC charges", "endorsement fee", "name transfer"], hi_latn=["transfer fee"], mr_latn=["hastantaran shulk"]),
        ["transfer charges", "noc", "endorsement", "name change"], ["calc.per_area", "calc.flat"], "area * rate | lumpsum",
        "own_rate", True, rate=18, conf="verify", roles=DEV, scales=BIG))

add(chg(V, "rwa_maintenance", "RWA / society monthly maintenance", "charge",
        "Monthly common area maintenance per member: per sq ft or flat-type based; may include sinking fund, repair fund, parking, non-occupancy charges.",
        A(["maintenance", "society maintenance", "CAM", "service charges", "outgoings"], hi_latn=["maintenance", "society kharcha"],
          mr_latn=["sabhasad shulk", "deakhbhal kharch", "maintenance"], gu_latn=["maintenance", "society no kharch"],
          ta_latn=["paramarippu kattanam"], te_latn=["nirvahana kharchu"], kn_latn=["nirvahane shulka"]),
        ["maintenance", "society", "rwa", "per sq ft per month", "cam", "outgoings"], ["calc.per_area", "calc.flat"],
        "area_sqft * rate_per_sqft (monthly)", "own_rate", True, rate=18, hsn="9995",
        tnotes="Exempt if ≤ ₹7,500 per month per member; if it exceeds, GST on the entire amount (not just excess). RWA needs registration only if its aggregate turnover > ₹20 L. Statutory dues (property tax, electricity) collected for remittance excluded.",
        conf="statutory", roles=["role.service_provider"], scales=["scale.micro", "scale.small"]))

add(chg(V, "non_occupancy_charges", "Non-occupancy charges (MH co-op housing)", "charge",
        "Charged to members who let out flats; capped at 10% of service charges (excluding municipal taxes) under MH co-op society rules.",
        A(["non occupancy charges", "NOC charges society", "letting charges"], mr_latn=["ana-vastavya shulk", "non occupancy"]),
        ["non occupancy", "non-occupancy"], ["calc.percent_of_base"], "service_charges * 10/100 (max)", "own_rate", True, rate=18,
        tnotes="Part of RWA consideration; counts toward ₹7,500 limit.", conf="regional_practice", roles=["role.service_provider"],
        scales=["scale.micro", "scale.small"], states=["state.MH"]))

add(chg(V, "design_fee", "Design / architect / interior design fee", "charge",
        "Interior designers and architects charge % of project cost (5-12%) or per sq ft; turnkey interior contracts bill modular furniture + civil + design.",
        A(["design fee", "architect fee", "consultancy fee", "interior design charges", "PMC fee"], hi_latn=["naksha fees", "design fees"],
          mr_latn=["vastuvishaarad shulk"]),
        ["design fee", "architect", "consultancy", "pmc", "interior design"], ["calc.percent_of_base", "calc.per_area"],
        "project_cost * fee_pct/100 | area * rate", "own_rate", True, rate=18, hsn="9983",
        tnotes="Professional service 18%; TDS 194J 10% (2025 Act sec 393).", conf="statutory",
        roles=["role.service_provider"], scales=ALLS))

add(chg(V, "modular_supply", "Modular furniture / interior goods supply", "base_value",
        "Interior contractors bill modular kitchen, wardrobes, false ceiling per sq ft / rft; when installed as part of an immovable fit-out it is a works contract.",
        A(["modular kitchen", "wardrobe", "false ceiling", "per rft", "carpentry work"], hi_latn=["modular", "almari", "false ceiling"],
          mr_latn=["modular kitchen", "kapat"]),
        ["modular kitchen", "wardrobe", "false ceiling", "per rft", "carpentry", "turnkey interior"], ["calc.per_area", "calc.per_length", "calc.per_piece"],
        "running_ft * rate | sqft * rate", "follows_principal", True, rate=18,
        tnotes="Works contract (immovable fit-out) 18%; movable furniture sold & delivered = goods (rate per HSN; 9403 furniture 18%, verify).",
        conf="verify", roles=["role.contractor", "role.manufacturer"], scales=ALLS))

add(chg(V, "plumbing_electrical_points", "Plumbing / electrical work per point", "base_value",
        "Plumbers and electricians bill per point (light point, fan point, water point) or per toilet lumpsum, labour only or with material.",
        A(["per point", "point wiring", "light point", "water point", "concealed wiring", "plumbing per bathroom"],
          hi_latn=["point ka rate", "fitting", "wiring point"], mr_latn=["point dar", "plumbing"], ta_latn=["point kooli"], te_latn=["point rate"]),
        ["per point", "point", "wiring", "plumbing", "concealed", "toilet lumpsum"], ["calc.per_unit", "calc.flat"],
        "points * rate_per_point", "follows_principal", True, rate=18,
        tnotes="Labour-only for single residential unit exempt; otherwise works contract 18%.",
        conf="common_practice", roles=CONTR, scales=["scale.nano", "scale.micro", "scale.small"]))

add(chg(V, "labour_advance_peshgi", "Advance to thekedar / labour gang (peshgi, kharchi)", "advance",
        "Weekly kharchi (subsistence) and lump advances given to thekedar/mistri, deducted at final settlement.",
        A(["advance", "peshgi", "kharchi", "weekly advance", "uchal"], hi=["पेशगी", "खर्ची"], hi_latn=["peshgi", "kharchi", "agrim", "advance diya"],
          mr_latn=["uchal", "agaau", "kharchi"], gu_latn=["upad", "advance"], pa_latn=["peshgi"], ta_latn=["munpanam", "advance"],
          te_latn=["adiance", "munduga"], kn_latn=["mungada"], bn_latn=["agrim"]),
        ["peshgi", "kharchi", "advance", "uchal", "upad"], ["calc.flat"], "sum of advances to date",
        "not_applicable", False, rx=[r"(?i)(peshgi|kharchi|uchal|upad)"], conf="common_practice",
        roles=CONTR, scales=["scale.nano", "scale.micro"], printed=["notebook hisab", "kacha parchi"]))

add(chg(V, "tds_194ia_property", "TDS on purchase of immovable property (1%)", "tax_withholding",
        "Buyer deducts 1% on consideration for property ≥ ₹50 lakh (194IA; Income-tax Act 2025 sec 393) and deposits via challan-cum-statement.",
        A(["TDS 194IA", "1% TDS", "TDS on property", "Form 26QB"], hi_latn=["sampatti TDS"], mr_latn=["malmatta TDS"]),
        ["194ia", "26qb", "1% tds", "tds on property"], ["calc.percent_of_base"], "instalment_consideration * 1/100 (when total consideration ≥ ₹50 L)",
        "not_applicable", False, rate=1, rx=[r"(?i)194\s*-?\s*IA", r"(?i)26\s*QB"],
        tnotes="it_1961: 194IA; it_2025: 393 (verify table sl.). Whether GST included in consideration: CBDT clarification excludes GST shown separately for TDS generally — verify for 194IA.",
        conf="verify", roles=DEV, scales=BIG))

C_UNIV = ["chg.base_price", "chg.retention_money", "chg.security_deposit_deduction", "chg.liquidated_damages", "chg.tds_income_tax",
          "chg.gst_tds", "chg.advance_adjusted", "chg.stamp_duty", "chg.registration_fee", "chg.late_payment_interest",
          "chg.cgst", "chg.sgst", "chg.igst", "chg.round_off", "chg.testing_inspection", "chg.brokerage_commission", "chg.amc",
          "chg.reimbursement_pure_agent", "chg.deposit_refundable", "chg.credit_note_adjusted", "chg.previous_balance",
          "chg.hamali_labour", "chg.loading", "chg.unloading", "chg.freight_outward", "chg.installation", "chg.damage_deduction",
          "chg.special_discount", "chg.tax_inclusive_adjustment"]

# ------------------------------------------------------------------ fields
HF = [
    fld(V, "contract_agreement_no", "Agreement / contract number", "string", req=True,
        aliases=A(["agreement no", "contract no", "LOA no", "B-1 agreement", "tender no"], hi_latn=["anubandh sankhya"], mr_latn=["karar kramank"]),
        examples=["B-1/12 of 2025-26", "CPWD/EE/ND/2025/45"]),
    fld(V, "work_order_no", "Work order / LOI number", "string", aliases=A(["WO no", "work order", "LOI", "PO no"], hi_latn=["karyadesh"], mr_latn=["karyarambh aadesh"]),
        examples=["WO/PUN/2025/118"]),
    fld(V, "name_of_work", "Name of work", "string", req=True, aliases=A(["name of work", "NOW", "project", "work description"], hi_latn=["kaary ka naam"], mr_latn=["kamache naav"])),
    fld(V, "ra_bill_no", "Running account bill number", "string", req=True,
        aliases=A(["RA bill no", "R.A. No", "running bill", "on account bill", "IPC no", "interim payment certificate", "final bill"],
                  hi_latn=["chalu bill", "RA bill"], mr_latn=["chalu deyak", "dhaav deyak"], ta_latn=["RA bill"]),
        validation="sequential per contract; last = 'Final'", examples=["7th RA", "RA-07", "Final bill"]),
    fld(V, "bill_period", "Period of work covered", "string", aliases=A(["period", "for the month of", "work done from-to"]), examples=["01-10-2026 to 30-11-2026"]),
    fld(V, "contract_value", "Contract / agreement value", "money", aliases=A(["contract value", "tendered cost", "agreement amount", "estimated cost put to tender"])),
    fld(V, "tender_pct", "Tender percentage (above/below)", "percent", aliases=A(["tender premium", "% above", "% below", "quoted %"]), validation="-30..+30", examples=["-4.50", "+2.25", "at par"]),
    fld(V, "date_of_start", "Date of start / commencement", "date", aliases=A(["date of commencement", "date of start", "DOS"])),
    fld(V, "stipulated_completion", "Stipulated date of completion", "date", aliases=A(["SDC", "time limit", "stipulated date"])),
    fld(V, "employer_division", "Employer / division / office", "string", aliases=A(["division", "sub-division", "executive engineer", "EE", "client"], hi_latn=["khand", "upkhand"], mr_latn=["vibhag", "upvibhag"])),
    fld(V, "mb_reference", "Measurement book reference", "string", aliases=A(["MB no", "M.B. No. & page", "measurement book", "naap pustika"], hi_latn=["naap pustika", "MB"], mr_latn=["mojmap pustika"]), examples=["MB 2134 pg 45-62"]),
    fld(V, "rera_registration", "RERA project registration number", "code", aliases=A(["RERA no", "MahaRERA", "K-RERA", "registration no"]), examples=["P52100054321"]),
    fld(V, "unit_no", "Unit / flat / tower number", "string", aliases=A(["flat no", "unit no", "tower", "wing", "apartment no"], hi_latn=["flat number"], mr_latn=["sadnika kramank"])),
    fld(V, "allottee_name", "Allottee / buyer name(s)", "string", aliases=A(["allottee", "purchaser", "buyer", "applicant"])),
    fld(V, "agreement_value_total", "Total agreement value / consideration", "money", aliases=A(["agreement value", "total consideration", "total sale consideration", "TSC"])),
    fld(V, "project_category", "Real-estate project category", "enum", enum=["affordable_residential", "other_residential", "commercial_in_rrep", "commercial_rep", "ongoing_old_scheme", "completed_ready"],
        aliases=A(["project type", "affordable housing", "RREP", "REP"]), validation="affordable = carpet ≤ 60 sqm metros / 90 sqm non-metros and value ≤ ₹45 L"),
    fld(V, "customer_type_works", "Recipient category for works contract", "enum",
        enum=["private", "central_state_govt", "local_authority", "governmental_authority", "govt_entity", "psu", "individual_own_house"],
        aliases=A(["client type", "employer type"]), notes="Drives GST TDS 2%, BOCW deduction and concessional rate entries."),
]

LF = [
    fld(V, "boq_item_no", "BOQ / schedule item number", "code", req=True, aliases=A(["item no", "BOQ no", "sr no", "DSR code", "SSR item", "schedule item", "CSR no"], hi_latn=["mad sankhya"], mr_latn=["baab kramank"]), examples=["2.1.1", "DSR 5.1.3", "EI-2"]),
    fld(V, "item_description", "Item description / specification", "string", req=True, aliases=A(["description", "particulars", "specification", "item of work"], hi_latn=["vivaran", "kaam ka vivran"], mr_latn=["tapshil", "kamache varnan"])),
    fld(V, "sor_reference", "Schedule of rates reference & year", "string", aliases=A(["DSR 2023", "SSR 2025-26", "CSR", "BSR", "SoR year"]), examples=["DSR 2023 item 5.33", "PWD MH SSR 2025-26"]),
    fld(V, "uom", "Unit of measurement", "enum", req=True, enum=["cum", "sqm", "rmt", "MT", "kg", "nos", "sqft", "rft", "cft", "brass", "LS", "point", "day"],
        aliases=A(["unit", "UOM", "per"], hi_latn=["ikai"], mr_latn=["ekak"])),
    fld(V, "boq_qty", "BOQ / tendered quantity", "quantity", aliases=A(["BOQ qty", "tendered qty", "estimated qty", "agreement qty"])),
    fld(V, "boq_rate", "BOQ / agreement rate", "money", req=True, aliases=A(["rate", "agreement rate", "tendered rate", "SOR rate"], hi_latn=["dar"], mr_latn=["dar"], gu_latn=["bhav"])),
    fld(V, "qty_upto_previous", "Quantity up to previous bill", "quantity", req=True, aliases=A(["upto previous", "previous qty", "qty as per last bill"], hi_latn=["pichhli matra"], mr_latn=["magil parimaan"])),
    fld(V, "qty_this_bill", "Quantity this bill / since previous", "quantity", req=True, aliases=A(["this bill", "since previous", "present qty", "current qty"], hi_latn=["is bill ki matra"], mr_latn=["chalu parimaan"])),
    fld(V, "qty_cumulative", "Cumulative quantity (up to date)", "quantity", req=True, aliases=A(["upto date", "total to date", "cumulative qty", "gross qty"], hi_latn=["kul matra"], mr_latn=["ekun parimaan"]), validation="= qty_upto_previous + qty_this_bill"),
    fld(V, "amount_upto_previous", "Amount up to previous bill", "money", aliases=A(["previous amount", "upto previous amount"])),
    fld(V, "amount_this_bill", "Amount this bill", "money", req=True, aliases=A(["this bill amount", "present amount", "since previous amount"])),
    fld(V, "amount_cumulative", "Cumulative amount", "money", aliases=A(["total amount to date", "cumulative value"])),
    fld(V, "gross_work_value", "Gross value of work done (this bill)", "money", aliases=A(["gross amount", "value of work done", "gross bill"])),
    fld(V, "meas_nos", "Measurement: number", "quantity", aliases=A(["nos", "no.", "number"], hi_latn=["sankhya"])),
    fld(V, "meas_length", "Measurement: length", "quantity", unit="unit.metre", aliases=A(["L", "length", "lambai"], hi_latn=["lambai"], mr_latn=["lambi"])),
    fld(V, "meas_breadth", "Measurement: breadth / width", "quantity", unit="unit.metre", aliases=A(["B", "W", "breadth", "chaudai"], hi_latn=["chaudai"], mr_latn=["rundi"])),
    fld(V, "meas_depth", "Measurement: depth / height / thickness", "quantity", unit="unit.metre", aliases=A(["D", "H", "depth", "height", "thickness"], hi_latn=["gahrai", "unchai"], mr_latn=["kholi", "unchi"])),
    fld(V, "deviation_pct", "Deviation % over BOQ quantity", "percent", aliases=A(["deviation %", "excess %"]), validation="(qty_cumulative/boq_qty - 1)*100"),
    fld(V, "item_type", "Item type", "enum", enum=["schedule", "extra", "substituted", "deviation", "reduced_rate", "provisional_sum", "dayworks"], aliases=A(["item category"])),
    fld(V, "rate_basis", "Rate basis", "enum", enum=["labour_only", "with_material", "material_only", "lumpsum", "cost_plus"],
        aliases=A(["labour rate", "with material", "M+L", "kachha theka", "pakka theka"], hi_latn=["kachha theka", "pakka theka", "maal sahit"], mr_latn=["ugadh", "maal sahit"]),
        notes="'kachha theka' = labour-only; 'pakka theka' = labour + material (north India usage)."),
    fld(V, "built_up_area", "Built-up / slab area", "quantity", unit="unit.sq_foot", aliases=A(["BUA", "slab area", "covered area", "built up"], hi_latn=["covered area", "lenter area"], mr_latn=["bandhiv kshetra"])),
    fld(V, "carpet_area", "RERA carpet area", "quantity", unit="unit.sq_metre", aliases=A(["carpet", "RERA carpet", "net usable area"], mr_latn=["chatai kshetra"]), validation="sqm * 10.7639 = sqft"),
    fld(V, "saleable_area", "Super built-up / saleable area", "quantity", unit="unit.sq_foot", aliases=A(["super area", "SBA", "saleable area", "super built-up"])),
    fld(V, "floor_level", "Floor / level", "string", aliases=A(["floor", "level", "storey"], hi_latn=["manzil"], mr_latn=["majla"]), examples=["11", "Stilt+7"]),
    fld(V, "stage_name", "Construction stage / milestone", "string", aliases=A(["stage", "milestone", "slab no"], mr_latn=["tappa"]), examples=["Completion of plinth", "Casting of 5th slab"]),
    fld(V, "stage_pct", "Stage % of agreement value", "percent", aliases=A(["% due", "instalment %"]), validation="Σ stage_pct = 100"),
    fld(V, "rate_per_sqft", "Rate per sq ft", "money", aliases=A(["rate psf", "per sq ft", "bhav per foot"], hi_latn=["foot ka bhav"], mr_latn=["chaurus foot dar"])),
    fld(V, "location_chainage", "Location / chainage / grid", "string", aliases=A(["chainage", "km", "grid", "location"]), examples=["Km 12/400-13/200", "Grid C-D/4-6"]),
    fld(V, "sac_code", "SAC / HSN", "code", aliases=A(["SAC", "HSN"]), examples=["995411", "995421", "995461"]),
    fld(V, "gst_rate_line", "GST rate applied", "percent", aliases=A(["GST %", "tax rate"]), enum=["0", "1", "5", "12", "18"]),
    fld(V, "escalation_index", "Price index base/current", "number", aliases=A(["WPI", "base index", "current index", "Io", "Ii"])),
    fld(V, "material_at_site_qty", "Material at site (quantity)", "quantity", aliases=A(["material at site", "MAS qty"])),
]

# ------------------------------------------------------------------ examples (computed)
def r2(x): return round(x + 1e-9, 2)

# Example 1: MH PWD RA bill (medium contractor, Pvt Ltd)
items = [  # (no, desc, uom, rate, prev, this)
    ("SSR 2.11", "Excavation in murum, lift up to 1.5 m", "cum", 285.0, 1850.0, 0.0),
    ("SSR 4.02", "PCC M15 in foundation", "cum", 6450.0, 210.0, 15.0),
    ("SSR 5.18", "RCC M25 in columns, beams, slab (excl. steel)", "cum", 11850.0, 640.0, 185.0),
    ("SSR 5.40", "TMT Fe500D reinforcement incl. cutting, bending, binding", "MT", 78500.0, 68.4, 21.6),
    ("SSR 6.07", "Brick masonry 230 mm in CM 1:6", "cum", 7250.0, 120.0, 95.0),
    ("SSR 11.3", "Internal cement plaster 12 mm CM 1:4", "sqm", 325.0, 0.0, 2400.0),
]
lines1 = []
sor_prev = sor_this = 0.0
for no, d, u, rt, pq, tq in items:
    ap, at = r2(pq * rt), r2(tq * rt)
    sor_prev += ap; sor_this += at
    lines1.append({"boq_item_no": no, "item_description": d, "uom": u, "boq_rate": rt, "qty_upto_previous": pq, "qty_this_bill": tq,
                   "qty_cumulative": r2(pq + tq), "amount_upto_previous": ap, "amount_this_bill": at, "amount_cumulative": r2(ap + at)})
sor_prev, sor_this = r2(sor_prev), r2(sor_this)
tp = -4.5
prem_this = r2(sor_this * tp / 100)
tendered_this = r2(sor_this + prem_this)
ei_qty, ei_rate = 1200.0, 85.0
ei = r2(ei_qty * ei_rate)
lines1.append({"boq_item_no": "EI-1", "item_description": "Anti-termite pre-construction treatment (extra item, derived rate, no tender premium)", "uom": "sqm",
               "boq_rate": ei_rate, "qty_upto_previous": 0, "qty_this_bill": ei_qty, "qty_cumulative": ei_qty, "amount_this_bill": ei})
comps = [("cement", 10, 128.4, 134.9), ("steel", 20, 152.3, 149.8), ("labour (min. wages)", 25, 512.0, 548.0), ("POL", 5, 142.0, 146.5)]
W = tendered_this
esc_lines = []
esc = 0.0
for nm, pct, i0, i1 in comps:
    v = r2(W * 0.85 * pct / 100 * (i1 - i0) / i0)
    esc += v
    esc_lines.append({"component": nm, "pct": pct, "base_index": i0, "current_index": i1, "amount": v})
esc = r2(esc)
taxable1 = r2(tendered_this + ei + esc)
cg1 = r2(taxable1 * 0.09)
gross1 = r2(taxable1 + 2 * cg1)
sa_new = r2(12 * 62000 * 0.75)
sa_rec = 420000.0
ret = r2(taxable1 * 0.05)
sd = r2(taxable1 * 0.025)
ma_rec = 500000.0
ma_int = r2(4850000 * 0.10 * 91 / 365)
it_tds = r2(taxable1 * 0.02)
gtds_c = r2(taxable1 * 0.01); gtds_s = gtds_c
bocw = r2(taxable1 * 0.01)
roy = r2(150 * 600)
water = r2(taxable1 * 0.01)
elec = 18450.0
withheld = 50000.0
total_ded = r2(ret + sd + ma_rec + ma_int + it_tds + gtds_c + gtds_s + bocw + roy + water + elec + withheld + sa_rec)
net1 = r2(gross1 + sa_new - total_ded)

ex1 = {
    "title": "7th RA bill — PWD building work, Pune (percentage-rate tender, 4.5% below SSR), contractor Pvt Ltd",
    "scale": "scale.medium", "state": "state.MH",
    "header": {"doc": "doc.running_account_bill", "ra_bill_no": "7th RA", "contract_agreement_no": "B-1/12 of 2025-26", "contract_value": 48500000,
               "tender_pct": tp, "employer_division": "Executive Engineer, PWD Building Division (illustrative)", "mb_reference": "MB 2134 pg 45-62",
               "bill_period": "01-10-2026 to 30-11-2026", "customer_type_works": "central_state_govt", "place_of_supply": "state.MH", "sac": "995411"},
    "lines": lines1,
    "escalation_10cc": esc_lines,
    "totals": {
        "sor_value_upto_previous": sor_prev, "sor_value_this_bill": sor_this, "sor_value_cumulative": r2(sor_prev + sor_this),
        "tender_premium_this_bill_minus_4_5pct": prem_this, "tendered_value_this_bill": tendered_this, "extra_item": ei, "escalation": esc,
        "taxable_value": taxable1, "cgst_9pct": cg1, "sgst_9pct": cg1, "gross_bill_incl_gst": gross1,
        "add_secured_advance_this_bill_75pct_of_12MT_steel_at_62000": sa_new,
        "deductions": {"secured_advance_recovered": sa_rec, "retention_5pct": ret, "security_deposit_2_5pct": sd, "mobilisation_advance_recovery": ma_rec,
                       "interest_on_MA_10pct_91_days_on_48_5L": ma_int, "income_tax_tds_194C_2pct": it_tds, "gst_tds_cgst_1pct": gtds_c,
                       "gst_tds_sgst_1pct": gtds_s, "bocw_cess_1pct": bocw, "royalty_150_brass_at_600_illustrative": roy,
                       "water_charges_1pct": water, "electricity_at_actuals": elec, "withheld_pending_cube_test_reports": withheld, "total": total_ded},
        "net_payable": net1, "net_payable_rounded": float(round(net1))},
    "notes": "Escalation per CPWD clause 10CC style: V = W x 0.85 x pct/100 x (Ii-Io)/Io with W = tendered value of work this bill; steel de-escalates. GST shown at 18% — rate for works contracts to State Government post GST 2.0 to be verified (was 12% under the old concessional entry for specified govt works; this building is a general office building). Retention, SD, TDS, GST TDS and BOCW cess computed on taxable value (excl. GST) — departments vary (some on gross incl. GST). Royalty rate illustrative; use the state's current minor-mineral schedule. Secured advance shown outside taxable value."}

# Example 2: nano thekedar labour bill UP
it2 = [("Inth chinai (9\" brickwork) — labour", "per 1000 bricks", 18.5, 1500.0),
       ("Plaster andar-bahar (internal+external plaster) — labour", "sqft", 2800, 18.0),
       ("Lintel / chhajja dhalai — labour", "rft", 85, 60.0),
       ("Lenter dhalai (roof slab casting) — labour, shuttering by owner", "sqft", 1200, 45.0)]
l2 = []; tot2 = 0.0
for d, u, q, rt in it2:
    a = r2(q * rt); tot2 += a
    l2.append({"item_description": d, "uom": u, "qty": q, "rate": rt, "amount": a})
tot2 = r2(tot2)
adv2 = [("peshgi 05-09", 60000.0), ("kharchi weekly (6 x 4,000)", 24000.0)]
adv_tot = r2(sum(a for _, a in adv2))
bal2 = r2(tot2 - adv_tot)
ex2 = {
    "title": "Kacha hisab of a thekedar (labour-only) for owner's own house, Lucknow",
    "scale": "scale.nano", "state": "state.UP",
    "header": {"doc": "doc.estimate_kacha_bill", "printed_as": "hand-written page in thekedar's notebook, Hindi/Hinglish", "supplier": "Ramesh thekedar (unregistered)",
               "customer": "individual house owner", "rate_basis": "labour_only (kachha theka)"},
    "lines": l2,
    "totals": {"kul kaam (gross)": tot2, "less peshgi + kharchi": adv_tot, "advances": [{"what": w, "amount": a} for w, a in adv2],
               "baaki dena (balance payable)": bal2, "gst": 0},
    "notes": "Pure labour contract for a single residential unit → exempt from GST; thekedar also below threshold. No TDS (individual owner, personal house). Measurement (naap) by tape in feet; bricks counted by thousand. Typical printed words: 'inth', 'chinai', 'palstar', 'lenter', 'dhalai', 'peshgi', 'baaki'."}

# Example 3: real estate demand letter Pune
carpet_sqft = 737.0
bsp = r2(carpet_sqft * 9800)
fr = r2(carpet_sqft * 50 * (11 - 4))
plc = r2(carpet_sqft * 200)
park = 350000.0
agr = r2(bsp + fr + plc + park)
stage_pct = 4.5
dem = r2(agr * stage_pct / 100)
gst3 = r2(dem * 0.025)
int_amt = r2(340000 * 0.109 * 20 / 365)
int_gst = r2(int_amt * 0.025)
tot3 = r2(dem + 2 * gst3 + int_amt + 2 * int_gst)
tds3 = r2(dem * 0.01)
ex3 = {
    "title": "Demand letter — 5th slab instalment, under-construction 2BHK, Pune (non-affordable)",
    "scale": "scale.large", "state": "state.MH",
    "header": {"doc": "doc.tax_invoice", "document_label": "Demand letter cum tax invoice", "rera_registration": "P521000XXXXX (illustrative)",
               "unit_no": "B-1104", "floor_level": "11", "carpet_area": "68.47 sqm (737 sqft)", "project_category": "other_residential",
               "agreement_value_total": agr, "stamp_duty_paid_at_agreement_memo": r2(agr * 0.06), "registration_fee_memo": 30000},
    "lines": [{"item": "BSP 737 sqft x ₹9,800", "amount": bsp}, {"item": "Floor rise ₹50/sqft x 7 floors above 4th", "amount": fr},
              {"item": "PLC garden facing ₹200/sqft", "amount": plc}, {"item": "Covered car parking 1", "amount": park},
              {"item": "Agreement value", "amount": agr},
              {"item": f"Demand: completion of 5th slab @ {stage_pct}%", "amount": dem},
              {"item": "Interest on delayed payment of 4th slab instalment ₹3,40,000 x 10.9% x 20 days (illustrative SBI MCLR+2%)", "amount": int_amt}],
    "totals": {"instalment": dem, "cgst_2_5pct": gst3, "sgst_2_5pct": gst3, "interest": int_amt, "cgst_on_interest": int_gst, "sgst_on_interest": int_gst,
               "total_due": tot3, "round_off": r2(round(tot3) - tot3), "total_due_rounded": float(round(tot3)), "buyer_tds_194IA_1pct_on_instalment_memo": tds3, "net_to_pay_after_tds": r2(round(tot3) - tds3)},
    "notes": "5% GST (2.5+2.5) without ITC; 1/3 land deduction already inside rate. Stamp duty 6% (5% + 1% metro cess, verify) and registration 1% capped ₹30,000 were paid at agreement stage — shown as memo only. TDS 1% because consideration ≥ ₹50 L; computed on instalment excl. GST (verify). Interest treated as part of value at 5% (verify)."}

# Example 4: sub-contractor gypsum plaster Bengaluru
q4, r4 = 18500.0, 42.0
v4 = r2(q4 * r4)
g4 = r2(v4 * 0.09)
gross4 = r2(v4 + 2 * g4)
ret4 = r2(v4 * 0.05)
tds4 = r2(v4 * 0.01)
labcamp = 12000.0
net4 = r2(gross4 - ret4 - tds4 - labcamp)
ex4 = {
    "title": "Sub-contractor bill — gypsum plaster (labour + material) to builder, Bengaluru",
    "scale": "scale.small", "state": "state.KA",
    "header": {"doc": "doc.tax_invoice", "supplier": "proprietor, regular GST", "recipient": "builder Pvt Ltd (main contractor)", "sac": "995461 (verify sub-head)", "place_of_supply": "state.KA"},
    "lines": [{"item_description": "Gypsum plaster 12 mm on walls incl. material, Tower B floors 3-6 (as per joint measurement)", "uom": "sqft", "qty": q4, "rate": r4, "amount": v4}],
    "totals": {"taxable_value": v4, "cgst_9pct": g4, "sgst_9pct": g4, "invoice_total": gross4,
               "deductions_by_builder": {"retention_5pct": ret4, "tds_194C_1pct_individual": tds4, "labour_camp_ppe_recovery": labcamp},
               "net_payable": net4},
    "notes": "Works contract 18%. TDS 194C at 1% as payee is an individual/proprietor (2025 Act sec 393). Labour-camp recovery — builder should invoice it separately with GST if it is a supply."}

# Example 5: RWA maintenance Gurugram
area5, rate5 = 2100.0, 4.2
m5 = r2(area5 * rate5)
g5 = r2(m5 * 0.09)
tot5 = r2(m5 + 2 * g5)
ex5 = {
    "title": "RWA monthly maintenance bill above ₹7,500 — Gurugram condominium",
    "scale": "scale.micro", "state": "state.HR",
    "header": {"doc": "doc.tax_invoice", "supplier": "Apartment owners' association (registered, turnover > ₹20 L)", "member_flat": "T3-1502", "saleable_area": area5, "period": "Dec 2026"},
    "lines": [{"item": "Common area maintenance 2,100 sqft x ₹4.20", "amount": m5}],
    "totals": {"taxable_value": m5, "cgst_9pct": g5, "sgst_9pct": g5, "total": tot5, "round_off": r2(round(tot5) - tot5), "total_rounded": float(round(tot5))},
    "notes": "₹8,820 > ₹7,500 per month per member, so GST is on the whole ₹8,820, not on ₹1,320. Electricity consumed by the flat (pre-paid DG/grid meter) billed separately at actuals outside GST."}

# ------------------------------------------------------------------ assemble
data = {
    "id": f"vert.{V}",
    "name": "Construction, contracting and real estate",
    "sector": "services",
    "summary": "Everything from a village thekedar's notebook hisab and per-sq-ft labour rates, through sub-contractor piece-rate bills, to government RA bills (BOQ, measurement book, tender premium, escalation, secured & mobilisation advances, retention, SD, BOCW cess, TDS, GST TDS, royalty) and developer demand letters (BSP, PLC, floor rise, parking, CLP stages, 1%/5% GST, 194IA TDS, stamp duty), plus RWA maintenance, interior and MEP contractors.",
    "subsegments": [
        sub(V, "govt_works_contract", "Government / PSU works contracts (EPC, item-rate, percentage-rate)",
            "CPWD/state PWD/irrigation/NHAI/railways/municipal works; tender via e-procurement; payment through RA bills.",
            ["RA bills cumulative with measurement book references", "tender premium % on SOR value", "escalation by clause 10CC / PVC formula",
             "deductions: retention/SD, mobilisation & secured advance recovery, IT TDS 194C/393, GST TDS 2%, BOCW 1%, royalty, water 1%",
             "final bill after completion; refund of SD after DLP", "GST rate entry depends on nature of work and recipient (verify post GST 2.0)"]),
        sub(V, "private_epc_building", "Private building / industrial EPC contractors",
            "Builders and factories engage general contractors; FIDIC-like IPCs certified by PMC/QS.",
            ["Interim payment certificate (IPC) with QS certification", "retention 5-10%, released half at completion and half after DLP",
             "TDS 194C 2% on company payees", "18% GST on works contract with ITC"]),
        sub(V, "sub_contracting_piece_rate", "Sub-contractors and piece-rate gangs",
            "Shuttering, bar bending, masonry, plaster, tiling, waterproofing, painting gangs paid per sq ft / rft / kg / point.",
            ["joint measurement sheet signed by site engineer", "rates per sq ft with or without material", "weekly kharchi advances adjusted",
             "labour camp/PPE/safety fines recovered", "many unregistered; main contractor may face RCM only for notified cases (not general)"]),
        sub(V, "thekedar_labour_contract", "Civil labour contractors (thekedar, mistri, maistry, mukadam)",
            "Owner-built houses in towns and villages; labour-only (kachha theka) or labour+material (pakka theka).",
            ["per sq ft all-in labour rate (₹150-500/sqft) or itemised naap", "hand-written notebook bills, no GSTIN", "peshgi/kharchi advances",
             "pure labour for single residential unit exempt"]),
        sub(V, "real_estate_developer", "Real-estate developers / promoters",
            "Residential (affordable / other), commercial, plotted; RERA-registered projects.",
            ["allotment letter + cost sheet + agreement for sale", "construction-linked demand letters (% of agreement value)",
             "GST 1% affordable / 5% other residential without ITC; commercial units rates vary (verify)", "no GST after completion certificate",
             "TDS 194IA 1% by buyer ≥ ₹50 L", "stamp duty and registration by buyer (state-wise)", "PLC, floor rise, parking, club, EDC/IDC, IFMS, advance maintenance, legal charges"]),
        sub(V, "jda_redevelopment", "Joint development & society redevelopment",
            "Landowner/society gives land/development rights for share in constructed area (Mumbai redevelopment, Bengaluru JDAs).",
            ["landowner's share flats valued at price of similar flats", "RCM on development rights / TDR (verify)", "hardship compensation and rent to members"]),
        sub(V, "rwa_society_maintenance", "RWAs / co-operative housing societies",
            "Monthly maintenance bills to members.",
            ["₹7,500/month/member exemption", "sinking fund, repair fund, parking, non-occupancy charges (MH 10% cap)", "property tax & water charges collected as pure agent"]),
        sub(V, "interior_fitout", "Interior and fit-out contractors",
            "Turnkey residential/office interiors: design fee + modular + civil + MEP.",
            ["design fee % or per sqft (194J)", "modular per rft/sqft", "BOQ-based with 50/40/10 stage payments", "works contract 18%"]),
        sub(V, "mep_contractors", "Plumbing, electrical, HVAC, fire-fighting contractors",
            "Per point / per fixture / per TR / per metre billing.",
            ["per point wiring rates", "supply & installation split (but works contract when fixed)", "testing & commissioning milestone"]),
    ],
    "typical_roles": ["role.contractor", "role.sub_contractor", "role.service_provider", "role.landlord", "role.govt_supplier", "role.pure_agent", "role.broker"],
    "typical_channels": ["chan.b2g_tender", "chan.b2b_credit", "chan.b2c_retail", "chan.gem_portal", "chan.institutional"],
    "hsn_sac": [
        hsn("9954", "Construction services (incl. composite works contract)", 18, "Default works contract rate with ITC.", "statutory"),
        hsn("995411", "Construction of single-dwelling / multi-dwelling residential buildings", 18, "Developer sale of under-construction residential apartment in RREP: 5% (1% affordable) without ITC, 1/3 land deduction built in.", "statutory"),
        hsn("995412", "Construction of commercial / industrial buildings", 18, "Commercial apartments in non-residential real estate project: was 12% with ITC pre-22 Sep 2025; current rate verify.", "verify"),
        hsn("9954", "Works contract to Central/State govt, local authority, governmental authority for specified non-commercial works (roads, bridges, canals, water supply, schools, hospitals)", 18, "Was 12% (concessional entry) before GST 2.0; reported to move to 18% from 22 Sep 2025 — verify.", "verify"),
        hsn("9954", "Works contract with ≥75% earthwork for govt", 5, "Concessional 5% entry pre-reform; current status verify.", "verify"),
        hsn("9954", "Pure labour contract for single residential unit / PMAY-type houses", 0, "Exempt.", "statutory"),
        hsn("9954", "Residential apartments — affordable (carpet ≤60 sqm metro/≤90 sqm non-metro, value ≤ ₹45 L)", 1, "Without ITC; 1/3 land deduction inside rate.", "statutory"),
        hsn("9954", "Residential apartments — other than affordable", 5, "Without ITC.", "statutory"),
        hsn("9954", "Commercial apartments in RREP (≤15% commercial carpet)", 5, "Without ITC.", "statutory"),
        hsn("9972", "Real estate services (brokerage, letting, RWA-type management)", 18, "", "statutory"),
        hsn("9995", "Services of membership organisations — RWA maintenance", 18, "Exempt up to ₹7,500/month/member.", "statutory"),
        hsn("9983", "Architecture, engineering, interior design, PMC", 18, "", "statutory"),
        hsn("9997", "Other services (cancellation charges / tolerating an act)", 18, "", "verify"),
        hsn("9973", "Renting of machinery / shuttering", 18, "", "statutory"),
    ],
    "billing_models": ["bm.running_account", "bm.milestone", "bm.contract_rate", "bm.area_based", "bm.volume_based", "bm.cost_plus", "bm.lease_rental", "bm.subscription", "bm.time_based"],
    "header_fields": HF,
    "line_item_fields": LF,
    "charge_elements": C,
    "uses_universal_charges": C_UNIV,
    "computation_order": [
        step(1, "Item cumulative value", "for each BOQ item: qty_cumulative * boq_rate", "amount_cumulative[i]"),
        step(2, "Item this-bill value", "amount_cumulative[i] - amount_upto_previous[i]  (= qty_this_bill * rate)", "amount_this_bill[i]"),
        step(3, "SOR value this bill", "Σ amount_this_bill (schedule items)", "sor_value_this_bill"),
        step(4, "Tender premium / rebate", "sor_value_this_bill * tender_pct/100", "tender_premium"),
        step(5, "Extra & deviation items", "Σ qty * derived_rate (usually without tender premium)", "extras"),
        step(6, "Escalation", "Σ W*0.85*pct_k/100*(Ii-Io)/Io", "escalation"),
        step(7, "Taxable value", "sor_value_this_bill + tender_premium + extras + escalation - reduced-rate differences", "taxable_value"),
        step(8, "GST", "taxable_value * rate (CGST+SGST intra / IGST inter; place of supply = location of immovable property)", "gst"),
        step(9, "Gross bill", "taxable_value + gst", "gross_bill"),
        step(10, "Advances added", "+ secured advance on materials at site; + mobilisation advance instalment (if paid through bill)", "gross_payable"),
        step(11, "Recoveries", "retention %, security deposit %, MA recovery + interest, SA recovery, departmental material, hire, water 1%, electricity, testing, LD, withheld, royalty", "recoveries"),
        step(12, "Statutory deductions", "IT TDS 194C/393 on value excl. GST (1%/2%); GST TDS 2% on taxable value (govt, contract > ₹2.5 L); BOCW cess 1%", "statutory_deductions"),
        step(13, "Net payable", "gross_payable - recoveries - statutory_deductions; round to rupee", "net_payable"),
        step(14, "Real estate demand", "agreement_value = BSP + PLC + floor_rise + parking + club (+EDC/IDC); instalment = agreement_value * stage_pct; GST = instalment * 1%|5%; separate 18% lines for advance maintenance/legal; buyer withholds 1% TDS if ≥ ₹50 L", "demand_total"),
    ],
    "documents": [
        doc("doc.work_order", "start of every contract (LOA/WO with BOQ)"),
        doc("doc.measurement_book", "every RA bill — measurements recorded and check-measured"),
        doc("doc.running_account_bill", "periodic interim bills; 'final bill' at completion"),
        doc("doc.tax_invoice", "registered contractor; GST invoice for each RA bill (time of supply = invoice/payment due)"),
        doc("doc.estimate_kacha_bill", "thekedar / small labour contractors", False),
        doc("doc.quotation", "BOQ-priced offer / rate quote per sq ft", False),
        doc("doc.receipt_voucher", "advances received (mobilisation, booking amount)"),
        doc("doc.credit_note", "negative escalation, reduced-rate, rate revision", False),
        doc("doc.debit_note", "positive escalation, rate revision upward", False),
        doc("doc.tds_certificate", "TDS 194C / 194IA / GST TDS certificate (GSTR-7A)"),
        doc("doc.royalty_pass", "proof of royalty paid on minor minerals used", False),
        doc("doc.test_certificate", "cube test, MTC of steel, third-party QC", False),
        doc("doc.statement_of_account", "developer's buyer ledger / contractor ledger", False),
        doc("doc.cash_receipt", "receipts to allottees and thekedar payments", False),
        doc("doc.ledger_khata", "thekedar's notebook / bahi", False),
        doc("doc.gem_contract", "govt works through GeM (limited)", False),
    ],
    "taxes": [
        tax("tax.gst.cgst", "intra-state (always, since place of supply for immovable property is its location; inter-state only when supplier registered in another state without registration in site state)"),
        tax("tax.gst.sgst", "intra-state"),
        tax("tax.gst.igst", "supplier location ≠ site state and not registered there (rare); interior goods supplies"),
        tax("tax.gst.tds_sec51", "govt dept/local authority/governmental agency/PSU notified recipients; contract value > ₹2.5 L; 1%+1% or 2% IGST on taxable value"),
        tax("tax.gst.rcm", "development rights/TDR, cement/capital goods bought from unregistered by developers to meet 80% registered-purchase norm (18% RCM on shortfall; cement 18% post GST 2.0)", "Developer must buy ≥80% inputs from registered suppliers under 1%/5% scheme or pay RCM on shortfall — verify current cement RCM rate."),
        tax("tax.it.tds", "194C contractor 1%/2% (2025 Act sec 393); 194J architects 10%; 194IA buyer 1%; 194-IB/194I on rent of equipment 2%"),
        tax("tax.cess.bocw", "1% of cost of construction; deducted by govt from bills or paid at plan approval by private builders"),
        tax("tax.state.stamp_duty", "conveyance / agreement for sale / works contract agreement (small stamp)"),
        tax("tax.state.registration_fee", "property registration"),
        tax("tax.mining.royalty", "minor minerals used in work without royalty pass — deducted by employer"),
    ],
    "compliance": [
        comp(V, "rera_registration", "RERA project registration and quoting on demand letters", "projects > 500 sqm or > 8 units", "Registration no. on all ads, allotment letters and demands; 70% of collections into designated account; quarterly updates.", "statutory"),
        comp(V, "rera_10pct_rule", "Not more than 10% advance before agreement for sale", "RERA sec 13", "Developer cannot take more than 10% of cost as advance/application fee before registered agreement.", "statutory"),
        comp(V, "gst_80pct_registered_inputs", "80% inputs from registered suppliers (1%/5% scheme)", "developers opting 1%/5% without ITC", "Shortfall taxed at 18% under RCM at FY end; cement and capital goods from unregistered fully RCM.", "statutory"),
        comp(V, "gst_tds_51", "GST TDS 2% on govt contracts", "notified recipients, contract > ₹2.5 L", "Deductor files GSTR-7; contractor claims credit in cash ledger; deducted on value excl. GST.", "statutory"),
        comp(V, "bocw_registration", "BOCW establishment registration and cess", "employers of ≥10 construction workers", "Register with state BOCW board; cess 1% of construction cost.", "statutory"),
        comp(V, "clra_licence", "Contract Labour (R&A) licence / labour codes", "contractors with ≥20 (now 50 under OSH Code, verify) workers", "Licence, wage registers, PF/ESI — documents often required before RA bill release.", "verify"),
        comp(V, "e_invoice", "E-invoice IRN for contractors with AATO > ₹5 cr", "B2B/B2G invoices", "RA bill GST invoice must carry IRN/QR.", "statutory"),
        comp(V, "tds_194ia", "Form 26QB-type challan for property TDS", "property ≥ ₹50 L", "Buyer deposits TDS within 30 days of month-end; seller gets 16B-type certificate (new forms under 2025 Act, verify).", "verify"),
        comp(V, "oc_cc_cutoff", "Completion / occupancy certificate cut-off for GST", "developers", "Consideration received after completion certificate/first occupation is not liable to GST; before is.", "statutory"),
        comp(V, "rwa_threshold", "RWA ₹7,500 test", "RWAs with turnover > ₹20 L", "Per member per month per flat; owner of two flats: test per flat.", "statutory"),
    ],
    "scale_variations": {
        "scale.nano": "Thekedar / mistri / single plumber or electrician: hand-written hisab in a notebook or WhatsApp image; per sq ft or per 1000 bricks naap; advances (peshgi, kharchi) netted; no GSTIN, no TDS; cash/UPI. Owner keeps own diary of 'theke ka hisab'.",
        "scale.micro": "Local contractor (often composition-ineligible for works contract — composition for works contract services allowed only under 6% services scheme, verify) with a printed letterhead estimate and simple invoice; BOQ in Excel; some registered at 18%; TDS 1% deducted by companies; RWA maintenance bills from society software.",
        "scale.small": "Registered contractor/sub-contractor on Tally/Busy: tax invoice per RA bill with measurement sheet attached; retention 5%; 194C 1-2%; e-way bills for material moved; GST TDS on small govt works.",
        "scale.medium": "Class-A/B registered PWD contractors and mid-size builders: full RA bill abstract + MB references + escalation statements; mobilisation/secured advances; e-invoice; RERA demand letters from CRM (Sell.Do / Salesforce / Farvision).",
        "scale.large": "EPC companies and large developers: ERP (SAP/Oracle/Farvision/RIB/Highrise) generating IPCs, QS-certified; multiple GSTINs per state site; separate advance receipt vouchers; JDA accounting; buyer statements and TDS reconciliation (26AS/AIS).",
        "scale.enterprise_listed": "Listed infra & real-estate majors: percentage-of-completion (Ind AS 115) revenue vs GST invoicing by milestone; NHAI HAM/EPC annuity bills; escrow (RERA 70%) and project SPVs; centralised AP/AR with e-invoice integration and vendor portal for sub-contractor bills.",
    },
    "role_variations": {
        "role.contractor": "Raises RA bills/IPCs to employer; receives net after deductions; pays GST on full taxable value; claims GST TDS credit and IT TDS.",
        "role.sub_contractor": "Bills main contractor (back-to-back terms), piece-rate or item-rate; retention and recoveries mirror the main contract; 18% works contract (exempt only if pure labour for single residential unit).",
        "role.service_provider": "Developer/promoter (as supplier of construction service to allottees), RWAs, architects, PMC and interior designers.",
        "role.landlord": "Landowner in JDA receives constructed area or revenue share; GST on development rights via RCM (verify).",
        "role.govt_supplier": "Govt contractor: registration class with PWD/CPWD; tender documents; GST TDS deductor is the department.",
        "role.pure_agent": "Developer collecting stamp duty, registration, utility deposits on buyer's behalf at actuals.",
        "role.broker": "Channel partner brokerage on unit sale (2-4%), 18% GST; 194H TDS.",
    },
    "state_variations": [
        stv("state.MH", "Stamp duty 5% + 1% metro cess (Mumbai, Pune, Thane, Nagpur, PMRDA areas) = 6%; 1% concession for women buyers; registration 1% capped ₹30,000. MahaRERA. PWD SSR (State Schedule of Rates) annual; mathadi (head-load) workers for loading/unloading at sites in many districts; co-op housing non-occupancy charges ≤10%; BOCW cess collected at building-permission stage by municipal bodies; redevelopment of societies with hardship compensation and rent.", ["SSR", "mathadi", "brass", "mukadam", "MahaRERA"], "verify"),
        stv("state.KA", "Stamp duty 5% + surcharge/cess (~5.6% effective) and registration fee (1%, revised upward 2025 — verify) on guidance value; K-RERA; KPWD SR; Bengaluru JDAs typically 35-45% landowner share; BBMP collects labour cess at plan approval.", ["guidance value", "khata", "mestri"], "verify"),
        stv("state.TN", "Stamp duty 7% + registration 2% (verify) on guideline value; TNRERA; TNPWD SoR; 'maistry' gangs paid weekly; composite value (UDS land + construction) agreements — separate sale deed for undivided share of land and construction agreement.", ["UDS", "maistry", "guideline value"], "verify"),
        stv("state.DL", "Stamp duty 6% men / 4% women / 5% joint + 1% registration; CPWD DSR and clause 10CC escalation standard; DDA/MCD works GST TDS.", ["DSR", "10CC", "circle rate"], "verify"),
        stv("state.HR", "Stamp duty 7% men / 5% women (urban; lower rural) — verify; EDC/IDC charged in Gurugram/Faridabad demand letters; HRERA (Gurugram & Panchkula benches); high-rise RWA maintenance often > ₹7,500.", ["EDC", "IDC", "circle rate"], "verify"),
        stv("state.UP", "Stamp duty 7% (1% rebate for women up to a value cap) + 1% registration; UP-RERA; Noida/Greater Noida authority dues on builder (land cost) disputes; 'thekedar' labour rates per sq ft common; UP PWD SOR.", ["thekedar", "theka", "lenter"], "verify"),
        stv("state.GJ", "Stamp duty 4.9% (incl. surcharge) + 1% registration (women exempt from registration fee — verify); GujRERA; R&B SOR; 'kadiya' (mason) labour per sq ft.", ["kadiya", "jantri"], "verify"),
        stv("state.RJ", "Stamp duty ~6% men / 5% women plus surcharges (verify); Rajasthan PWD BSR (Basic Schedule of Rates); RERA Rajasthan.", ["BSR", "theka"], "verify"),
        stv("state.WB", "Stamp duty 6% (≤ ₹1 cr urban) / 7% above + 1% registration; periodic rebates; WB-RERA (WBHIRA struck down by SC, 2021); 'rajmistri' masons.", ["rajmistri", "katha", "shotok"], "verify"),
        stv("state.TS", "Stamp duty + transfer duty + registration ≈ 7.5% (4% + 1.5% + 0.5% + others, verify); TS-RERA; Hyderabad HMDA; 'mestri' gangs; seigniorage charges deducted by I&CAD/R&B.", ["seigniorage", "mestri"], "verify"),
        stv("state.AP", "Stamp 5% + transfer 1.5% + registration 1% ≈ 7.5% (verify); AP-RERA; seigniorage on minor minerals recovered from contractor bills.", ["seigniorage", "mestri"], "verify"),
        stv("state.KL", "Stamp duty 8% + registration 2% (verify); KPWD adopts CPWD DSR-based Kerala DSR; 'maistri' daily wage system; K-RERA.", ["maistri", "cent"], "verify"),
        stv("state.PB", "Stamp duty 7% men / 5% women incl. social infrastructure cess (verify); Punjab PWD CSR (Common Schedule of Rates).", ["CSR", "theka", "mistri"], "verify"),
        stv("state.MP", "High combined stamp duty + municipal/janpad duty ~9.5-12.5% (verify); MP RERA; 'thekedar' system; MP PWD USOR.", ["USOR", "thekedar"], "verify"),
        stv("state.BR", "Stamp duty ~6.3% and registration ~2% (women concession) — verify; Bihar BSR; thekedar labour.", ["BSR", "thekedar"], "verify"),
        stv("state.OD", "Stamp duty 5% (4% women) + registration 2% — verify; ORERA.", ["thikadar"], "verify"),
        stv("state.JH", "Stamp duty 4% + registration 3% — verify.", ["thikedar"], "verify"),
        stv("state.CG", "Stamp duty ~5% + upkar; registration 4% (verify).", ["thekedar"], "verify"),
        stv("state.GA", "Slab-based stamp duty 3.5-6% depending on value — verify; Goa RERA.", [], "verify"),
        stv("state.AS", "Stamp duty ~6-8.25% — verify; special-category threshold (goods ₹20 L) matters for small material-supplying contractors (verify Assam opted ₹40 L).", [], "verify"),
        stv("state.JK", "Stamp duty 7% (women 3% — verify); J&K PWD SOR; BOCW cess deducted.", [], "verify"),
        stv("state.CH", "Stamp duty 6% (verify); CPWD DSR followed by UT engineering dept.", [], "verify"),
    ],
    "regional_terms": [
        term("theka", "hi_latn", CH("labour_rate_sqft")), term("thekedar", "hi_latn", CH("labour_rate_sqft")),
        term("kachha theka", "hi_latn", CH("labour_rate_sqft")), term("pakka theka", "hi_latn", CH("material_supply_by_contractor")),
        term("naap", "hi_latn", CH("piece_rate_item")), term("mojmap", "mr_latn", CH("piece_rate_item")),
        term("peshgi", "hi_latn", CH("labour_advance_peshgi")), term("kharchi", "hi_latn", CH("labour_advance_peshgi")),
        term("uchal", "mr_latn", CH("labour_advance_peshgi")), term("upad", "gu_latn", CH("labour_advance_peshgi")),
        term("lenter dhalai", "hi_latn", CH("piece_rate_item")), term("chinai", "hi_latn", CH("piece_rate_item")),
        term("palstar", "hi_latn", CH("piece_rate_item")), term("centring", "hi_latn", CH("shuttering_scaffolding")),
        term("malba", "hi_latn", CH("debris_removal")), term("rada", "mr_latn", CH("debris_removal")),
        term("labour cess", "en", CH("bocw_cess")), term("seigniorage", "te_latn", CH("royalty_deduction")),
        term("swamitva dhan", "mr_latn", CH("royalty_deduction")), term("anamat", "mr_latn", CH("retention_release")),
        term("zamanat", "hi_latn", "chg.security_deposit_deduction"), term("hapta", "mr_latn", CH("construction_linked_instalment")),
        term("kisht", "hi_latn", CH("construction_linked_instalment")), term("maistry kooli", "ta_latn", CH("labour_rate_sqft")),
        term("mestri", "te_latn", CH("labour_rate_sqft")), term("rajmistri", "bn_latn", CH("labour_rate_sqft")),
        term("kadiya", "gu_latn", CH("piece_rate_item")), term("mukadam", "mr_latn", CH("labour_rate_sqft")),
        term("corpus", "en", CH("ifms_maintenance_deposit")), term("PLC", "en", CH("plc")),
    ],
    "detection_signals": {
        "strong": ["RA bill", "running account", "measurement book", "MB no", "upto previous bill", "since previous", "tender premium", "% below", "clause 10CC",
                   "secured advance", "mobilisation advance", "retention", "labour cess", "BOCW", "GST TDS", "agreement value", "demand letter", "completion of slab",
                   "RERA", "PLC", "floor rise", "194IA", "per sq ft labour", "theka", "naap", "peshgi"],
        "medium": ["BOQ", "DSR", "SSR", "SOR", "extra item", "escalation", "carpet area", "car parking", "maintenance", "sinking fund", "per point", "shuttering", "centring",
                   "royalty", "withheld"],
        "weak": ["cum", "sqm", "rft", "lumpsum", "site", "work", "project"],
        "hsn_prefixes": ["9954", "995411", "995412", "995421", "995461", "9972", "9983", "9995"],
        "units": ["unit.cubic_metre", "unit.sq_metre", "unit.sq_foot", "unit.running_metre", "unit.running_foot", "unit.brass", "unit.metric_ton", "unit.thousand", "unit.month"],
        "negative": ["per bag cement only invoice without works", "HSN 2523", "e-way bill only (material supply)", "rent receipt", "hotel"],
    },
    "validation_rules": [
        rule(V, "ra_cumulative", "qty_cumulative = qty_upto_previous + qty_this_bill for every item (±0.001)", "error", "0.001 unit"),
        rule(V, "ra_amount", "amount_this_bill = qty_this_bill * boq_rate (±1 rupee); amount_cumulative = amount_upto_previous + amount_this_bill", "error", "₹1"),
        rule(V, "prev_matches_last", "this bill's 'upto previous' = previous RA bill's cumulative (item-wise and total)", "error"),
        rule(V, "ra_sequence", "RA bill numbers sequential per contract; only one 'Final'", "warn"),
        rule(V, "tender_premium_calc", "tender_premium = sor_value_this_bill * tender_pct/100 (±₹1); extras not double-premiumed", "warn"),
        rule(V, "retention_pct", "retention between 2.5% and 10% of gross work value; cumulative retention ≤ contract cap (often 5% of contract value)", "warn"),
        rule(V, "deviation_limit", "qty_cumulative ≤ boq_qty * (1 + deviation_limit) unless item flagged deviation/extra", "warn"),
        rule(V, "ma_recovery_complete", "cumulative MA recovery = MA paid by the time work done reaches 80% of contract value", "warn"),
        rule(V, "gst_tds_base", "GST TDS = 2% of taxable value (excl. GST) when recipient is govt-notified and contract > ₹2.5 L", "error"),
        rule(V, "bocw_1pct", "BOCW cess = 1% of gross value (±₹1) on govt bills", "warn"),
        rule(V, "it_tds_rate", "194C TDS = 1% (individual/HUF) or 2% (others) of value excl. GST shown separately", "warn"),
        rule(V, "measurement_product", "MB line quantity = nos x L x B x D (deductions for openings shown negative)", "warn"),
        rule(V, "re_rate_by_category", "Under-construction residential: GST 1% (affordable) or 5% (other); no ITC claimed; if 18%/12% seen check project category or ongoing-project option", "error"),
        rule(V, "re_stage_sum", "Σ stage_pct of demand schedule = 100; booking + agreement ≤ 30% (MH model) and booking ≤ 10% before agreement (RERA sec 13)", "warn"),
        rule(V, "re_tds_threshold", "If agreement_value ≥ ₹50 L, buyer TDS 1% expected on each instalment", "info"),
        rule(V, "rwa_7500", "If monthly maintenance per member > ₹7,500, GST 18% on full amount; if ≤ ₹7,500, no GST", "error"),
        rule(V, "carpet_conversion", "carpet_area_sqm * 10.7639 ≈ carpet_area_sqft (±0.5 sqft)", "warn"),
        rule(V, "pure_labour_exempt", "Labour-only invoice for single residential unit with GST charged → flag (exempt)", "info"),
        rule(V, "place_of_supply_site", "Place of supply = state of the site (immovable property); IGST on intra-site supplies is an error", "error"),
    ],
    "example_invoices": [ex1, ex2, ex3, ex4, ex5],
    "edge_cases": [
        "Government works contract rate post GST 2.0: older 12% concessional entries (roads, bridges, canals, water supply, govt schools/hospitals) reportedly moved to 18%; contracts signed earlier have change-in-law clauses for reimbursement — verify the entry used on each invoice.",
        "Transition contracts spanning 22 Sep 2025: rate applies by time of supply (invoice/payment date rules of sec 14) — RA bills issued after for work done before may get old rate if both invoice and payment earlier.",
        "Mobilisation advance: some departments do not allow GST on advance invoice; contractor pays GST on receipt anyway (receipt voucher) and adjusts against later RA bills.",
        "Retention and withheld amounts do not reduce taxable value; GST paid upfront on full RA bill value even though cash comes 2 years later.",
        "Negative escalation (steel price fall) — needs credit note within sec 34 time limit (30 Nov of next FY); otherwise recovery without GST adjustment.",
        "Free-issue material by client (cement/steel FOC) excluded from value; chargeable issue at issue rate included — check how RA bill shows it.",
        "Labour-only bill for one owner's house is exempt, but the same thekedar working for a builder's residential complex must charge 18% if registered.",
        "Developer receives final instalment after completion certificate — no GST on that part; demand letters before and after OC differ.",
        "Allottee cancels: GST on refunded instalments adjusted via credit note only if within time limit; forfeiture amount taxed 18% (verify).",
        "JDA: landowner's flats — GST on construction service to landowner payable on date of completion certificate; value = price of similar flats sold nearest date (verify).",
        "RWA bill of ₹7,800 including ₹500 sinking fund: whether sinking fund counts toward ₹7,500 test is disputed; conservative view counts it.",
        "Two flats owned by one member in the same society: ₹7,500 limit applied per flat/residential unit (CBIC clarification), not per member aggregate.",
        "Composite 'supply + installation' of lifts, modular kitchen, solar on a building may be works contract or composite goods supply depending on immovability — rate differs.",
        "Royalty deducted from contractor although the material came from a licensed quarry with e-TP — refund requires producing passes; track as recoverable.",
        "Old pre-GST contracts in arbitration still carry VAT/WCT and service-tax abatement computations.",
    ],
    "related_verticals": ["vert.cement_building_materials", "vert.steel_metals_scrap", "vert.hardware_paints_sanitary_tiles_plywood", "vert.mining_coal_minerals",
                          "vert.equipment_rental_hire", "vert.rent_leasing_property", "vert.government_supply_b2g", "vert.professional_services",
                          "vert.manpower_security_facility", "vert.solar_renewable_energy", "vert.furniture_home_furnishing"],
    "sources_to_verify": [
        "CBIC rate notifications for services effective 22 Sep 2025 (GST 2.0) — entries for works contracts to government and affordable housing",
        "Real-estate rate notification (1%/5% scheme, 1 Apr 2019) and any GST 2.0 amendments for commercial apartments",
        "CBIC circular on RWA ₹7,500 exemption (per member per month, per flat)",
        "CBIC circular on liquidated damages / cancellation charges (sec 7 'tolerating an act')",
        "BOCW Welfare Cess Act 1996 & Rules; state BOCW board notifications on collection at plan approval",
        "CPWD Works Manual & GCC clauses 10C, 10CA, 10CC; state PWD equivalents",
        "Income-tax Act 2025 section 393 TDS table entries for contractors (194C) and immovable property (194IA)",
        "State stamp duty & registration fee schedules (IGR portals of each state)",
        "State RERA rules on interest rate (SBI MCLR + 2%) and model agreement payment schedules",
        "State minor mineral concession rules — royalty rates per brass/cum/MT",
    ],
}

if __name__ == "__main__":
    sys.exit(write(data, V))
