import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[4] / "tools/generators/gen/agrifork")); from agrilib import *
V = "agro_processing"
def c(*a, **k): return ch(V, *a, **k)
def f(*a, **k): return fd(V, *a, **k)
F = lambda k: f"fld.{V}.{k}"
C = lambda k: f"chg.{V}.{k}"
PROC = ["role.manufacturer", "role.job_worker", "role.principal"]

header_fields = [
  f("mill_name", "Mill / factory name & type", "string", {"en": ["rice mill", "flour mill", "dal mill", "oil mill", "ginning factory", "sugar mill", "BLF"], "hi_latn": ["chawal mill", "aata chakki", "dal mill", "tel ghani", "ginning", "chini mill"], "mr_latn": ["giranee", "sakhar karkhana", "jinning"], "gu_latn": ["ghani", "jinning", "khand"], "te_latn": ["rice mill", "chakkera factory"], "ta_latn": ["arisi aalai", "sakkarai aalai", "chekku"], "kn_latn": ["akki girani", "sakkare karkhane"], "bn_latn": ["chal kol", "ghani", "chini kol"]}, required=True),
  f("fssai_licence", "FSSAI licence / registration no.", "code", ["FSSAI", "Lic. No."], validation="14-digit; mandatory on food sale bills (rice, atta, dal, oil, sugar, gur, spices)", examples=["10024021000123"]),
  f("apmc_licence", "APMC trader / processor licence no.", "code", ["mandi licence", "market licence", "trader licence", "kharidar licence"], validation="Needed for buying notified produce in market area"),
  f("cmr_agreement_no", "Custom milling agreement / allotment no.", "code", ["CMR agreement", "milling agreement", "allotment", "release order"], examples=["PUNGRAIN/KMS2025-26/LDH/0412"]),
  f("procuring_agency", "Procuring agency", "enum", ["FCI", "state agency", "civil supplies corporation", "NAFED", "CCI"], enum=["FCI", "state_civil_supplies", "state_marketing_federation", "NAFED", "NCCF", "CCI", "private"]),
  f("marketing_season", "Marketing / crushing / cotton season", "string", ["KMS", "RMS", "crushing season", "cotton season Oct–Sep"], examples=["KMS 2025-26", "SS 2025-26", "CS 2025-26"]),
  f("gate_pass_no", "Gate pass / inward slip no.", "code", ["gate pass", "inward no", "token"]),
  f("vehicle_no", "Truck / tractor no.", "code", ["truck no", "gaadi no", "trolley no"]),
  f("weighbridge_slip_no", "Weighbridge slip no.", "code", ["kanta parchi", "WB slip", "dharam kanta"], validation="Gross − tare = net on slip must match invoice"),
  f("cane_parchi_no", "Cane supply ticket (parchi / slip) no.", "code", {"en": ["cane slip", "supply ticket", "indent"], "hi_latn": ["parchi", "ganna parchi", "purchi"], "mr_latn": ["oos slip", "tod chitthi"]}),
  f("farmer_grower_code", "Farmer / grower / member code", "code", ["grower code", "sabhasad no", "society code", "khata no"]),
  f("cane_society", "Cane cooperative society / centre", "string", ["sahkari ganna samiti", "purchase centre", "kanta centre"]),
  f("gin_registration", "Ginning factory / CCI empanelment / press mark", "code", ["press mark", "gin mark", "CCI centre code", "BIS ginning certificate"]),
  f("hvi_report_no", "HVI test report no.", "code", ["HVI", "test report", "lab report"]),
  f("lot_no", "Lot / ACK / stack no.", "code", ["lot", "ACK", "stack", "heap"], validation="CMR rice is delivered in lots ('ACK'/acceptance notes) of fixed size per agency (verify size)"),
  f("job_work_challan_ref", "Job work challan ref (principal's material)", "code", ["challan", "JW challan", "ITC-04 ref"]),
  f("excise_pass_no", "Molasses movement pass / permit no.", "code", ["molasses pass", "permit", "excise pass", "MF-4"], validation="State excise permit for molasses movement (form names vary — verify)"),
  f("tea_board_reg", "Tea Board factory registration / BLF code", "code", ["Tea Board reg", "manufacturing licence", "BLF"]),
  f("cashew_kor_basis", "KOR basis declared in contract", "string", ["KOR", "outturn lbs/80kg", "nut count"], examples=["48 lbs / 80 kg bag, nut count 190/kg"]),
]

line_fields = [
  f("commodity", "Commodity", "string", {"en": ["commodity", "item"], "hi_latn": ["jins", "maal", "fasal"], "mr_latn": ["shetmal"], "pa_latn": ["jins"]}, required=True, examples=["paddy", "rice", "kapas", "lint", "wheat", "sugarcane", "molasses", "RCN", "green leaf"]),
  f("variety", "Variety / grade", "string", ["variety", "kism", "grade", "quality"], examples=["PR-126", "Pusa 1121", "Pusa 1509", "Shankar-6", "Co 0238", "W320", "Common A"]),
  f("gross_weight", "Gross weight", "quantity", {"en": ["gross", "gr wt", "loaded"], "hi_latn": ["kul vajan", "bharat"], "mr_latn": ["ekun vajan"]}, unit="unit.quintal"),
  f("tare_weight", "Tare weight (vehicle/bags)", "quantity", ["tare", "khali vajan", "bardana", "less bags"], unit="unit.quintal"),
  f("net_weight", "Net weight", "quantity", {"en": ["net", "net wt"], "hi_latn": ["safi vajan", "nett"], "mr_latn": ["nivval vajan"], "gu_latn": ["chokhkhu vajan"], "te_latn": ["nikaram baruvu"], "ta_latn": ["nikara edai"]}, unit="unit.quintal", required=True, validation="net = gross − tare − moisture/quality cut weight (±0.005 qtl)"),
  f("no_of_bags", "No. of bags", "quantity", ["bags", "bori", "katta", "nag"], unit="unit.bag"),
  f("bag_weight_kg", "Bag weight / packing size", "quantity", ["50 kg", "25 kg", "37.5 kg", "10 kg"], unit="unit.kilogram"),
  f("moisture_pct", "Moisture %", "percent", {"en": ["moisture", "MC", "nami"], "hi_latn": ["nami", "geelapan"], "pa_latn": ["nami"], "mr_latn": ["ola", "ardrata"], "te_latn": ["thema"], "ta_latn": ["eerappadham"]}, validation="Paddy FAQ ≤ 17%; rice ≤ 14%; kapas full price ≤ 8% (CCI) — verify"),
  f("foreign_matter_pct", "Foreign matter / refraction %", "percent", ["FM", "refraction", "kachra", "mitti", "trash"]),
  f("damaged_discoloured_pct", "Damaged / discoloured / sprouted %", "percent", ["DD", "damaged", "discoloured", "kala dana"]),
  f("broken_pct", "Broken %", "percent", ["brokens", "tukda", "kanki", "nuka"], validation="CMR raw rice broken ≤ 25% (verify current spec)"),
  f("out_turn_ratio_pct", "Out-turn ratio (OTR) %", "percent", ["OTR", "out turn", "recovery", "utaar"], validation="FCI norm raw rice 67%, parboiled 68% (verify)"),
  f("rice_due_qty", "Rice due (CMR) qty", "quantity", ["rice due", "CMR due"], unit="unit.quintal", validation="= paddy_net × OTR/100"),
  f("ginning_outturn_pct", "Ginning out-turn (GOT) %", "percent", ["GOT", "lint %", "rui utaar", "utara"], validation="Typically 32–38% lint on kapas"),
  f("lint_qty_kg", "Lint quantity", "quantity", ["lint", "rui", "pañji"], unit="unit.kilogram"),
  f("no_of_bales", "No. of bales", "quantity", ["bales", "gaanth", "gathan", "gatha"], unit="unit.bale"),
  f("bale_weight_kg", "Bale net weight", "quantity", ["bale wt", "170 kg"], unit="unit.kilogram", validation="Standard 170 kg lint per bale (±5 kg)"),
  f("candy_qty", "Quantity in candies", "quantity", ["candy", "khandi"], unit="unit.candy", validation="candy = lint_kg / 355.6"),
  f("staple_length_mm", "Staple length (2.5% SL)", "number", ["staple", "length", "mm"], examples=["29", "30.5"]),
  f("micronaire", "Micronaire", "number", ["mic", "micronaire"], examples=["3.8", "4.2"]),
  f("trash_pct", "Trash %", "percent", ["trash", "kachra"]),
  f("cottonseed_qty", "Cottonseed (binola/sarki) qty", "quantity", ["binola", "kapasiya", "sarki", "cotton seed"], unit="unit.quintal"),
  f("cane_qty_t", "Cane quantity", "quantity", ["cane wt", "ganna vajan", "oos vajan"], unit="unit.metric_ton"),
  f("cane_variety_class", "Cane variety class (early / general / rejected)", "enum", ["early", "agaiti", "general", "samanya", "rejected"], enum=["early", "general", "rejected"]),
  f("sugar_recovery_pct", "Sugar recovery % (basis for FRP)", "percent", ["recovery", "utara", "ups"], validation="FRP base recovery 10.25%; premium per 0.1% above (verify for season)"),
  f("frp_sap_rate", "Cane rate (FRP / SAP)", "money", ["FRP", "SAP", "cane rate", "ganna mulya", "oos dar"]),
  f("kor_lbs", "Cashew kernel out-turn (KOR) lbs per 80 kg", "number", ["KOR", "outturn", "lbs"], examples=["46", "48", "52"]),
  f("nut_count_per_kg", "Nut count per kg", "number", ["nut count", "count"], examples=["180", "200"]),
  f("kernel_grade", "Cashew kernel grade", "enum", ["W180", "W240", "W320", "W450", "SW", "S", "B", "LWP", "SWP", "BB"], enum=["W180", "W210", "W240", "W320", "W450", "SW320", "S", "B", "LWP", "SWP", "BB", "DW"]),
  f("fine_leaf_count_pct", "Tea green leaf fine-leaf count %", "percent", ["FLC", "fine leaf", "2 leaves and a bud"], validation="Leaf price slabs keyed to FLC"),
  f("oil_recovery_pct", "Oil recovery %", "percent", ["oil %", "tel utara", "recovery"]),
  f("cake_qty", "Oil cake (khal/pend) qty", "quantity", ["khal", "khali", "pend", "punnakku", "oil cake", "DOC"], unit="unit.quintal"),
  f("job_qty_kg", "Job-work quantity (customer's material)", "quantity", ["pisai qty", "grinding kg", "crushing kg"], unit="unit.kilogram"),
  f("job_rate", "Job / conversion rate", "money", ["pisai", "pilai", "milling rate", "conversion"]),
  f("rate", "Rate per unit (qtl / candy / kg / t)", "money", ["rate", "bhav", "dar"], required=True),
  f("hsn", "HSN / SAC", "code", ["HSN"], required=True, examples=["1006", "1101", "1201", "5201", "1701", "1703", "0801", "0902", "9988"]),
  f("gst_rate", "GST rate %", "percent", ["GST %"], enum=["0", "5", "18"]),
  f("taxable_value", "Taxable value", "money", ["taxable", "amount"], required=True),
  f("pre_packaged_labelled", "Pre-packaged & labelled (≤ 25 kg)?", "boolean", ["branded", "packed", "LM declaration"], validation="Cereals/atta/dal/rice: true → 5%, false (loose or > 25 kg bag) → nil (verify GST 2.0)"),
]

charges = [
  c("raw_material_value", "Raw produce value (paddy / kapas / cane / oilseed / RCN / leaf)", "base_value", "Purchase value of agricultural raw material from farmer, arhatiya or agency.", {"en": ["amount", "value", "purchase"], "hi_latn": ["rakam", "maal ki keemat", "kharid"], "pa_latn": ["raqam"], "mr_latn": ["rakkam", "kharedi"], "gu_latn": ["rakam"], "te_latn": ["motham", "konugolu"], "ta_latn": ["thogai", "kolmudal"], "kn_latn": ["motta", "kharidi"], "bn_latn": ["dam", "kena"]}, ["amount", "net qtl", "rate"], ["calc.per_weight"], "net_weight_qtl * rate_per_qtl", "follows_principal", basis=F("net_weight"), tnotes="Unprocessed paddy/wheat/cane/green leaf exempt; raw cotton & raw cashew 5% under RCM when bought from agriculturist.", conf="statutory", roles=["role.manufacturer", "role.trader_stockist"], ledger="Purchases", side="dr"),
  c("custom_milling_charge", "Custom milling charges (CMR) payable by agency", "charge", "Milling charge per quintal of paddy paid by FCI/state agency to miller for converting govt paddy into rice.", {"en": ["milling charges", "CMR charges", "custom milling"], "hi_latn": ["milling kharcha", "kutai"], "pa_latn": ["milling"], "te_latn": ["milling chaarjilu"], "or_latn": ["milling charge"], "bn_latn": ["bhanga khoroch"]}, ["milling charges", "custom milling", "cmr"], ["calc.per_weight"], "paddy_qtl * rate (raw vs parboiled rate differs)", "exempt", co=[F("cmr_agreement_no"), F("out_turn_ratio_pct")], rng={"INR_per_qtl_paddy": [10, 50]}, hsn="9988", conf="verify", tnotes="Composite supply of milling to Govt for PDS exempt if goods value ≤ 25% (CBIC circular on paddy milling — verify); otherwise job work rate. States pay additional milling incentives.", roles=["role.job_worker"], ledger="Milling income", side="cr"),
  c("job_grinding_charge", "Grinding / pisai charge (atta chakki, masala chakki)", "charge", "Per kg charge for grinding customer's own wheat, bajra, jowar, rice, besan or spices.", {"en": ["grinding", "pisai", "milling charge"], "hi": ["पिसाई"], "hi_latn": ["pisai", "pisaai", "pisayi", "chakki kharcha"], "pa_latn": ["pisai"], "mr_latn": ["dalan", "dalnavalan", "girni"], "gu_latn": ["dalamani", "ghantu"], "te_latn": ["pindi pattu", "visurudu"], "ta_latn": ["arappu kooli", "maavu arappu"], "kn_latn": ["hittu beesuvudu", "girani kooli"], "bn_latn": ["peshai", "bhangano"]}, ["pisai", "grinding", "per kg"], ["calc.per_weight", "calc.minimum_charge"], "kg * rate_per_kg (min ₹10–20)", "own_rate", rng={"INR_per_kg": [2, 8]}, rate=5, hsn="9988", conf="verify", tnotes="Job work on food products 5% (verify applicability when customer is unregistered); most chakkis below threshold → no GST.", scales=["scale.nano", "scale.micro"], roles=["role.job_worker"]),
  c("dal_milling_charge", "Dal milling / dehulling job charge", "charge", "Per quintal for dehusking and splitting customer's pulses.", {"en": ["dal milling", "dehulling", "splitting"], "hi_latn": ["dal dalai", "dalai"], "mr_latn": ["dal girni"], "gu_latn": ["dal paadvi"], "te_latn": ["pappu aadinchu"]}, ["dal milling", "dalai", "dehulling"], ["calc.per_weight"], "qtl * rate", "own_rate", rate=5, hsn="9988", conf="verify", roles=["role.job_worker"]),
  c("oil_crushing_charge", "Oil crushing / pilai charge (ghani, expeller)", "charge", "Per kg/qtl charge for crushing customer's mustard, groundnut, sesame, coconut copra.", {"en": ["crushing", "expelling", "ghani charge"], "hi_latn": ["pilai", "perai", "ghani kharcha", "kolhu"], "pa_latn": ["perai"], "mr_latn": ["ghana", "telghani"], "gu_latn": ["pilaman", "ghani"], "te_latn": ["gaanuga", "aadinchu"], "ta_latn": ["chekku aatuthal", "aattu kooli"], "kn_latn": ["gaana", "ganige"], "bn_latn": ["ghani", "tel bhangano"]}, ["crushing", "pilai", "ghani", "expeller"], ["calc.per_weight"], "kg_seed * rate", "own_rate", rng={"INR_per_kg_seed": [6, 20]}, rate=5, hsn="9988", conf="verify", roles=["role.job_worker"]),
  c("ginning_pressing_charge", "Ginning & pressing charge", "charge", "Job charge per bale (or per qtl kapas) for ginning principal's kapas and pressing lint into 170 kg bales (CCI / trader as principal).", {"en": ["ginning charges", "pressing charges", "G&P"], "hi_latn": ["ginning kharcha", "pressing", "gathan bandhai"], "mr_latn": ["jinning-pressing"], "gu_latn": ["jinning bhadu", "pressing"], "te_latn": ["ginning chaarjilu"]}, ["ginning", "pressing", "per bale"], ["calc.per_unit", "calc.per_weight"], "bales * rate_per_bale  |  kapas_qtl * rate", "own_rate", rng={"INR_per_bale": [900, 1800]}, rate=5, hsn="9988", conf="verify", tnotes="Job work on textiles (raw cotton) 5%; ginner keeps nothing — lint & seed belong to principal.", roles=["role.job_worker"]),
  c("spice_processing_charge", "Spice cleaning / sorting / steam sterilisation charge", "charge", "Per kg/qtl job charge for cleaning, grading, polishing turmeric, sorting chilli, sterilising spices.", {"en": ["cleaning", "sortex", "polishing", "sterilisation"], "hi_latn": ["safai", "chhanai", "polish"], "te_latn": ["shubhram", "polish"], "ta_latn": ["suththam", "polish"]}, ["cleaning", "sortex", "polish", "sterilisation"], ["calc.per_weight"], "qtl * rate", "own_rate", rate=5, hsn="9988", conf="verify", roles=["role.job_worker"]),
  c("parboiling_charge", "Parboiling / drying charge", "charge", "Per qtl for soaking, steaming and drying paddy (ukhda/usna) or drying wet paddy in dryer.", {"en": ["parboiling", "drying", "dryer charges"], "hi_latn": ["usna", "ubala", "sukhai"], "bn_latn": ["siddho", "shukano"], "or_latn": ["usuna"], "te_latn": ["uppudu biyyam", "aarabettu"], "ta_latn": ["puzhungal"]}, ["parboil", "usna", "dryer", "drying"], ["calc.per_weight"], "qtl * rate", "follows_principal", rng={"INR_per_qtl": [40, 120]}, conf="verify"),
  c("sortex_polishing_charge", "Sortex / colour sorting / silky polishing charge", "charge", "Per qtl charge for colour sorting and polishing rice (job or recovered from buyer).", {"en": ["sortex", "colour sorter", "silky polish", "double polish"], "hi_latn": ["sortex", "polish"]}, ["sortex", "polish", "colour sort"], ["calc.per_weight"], "qtl * rate", "follows_principal", conf="common_practice"),
  c("cleaning_grading_charge", "Pre-cleaning / grading charge", "charge", "Destoning, grading, sieving before milling (often deducted from customer at chakki).", {"en": ["cleaning", "grading"], "hi_latn": ["safai", "chalai", "binai"], "mr_latn": ["saafsafai", "chalni"], "gu_latn": ["saaf", "chaarni"]}, ["cleaning", "safai", "grading"], ["calc.per_weight", "calc.flat"], "kg * rate", "follows_principal", scales=["scale.nano", "scale.micro", "scale.small"]),
  c("cane_price", "Cane price (FRP / SAP)", "base_value", "Sugarcane price paid to grower per quintal/tonne: Centre's FRP linked to recovery, or State Advised Price (UP, Punjab, Haryana, Uttarakhand, etc.).", {"en": ["FRP", "SAP", "cane price", "cane value"], "hi_latn": ["ganna mulya", "ganne ka bhav", "ganna bhugtan"], "pa_latn": ["ganne da bhaa"], "mr_latn": ["oos dar", "FRP", "oos bil"], "gu_latn": ["sherdi bhav"], "ta_latn": ["karumbu vilai"], "te_latn": ["cheruku dhara"], "kn_latn": ["kabbu bele"]}, ["frp", "sap", "cane price", "ganna"], ["calc.per_weight", "calc.formula"], "FRP = base_frp + premium_per_0.1pct * max(0,(recovery-10.25)/0.1) (minus reduction below 10.25%, floor at 9.5%); value = cane_t * rate", "exempt", rng={"FRP_2025_26_INR_per_qtl_at_10_25pct": [355, 355]}, hsn="1212", conf="verify", tnotes="Sugarcane exempt. FRP 2025-26 ₹355/qtl at 10.25% recovery, premium ₹3.46/qtl per 0.1% (verify; 2026-27 notification may apply).", roles=["role.manufacturer", "role.cooperative_society"]),
  c("harvest_transport_deduction", "Harvesting & transport (H&T / tod-vahatuk) deduction", "deduction", "Mill-arranged harvesting gangs and transport recovered from cane price per tonne (Maharashtra/Karnataka model).", {"en": ["H&T", "harvesting and transport", "HT charges"], "hi_latn": ["katai dhulai"], "mr_latn": ["tod vahatuk", "todni vahtuk", "tod-vah"], "kn_latn": ["kataavu saagane"], "gu_latn": ["katai bhadu"]}, ["h&t", "harvesting", "transport", "tod vahatuk"], ["calc.per_weight"], "cane_t * ht_rate_per_t (distance slab)", "not_applicable", False, rng={"INR_per_t": [600, 1100]}, conf="regional_practice", tnotes="Mill acts on farmer's behalf; H&T contractor payments may attract TDS 194C (393 in 2025 Act).", states=["state.MH", "state.KA", "state.GJ", "state.TN", "state.AP", "state.TS"]),
  c("cane_society_commission", "Cane society commission (paid by mill)", "charge", "Per quintal commission mill pays to cane cooperative society/council (UP, Uttarakhand, Bihar model).", {"en": ["society commission", "cane commission"], "hi_latn": ["samiti kamishan", "ganna samiti ansh"]}, ["society commission", "samiti"], ["calc.per_weight"], "cane_qtl * rate", "not_applicable", False, conf="verify", tnotes="Not deducted from grower; mill expense. Rate fixed by state (verify).", states=["state.UP", "state.UK", "state.BR"]),
  c("crop_loan_recovery", "Crop loan / advance recovery", "deduction", "Bank/society crop loan, seed-fertiliser advance or mill advance recovered from cane/produce payment under tie-up.", {"en": ["loan recovery", "advance recovery", "society dues"], "hi_latn": ["karz katauti", "rin vasooli", "samiti katauti"], "mr_latn": ["karj vasuli", "society kapat"], "te_latn": ["runam vasooli"], "kn_latn": ["saala vasuli"], "pa_latn": ["karza katauti"]}, ["loan recovery", "advance", "katauti", "kapat"], ["calc.actuals"], "as per lien schedule", "not_applicable", False, conf="common_practice"),
  c("share_capital_deduction", "Cooperative share / deposit deduction", "deduction", "Cooperative sugar factory / dairy deducts share money or deposit per tonne.", {"en": ["share deduction", "deposit", "share money"], "mr_latn": ["shares kapat", "theva"], "gu_latn": ["shair"]}, ["share", "deposit", "theva"], ["calc.per_weight", "calc.flat"], "cane_t * rate_per_t", "outside_scope", False, conf="regional_practice", roles=["role.cooperative_society"]),
  c("cane_development_deduction", "Cane development / other statutory deductions", "deduction", "Per tonne deductions for cane development fund, CM relief fund, Gopinath Munde sugarcane workers fund (Maharashtra levy) etc.", {"en": ["cane development", "relief fund", "welfare fund"], "mr_latn": ["oos vikas", "kamgar kalyan nidhi"]}, ["development fund", "relief fund", "welfare"], ["calc.per_weight"], "cane_t * rate", "not_applicable", False, conf="verify", tnotes="Some levies are borne by mill, not farmer — verify each.", states=["state.MH", "state.KA"]),
  c("late_cane_payment_interest", "Interest on delayed cane payment", "charge", "Cane price payable within 14 days of delivery; interest (15% p.a. under Sugarcane Control Order) for delay.", {"en": ["interest on delay", "late payment interest"], "hi_latn": ["vilamb byaj", "deri ka byaj"], "mr_latn": ["vilamb vyaj"]}, ["delayed payment", "interest", "14 days"], ["calc.formula"], "unpaid * 15%/365 * days_delayed", "not_applicable", False, conf="verify", tnotes="Statutory compensation to farmer; not a supply by mill."),
  c("moisture_cut", "Moisture cut / dryage", "deduction", "Weight or price reduction when moisture exceeds norm (paddy 17%, kapas 8%, maize 14% etc.).", {"en": ["moisture cut", "dryage", "moisture deduction"], "hi": ["नमी कटौती"], "hi_latn": ["nami katauti", "nami kat", "sukhaai kat", "geela kat"], "pa_latn": ["nami katt"], "mr_latn": ["ola ghat", "ardrata kapat"], "gu_latn": ["bhej kapat"], "te_latn": ["thema tarugu"], "ta_latn": ["eerappadham kazhivu"], "kn_latn": ["thevaamsha kadita"], "bn_latn": ["bhija bad"]}, ["moisture", "nami", "dryage", "cut"], ["calc.percent_of_base", "calc.per_weight", "calc.slab"], "weight_cut = net * (moisture - norm)/100 (paddy) | price_cut = rate * 1% * (moisture-8) (kapas, CCI style)", "follows_principal", co=[F("moisture_pct")], rng={"pct_cut": [0, 6]}, conf="verify", tnotes="Reduces purchase value.", edge=["Some buyers deduct 1 kg/qtl per 1% even inside norm — check against agency spec"]),
  c("refraction_cut", "Foreign matter / refraction / kachra cut", "deduction", "Deduction for dust, stones, immature grains, trash.", {"en": ["refraction", "foreign matter", "FM cut", "trash"], "hi_latn": ["kachra", "mitti kat", "dhool kat"], "mr_latn": ["kachra", "mati ghat"], "gu_latn": ["kachro"], "te_latn": ["chetta"], "ta_latn": ["kuppai"]}, ["refraction", "kachra", "foreign matter", "trash"], ["calc.percent_of_base", "calc.per_weight"], "net * (fm - fm_norm)/100", "follows_principal", co=[F("foreign_matter_pct")]),
  c("quality_cut", "Damaged / discoloured / broken / low-grade cut", "deduction", "Value cut for damaged, discoloured, sprouted grains or excess brokens; CMR rejection penalties.", {"en": ["quality cut", "DD cut", "broken cut", "value cut"], "hi_latn": ["daag kat", "kala dana kat", "tukda kat"], "pa_latn": ["katt"]}, ["damaged", "discoloured", "quality cut", "value cut"], ["calc.slab", "calc.percent_of_base"], "as per agency value-cut slabs", "follows_principal", conf="verify"),
  c("otr_shortfall_recovery", "Out-turn shortfall recovery (CMR)", "deduction", "Agency recovers value of rice short of OTR (e.g. 67%) at economic cost / penalty rate from miller.", {"en": ["shortage recovery", "OTR shortfall", "short delivery"], "hi_latn": ["kami vasooli", "chawal kami"]}, ["shortfall", "short delivery", "otr"], ["calc.per_weight"], "(rice_due - rice_delivered) * recovery_rate", "not_applicable", False, conf="verify", tnotes="Recovery of value of govt-owned rice; may be treated as consideration for goods supplied by miller — verify."),
  c("gunny_charges", "Gunny / bag charges (bardana)", "charge", "New/used jute or PP bags supplied with rice/atta/dal; or usage charges for miller's own used gunnies in CMR.", {"en": ["gunny", "bags", "bardana", "packing"], "hi_latn": ["bardana", "bori", "boriya", "katta"], "pa_latn": ["bardana", "bori"], "mr_latn": ["baradan", "goni"], "gu_latn": ["bardan", "kothla"], "te_latn": ["gonela sanchulu", "basta"], "ta_latn": ["gonipai", "chakku"], "kn_latn": ["gooni chila"], "bn_latn": ["bosta", "chot"]}, ["gunny", "bardana", "bags", "katta"], ["calc.per_unit"], "bags * rate_per_bag", "follows_principal", rng={"INR_per_bag": [12, 60]}, conf="common_practice", tnotes="When packing material is supplied with the goods, it takes the goods' rate. Separately sold jute bags 5%, HDPE/PP bags 18%."),
  c("frk_blending_cost", "Fortified rice kernel (FRK) blending cost", "reimbursement", "FRK blended at ~1:100 in CMR rice; cost of FRK and blending reimbursed to miller by GoI/agency (verify mechanism).", {"en": ["FRK", "fortified rice", "fortification"], "hi_latn": ["fortified chawal"]}, ["frk", "fortified", "blending"], ["calc.per_weight"], "rice_qtl * 1% * frk_rate + blending_charge", "follows_principal", conf="verify", tnotes="FRK itself taxable (5% — verify); reimbursement treatment depends on agreement."),
  c("rice_transport_to_depot", "Transport of rice to FCI depot / paddy from mandi", "charge", "Transport cost reimbursed per qtl by slab of distance for CMR (mandi → mill, mill → depot).", {"en": ["transport", "cartage", "freight"], "hi_latn": ["dhulai", "bhada", "gaadi bhada"], "pa_latn": ["dhoi", "bhada"], "te_latn": ["ravana", "kiraya"], "or_latn": ["paribahan"]}, ["transport", "dhulai", "cartage", "freight"], ["calc.per_weight", "calc.slab"], "qtl * rate(distance slab)", "follows_principal", conf="verify", tnotes="Composite with milling service to Govt; separately invoiced GTA → GTA rules."),
  c("storage_custody_charge", "Storage / custody of govt paddy", "charge", "Custody & maintenance of agency paddy stored at mill (some states pay per qtl per month).", {"en": ["storage", "custody", "godown"], "hi_latn": ["bhandaran", "godam kiraya"]}, ["storage", "custody", "godown"], ["calc.per_time", "calc.per_weight"], "qtl * months * rate", "exempt", conf="verify", tnotes="Storage/warehousing of rice/paddy exempt (agri produce storage)."),
  c("bran_value", "Rice bran / wheat bran (chokar) value", "base_value", "By-product sold to solvent plants or cattle-feed buyers.", {"en": ["bran", "rice bran", "wheat bran", "DORB"], "hi_latn": ["chokar", "bhusi", "kunda", "polish"], "pa_latn": ["chokar", "phuk"], "mr_latn": ["konda", "bhusa"], "gu_latn": ["thulu", "bhusu"], "te_latn": ["thavudu"], "ta_latn": ["thavidu"], "kn_latn": ["thavudu"], "bn_latn": ["kuro", "bhushi"]}, ["bran", "chokar", "thavidu", "kunda"], ["calc.per_weight"], "qtl * rate", "own_rate", rate=5, hsn="2302", conf="verify", tnotes="Rice bran & de-oiled rice bran 5%; wheat bran exempt (cattle feed) — verify."),
  c("husk_value", "Husk / bhusi value", "base_value", "Rice husk sold as boiler fuel; pulse husk (chuni/chilka) as cattle feed.", {"en": ["husk", "rice husk", "chuni", "chilka"], "hi_latn": ["bhoosi", "bhusi", "chhilka", "chuni"], "pa_latn": ["phakk"], "te_latn": ["pottu", "oka"], "ta_latn": ["umi"], "kn_latn": ["hottu"], "bn_latn": ["tush"]}, ["husk", "bhusi", "chhilka", "chuni"], ["calc.per_weight", "calc.per_trip"], "qtl * rate | per truck", "exempt", hsn="1213/2302", conf="verify", tnotes="Cereal husks unprepared and pulse husk (cattle feed) exempt — verify."),
  c("broken_rice_value", "Broken rice (kanki / nuka) value", "base_value", "Brokens sold to ethanol/feed/idli-flour buyers.", {"en": ["broken rice", "brokens", "kanki"], "hi_latn": ["kanki", "tukda chawal", "khanda"], "bn_latn": ["khud"], "te_latn": ["nooka"], "ta_latn": ["noi arisi"], "or_latn": ["khuda"]}, ["broken", "kanki", "khanda", "nuka"], ["calc.per_weight"], "qtl * rate", "exempt", hsn="1006 40", conf="verify", tnotes="Unbranded broken rice exempt; pre-packaged labelled 5%."),
  c("oil_cake_value", "Oil cake / khal / de-oiled cake value", "base_value", "By-product of oil milling sold for cattle feed or fertiliser.", {"en": ["oil cake", "DOC", "khal", "cake"], "hi_latn": ["khal", "khali", "khali gola"], "pa_latn": ["khal"], "mr_latn": ["pend"], "gu_latn": ["khol"], "te_latn": ["chekka", "pinnakku"], "ta_latn": ["punnakku"], "kn_latn": ["hindi"], "bn_latn": ["khol"]}, ["khal", "oil cake", "doc", "pend", "punnakku"], ["calc.per_weight"], "qtl * rate", "exempt", hsn="2306", conf="verify", tnotes="Oil cake for cattle feed exempt (other than rice bran DOC, 5%); cake sold as manure/industrial — verify."),
  c("cottonseed_value", "Cottonseed (binola / kapasiya / sarki) value", "base_value", "Ginning by-product sold to oil mills/cattle feed.", {"en": ["cotton seed", "cottonseed", "binola"], "hi_latn": ["binola", "binaula", "banola"], "pa_latn": ["vadeve", "binola"], "mr_latn": ["sarki", "sarki dhep"], "gu_latn": ["kapasiya"], "te_latn": ["patthi ginjalu"], "ta_latn": ["paruthi kottai"], "kn_latn": ["hatti beeja"]}, ["binola", "kapasiya", "sarki", "cotton seed"], ["calc.per_weight"], "qtl * rate", "own_rate", rate=5, hsn="1207 29", conf="verify", tnotes="Cottonseed (not for sowing) 5% — verify; cottonseed oil cake exempt."),
  c("lint_value", "Lint / cotton bale value (per candy)", "base_value", "Ginned cotton sold per candy (355.6 kg) in bales of ~170 kg.", {"en": ["lint", "bales", "per candy", "cotton bales"], "hi_latn": ["rui", "gaanth", "khandi"], "mr_latn": ["rui", "gathan", "khandi"], "gu_latn": ["ru", "gaansdi", "khandi"], "te_latn": ["dhoodi", "bale"], "ta_latn": ["panju", "pothi"]}, ["candy", "lint", "bale", "rui", "khandi"], ["calc.per_weight"], "lint_kg / 355.6 * rate_per_candy", "own_rate", rate=5, hsn="5201", conf="statutory", co=[F("candy_qty"), F("no_of_bales")]),
  c("cotton_trash_moisture_deduction", "Kapas trash / moisture price deduction (CCI norm)", "deduction", "CCI/trader reduces kapas price 1% per 1% moisture above 8% (up to 12%); trash and colour discounts.", {"en": ["moisture deduction", "trash deduction"], "hi_latn": ["nami kat"], "mr_latn": ["ola kapat"], "gu_latn": ["bhej kapat"], "te_latn": ["thema kotha"]}, ["moisture", "trash", "deduction"], ["calc.percent_of_base", "calc.slab"], "rate * (moisture - 8)% for 8 < m ≤ 12", "follows_principal", conf="verify"),
  c("hvi_testing_charge", "HVI testing charge per bale/lot", "charge", "High Volume Instrument test charges recovered from buyer or seller.", {"en": ["HVI", "testing charges", "lab charges"], "hi_latn": ["jaanch kharcha"]}, ["hvi", "testing"], ["calc.per_unit"], "bales_tested * rate", "own_rate", rate=18, hsn="9983", conf="verify"),
  c("bale_packing_material", "Bale packing (hoops, wrapping cloth)", "charge", "Steel hoops/strapping and cotton/HDPE wrapping per bale.", {"en": ["bale packing", "hoops", "patti", "wrapping"], "hi_latn": ["patti", "baardana"], "gu_latn": ["patta"]}, ["hoops", "packing", "wrapping"], ["calc.per_unit"], "bales * rate", "follows_principal", conf="common_practice"),
  c("dalali_per_candy", "Cotton / rice broker dalali (per candy / per bag)", "charge", "Brokerage per candy/bale or per bag paid to sauda broker by seller and/or buyer.", {"en": ["brokerage", "dalali", "broker"], "hi_latn": ["dalali", "dalaali", "aadhat"], "gu_latn": ["dalali"], "mr_latn": ["dalali"], "te_latn": ["dalali", "commission"]}, ["dalali", "brokerage", "per candy"], ["calc.per_unit", "calc.percent_of_base"], "candies * rate | value * pct", "own_rate", rate=18, hsn="9961", conf="verify", tnotes="Broker's own invoice at 18%; agri produce commission agent exemption covers only unprocessed agri produce — lint is processed (verify)."),
  c("market_fee_on_purchase", "Market fee / mandi shulk on processor's purchase", "tax", "APMC market fee paid by processor/buyer on purchase of notified produce (paddy, kapas, oilseeds, pulses).", {"en": ["market fee", "mandi fee", "market cess"], "hi_latn": ["mandi shulk", "mandi fee", "bazar fee"], "pa_latn": ["market fee", "mandi fee"], "mr_latn": ["bazar shulk", "seas"], "gu_latn": ["bazar fee", "seas"], "te_latn": ["market fee", "sunkam"], "ta_latn": ["sandhai kattanam"], "kn_latn": ["marukatte shulka"]}, ["market fee", "mandi fee", "shulk", "cess"], ["calc.percent_of_base"], "purchase_value * fee_pct", "non_gst", False, rng={"pct": [0.25, 3]}, conf="verify", tnotes="State levy under APMC Acts (tax.state.mandi_fee); not part of GST value of purchase. Rate per state (PB 3%, HR ~2%, UP ~1–2%, MP ~1–1.5%, MH ~1–1.05%, GJ per APMC — verify).", co=[F("apmc_licence")]),
  c("rural_development_fee", "Rural development fee / infra cess on purchase", "tax", "Punjab RDF, Haryana HRDF, Rajasthan krishak kalyan fee etc. paid on purchase of notified produce.", {"en": ["RDF", "rural development fee", "HRDF", "infrastructure cess", "krishak kalyan fee"], "hi_latn": ["gramin vikas shulk", "krishak kalyan shulk"], "pa_latn": ["dehati vikas fund"]}, ["rdf", "rural development", "krishak kalyan", "hrdf"], ["calc.percent_of_base"], "purchase_value * rdf_pct", "non_gst", False, conf="verify", tnotes="tax.state.rural_development_fee; PB RDF up to 3% (Centre caps reimbursement on central procurement — verify).", states=["state.PB", "state.HR", "state.RJ", "state.MP"]),
  c("rcm_gst_on_purchase", "GST under reverse charge on raw cotton / raw cashew / tobacco leaf from agriculturist", "tax", "Processor buying raw cotton (kapas) or cashew in shell from agriculturist pays GST under RCM and issues self-invoice + payment voucher.", {"en": ["RCM", "reverse charge", "self invoice"], "hi_latn": ["reverse charge"], "gu_latn": ["RCM"]}, ["rcm", "reverse charge", "self invoice"], ["calc.percent_of_base"], "purchase_taxable_value * 5%", "rcm", False, rate=5, conf="verify", tnotes="Notified RCM list (raw cotton, cashew not shelled/peeled, tobacco leaves, etc. — verify). ITC available to processor."),
  c("green_leaf_price", "Tea green leaf price (bought leaf)", "base_value", "Price per kg of green leaf from small tea growers, linked to quality (FLC) and Tea Board price-sharing formula.", {"en": ["green leaf price", "GL rate", "leaf price"], "as_latn": ["kesa paat"], "bn_latn": ["kancha pata", "pata dam"], "ta_latn": ["pachai ilai vilai"]}, ["green leaf", "gl", "leaf price"], ["calc.per_weight", "calc.slab"], "kg_net * rate(FLC slab)", "exempt", hsn="0902", conf="verify", tnotes="Green tea leaf exempt; made tea 5%. Price-sharing formula share % — verify."),
  c("leaf_water_deduction", "Surface water / wet leaf deduction", "deduction", "Weight cut (e.g. 5–10%) for rain-wet leaf; bad leaf rejection.", {"en": ["water deduction", "wet leaf", "rejection"], "bn_latn": ["bhija pata kat"], "as_latn": ["pani kat"]}, ["water", "wet leaf", "rejection"], ["calc.percent_of_base"], "gross_kg * deduction_pct", "follows_principal", conf="regional_practice", states=["state.AS", "state.WB", "state.TN", "state.KL", "state.KA"]),
  c("leaf_agent_commission", "Leaf agent / collector commission", "charge", "Per kg commission to leaf collection agent who aggregates small growers' leaf.", {"en": ["agent commission", "leaf agent", "collection charges"], "bn_latn": ["dalal commission"]}, ["agent commission", "collection"], ["calc.per_weight"], "kg * rate", "exempt", conf="verify", tnotes="Commission agent for unprocessed agri produce — exemption likely applies (verify)."),
  c("kor_adjustment", "Cashew KOR price adjustment", "adjustment", "RCN price adjusted up/down per lb of kernel out-turn above/below contract KOR.", {"en": ["KOR adjustment", "outturn claim", "quality claim"], "ml_latn": ["KOR kuravu"]}, ["kor", "outturn", "claim"], ["calc.formula"], "(actual_kor - contract_kor) * rate_per_lb_per_MT * MT", "follows_principal", conf="regional_practice"),
  c("cashew_processing_job", "Cashew shelling / peeling / grading job charge", "charge", "Per kg charge by job processors (cottage units) for shelling, peeling, grading RCN of principal.", {"en": ["shelling charges", "peeling", "processing charges"], "ml_latn": ["thallu kooli", "thol kalayal"], "kn_latn": ["godambi sippe"], "or_latn": ["kaju chhada"]}, ["shelling", "peeling", "processing"], ["calc.per_weight"], "kg_rcn * rate | kg_kernel * rate", "own_rate", rate=5, hsn="9988", conf="verify", roles=["role.job_worker"]),
  c("molasses_value", "Molasses value", "base_value", "Molasses sold to distilleries; quantity per state molasses control/permit.", {"en": ["molasses", "C-heavy", "B-heavy"], "hi_latn": ["sheera", "shira", "rab"], "mr_latn": ["malli", "molasses"], "gu_latn": ["mol"], "ta_latn": ["sakkarai kazhivu"]}, ["molasses", "sheera", "c-heavy", "b-heavy"], ["calc.per_weight"], "qtl * rate", "own_rate", rate=5, hsn="1703", conf="statutory", tnotes="Molasses 5% (cut from 28% in Oct 2023)."),
  c("molasses_admin_fee", "Molasses administrative / permit fee (state excise)", "tax", "State fee per quintal on molasses movement/sale (UP, Maharashtra etc.); paid to excise department.", {"en": ["admin fee", "permit fee", "molasses levy", "excise fee"], "hi_latn": ["sheera shulk", "pravahan shulk"]}, ["admin fee", "permit fee", "molasses"], ["calc.per_weight"], "qtl * fee", "non_gst", False, conf="verify", tnotes="State levy outside GST; may be borne by buyer.", states=["state.UP", "state.MH", "state.KA", "state.BR", "state.UK"]),
  c("bagasse_pressmud_value", "Bagasse / press mud value", "base_value", "Bagasse sold as fuel/paper raw material; press mud as manure.", {"en": ["bagasse", "press mud", "filter cake"], "hi_latn": ["khoi", "maili"], "mr_latn": ["chipad", "press mud"], "ta_latn": ["sakkai"]}, ["bagasse", "press mud", "khoi"], ["calc.per_weight"], "t * rate", "own_rate", rate=5, hsn="2303/3101", conf="verify", tnotes="Bagasse 5% (verify); press mud as manure may be exempt — verify."),
  c("kolhu_crushing_charge", "Kolhu / crusher custom crushing (gur making)", "charge", "Per qtl charge by gur kolhu/khandsari unit for crushing farmer's cane and boiling into gur.", {"en": ["kolhu charges", "crushing", "gur making"], "hi_latn": ["kolhu kharcha", "pelai", "gur banai"], "pa_latn": ["velna"], "mr_latn": ["gurhal", "gul banvane"], "kn_latn": ["aalemane"]}, ["kolhu", "pelai", "crushing"], ["calc.per_weight"], "cane_qtl * rate | gur_qtl * rate", "own_rate", rate=5, hsn="9988", conf="verify", scales=["scale.nano", "scale.micro"], roles=["role.job_worker"]),
  c("processed_product_value", "Processed product value (rice, atta, dal, oil, sugar, gur, spices, poha, kernels, made tea)", "base_value", "Sale of processed output.", {"en": ["rice", "atta", "dal", "oil", "sugar", "gur", "jaggery", "masala", "poha", "kernels", "made tea"], "hi_latn": ["chawal", "aata", "dal", "tel", "cheeni", "gud", "masala", "poha", "murmura"], "mr_latn": ["tandul", "peeth", "dal", "tel", "sakhar", "gul", "pohe", "churmure"], "gu_latn": ["chokha", "lot", "dal", "tel", "khand", "gol", "pauva", "mamra"], "te_latn": ["biyyam", "pindi", "pappu", "noone", "chakkera", "bellam", "atukulu", "borugulu"], "ta_latn": ["arisi", "maavu", "paruppu", "ennai", "sakkarai", "vellam", "aval", "pori"], "kn_latn": ["akki", "hittu", "bele", "enne", "sakkare", "bella", "avalakki", "mandakki"], "bn_latn": ["chal", "ata", "dal", "tel", "chini", "gur", "chire", "muri"]}, ["rice", "atta", "dal", "oil", "sugar", "jaggery", "poha"], ["calc.per_weight", "calc.per_unit", "calc.back_calculated_from_mrp"], "qty * rate", "follows_principal", conf="verify", tnotes="Loose/unbranded cereals, flour, pulses, jaggery, poha/muri: nil; pre-packaged & labelled ≤ 25 kg: 5%; edible oil, sugar, spices, kernels, made tea 5% regardless (verify GST 2.0 entries)."),
  c("packing_charge", "Packing charge (PP/BOPP/jute bags, cartons)", "charge", "Per bag/carton packing charged to buyer.", {"en": ["packing", "packing charges"], "hi_latn": ["packing", "bharai", "silai"], "mr_latn": ["bharai", "shivai"], "gu_latn": ["bharti"]}, ["packing", "bharai", "silai"], ["calc.per_unit"], "bags * rate", "follows_principal", tnotes="Takes the rate of goods packed."),
  c("dhalta_allowance", "Dhalta / dhara (trade weight allowance)", "deduction", "Customary weight allowance (e.g. 0.5–1 kg per qtl or per bag) given by seller in grain/pulse trade.", {"en": ["dhalta", "allowance", "katta"], "hi_latn": ["dhalta", "dhara", "karda", "kadta"], "mwr_latn": ["dhalta"], "gu_latn": ["dhalto", "kas"], "mr_latn": ["kas"]}, ["dhalta", "karda", "dhara"], ["calc.per_weight", "calc.per_unit"], "bags * kg_allowance * rate/100", "follows_principal", conf="regional_practice"),
  c("process_loss_allowance", "Process loss / wastage allowance (job work)", "informational", "Allowed loss in job work (e.g. 1–2% in grinding, invisible loss in ginning) reconciled in ITC-04/challan.", {"en": ["process loss", "wastage", "shortage allowance"], "hi_latn": ["ghatt", "ghati", "chhijat"], "gu_latn": ["ghat"], "mr_latn": ["ghat"]}, ["wastage", "ghatt", "process loss"], ["calc.percent_of_base"], "input_qty * loss_pct", "not_applicable", False),
  c("advance_to_farmer", "Advance to farmer / grower", "advance", "Pre-season advance (cane, kapas, leaf, RCN) recovered from produce payment.", {"en": ["advance", "agrim"], "hi_latn": ["peshgi", "advance", "dadni"], "bn_latn": ["dadon"], "mr_latn": ["uchal"], "gu_latn": ["upad"]}, ["advance", "peshgi", "dadni", "dadon", "uchal"], ["calc.flat"], "amount", "not_applicable", False, conf="common_practice"),
]

hsn_sac = [
  {"code": "1006 10", "description": "Paddy (rice in husk)", "gst_rate_pct": 0, "notes": "Unprocessed", "confidence": "statutory"},
  {"code": "1006", "description": "Rice (husked, milled, broken)", "gst_rate_pct": 0, "notes": "Pre-packaged & labelled ≤ 25 kg: 5% (verify GST 2.0)", "confidence": "verify"},
  {"code": "1101", "description": "Wheat flour (atta, maida)", "gst_rate_pct": 0, "notes": "Pre-packaged labelled 5% (verify)", "confidence": "verify"},
  {"code": "0713", "description": "Pulses / dal", "gst_rate_pct": 0, "notes": "Pre-packaged labelled 5% (verify)", "confidence": "verify"},
  {"code": "1507-1515", "description": "Edible vegetable oils", "gst_rate_pct": 5, "notes": "", "confidence": "statutory"},
  {"code": "2306", "description": "Oil cake / de-oiled cake", "gst_rate_pct": 0, "notes": "Cattle-feed use exempt; rice bran DOC 5% (verify)", "confidence": "verify"},
  {"code": "2302", "description": "Bran (rice/wheat)", "gst_rate_pct": 5, "notes": "Wheat bran exempt; rice bran 5% (verify)", "confidence": "verify"},
  {"code": "5201", "description": "Cotton, not carded or combed (kapas & lint)", "gst_rate_pct": 5, "notes": "RCM when kapas bought from agriculturist", "confidence": "statutory"},
  {"code": "1207 29", "description": "Cottonseed (not for sowing)", "gst_rate_pct": 5, "notes": "verify", "confidence": "verify"},
  {"code": "1404 20", "description": "Cotton linters", "gst_rate_pct": 5, "notes": "verify", "confidence": "verify"},
  {"code": "1212 93", "description": "Sugarcane", "gst_rate_pct": 0, "notes": "", "confidence": "statutory"},
  {"code": "1701", "description": "Cane sugar; jaggery/gur; khandsari", "gst_rate_pct": 5, "notes": "Gur/jaggery not pre-packaged: nil; khandsari — verify", "confidence": "verify"},
  {"code": "1703", "description": "Molasses", "gst_rate_pct": 5, "notes": "", "confidence": "statutory"},
  {"code": "2303 20", "description": "Bagasse", "gst_rate_pct": 5, "notes": "verify", "confidence": "verify"},
  {"code": "0801 31", "description": "Cashew nuts in shell (RCN)", "gst_rate_pct": 5, "notes": "RCM from agriculturist", "confidence": "statutory"},
  {"code": "0801 32", "description": "Cashew kernels", "gst_rate_pct": 5, "notes": "", "confidence": "statutory"},
  {"code": "0902", "description": "Tea (green leaf exempt; made tea 5%)", "gst_rate_pct": 5, "notes": "", "confidence": "statutory"},
  {"code": "0904/0910", "description": "Dried/ground spices (chilli, turmeric, coriander)", "gst_rate_pct": 5, "notes": "Fresh: nil", "confidence": "statutory"},
  {"code": "1904", "description": "Muri, chira, khoi (puffed/flattened/parched rice)", "gst_rate_pct": 0, "notes": "Pre-packaged status — verify", "confidence": "verify"},
  {"code": "9988", "description": "Job work / manufacturing services on others' goods (food, textiles)", "gst_rate_pct": 5, "notes": "Food & textile job work 5%; others 18%", "confidence": "verify"},
  {"code": "9986", "description": "Support services to agriculture", "gst_rate_pct": 0, "notes": "Primary processing that doesn't change essential character can be exempt (cleaning, drying, grading) — verify", "confidence": "verify"},
]

computation = [
  {"step": 1, "name": "Net weight", "formula": "net = gross − tare (bags/vehicle)", "output": "net_weight"},
  {"step": 2, "name": "Quality cuts", "formula": "net_payable = net − net*(moisture−norm)/100 − net*(fm−fm_norm)/100  OR  rate_eff = rate*(1 − price_cut%)", "output": "net_payable / rate_eff"},
  {"step": 3, "name": "Purchase value", "formula": "value = net_payable_qtl * rate_eff (cane: t * FRP/SAP; kapas: qtl * rate; lint: kg/355.6 * rate_per_candy)", "output": "purchase_value"},
  {"step": 4, "name": "Buyer-side levies", "formula": "market_fee = value*fee%; rdf = value*rdf%; RCM GST = value*5% (raw cotton/RCN)", "output": "levies"},
  {"step": 5, "name": "Farmer deductions", "formula": "farmer_net = value − H&T − loan_recovery − share − weighment/hamali (if farmer-borne) − advances", "output": "farmer_net"},
  {"step": 6, "name": "Conversion", "formula": "rice_due = paddy_net*OTR; lint = kapas*GOT; oil = seed*oil%; cane → sugar by recovery", "output": "output_qty"},
  {"step": 7, "name": "Job work bill", "formula": "job_value = qty * job_rate (+ cleaning/packing); GST 5% food/textile job work", "output": "job_invoice"},
  {"step": 8, "name": "Sale invoice", "formula": "Σ qty*rate (+ packing, freight in value) ; GST per item (loose cereal 0, pre-packed 5, oil/sugar/lint 5); round off", "output": "invoice_total"},
  {"step": 9, "name": "By-product credits", "formula": "bran + husk + broken + cake + cottonseed + molasses values recognised separately", "output": "byproduct_income"},
]

documents = [
  {"doc": "doc.mandi_purchase_form", "when": "purchase of notified produce through mandi (J/I form, 6R etc.)", "mandatory": True},
  {"doc": "doc.self_invoice_rcm", "when": "raw cotton / RCN / tobacco leaf bought from agriculturist", "mandatory": True},
  {"doc": "doc.payment_voucher", "when": "with RCM self-invoice", "mandatory": True},
  {"doc": "doc.purchase_bill_urd", "when": "direct purchase from unregistered farmer (exempt produce)", "mandatory": False},
  {"doc": "doc.weighbridge_slip", "when": "every inward/outward truck", "mandatory": True},
  {"doc": "doc.gate_pass", "when": "inward/outward at mill and mandi", "mandatory": True},
  {"doc": "doc.job_work_challan", "when": "principal sends kapas/paddy/grain for job work", "mandatory": True},
  {"doc": "doc.tax_invoice", "when": "sale of taxable output (oil, sugar, lint, packed rice/atta, molasses) and job work", "mandatory": True},
  {"doc": "doc.bill_of_supply", "when": "exempt output (loose rice, atta, husk, broken rice, green leaf)", "mandatory": True},
  {"doc": "doc.estimate_kacha_bill", "when": "chakki/kolhu/ghani nano units", "mandatory": False},
  {"doc": "doc.running_account_bill", "when": "CMR milling bills to agency (periodic)", "mandatory": False},
  {"doc": "doc.statement_of_account", "when": "fortnightly cane payment statement to grower", "mandatory": False},
  {"doc": "doc.sauda_patrak", "when": "cotton/rice sauda via broker", "mandatory": False},
  {"doc": "doc.test_certificate", "when": "HVI report, rice quality analysis, oil lab test", "mandatory": False},
  {"doc": "doc.e_way_bill", "when": "taxable consignments above limit (lint, oil, sugar, molasses, cottonseed)", "mandatory": True},
  {"doc": "doc.e_invoice_irn", "when": "AATO > ₹5 cr B2B", "mandatory": True},
  {"doc": "doc.excise_permit", "when": "molasses movement", "mandatory": True},
  {"doc": "doc.export_invoice", "when": "basmati / cashew / spice exports", "mandatory": False},
  {"doc": "doc.lorry_receipt", "when": "GTA movement", "mandatory": False},
]

taxes = [
  {"tax": "tax.gst.cgst", "when": "intra-state taxable output / job work", "notes": "5% → 2.5+2.5"},
  {"tax": "tax.gst.sgst", "when": "intra-state", "notes": ""},
  {"tax": "tax.gst.igst", "when": "inter-state (lint to TN/other states, cashew kernels)", "notes": ""},
  {"tax": "tax.gst.rcm", "when": "raw cotton, RCN, tobacco leaves bought from agriculturist", "notes": "self-invoice"},
  {"tax": "tax.state.mandi_fee", "when": "purchase of notified produce in market area", "notes": "rates vary by state"},
  {"tax": "tax.state.rural_development_fee", "when": "PB/HR/RJ etc.", "notes": ""},
  {"tax": "tax.it.tds", "when": "194Q (0.1%) purchases > ₹50 L; 194C on H&T/transport contractors; 194H on commission", "notes": "it_1961: 194Q/194C/194H; it_2025: 393(1) Table (verify sl. nos.)"},
  {"tax": "tax.customs.bcd", "when": "imported RCN, pulses, edible oil", "notes": "rates change frequently — verify"},
  {"tax": "tax.gst.tds_sec51", "when": "supplies/services to Govt agencies above ₹2.5 L (milling bills where taxable)", "notes": "verify"},
]

compliance = [
  {"id": "comp.agro_processing.fssai", "name": "FSSAI licence/registration", "applies_when": "any food processing unit", "detail": "Licence no. on bills and labels; state/central licence by capacity/turnover.", "confidence": "statutory"},
  {"id": "comp.agro_processing.cmr_agreement", "name": "Custom milling agreement & security", "applies_when": "rice mills milling govt paddy", "detail": "State custom milling policy each KMS: OTR, delivery schedule, bank guarantee, FRK blending, penalties for delay/shortfall.", "confidence": "verify"},
  {"id": "comp.agro_processing.sugarcane_control_order", "name": "Sugarcane (Control) Order 1966 — FRP & 14-day payment", "applies_when": "sugar mills", "detail": "Pay at least FRP within 14 days; interest on delay; state cane acts (reservation of area, SAP).", "confidence": "statutory"},
  {"id": "comp.agro_processing.sugar_release", "name": "Sugar monthly release quota & minimum selling price", "applies_when": "sugar sale", "detail": "DFPD monthly quota; minimum selling price of sugar (verify current ₹/kg).", "confidence": "verify"},
  {"id": "comp.agro_processing.molasses_control", "name": "State molasses control / permit", "applies_when": "molasses storage/sale", "detail": "Reservation quota for country liquor (UP), permit for movement, admin fee.", "confidence": "verify"},
  {"id": "comp.agro_processing.cotton_ginning", "name": "Ginning factory registration, press marks, BIS/quality norms", "applies_when": "ginning & pressing", "detail": "Bale marking (press mark, lot, bale no.), CCI empanelment, contamination control; cotton data reporting to Committee on Cotton Production & Consumption (verify).", "confidence": "verify"},
  {"id": "comp.agro_processing.legal_metrology", "name": "Legal Metrology (Packaged Commodities) Rules", "applies_when": "pre-packed rice/atta/dal/oil/spices", "detail": "MRP, net qty, date, customer care; ≤ 25 kg pre-packaged triggers 5% GST status for cereals (verify).", "confidence": "statutory"},
  {"id": "comp.agro_processing.tea_board", "name": "Tea Board licensing & price-sharing formula", "applies_when": "tea factories (BLF)", "detail": "Manufacturing licence; green leaf price sharing per Tea (Marketing) Control Order; mandatory auction share (verify).", "confidence": "verify"},
  {"id": "comp.agro_processing.itc04", "name": "Job work ITC-04", "applies_when": "principal sends goods for job work", "detail": "Principal files ITC-04 (frequency by turnover); goods to return within 1 year (inputs).", "confidence": "statutory"},
  {"id": "comp.agro_processing.stock_limits", "name": "Essential Commodities stock limits", "applies_when": "pulses, wheat, edible oils when notified", "detail": "Stock limits for processors/traders when imposed; disclosure on portal (verify current orders).", "confidence": "verify"},
]

scale_variations = {
  "scale.nano": "Village atta chakki / masala chakki / tel ghani / gur kolhu: unregistered, charges ₹2–8/kg pisai on customer's grain, writes nothing or a slip; sells small loose atta/besan/oil; kolhu buys cane below SAP for cash.",
  "scale.micro": "Mini rice huller, small dal mill, single-expeller oil mill, small ginning unit (DR gins) — kacha + pakka bills, mandi purchase forms, loose sales exempt; job work for traders.",
  "scale.small": "Ginning & pressing factories (24–48 gins), sortex rice mills, regional oil mills: Tally, RCM self-invoices on kapas, e-way bills, broker saudas per candy, HVI.",
  "scale.medium": "CMR rice millers with 5–10 TPH, branded atta/dal mills, cashew factories: agency portals, e-invoice, FSSAI state licence, branded packed goods at 5%.",
  "scale.large": "Cooperative and private sugar mills, solvent extraction plants, large basmati exporters: cane accounting systems (parchi, recovery-based FRP), molasses permits, ERP, export documentation.",
  "scale.enterprise_listed": "Listed sugar–ethanol companies, branded staples (atta, rice, oil) FMCG, listed cotton/spinning integrated groups, listed tea companies: SAP, multi-state GSTIN, e-invoice APIs, commodity hedging.",
}

role_variations = {
  "role.manufacturer": "Buys raw produce, processes and sells under own name/brand; pays mandi fee, RCM where applicable.",
  "role.job_worker": "Processes principal's goods (CMR for Govt, ginning for CCI, chakki for households); bills only conversion charges.",
  "role.principal": "CCI, state agencies, traders who send kapas/paddy for job work and own output.",
  "role.cooperative_society": "Cooperative sugar factories, oil federations, dairy feed plants — member growers, share deductions, patronage.",
  "role.farmer_producer": "FPO-run mini dal/oil/rice mills selling members' produce value-added.",
  "role.trader_stockist": "Buys output (lint, rice, oil, cake) and resells; broker saudas.",
  "role.exporter": "Basmati, cashew kernels, spices, tea exports — LUT/zero-rated, APEDA/Spices Board/Tea Board registration.",
  "role.broker": "Cotton/rice brokers on per-candy/per-bag dalali.",
}

state_variations = [
  {"state": "state.PB", "detail": "Largest CMR state: paddy bought through arhtiyas (arhat 2.5%), market fee 3% + RDF (up to 3%, centre caps — verify); millers allotted paddy by PUNGRAIN/PUNSUP/Markfed/PSWC/FCI; basmati private trade.", "terms": ["sheller", "CMR", "ACK", "jhona"], "confidence": "verify"},
  {"state": "state.HR", "detail": "CMR via HAFED/HWC/FCI; basmati shellers in Karnal/Kaithal export; market fee & HRDF (verify rates); sugar SAP among highest.", "terms": ["sheller", "jhona"], "confidence": "verify"},
  {"state": "state.UP", "detail": "Sugar: SAP for early/general/rejected varieties; payment via cane societies with society commission; gur/khandsari kolhus around Muzaffarnagar (largest gur mandi); molasses reserved quota for country liquor; rice mills CMR in east UP.", "terms": ["ganna parchi", "SAP", "kolhu", "khandsari", "sheera"], "confidence": "regional_practice"},
  {"state": "state.MH", "detail": "Cooperative sugar factories: FRP with H&T deduction, two-instalment FRP debate, share deductions; Vidarbha/Marathwada cotton ginning; dal mills (Latur, Akola); market fee on kapas & pulses.", "terms": ["tod vahatuk", "FRP", "sakhar karkhana", "jinning", "dal mill"], "confidence": "regional_practice"},
  {"state": "state.GJ", "detail": "Saurashtra ginning hub (Rajkot, Amreli, Kadi): kapas bought in APMC (Gondal, Rajkot) with market fee; groundnut & cottonseed oil mills; RCM on kapas from farmers; ginners sell per candy.", "terms": ["kapas", "khandi", "jinning", "pressing", "kapasiya"], "confidence": "regional_practice"},
  {"state": "state.RJ", "detail": "Mustard oil mills (Bharatpur, Alwar, Jaipur kachi ghani); guar gum processing (Jodhpur); mandi fee + krishak kalyan fee on purchases.", "terms": ["kachi ghani", "khal", "guar"], "confidence": "verify"},
  {"state": "state.MP", "detail": "Soybean solvent plants (Indore, Ujjain), dal mills (Katni), rice CMR in Balaghat; mandi fee (verify current %).", "terms": ["soya DOC", "dal mill"], "confidence": "verify"},
  {"state": "state.CG", "detail": "Large CMR rice milling for state procurement (Markfed); millers get incentive per qtl; usna (parboiled) rice.", "terms": ["CMR", "usna", "arwa"], "confidence": "regional_practice"},
  {"state": "state.OD", "detail": "CMR by OSCSC; parboiled rice; cashew processing (Ganjam).", "terms": ["usuna", "arua"], "confidence": "regional_practice"},
  {"state": "state.TS", "detail": "Very large CMR volumes (raw/boiled), cotton ginning (Adilabad, Warangal) with CCI procurement; turmeric processing (Nizamabad).", "terms": ["CMR", "ginning", "pasupu"], "confidence": "regional_practice"},
  {"state": "state.AP", "detail": "Godavari parboiled rice mills; Guntur chilli processing and cold storage; cotton ginning; sugar cooperatives.", "terms": ["mirapa", "uppudu biyyam"], "confidence": "regional_practice"},
  {"state": "state.TN", "detail": "Erode turmeric polishing, Kangeyam coconut oil, modern rice mills (Kangeyam/Thanjavur), sugar cooperatives (SAP top-ups), Nilgiris BLF tea.", "terms": ["manjal", "chekku ennai", "BLF"], "confidence": "regional_practice"},
  {"state": "state.KL", "detail": "Kollam cashew factories (RCN imports + RCM on domestic), coconut oil mills, BLF tea in Idukki; no APMC regime for most produce.", "terms": ["andi parippu", "velichenna", "copra"], "confidence": "regional_practice"},
  {"state": "state.KA", "detail": "Sugar (FRP + H&T like MH), arecanut processing, coffee curing works, Mangaluru cashew, Davangere rice/maize.", "terms": ["kabbu", "adike", "curing"], "confidence": "regional_practice"},
  {"state": "state.WB", "detail": "Burdwan rice mills (parboiled), muri/chira cottage units, North Bengal BLF tea from small growers.", "terms": ["chal kol", "muri", "chire", "kancha pata"], "confidence": "regional_practice"},
  {"state": "state.AS", "detail": "Bought-leaf factories buy from ~1 lakh+ small tea growers; leaf price per Tea Board formula; leaf agents.", "terms": ["BLF", "kesa paat", "STG"], "confidence": "regional_practice"},
  {"state": "state.BR", "detail": "No APMC (abolished 2006): paddy/maize bought by PACS/vyapar mandals; makhana processing (Darbhanga, Purnia); CMR via SFC.", "terms": ["makhana", "PACS"], "confidence": "regional_practice"},
  {"state": "state.UK", "detail": "Sugar mills (Kichha, Kashipur) with SAP; basmati rice in Udham Singh Nagar.", "terms": ["ganna"], "confidence": "regional_practice"},
  {"state": "state.GA", "detail": "Cashew processing & feni (feni outside GST as alcohol).", "terms": ["kaju"], "confidence": "regional_practice"},
  {"state": "state.JH", "detail": "Small rice mills, CMR via state food corporation.", "terms": ["CMR"], "confidence": "regional_practice"},
]

regional_terms = [
  {"term": "pisai", "lang": "hi_latn", "means": C("job_grinding_charge")},
  {"term": "dalan", "lang": "mr_latn", "means": C("job_grinding_charge")},
  {"term": "arappu kooli", "lang": "ta_latn", "means": C("job_grinding_charge")},
  {"term": "pilai", "lang": "hi_latn", "means": C("oil_crushing_charge")},
  {"term": "chekku", "lang": "ta_latn", "means": C("oil_crushing_charge")},
  {"term": "ganige", "lang": "kn_latn", "means": C("oil_crushing_charge")},
  {"term": "khandi", "lang": "gu_latn", "means": F("candy_qty")},
  {"term": "gaanth", "lang": "hi_latn", "means": F("no_of_bales")},
  {"term": "binola", "lang": "hi_latn", "means": C("cottonseed_value")},
  {"term": "kapasiya", "lang": "gu_latn", "means": C("cottonseed_value")},
  {"term": "sarki", "lang": "mr_latn", "means": C("cottonseed_value")},
  {"term": "khal", "lang": "hi_latn", "means": C("oil_cake_value")},
  {"term": "pend", "lang": "mr_latn", "means": C("oil_cake_value")},
  {"term": "punnakku", "lang": "ta_latn", "means": C("oil_cake_value")},
  {"term": "chokar", "lang": "hi_latn", "means": C("bran_value")},
  {"term": "thavidu", "lang": "ta_latn", "means": C("bran_value")},
  {"term": "kanki", "lang": "hi_latn", "means": C("broken_rice_value")},
  {"term": "nooka", "lang": "te_latn", "means": C("broken_rice_value")},
  {"term": "bhoosi", "lang": "hi_latn", "means": C("husk_value")},
  {"term": "umi", "lang": "ta_latn", "means": C("husk_value")},
  {"term": "tod vahatuk", "lang": "mr_latn", "means": C("harvest_transport_deduction")},
  {"term": "ganna parchi", "lang": "hi_latn", "means": F("cane_parchi_no")},
  {"term": "sheera", "lang": "hi_latn", "means": C("molasses_value")},
  {"term": "nami katauti", "lang": "hi_latn", "means": C("moisture_cut")},
  {"term": "bardana", "lang": "hi_latn", "means": C("gunny_charges")},
  {"term": "usna", "lang": "hi_latn", "means": C("parboiling_charge")},
  {"term": "dadon", "lang": "bn_latn", "means": C("advance_to_farmer")},
  {"term": "dhalta", "lang": "hi_latn", "means": C("dhalta_allowance")},
  {"term": "kolhu", "lang": "hi_latn", "means": C("kolhu_crushing_charge")},
  {"term": "kancha pata", "lang": "bn_latn", "means": C("green_leaf_price")},
]

detection = {
  "strong": ["custom milling / CMR", "OTR 67%", "ACK", "per candy", "bales × 170 kg", "kapas + RCM self invoice", "FRP / SAP + recovery %", "H&T / tod vahatuk", "ganna parchi", "molasses pass", "pisai per kg", "ghani / kachi ghani", "KOR lbs", "W320", "green leaf FLC", "binola / kapasiya", "khal / DOC"],
  "medium": ["paddy", "lint", "husk", "bran", "broken", "moisture %", "out-turn", "gunny", "parboiled / usna", "dhalta"],
  "weak": ["quintal", "bags", "mill", "weighbridge"],
  "hsn_prefixes": ["1006", "1101", "1102", "0713", "1507", "1508", "1512", "1514", "1515", "2302", "2303", "2306", "5201", "1207", "1212", "1701", "1703", "0801", "0902", "0904", "0910", "1904", "9988"],
  "units": ["unit.quintal", "unit.candy", "unit.bale", "unit.metric_ton", "unit.kilogram", "unit.bag", "unit.katta", "unit.maund"],
  "negative": ["arhat commission only (pure mandi)", "MRP fertiliser", "KOT", "room tariff", "making charges"],
}

validation_rules = [
  {"id": "rule.agro_processing.net_weight", "check": "net = gross − tare (±0.005 qtl / ±1 kg on weighbridge slips)", "severity": "error"},
  {"id": "rule.agro_processing.otr", "check": "rice_due = paddy_net × OTR/100 (±0.01 qtl); OTR raw 67 / parboiled 68 unless state notifies otherwise", "severity": "error"},
  {"id": "rule.agro_processing.candy", "check": "candy_qty = lint_kg / 355.6 (±0.001); amount = candy_qty × rate (±₹1)", "severity": "error"},
  {"id": "rule.agro_processing.bale_weight", "check": "lint_kg / no_of_bales between 160 and 180 kg", "severity": "warn"},
  {"id": "rule.agro_processing.got", "check": "lint_kg / kapas_kg between 0.30 and 0.40; lint + seed + loss ≈ kapas (loss ≤ 3%)", "severity": "warn"},
  {"id": "rule.agro_processing.frp", "check": "cane rate ≥ FRP(recovery) for season; FRP = base + premium×max(0,(rec−10.25)/0.1)", "severity": "error"},
  {"id": "rule.agro_processing.cane_payment_14d", "check": "payment_date − delivery_date ≤ 14 days else interest due", "severity": "warn"},
  {"id": "rule.agro_processing.moisture_cut", "check": "moisture cut weight = net × (moisture − norm)/100 (±0.01) and only when moisture > norm", "severity": "warn"},
  {"id": "rule.agro_processing.rcm_present", "check": "kapas/RCN purchase from agriculturist ⇒ RCM self-invoice with 5% tax", "severity": "error"},
  {"id": "rule.agro_processing.packed_rate", "check": "pre_packaged_labelled cereal/atta/dal line → 5%; loose → 0% (verify)", "severity": "warn"},
  {"id": "rule.agro_processing.job_rate", "check": "chakki pisai rate ₹1–10/kg; ginning charge ₹700–2,000/bale — outliers flagged", "severity": "info"},
  {"id": "rule.agro_processing.oil_mass_balance", "check": "oil_kg + cake_kg ≈ seed_kg × (1 − loss 1–3%)", "severity": "warn"},
]

# ---------- examples ----------
ex = []
# 1 nano chakki Jaipur
items = [("Wheat pisai (customer's grain)", 10, 3.00), ("Bajra pisai", 5, 4.00), ("Cleaning (safai) of wheat", 10, 1.00), ("Besan loose (sale)", 1, 110.00), ("Mustard oil kachi ghani loose 1 L (sale)", 1, 190.00)]
L = [{"item": i, "qty_kg_or_L": q, "rate": r, "amount": r2(q * r)} for i, q, r in items]
t = r2(sum(x["amount"] for x in L))
ex.append({"title": "Neighbourhood atta chakki slip (Jaipur)", "scale": "scale.nano", "state": "state.RJ", "document": "doc.estimate_kacha_bill",
  "header": {"shop": "Shree Shyam Aata Chakki", "gst_status": "unregistered (turnover < ₹40 L)", "date": "2026-12-10"},
  "lines": L, "totals": {"total": t, "paid": "UPI", "gst": 0.0},
  "notes": "Customer's grain ground per kg; ~1–2% process loss (ghatt) absorbed. No GST — unregistered. If registered, pisai = job work 5% (verify) and packed oil 5%."})
# 2 small GJ kapas purchase RCM
qtl = 42.50; rate = 7450.00; moist = 10.0
cut_pct = max(0, min(moist, 12) - 8) * 1.0
rate_eff = r2(rate * (1 - cut_pct / 100))
val = r2(qtl * rate_eff)
mfee = r2(val * 0.005)
weigh = 60.00
rcm = r2(val * 0.05); cg = r2(rcm / 2); sg = r2(rcm - cg)
ex.append({"title": "Ginner buys kapas from farmer — RCM self-invoice (Rajkot APMC)", "scale": "scale.small", "state": "state.GJ", "document": "doc.self_invoice_rcm",
  "header": {"buyer": "Saurashtra Cotton Ginning & Pressing", "gstin": "24AAKFS1234H1ZQ", "apmc_licence": "RJT/APMC/TR/0789", "seller": "Bhaveshbhai Patel (agriculturist, unregistered)", "weighbridge_slip_no": "WB-58231", "vehicle_no": "GJ03 tractor trolley", "date": "2026-11-18"},
  "lines": [{"commodity": "Kapas (seed cotton) Shankar-6", "net_weight_qtl": qtl, "moisture_pct": moist, "rate_quoted": rate, "price_cut_pct": cut_pct, "rate_effective": rate_eff, "taxable_value": val, "hsn": "5201"}],
  "totals": {"purchase_value": val, "rcm_cgst_2_5": cg, "rcm_sgst_2_5": sg, "rcm_total_payable_by_buyer": rcm, "market_fee_0_5pct_paid_by_buyer": mfee, "weighment_deducted_from_farmer": weigh, "paid_to_farmer_by_RTGS": r2(val - weigh)},
  "notes": "Moisture 10% → 2% price cut (CCI-style norm, verify). Market fee % per APMC (assumed 0.5% — verify). RCM ITC available to ginner. Payment > ₹2 L via bank (269ST/IT Act 2025 equivalent)."})
# 3 medium GJ -> TN lint bales
bales = 100; lint_kg = 17012.0; rpc = 55800.00
candies = round(lint_kg / 355.6, 4)
val = r2(lint_kg / 355.6 * rpc)
igst = r2(val * 0.05)
tot = r2(val + igst)
ro = r2(round(tot) - tot)
tds = r2(val * 0.001)
ex.append({"title": "Lint bale sale per candy, Gujarat ginner → Tamil Nadu spinning mill", "scale": "scale.medium", "state": "state.GJ", "document": "doc.tax_invoice",
  "header": {"seller_gstin": "24AAKFS1234H1ZQ", "buyer_gstin": "33AABCT5678M1Z4", "place_of_supply": "Tamil Nadu (33)", "press_mark": "SCG-RJT", "lot_no": "L-114", "hvi_report_no": "HVI/26/1142", "irn": "yes", "e_way_bill": "yes", "sauda_ref": "Broker sauda 12-Nov-2026", "date": "2026-11-25"},
  "lines": [{"commodity": "Cotton lint Shankar-6, 29 mm, mic 4.1", "no_of_bales": bales, "lint_kg": lint_kg, "candy_qty": candies, "rate_per_candy": rpc, "taxable_value": val, "hsn": "520100", "igst_rate": 5}],
  "totals": {"taxable_value": val, "igst": igst, "round_off": ro, "invoice_total": r2(tot + ro), "buyer_tds_194Q_0_1pct_if_applicable": tds},
  "notes": "Amount = kg/355.6 × rate. Average bale 170.12 kg. Broker dalali billed separately (18%). Buyer TDS 194Q / 393 (2025 Act) is on value excluding GST and applies only once purchases exceed ₹50 L in FY."})
# 4 medium PB CMR milling bill
paddy = 20000.0; otr = 67.0
rice_due = r2(paddy * otr / 100); delivered = 13400.0
mill_rate = 10.00; mill = r2(paddy * mill_rate)
trans_rate = 12.00; trans = r2(delivered * trans_rate)
qcut = 18500.00
ex.append({"title": "Custom milling (CMR) bill to state agency, KMS 2025-26 (Ludhiana)", "scale": "scale.medium", "state": "state.PB", "document": "doc.running_account_bill",
  "header": {"miller": "Guru Nanak Rice & General Mills", "procuring_agency": "state_civil_supplies", "cmr_agreement_no": "KMS2025-26/LDH/0412", "marketing_season": "KMS 2025-26", "date": "2026-03-31"},
  "lines": [{"item": "Paddy allotted & milled (raw, common)", "qty_qtl": paddy, "out_turn_ratio_pct": otr, "rice_due_qtl": rice_due, "rice_delivered_qtl": delivered},
            {"item": "Milling charges", "basis_qtl_paddy": paddy, "rate": mill_rate, "amount": mill},
            {"item": "Transport of rice to FCI depot (0–8 km slab)", "basis_qtl_rice": delivered, "rate": trans_rate, "amount": trans},
            {"item": "Less: quality value cut on 2 lots (excess brokens)", "amount": -qcut}],
  "totals": {"gross_claim": r2(mill + trans), "less_cuts": qcut, "net_claim": r2(mill + trans - qcut), "gst": 0.0},
  "notes": "Milling and transport rates illustrative (state notifies per KMS — verify). Treated as exempt composite supply to Govt for PDS where goods ≤ 25% (verify). OTR fully met so no shortfall recovery. FRK blending reimbursed separately (verify)."})
# 5 large MH cane bill
cane_t = 52.400; rec = 11.00
base = 3550.00; prem = 34.60
frp = r2(base + prem * max(0, round((rec - 10.25) / 0.1, 6)))
gross = r2(cane_t * frp)
ht_rate = 890.00; ht = r2(cane_t * ht_rate)
loan = 60000.00; share = r2(cane_t * 10.00)
net = r2(gross - ht - loan - share)
ex.append({"title": "Cooperative sugar factory cane bill — FRP less H&T (Kolhapur)", "scale": "scale.large", "state": "state.MH", "document": "doc.statement_of_account",
  "header": {"factory": "Cooperative sakhar karkhana", "farmer_grower_code": "G-11872", "village": "Shirol", "marketing_season": "SS 2025-26", "fortnight": "16–30 Nov 2025", "date": "2025-12-12"},
  "lines": [{"commodity": "Sugarcane Co 86032", "cane_qty_t": cane_t, "sugar_recovery_pct": rec, "frp_base_per_t_at_10_25": base, "premium_per_0_1pct_per_t": prem, "frp_rate_per_t": frp, "gross_cane_value": gross}],
  "charges": [{"charge": "chg.agro_processing.harvest_transport_deduction", "rate_per_t": ht_rate, "amount": -ht}, {"charge": "chg.agro_processing.crop_loan_recovery", "amount": -loan}, {"charge": "chg.agro_processing.share_capital_deduction", "rate_per_t": 10.0, "amount": -share}],
  "totals": {"gross_cane_value": gross, "deductions": r2(ht + loan + share), "net_credited_to_bank": net, "gst": 0.0},
  "notes": "FRP 2025-26 ₹355/qtl at 10.25%, premium ₹3.46/qtl per 0.1% (verify). H&T rate is factory-specific (verify). Sugarcane exempt; no GST on bill. Pay within 14 days or 15% p.a. interest."})
# 6 enterprise UP molasses sale
qtl_m = 2000.0; rate_m = 750.00
val = r2(qtl_m * rate_m); g = r2(val * 0.05); cg = r2(g / 2); sg = r2(g - cg)
fee = r2(qtl_m * 11.00)
ex.append({"title": "Molasses sale to distillery with excise pass (western UP)", "scale": "scale.enterprise_listed", "state": "state.UP", "document": "doc.tax_invoice",
  "header": {"seller": "Listed sugar company unit", "buyer": "Distillery (same state)", "excise_pass_no": "MF/2026/xxxx", "irn": "yes", "e_way_bill": "yes", "date": "2026-02-15"},
  "lines": [{"commodity": "C-heavy molasses", "qty_qtl": qtl_m, "rate_per_qtl": rate_m, "taxable_value": val, "hsn": "170310", "gst_rate": 5}],
  "charges": [{"charge": "chg.agro_processing.molasses_admin_fee", "basis_qtl": qtl_m, "rate": 11.00, "amount": fee, "gst": "non_gst"}],
  "totals": {"taxable_value": val, "cgst_2_5": cg, "sgst_2_5": sg, "admin_fee_non_gst": fee, "invoice_total": r2(val + g + fee)},
  "notes": "Molasses 5% GST. Admin fee per qtl illustrative and often paid by buyer directly to excise (verify UP rate). Price illustrative."})

edge_cases = [
  "Chakki grinding the customer's own grain is job work; selling atta from the chakki's own grain is a sale of goods (loose = nil, packed & labelled = 5%).",
  "CMR milling: if the miller supplies gunnies/FRK, goods may exceed 25% of the composite value, so the Govt exemption for composite supplies may not apply (verify).",
  "Kapas bought from a trader (not an agriculturist) means forward-charge 5%, not RCM. Mis-tagging is common.",
  "Ginner buys kapas at ₹/qtl and sells lint at ₹/candy plus seed at ₹/qtl, so margin needs a mass balance (GOT) to reconcile.",
  "Sugar FRP for a mill with recovery below 9.5% is floored at the 9.5% rate. For UP mills, SAP overrides FRP, and early-variety rates differ.",
  "H&T deducted from FRP is disputed: some farmers' organisations say FRP should be paid at the field level. Expect regional disputes and two-instalment FRP.",
  "Molasses moves only under an excise permit. A GST invoice without the pass number signals diversion.",
  "Rice sold in 26 kg or 30 kg bags to avoid the '≤ 25 kg pre-packaged' 5% rule. Watch for unusual pack sizes (verify current definition).",
  "Tea BLF green leaf weighed after a 5–10% water deduction. Disputes over FLC slabs.",
  "Cashew RCN imported (customs + IGST) and domestic RCN (RCM) mixed in one lot. KOR claims settled by credit note.",
  "Oil ghani cake (khal) sold as cattle feed is exempt, but sold to a fertiliser/industrial buyer it may be taxable.",
  "Gur kolhus buy cane below SAP for cash, which is outside the cane act. These are nano unregistered units with no documents.",
  "Paddy dryage cut taken twice (at mandi by arhatiya and again at the mill).",
]

sources = [
  "FCI / DFPD custom milling policy, uniform specifications & OTR for KMS (raw 67%, parboiled 68%)",
  "State custom milling policies (Punjab, Haryana, Telangana, Chhattisgarh, Odisha) for milling/transport rates",
  "CBIC circular on milling of paddy for PDS (composite supply, 25% goods test)",
  "Sugarcane (Control) Order 1966; CCEA FRP decision for sugar seasons 2025-26 / 2026-27; state SAP notifications (UP, Punjab, Haryana, Uttarakhand)",
  "GST notification on molasses rate (Oct 2023) and GST 2.0 rate schedules (Sep 2025)",
  "Notification 4/2017-CTR (RCM goods list: raw cotton, cashew, tobacco leaves) as amended",
  "CCI MSP procurement norms (moisture 8–12% deduction rule)",
  "Tea (Marketing) Control Order & Tea Board price-sharing formula for green leaf",
  "Legal Metrology (Packaged Commodities) Rules — definition of pre-packaged and the 25 kg limit for GST 5% on cereals",
  "State APMC Acts: market fee / RDF / krishak kalyan fee rates",
]

obj = {
  "id": "vert.agro_processing", "name": "Agro-processing: rice, flour, dal, oil, ginning, sugar, gur, spices, cashew, tea, poha", "sector": "manufacturing",
  "summary": "Billing in primary agro-processing: buying unprocessed produce (paddy, wheat, kapas, cane, oilseed, RCN, green leaf) with weight/quality cuts, mandi levies and RCM; conversion via out-turn ratios; custom milling for Govt (CMR); household job work (chakki/ghani/kolhu per kg); sale of output (nil when loose, 5% when pre-packaged or for oil/sugar/lint/molasses); and by-product credits (bran, husk, brokens, cake, cottonseed, molasses, bagasse).",
  "subsegments": [
    {"id": "vert.agro_processing.rice_mill", "name": "Rice mills (raw, parboiled, basmati, CMR)", "notes": "Govt CMR and private trade.", "billing_specifics": ["Paddy net after moisture/FM cuts", "OTR 67/68% rice due", "Milling & transport charges to agency", "Bran (5%), husk & brokens (nil) by-products", "Packed ≤ 25 kg rice 5% vs loose nil"]},
    {"id": "vert.agro_processing.flour_mill_chakki", "name": "Flour mills & atta chakki", "notes": "Roller mills and nano chakkis.", "billing_specifics": ["Pisai ₹/kg on customer's grain", "Atta/maida/suji sale loose nil, packed 5%", "Wheat bran (chokar) exempt"]},
    {"id": "vert.agro_processing.dal_mill", "name": "Dal / pulse mills", "notes": "", "billing_specifics": ["Dal recovery 70–80%", "Chuni/chilka (husk) cattle feed exempt", "Dalai job charge per qtl"]},
    {"id": "vert.agro_processing.oil_mill", "name": "Oil mills (ghani, expeller, solvent)", "notes": "", "billing_specifics": ["Pilai per kg on customer's seed", "Oil 5% (loose too)", "Khal/cake exempt for feed", "Tanker/tin (15 kg/15 L) sales"]},
    {"id": "vert.agro_processing.cotton_ginning", "name": "Cotton ginning & pressing", "notes": "", "billing_specifics": ["Kapas ₹/qtl with moisture price cut", "RCM self-invoice on purchase from farmer", "Lint ₹/candy (355.6 kg), 170 kg bales", "Cottonseed ₹/qtl", "G&P job charge per bale for CCI"]},
    {"id": "vert.agro_processing.sugar_mill", "name": "Sugar mills (cooperative & private)", "notes": "", "billing_specifics": ["FRP/SAP per qtl/t; recovery-linked", "H&T, loan, share deductions", "14-day payment", "Molasses 5% + excise pass", "Bagasse/press mud"]},
    {"id": "vert.agro_processing.jaggery_khandsari", "name": "Gur / khandsari / kolhu", "notes": "", "billing_specifics": ["Cane bought per qtl (often below SAP)", "Gur loose nil, packed 5% (verify)", "Gur mandi sale with mandi fee (UP)"]},
    {"id": "vert.agro_processing.spice_processing", "name": "Spice grinding / processing", "notes": "", "billing_specifics": ["Whole dried & ground spices 5%", "Cleaning/sortex/sterilisation job per kg", "Turmeric polishing (Erode, Nizamabad)"]},
    {"id": "vert.agro_processing.cashew_processing", "name": "Cashew processing", "notes": "", "billing_specifics": ["RCN 5% RCM from agriculturist", "KOR lbs/80 kg adjustments", "Kernel grades W180–W450, splits, pieces", "Export via LUT"]},
    {"id": "vert.agro_processing.tea_factory", "name": "Tea factories (estate & bought-leaf)", "notes": "", "billing_specifics": ["Green leaf ₹/kg by FLC slab (exempt)", "Water deduction", "Leaf agent commission", "Made tea 5% via auction/private sale"]},
    {"id": "vert.agro_processing.poha_murmura", "name": "Poha, murmura, muri, chira units", "notes": "", "billing_specifics": ["Per bag/kg loose nil", "Packed status verify"]},
    {"id": "vert.agro_processing.other_primary", "name": "Makhana, millet, groundnut decorticating, guar, maize processing", "notes": "", "billing_specifics": ["Per qtl processing charges", "Mandi fee on purchase"]},
  ],
  "typical_roles": ["role.manufacturer", "role.job_worker", "role.principal", "role.cooperative_society", "role.farmer_producer", "role.trader_stockist", "role.exporter", "role.broker", "role.brand_owner", "role.govt_supplier"],
  "typical_channels": ["chan.walk_in_counter", "chan.b2b_credit", "chan.b2b_cash", "chan.b2g_tender", "chan.institutional", "chan.general_trade", "chan.modern_trade", "chan.export", "chan.auction"],
  "hsn_sac": hsn_sac,
  "billing_models": ["bm.weight_based", "bm.job_work_conversion", "bm.contract_rate", "bm.per_piece", "bm.mrp_based", "bm.auction", "bm.running_account"],
  "header_fields": header_fields, "line_item_fields": line_fields, "charge_elements": charges,
  "uses_universal_charges": ["chg.base_price", "chg.trade_discount", "chg.cash_discount", "chg.quantity_discount", "chg.freight_outward", "chg.freight_inward", "chg.loading", "chg.unloading", "chg.hamali_labour", "chg.weighment", "chg.packing_material", "chg.insurance_transit", "chg.brokerage_commission", "chg.quality_deduction", "chg.shortage_deduction", "chg.damage_deduction", "chg.testing_inspection", "chg.dharmada_charity", "chg.late_payment_interest", "chg.advance_adjusted", "chg.previous_balance", "chg.round_off", "chg.cgst", "chg.sgst", "chg.igst", "chg.tds_income_tax", "chg.gst_tds", "chg.compensation_cess_legacy"],
  "computation_order": computation, "documents": documents, "taxes": taxes, "compliance": compliance,
  "scale_variations": scale_variations, "role_variations": role_variations, "state_variations": state_variations,
  "regional_terms": regional_terms, "detection_signals": detection, "validation_rules": validation_rules,
  "example_invoices": ex, "edge_cases": edge_cases,
  "related_verticals": ["vert.agri_mandi_apmc", "vert.agri_inputs", "vert.dairy_poultry_fisheries_meat", "vert.fmcg_distribution", "vert.manufacturing_job_work", "vert.textiles_apparel", "vert.liquor_alcobev", "vert.warehousing_cold_storage_3pl", "vert.import_export_trade", "vert.government_supply_b2g", "vert.road_transport_gta"],
  "sources_to_verify": sources,
}
write(obj)
