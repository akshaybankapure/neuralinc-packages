from h import *

TS_EWB = "https://taxguru.in/goods-and-service-tax/synopsis-intra-state-e-way-bill.html"
MBB_EWB = "https://mybillbook.in/s/eway-bill-limit/"
NE_SC = "Art. 279A special category."
STATES = []

# ---------------------------------------------------------------- Bihar
STATES.append(state(
    id="state.BR", name="Bihar", type="state", gst_state_code="10", legacy_codes=[{"code": "10", "note": "Jharkhand (20) carved out 15 Nov 2000; pre-2000 Ranchi/Dhanbad/Jamshedpur bills show Bihar."}], gst_tax_type="SGST",
    special_category=sc(False), capital="Patna",
    major_trade_hubs=[hub("Patna", ["wholesale FMCG, Marufganj grain/spice mandi"]), hub("Bhagalpur", ["tussar silk (Bhagalpuri), Zardalu mango"]), hub("Muzaffarpur", ["Shahi litchi (GI), lahthi bangles, wholesale cloth"]),
                      hub("Darbhanga / Madhubani / Purnea", ["makhana (fox nut) — largest producer; Makhana Board 2025", "Madhubani painting"]), hub("Gulabbagh (Purnea)", ["maize — largest private maize mandi"]),
                      hub("Hajipur", ["banana, industrial area"]), hub("Begusarai", ["refinery, fertiliser"]), hub("Gaya / Bodh Gaya", ["tourism, tilkut"]), hub("Rohtas / Sasaram", ["stone, rice 'Dhan ka katora'"])],
    languages=["hi", "ur", "en"], billing_language_notes="Hindi Devanagari; Urdu second official language; Maithili/Bhojpuri/Magahi spoken (written in Devanagari).",
    eway_bill=ewb(100000, ["No EWB for consignment value ≤ ₹1 lakh within Bihar"], "₹1 lakh from 21 Jan 2019 (was ₹2 lakh earlier).", "verify", [TS_EWB, MBB_EWB]),
    petroleum_vat=fuel(r("23.58% or ₹16.65/L whichever higher (30% surcharge on VAT as irrecoverable tax)", 23.58, min_l=16.65, cess=["30% surcharge on VAT"]),
                       r("16.37% or ₹12.33/L whichever higher (30% surcharge on VAT)", 16.37, min_l=12.33, cess=["30% surcharge on VAT"]),
                       r("ATF: VAT (Patna/Gaya/Darbhanga) — verify"), r("CNG/PNG VAT (verify)")),
    liquor=liquor("prohibition", "None — total prohibition since 5 Apr 2016 (Bihar Prohibition and Excise Act 2016); still in force Dec 2026 despite review demands", "BSBCL (Bihar State Beverages Corp) — dormant",
                  "N/A", "Manufacture, sale, storage, transport and consumption banned; Ethanol/molasses/denatured spirit under permit only", ["Any liquor invoice addressed to a Bihar consignee is a red flag (except permitted industrial spirit)"], "statutory"),
    electricity_duty=eduty("ED ~6–8% (verify)", "verify", "verify", "NBPDCL/SBPDCL bills; prepaid smart meters widespread."),
    stamp_duty_registration=stamp("6% stamp + 2% registration (men)", "Female buyer from male seller 5.7% stamp (verify)", "2%", "Lease per Bihar Stamp rules", sources=["https://www.squareyards.com/blog/stamp-duty-and-registration-charges-guide"]),
    apmc_mandi=apmc("Bihar Agricultural Produce Markets Act 1960 — REPEALED in 2006", "repealed_2006", "None (no APMC market fee since 2006)", "None", "Private commission agents; unregulated",
                    [lev("Market fee on rice/paddy procurement", "PACS/Vyapar Mandal procurement under state cooperative; no mandi fee", None, "common_practice")], "N/A (no APMC)", [],
                    "Post-repeal: farm-gate private trade; PACS procure paddy/wheat at MSP; Gulabbagh maize market private. Makhana and litchi sold via traders without mandi fee.", "statutory"),
    professional_tax=pt(True, "Bihar Professions, Trades, Callings and Employments Taxation Act 2011", "annual", [(0, 300000, 0), (300001, 500000, 1000), (500001, 1000000, 2000), (1000001, None, 2500)],
                        ["Registration certificate (employer)", "Enrolment certificate (self)"], "Annual/ periodic per rules (verify)", "Annual income slabs.", "verify"),
    road_tax_vehicle=road("8–12% by price (verify)", "8–12% by price (verify)", "EV: 50–75% road tax rebate under Bihar EV policy (verify)"),
    other_state_levies=[lev("Sand mining & e-challan", "Bihar sand (balu) transit via e-challan; royalty per cft", "tax.mining.royalty"), lev("Labour welfare", "Bihar Shops & Establishments", None, "verify")],
    tcs_or_state_specific_compliance=["Prohibition: transport of liquor through Bihar needs transit permit; vehicles seized", "Mines & Geology e-challan for sand/stone"],
    local_billing_practices=["Makhana graded by 'suta' size (4 suta, 5 suta, 6 suta)", "Litchi sold per box/crate", "Maize traded per quintal at Gulabbagh with moisture deduction", "Bills in Hindi with 'Shri Ganeshay Namah'"],
    regional_units=[unit("Bigha (Bihar)", "≈ 27,220 sq ft (20 katha) — varies by district (some 20,000 sq ft)", "unit.bigha", "", "verify"), unit("Katha (kattha)", "≈ 1,361.25 sq ft (20 dhur)", None, "", "verify"),
                    unit("Dhur", "≈ 68.06 sq ft", None, "", "verify"), unit("Decimal (dismil)", "435.6 sq ft = 1/100 acre", "unit.cent_land", "Same as South Indian cent")],
    jurisdiction_and_misc=juris(["Subject to Patna jurisdiction", "Subject to Muzaffarpur jurisdiction"], "Chhath (Oct/Nov) — business holiday week.")))

# ---------------------------------------------------------------- Sikkim
STATES.append(state(
    id="state.SK", name="Sikkim", type="state", gst_state_code="11", legacy_codes=[], gst_tax_type="SGST",
    special_category=sc(True, 2000000, 2000000, 7500000, NE_SC + " Goods ₹20 L (Notification 10/2019-CT exception list), services ₹20 L, composition ₹75 L.", "statutory"), capital="Gangtok",
    major_trade_hubs=[hub("Gangtok", ["tourism, retail"]), hub("Rangpo / Majitar / Melli", ["pharma cluster (Cipla, Sun, Zydus, Torrent etc.)"]), hub("Singtam", ["large cardamom, ginger"]), hub("Nathu La (Sherathang)", ["seasonal India–China border trade mart"])],
    languages=["en", "hi"], billing_language_notes="English official; Nepali (Devanagari) widely used on small bills — Nepali not in registry, treat as hi script.",
    eway_bill=ewb(50000, [], "", "verify", [MBB_EWB]),
    petroleum_vat=fuel(r("22% VAT + ₹4,000/KL cess", 22, cess=["₹4,000/KL cess"]), r("12% VAT + ₹3,500/KL cess", 12, cess=["₹3,500/KL cess"]), r("No commercial airport ATF sales except Pakyong (verify)"), r("No CNG")),
    liquor=liquor("private_retail", "Private bars/shops licensed by Sikkim Excise", None, "verify", "Sikkim Excise Act; distilleries in Rangpo; liquor cheaper than WB"),
    electricity_duty=eduty("verify", "verify", "verify", "Sikkim Power Dept."),
    stamp_duty_registration=stamp("5% (Sikkimese) / higher for others — verify", "verify", "1% (verify)", "verify", notes="Land transfer restricted to Sikkim Subject holders (Revenue Order No. 1)."),
    apmc_mandi=apmc("Sikkim Agricultural Produce Marketing Act 2017? (verify)", "limited", "verify", "None", "verify", notes="Organic state — chemical fertiliser ban; organic certification on produce bills."),
    professional_tax=pt(True, "Sikkim Tax on Professions, Trades, Callings and Employments Act 2006", "monthly", [(0, 20000, 0), (20001, 30000, 125), (30001, 40000, 150), (40001, None, 200)], ["Registration (employer)"], "Monthly", "", "verify"),
    road_tax_vehicle=road("verify", "verify", "verify"),
    other_state_levies=[lev("Tourist permits / environment fee", "Inner Line/Protected Area permits for Nathu La, Tsomgo, North Sikkim; foreigners RAP; Sikkim tourist fee (verify)", "tax.state.tourism_levy", "verify"),
                        lev("Income-tax exemption", "Sikkimese individuals exempt under IT Act 1961 sec 10(26AAA) — relevant for TDS on Sikkim payees (check 2025 Act mapping)", None, "statutory")],
    tcs_or_state_specific_compliance=["Inner Line permits for tourists", "Pharma units in Rangpo cluster claim area-based incentives"],
    local_billing_practices=["Large cardamom per kg/ 'maund'", "Tour operator packages with permit charges as pure-agent reimbursements"],
    regional_units=[unit("Large cardamom maund", "≈ 40 kg (verify)", "unit.maund", "", "verify")],
    jurisdiction_and_misc=juris(["Subject to Gangtok jurisdiction"])))

# ---------------------------------------------------------------- Arunachal Pradesh
STATES.append(state(
    id="state.AR", name="Arunachal Pradesh", type="state", gst_state_code="12", legacy_codes=[], gst_tax_type="SGST",
    special_category=sc(True, 2000000, 2000000, 7500000, NE_SC + " Goods ₹20 L, services ₹20 L, composition ₹75 L.", "statutory"), capital="Itanagar",
    major_trade_hubs=[hub("Itanagar / Naharlagun", ["retail, govt contracts"]), hub("Pasighat", ["orange, ginger"]), hub("Ziro", ["kiwi, rice-fish"]), hub("Tawang", ["tourism"])],
    languages=["en", "hi"], billing_language_notes="English official; Hindi lingua franca.",
    eway_bill=ewb(50000, [], "", "verify", [TS_EWB]),
    petroleum_vat=fuel(r("14.50%", 14.5), r("7.00%", 7.0), r("verify"), r("No CNG")),
    liquor=liquor("private_retail", "Licensed private shops", None, "verify", "Arunachal Excise Act"),
    electricity_duty=eduty("verify", "verify", "verify", "Dept of Power bills."),
    stamp_duty_registration=stamp("6% (verify)", "verify", "verify", "verify", notes="Land belongs to tribal communities; outsiders cannot buy land (BEFR 1873 ILP regime)."),
    apmc_mandi=apmc("Arunachal Pradesh Agricultural Produce Marketing (Regulation) Act 2014? (verify)", "limited", "verify", "None", "verify"),
    professional_tax=NO_PT(), road_tax_vehicle=road("verify", "verify", "verify"),
    other_state_levies=[lev("Inner Line Permit", "ILP fee for Indian visitors (~₹100 per person, e-ILP) — verify", "tax.state.tourism_levy"), lev("Forest transit", "Timber transit (SC-regulated)", "tax.forest.transit_fee")],
    tcs_or_state_specific_compliance=["ILP; Protected Area Permits for foreigners"], local_billing_practices=["Govt-contractor bills dominate; GST TDS by state departments", "Cash-heavy rural trade"],
    regional_units=[], jurisdiction_and_misc=juris(["Subject to Itanagar jurisdiction"], "Gauhati High Court (Itanagar bench).")))

# ---------------------------------------------------------------- Nagaland
STATES.append(state(
    id="state.NL", name="Nagaland", type="state", gst_state_code="13", legacy_codes=[], gst_tax_type="SGST",
    special_category=sc(True, 2000000, 1000000, 7500000, NE_SC + " Services ₹10 L, composition ₹75 L. Goods: commonly printed ₹20 L; strict reading of sec 22 first proviso may give ₹10 L for goods too (state not notified for higher goods limit) — verify.", "verify"), capital="Kohima",
    major_trade_hubs=[hub("Dimapur", ["commercial hub — wholesale for Nagaland & Manipur, railhead"]), hub("Kohima", ["govt, retail, Hornbill festival tourism"])],
    languages=["en", "hi"], billing_language_notes="English official; Nagamese (Assamese-based creole) spoken.",
    eway_bill=ewb(50000, [], "", "verify", [TS_EWB]),
    petroleum_vat=fuel(r("21.75% VAT or ₹16.94/L whichever higher", 21.75, min_l=16.94), r("17.20% VAT or ₹12.83/L whichever higher", 17.2, min_l=12.83), r("ATF Dimapur — verify"), r("No CNG")),
    liquor=liquor("prohibition", "None — Nagaland Liquor Total Prohibition Act 1989 in force (periodic debate on relaxation)", None, "N/A", "Total prohibition; illicit trade widespread", [], "verify"),
    electricity_duty=eduty("verify", "verify", "verify"), stamp_duty_registration=stamp("verify", "verify", "verify", "verify", notes="Art. 371A — land and resources belong to communities."),
    apmc_mandi=apmc("Nagaland Agricultural Produce Marketing (Regulation) Act 1985? (verify)", "limited", "verify", "None", "verify"),
    professional_tax=pt(True, "Nagaland Professions, Trades, Callings and Employments Taxation Act 1968", "monthly", [(0, 4000, 0), (4001, 5000, 35), (5001, 7000, 75), (7001, 9000, 110), (9001, 12000, 180), (12001, None, 208)], ["Registration (employer)"], "", "", "verify"),
    road_tax_vehicle=road("verify", "verify", "verify"),
    other_state_levies=[lev("Inner Line Permit", "ILP required (Dimapur included since 2019); fees for Indian visitors", "tax.state.tourism_levy"), lev("Town committee / municipal levies", "Local trade licences", "tax.local.trade_licence")],
    tcs_or_state_specific_compliance=["ILP"], local_billing_practices=["Dimapur wholesalers bill Manipur buyers inter-state", "Cash-dominant"], regional_units=[],
    jurisdiction_and_misc=juris(["Subject to Dimapur jurisdiction", "Subject to Kohima jurisdiction"])))

# ---------------------------------------------------------------- Manipur
STATES.append(state(
    id="state.MN", name="Manipur", type="state", gst_state_code="14", legacy_codes=[], gst_tax_type="SGST",
    special_category=sc(True, 2000000, 1000000, 7500000, NE_SC + " Services ₹10 L, composition ₹75 L; goods ₹20 L commonly printed (statutory reading may be ₹10 L — verify).", "verify"), capital="Imphal",
    major_trade_hubs=[hub("Imphal (Ima Keithel)", ["women-run market — handloom, food"]), hub("Moreh", ["India–Myanmar border trade (Tamu)"]), hub("Churachandpur", ["retail"])],
    languages=["en", "hi", "bn"], billing_language_notes="Manipuri (Meitei Mayek / Bengali script) on local bills; English official.",
    eway_bill=ewb(50000, [], "", "verify", [TS_EWB]),
    petroleum_vat=fuel(r("25% VAT", 25), r("13.5% VAT", 13.5), r("ATF Imphal — verify"), r("No CNG")),
    liquor=liquor("partial_prohibition", "Manipur Liquor Prohibition Act 1991 relaxed (2022–24) to allow licensed sale in select areas/ hotels (verify)", None, "verify", "verify", [], "verify"),
    electricity_duty=eduty("verify", "verify", "verify", "Prepaid meters widespread (MSPDCL)."), stamp_duty_registration=stamp("verify", "verify", "verify", "verify"),
    apmc_mandi=apmc("None / limited", "limited", "verify", "None", "verify"),
    professional_tax=pt(True, "Manipur Professions, Trades, Callings and Employments Taxation Act 1981", "annual", [(0, 50000, 0), (50001, 75000, 1200), (75001, 100000, 2000), (100001, None, 2500)], ["Registration"], "", "", "verify"),
    road_tax_vehicle=road("verify", "verify", "verify"),
    other_state_levies=[lev("Inner Line Permit", "ILP since Dec 2019", "tax.state.tourism_levy")], tcs_or_state_specific_compliance=["ILP", "Border trade documentation at Moreh ICP"],
    local_billing_practices=["Disruption since 2023 ethnic conflict — supply via Jiribam/Mizoram routes; prices volatile", "Cash-dominant markets"], regional_units=[],
    jurisdiction_and_misc=juris(["Subject to Imphal jurisdiction"])))

# ---------------------------------------------------------------- Mizoram
STATES.append(state(
    id="state.MZ", name="Mizoram", type="state", gst_state_code="15", legacy_codes=[], gst_tax_type="SGST",
    special_category=sc(True, 2000000, 1000000, 7500000, NE_SC + " Services ₹10 L, composition ₹75 L; goods ₹20 L commonly printed (statutory reading may be ₹10 L — verify).", "verify"), capital="Aizawl",
    major_trade_hubs=[hub("Aizawl", ["retail, bamboo, broom grass"]), hub("Zokhawthar / Champhai", ["Myanmar border trade"]), hub("Kolasib / Vairengte", ["entry point from Assam"])],
    languages=["en", "hi"], billing_language_notes="Mizo (Latin script) and English.",
    eway_bill=ewb(50000, ["EWB only for taxable goods above ₹50,000"], "", "verify", [TS_EWB]),
    petroleum_vat=fuel(r("18% + Social Infrastructure & Services Cess ₹2,000/KL + Road Maintenance Cess ₹2,000/KL", 18, cess=["SISC ₹2,000/KL", "Road maintenance cess ₹2,000/KL"]),
                       r("10% + SISC ₹2,000/KL + Road Maintenance Cess ₹2,000/KL", 10, cess=["SISC ₹2,000/KL", "Road maintenance cess ₹2,000/KL"]), r("verify"), r("No CNG")),
    liquor=liquor("prohibition", "None — Mizoram Liquor (Prohibition) Act 2019 (total prohibition, replaced the 2014 MLPC Act regime)", None, "N/A", "Home-made wine (grape) under limited licences? (verify)", [], "verify"),
    electricity_duty=eduty("verify", "verify", "verify"), stamp_duty_registration=stamp("verify", "verify", "verify", "verify"),
    apmc_mandi=apmc("Mizoram Agricultural Produce Marketing (Regulation) Act? (verify)", "limited", "verify", "None", "verify"),
    professional_tax=pt(True, "Mizoram Professions, Trades, Callings and Employments Taxation Act 1995", "monthly", [(0, 5000, 0), (5001, 8000, 75), (8001, 10000, 120), (10001, 12000, 150), (12001, 15000, 180), (15001, None, 208)], ["Registration"], "", "", "verify"),
    road_tax_vehicle=road("verify", "verify", "verify"),
    other_state_levies=[lev("Inner Line Permit", "ILP under BEFR 1873", "tax.state.tourism_levy")], tcs_or_state_specific_compliance=["ILP"],
    local_billing_practices=["Traffic discipline / no-honk culture irrelevant; shop bills often in Mizo", "Imports from Myanmar at Champhai"], regional_units=[],
    jurisdiction_and_misc=juris(["Subject to Aizawl jurisdiction"])))

# ---------------------------------------------------------------- Tripura
STATES.append(state(
    id="state.TR", name="Tripura", type="state", gst_state_code="16", legacy_codes=[], gst_tax_type="SGST",
    special_category=sc(True, 2000000, 1000000, 7500000, NE_SC + " Services ₹10 L, composition ₹75 L; goods ₹20 L commonly printed (statutory reading may be ₹10 L — verify).", "verify"), capital="Agartala",
    major_trade_hubs=[hub("Agartala", ["rubber (2nd largest producer), bamboo, Queen pineapple", "Akhaura ICP — Bangladesh trade"]), hub("Udaipur / Dharmanagar", ["retail, tea"])],
    languages=["bn", "en"], billing_language_notes="Bengali script dominant on bills; Kokborok (Latin/Bengali) spoken.",
    eway_bill=ewb(50000, [], "", "verify", [TS_EWB]),
    petroleum_vat=fuel(r("17.50% VAT + 3% Tripura Road Development Cess", 17.5, cess=["Tripura Road Development Cess 3%"]), r("10.00% VAT + 3% Tripura Road Development Cess", 10, cess=["TRDC 3%"]), r("ATF Agartala — verify"), r("CNG/PNG (TNGCL) VAT — verify")),
    liquor=liquor("private_retail", "Licensed private shops; Tripura State? (verify)", None, "verify", "Tripura Excise Act"),
    electricity_duty=eduty("verify", "verify", "verify", "TSECL bills."), stamp_duty_registration=stamp("5% (verify)", "verify", "verify", "verify"),
    apmc_mandi=apmc("Tripura Agricultural Produce Markets Act 1980", "in_force", "verify", "None", "verify"),
    professional_tax=pt(True, "Tripura Professions, Trades, Callings and Employments Taxation Act 1997", "monthly", [(0, 7500, 0), (7501, 15000, 150), (15001, None, 208)], ["Registration"], "", "", "verify"),
    road_tax_vehicle=road("verify", "verify", "verify"),
    other_state_levies=[lev("Rubber board cess", "Rubber cess abolished 2016 (historic)", None, "verify")], tcs_or_state_specific_compliance=["Border trade via Akhaura ICP; border haats (suspended — verify)"],
    local_billing_practices=["Rubber sheets graded RSS-4/RSS-5 per kg", "Bengali calendar dates; Poila Baisakh haal khata"],
    regional_units=[unit("Kani", "≈ 0.4 acre? (Tripura land unit, 1 kani = 20 ganda — verify)", None, "", "verify"), unit("Ganda", "1/20 kani (verify)", None, "", "verify")],
    jurisdiction_and_misc=juris(["Subject to Agartala jurisdiction"])))

# ---------------------------------------------------------------- Meghalaya
STATES.append(state(
    id="state.ML", name="Meghalaya", type="state", gst_state_code="17", legacy_codes=[], gst_tax_type="SGST",
    special_category=sc(True, 2000000, 2000000, 7500000, NE_SC + " Goods ₹20 L, services ₹20 L, composition ₹75 L.", "statutory"), capital="Shillong",
    major_trade_hubs=[hub("Shillong (Iewduh/Bara Bazar)", ["wholesale, retail"]), hub("Byrnihat (EPIP)", ["ferro-alloys, cement, steel — Assam border"]), hub("East Jaintia Hills", ["cement, limestone, coal (regulated scientific mining 2024+)"]), hub("Dawki", ["Bangladesh border trade (stone, coal)"])],
    languages=["en", "hi"], billing_language_notes="English official; Khasi & Garo (Latin script).",
    eway_bill=ewb(50000, [], "", "verify", [TS_EWB]),
    petroleum_vat=fuel(r("13.5% or ₹13.50/L whichever higher (₹0.10/L pollution surcharge)", 13.5, min_l=13.5, cess=["Pollution surcharge ₹0.10/L"]), r("5% or ₹9.50/L whichever higher (₹0.10/L pollution surcharge)", 5, min_l=9.5, cess=["Pollution surcharge ₹0.10/L"]), r("verify"), r("No CNG")),
    liquor=liquor("private_retail", "Licensed private shops", None, "verify", "Meghalaya Excise Act"),
    electricity_duty=eduty("verify", "verify", "verify", "MePDCL bills."), stamp_duty_registration=stamp("verify", "verify", "verify", "verify", notes="Meghalaya Transfer of Land (Regulation) Act 1971 — land transfer to non-tribals restricted."),
    apmc_mandi=apmc("Meghalaya Agricultural Produce Markets Act 1980", "in_force", "verify", "None", "verify"),
    professional_tax=pt(True, "Meghalaya Professions, Trades, Callings and Employments Taxation Act 1947", "monthly",
                        [(0, 4166, 0), (4167, 6250, 16.5), (6251, 8333, 25), (8334, 12500, 41.5), (12501, 16666, 62.5), (16667, 20833, 83.33), (20834, 25000, 104.16), (25001, 29166, 125), (29167, 33333, 150), (33334, 37500, 175), (37501, 41666, 200), (41667, None, 208)],
                        ["Registration"], "", "Very granular slabs (decimal amounts).", "verify"),
    road_tax_vehicle=road("verify", "verify", "verify"),
    other_state_levies=[lev("Mining royalty / coal transport challan", "Coal & limestone transport challans (NGT-supervised)", "tax.mining.royalty"), lev("Tourist / community fees", "Village councils collect entry fees at waterfalls/caves", "tax.state.tourism_levy")],
    tcs_or_state_specific_compliance=["Coal transport challans (post NGT 2014 ban; scientific mining resumed 2024 — verify)"], local_billing_practices=["Bara Bazar cash trade", "Cement units' large B2B invoices with e-way bills into Assam"], regional_units=[],
    jurisdiction_and_misc=juris(["Subject to Shillong jurisdiction"])))

# ---------------------------------------------------------------- Assam
STATES.append(state(
    id="state.AS", name="Assam", type="state", gst_state_code="18", legacy_codes=[], gst_tax_type="SGST",
    special_category=sc(True, 4000000, 2000000, 15000000, NE_SC + " Assam excluded from sec 22 special category; goods ₹40 L, services ₹20 L; composition ₹1.5 cr per most readings (some lists still show ₹75 L — verify).", "verify"), capital="Dispur (Guwahati)",
    major_trade_hubs=[hub("Guwahati (Fancy Bazar)", ["NE wholesale hub", "Guwahati Tea Auction Centre (GTAC)"]), hub("Sualkuchi", ["muga & pat silk ('Manchester of the East')"]), hub("Jorhat / Dibrugarh / Tinsukia", ["tea gardens, oil (Duliajan, Digboi)"]),
                      hub("Numaligarh / Bongaigaon", ["refineries"]), hub("Silchar", ["Barak valley trade, gateway to Mizoram/Tripura/Manipur"]), hub("Barpeta", ["bell metal (Sarthebari)"])],
    languages=["as", "bn", "en", "hi"], billing_language_notes="Assamese (Bengali-Assamese script) on local bills; Bengali in Barak valley; English corporate.",
    eway_bill=ewb(50000, [], "Assam had temporarily suspended intra-state EWB at times (2019 notification); currently ₹50,000.", "verify", [TS_EWB, MBB_EWB]),
    petroleum_vat=fuel(r("24.77% or ₹18.80/L whichever higher", 24.77, min_l=18.8), r("22.19% or ₹14.60/L whichever higher; rebate ₹1.50/L; minimum tax ₹14.60/L", 22.19, min_l=14.6), r("ATF Guwahati — verify"), r("CNG/PNG (Assam Gas Co., Purba Bharati) — verify")),
    liquor=liquor("private_retail", "Licensed private retail (IMFL 'off' shops); Assam government warehouses", "Assam excise bonded warehouses (verify)", "VAT on liquor (verify)", "Assam Excise Act 2000"),
    electricity_duty=eduty("verify", "verify", "verify", "APDCL bills."),
    stamp_duty_registration=stamp("8.25% (men) — verify", "7.25% women (verify)", "8.5%? (verify)", "verify"),
    apmc_mandi=apmc("Assam Agricultural Produce Market Act 1972 (amended 2020)", "in_force", "Market fee ~1% (verify)", "None", "verify",
                    [lev("Tea", "Tea sold via e-auction (GTAC), private sales; Tea Board levies; Assam Agricultural Income Tax on tea estates", None, "regional_practice")], "verify"),
    professional_tax=pt(True, "Assam Professions, Trades, Callings and Employments Taxation Act 1947", "monthly", [(0, 15000, 0), (15001, 25000, 180), (25001, None, 208)], ["Registration (employer)", "Enrolment"], "Monthly by 28th (verify)", "", "verify"),
    road_tax_vehicle=road("verify", "verify", "verify"),
    other_state_levies=[lev("Assam Taxation (on Specified Lands) Act", "Tax on tea-garden land / green leaf cess (verify)", None, "verify"), lev("Agricultural income tax (tea)", "State tax on agricultural portion of tea income (Rule 8 IT rules: 60% agri)", None, "statutory"),
                        lev("Forest transit", "Timber/bamboo transit passes", "tax.forest.transit_fee")],
    tcs_or_state_specific_compliance=["Tea Board registration, Tea Marketing Control Order; auction broker invoices", "Forest transit passes"],
    local_billing_practices=["Tea auction invoices: lot no., garden mark, grade (BOP, CTC, Orthodox), package count, net kg, broker & warehouse charges", "Bihu (Bohag Bihu mid-April) new-year sales; Assamese calendar", "Muga silk per metre/ mekhela-chador set"],
    regional_units=[unit("Bigha (Assam)", "14,400 sq ft (1,337.8 m²) = 5 katha", "unit.bigha", "Standard Assam conversion", "regional_practice"), unit("Katha", "2,880 sq ft = 20 lessa", None), unit("Lessa (lecha)", "144 sq ft", None), unit("Tola", "11.66 g", "unit.tola")],
    jurisdiction_and_misc=juris(["Subject to Guwahati jurisdiction", "Subject to Kamrup jurisdiction"], "Gauhati High Court principal seat.")))

# ---------------------------------------------------------------- West Bengal
STATES.append(state(
    id="state.WB", name="West Bengal", type="state", gst_state_code="19", legacy_codes=[], gst_tax_type="SGST", special_category=sc(False), capital="Kolkata",
    major_trade_hubs=[hub("Kolkata — Burrabazar / Posta", ["Asia's largest wholesale market — textiles, FMCG, dry fruits, spices"]), hub("Kolkata — Bowbazar", ["gold jewellery (karigars)"]), hub("Kolkata tea auction (J. Thomas etc.)", ["Darjeeling/Dooars tea"]),
                      hub("Howrah", ["foundry, engineering, jute mills, Howrah fish market"]), hub("Siliguri", ["NE/ Nepal/ Bhutan transit, Dooars tea auction"]), hub("Durgapur / Asansol", ["steel, coal"]), hub("Haldia", ["petrochemicals, port"]),
                      hub("Shantipur / Phulia / Dhaniakhali", ["handloom sarees (tant)"]), hub("Murshidabad", ["silk"]), hub("Bishnupur", ["Baluchari sarees, terracotta"]), hub("Malda", ["mango"]), hub("Darjeeling", ["tea (GI)"])],
    languages=["bn", "hi", "en"], billing_language_notes="Bengali script on local bills; Hindi among Marwari traders in Burrabazar; English corporate. Bengali calendar (Bangabda) dates on festival bills.",
    eway_bill=ewb(50000, ["Job work movement exemption existed under earlier notification (verify current)"], "Reduced from ₹1 lakh to ₹50,000 from 1 Dec 2023.", "verify", [MBB_EWB]),
    petroleum_vat=fuel(r("25% or ₹13.12/L whichever higher, as sales tax + ₹1,000/KL cess (20% additional tax on VAT as irrecoverable tax)", 25, min_l=13.12, cess=["₹1,000/KL cess", "20% additional tax on VAT"]),
                       r("17% or ₹7.70/L whichever higher + ₹1,000/KL cess (20% additional tax)", 17, min_l=7.7, cess=["₹1,000/KL cess", "20% additional tax on VAT"]), r("ATF Kolkata 25% (verify)"), r("CNG/PNG VAT (verify)")),
    liquor=liquor("private_retail", "Private 'off' shops, 'on' shops; country spirit", "WBSBCL (West Bengal State Beverages Corporation) — wholesale monopoly",
                  "VAT on liquor (verify)", "Bengal Excise Act 1909"),
    electricity_duty=eduty("ED ~10%? (verify)", "verify", "verify", "WBSEDCL; CESC (Kolkata) bills; 'Hasir Alo' free power for low-consumption domestic."),
    stamp_duty_registration=stamp("5% up to ₹1 cr (urban 6% above ₹1 cr? verify); rural 5%", "No women concession (verify)", "1%", "Lease per WB schedule", notes="WB stamp duty rebate of 2% (2021–2024) expired/withdrawn — historic deeds lower.", sources=["https://www.squareyards.com/blog/stamp-duty-and-registration-charges-guide"]),
    apmc_mandi=apmc("West Bengal Agricultural Produce Marketing (Regulation) Act 1972", "in_force", "Market fee low (~0.25–1%) — verify", "None",
                    "Aratdar commission (verify)", [lev("Rural Employment Cess on tea", "Under WB Rural Employment & Production Act — on tea dispatched (verify current rate/ waivers)", None, "verify")],
                    "Partially (WB never adopted model APMC fully)", ["Mandi sale slip"], "Jute: raw jute traded per quintal; JCI procurement; jute bales 180 kg."),
    professional_tax=pt(True, "West Bengal State Tax on Professions, Trades, Callings and Employments Act 1979 (Schedule substituted 16 Sep 2026)", "monthly",
                        [(0, 20000, 0), (20001, 30000, 100), (30001, 50000, 140), (50001, 100000, 170), (100001, None, 208)],
                        ["Enrolment Certificate (EC)", "Registration Certificate (RC) for employers"], "Monthly by 21st of following month",
                        "New schedule from 1 Oct 2026 (salary of each month taxed on slab in force). Old schedule (Apr–Sep 2026 and earlier): ≤₹10,000 nil; ₹10,001–15,000 ₹110; ₹15,001–25,000 ₹130; ₹25,001–40,000 ₹150; >₹40,000 ₹200. BSF personnel posted in WB exempted (2026).", "verify",
                        ["https://www.taxaj.com/learn/west-bengal-professional-tax-new-slabs-2026/", "https://wbxpress.com/schedule-rates-tax-professions-trades-callings-employments-2026/"]),
    road_tax_vehicle=road("verify", "By cc/ price — one-time; verify", "EV: road tax waiver (WB EV policy 2021 — verify)"),
    other_state_levies=[lev("WB Labour Welfare Fund", "Employer contribution enhanced (Deloitte alert); employee ₹3, employer ₹15 half-yearly? (verify)", None, "verify"),
                        lev("Kolkata Municipal trade licence ('Certificate of Enlistment')", "KMC annual enlistment fee printed on shop bills", "tax.local.trade_licence", "common_practice"),
                        lev("Entertainment-cum-amusement tax (local)", "Post-GST WB levies local amusement tax on cable/DTH? (verify)", "tax.state.entertainment_local", "verify")],
    tcs_or_state_specific_compliance=["Sand mining e-challan (WBMDTCL portal)", "Tea Board auction compliance", "Jute packaging (JPMA) mandatory for food grains"],
    local_billing_practices=["Poila Baisakh (mid-April) 'Haal Khata' — new red ledger opened, customers clear dues, get sweets & calendar", "Akshaya Tritiya also used for haal khata by some", "Bowbazar gold: bhori/ana/rati weights; 'making' + 'wastage' (khad)", "Burrabazar Marwari 'gaddi' — dalal, hundi, 'dhara' credit", "Tea auction invoices with broker, lot, grade", "Fish priced per kg at Howrah/Sealdah wholesale"],
    regional_units=[unit("Bhori (bhari)", "11.66 g = 1 tola (gold)", "unit.tola", "Kolkata jewellers quote per bhori; 16 ana = 1 bhori; 1 ana ≈ 0.729 g; 1 rati ≈ 0.1215 g", "regional_practice"),
                    unit("Bigha (WB)", "14,400 sq ft (20 katha) = 1,337.8 m²", "unit.bigha", "", "regional_practice"), unit("Katha (kottah)", "720 sq ft (16 chhatak)", None), unit("Chhatak (land)", "45 sq ft", None),
                    unit("Decimal (dismil / satak)", "435.6 sq ft = 1/100 acre", "unit.cent_land"), unit("Maund (mon)", "≈ 37.32 kg (Bengal maund, 40 seer)", "unit.maund"), unit("Jute bale", "180 kg", "unit.bale", "", "common_practice")],
    jurisdiction_and_misc=juris(["Subject to Kolkata jurisdiction", "Subject to Calcutta High Court jurisdiction", "Subject to Siliguri jurisdiction"], "Durga Puja (Oct) — 4–5 day business holiday; payment due dates slip.")))

# ---------------------------------------------------------------- Jharkhand
STATES.append(state(
    id="state.JH", name="Jharkhand", type="state", gst_state_code="20", legacy_codes=[{"code": "20", "note": "Created 15 Nov 2000 from Bihar."}], gst_tax_type="SGST", special_category=sc(False), capital="Ranchi",
    major_trade_hubs=[hub("Jamshedpur", ["steel (Tata Steel), auto (Tata Motors), Adityapur auto-components"]), hub("Dhanbad / Jharia", ["coal (BCCL), coke, refractories"]), hub("Bokaro", ["steel (SAIL)"]),
                      hub("Ranchi", ["HEC, wholesale, lac"]), hub("Khunti", ["lac"]), hub("Godda / Sahebganj", ["stone chips, power"]), hub("Bhagalpur-border tasar belt (Kharsawan)", ["tasar silk"])],
    languages=["hi", "en", "ur", "bn"], billing_language_notes="Hindi Devanagari; Bengali in border districts.",
    eway_bill=ewb(100000, ["Specified goods stay at ₹50,000 (verify list)"], "₹1 lakh for goods other than specified goods (notification 26-09-2018).", "verify", [TS_EWB, MBB_EWB], special_limits=[{"goods": "specified goods", "threshold": 50000}]),
    petroleum_vat=fuel(r("22% on sale price or ₹17/L whichever higher + ₹1/L cess", 22, min_l=17, cess=["₹1/L cess"]), r("22% or ₹12.50/L whichever higher + ₹1/L cess", 22, min_l=12.5, cess=["₹1/L cess"]), r("ATF Ranchi — verify"), r("CNG/PNG VAT — verify")),
    liquor=liquor("private_retail", "Private licensees via lottery under 2025 excise policy (2022–25 JSBCL ran retail via placement agencies) — verify", "JSBCL (Jharkhand State Beverages Corporation) — wholesale", "VAT on liquor (verify)", "Jharkhand Excise Act 1915 (as adapted)"),
    electricity_duty=eduty("verify", "verify", "verify", "JBVNL bills."),
    stamp_duty_registration=stamp("4% stamp + 3% registration (verify)", "Women: ₹1 token registration scheme (2017) withdrawn 2020 — verify", "3%", "verify"),
    apmc_mandi=apmc("Jharkhand State Agricultural Produce Marketing (Development & Regulation) Act 2022", "reintroduced",
                    "2% on non-perishable, 1% on perishable (JSAMB) — traders opposed; operational status verify", "None", "verify",
                    notes="Market fee abolished 2015, reintroduced via 2022 Act amid trader protests (FJCCI).", conf="verify"),
    professional_tax=pt(True, "Jharkhand Tax on Profession, Trades, Callings and Employments Act 2011", "annual", [(0, 300000, 0), (300001, 500000, 1200), (500001, 800000, 1800), (800001, 1000000, 2100), (1000001, None, 2500)], ["Registration", "Enrolment"], "", "", "verify"),
    road_tax_vehicle=road("verify", "verify", "verify"),
    other_state_levies=[lev("Mining royalty, DMF, NMET", "Coal, iron ore, bauxite; JIMMS e-challan/ transit", "tax.mining.royalty"), lev("Jharkhand Minerals Bearing Land Cess", "Cess on mineral-bearing land (Jharkhand Mineral Bearing Lands Cess Act 2024 — verify)", None, "verify")],
    tcs_or_state_specific_compliance=["JIMMS (Jharkhand Integrated Mines & Minerals Management System) e-challan/transit pass", "Coal sale via CIL e-auction; TCS 1% on coal (IT 206C / sec 394)"],
    local_billing_practices=["Coal invoices with grade (G1–G17), GCV, royalty, DMF, NMET, forest permit fee, 'evacuation facility charge'", "Lac traded per kg/maund", "Adityapur auto-component job-work challans"],
    regional_units=[unit("Decimal (dismil)", "435.6 sq ft", "unit.cent_land"), unit("Katha (Ranchi)", "≈ 720 sq ft? (verify)", None, "", "verify"), unit("Bigha", "varies (verify)", "unit.bigha", "", "verify")],
    jurisdiction_and_misc=juris(["Subject to Ranchi jurisdiction", "Subject to Dhanbad jurisdiction", "Subject to Jamshedpur jurisdiction"])))

# ---------------------------------------------------------------- Odisha
STATES.append(state(
    id="state.OD", name="Odisha", type="state", gst_state_code="21", legacy_codes=[{"code": "21", "note": "State renamed from Orissa (2011); ISO code changed OR → OD; old bills say 'Orissa'."}], gst_tax_type="SGST", special_category=sc(False), capital="Bhubaneswar",
    major_trade_hubs=[hub("Cuttack", ["silver filigree (tarakasi), wholesale (Chandni Chowk Cuttack)"]), hub("Bhubaneswar", ["IT, retail"]), hub("Rourkela / Kalinganagar / Angul", ["steel, aluminium (NALCO Angul), ferro-alloys"]),
                      hub("Paradip", ["port, refinery, fertiliser"]), hub("Keonjhar / Joda / Barbil", ["iron & manganese ore"]), hub("Talcher / Jharsuguda", ["coal, aluminium (Vedanta)"]), hub("Sambalpur / Bargarh", ["Sambalpuri ikat; paddy"]),
                      hub("Berhampur", ["silk (Berhampuri patta), cashew"]), hub("Puri / Pipili", ["appliqué, tourism"])],
    languages=["or", "en", "hi"], billing_language_notes="Odia script on local bills; English corporate.",
    eway_bill=ewb(50000, ["Cases without EWB listed in Odisha public notice (verify)"], "", "verify", [TS_EWB, MBB_EWB]),
    petroleum_vat=fuel(r("28% VAT", 28), r("24% VAT", 24), r("ATF Bhubaneswar — concessional (verify)"), r("CNG/PNG VAT — verify")),
    liquor=liquor("private_retail", "Private OFF/ON shops via lottery/auction", "OSBC (Odisha State Beverages Corporation) — wholesale", "VAT on liquor (verify)", "Odisha Excise Act 2008"),
    electricity_duty=eduty("ED ~4% domestic? (verify)", "verify", "verify", "TP Central/ Western/ Southern/ Northern Odisha Distribution (Tata Power) bills."),
    stamp_duty_registration=stamp("5% stamp + 2% registration (men)", "Women 4%", "2%", "verify"),
    apmc_mandi=apmc("Odisha Agricultural Produce Markets Act 1956", "in_force", "Market fee 1–2% (verify)", "None", "verify",
                    [lev("Kendu leaf monopoly", "State trades kendu leaf through OFDC/ Kendu Leaf Org; TCS 5% on tendu leaves (IT 206C/sec 394)", None, "statutory")], "verify", ["Paddy procurement token (P-PAS)"], "Paddy procured via PACS/ mandis under OSCSC P-PAS online system."),
    professional_tax=pt(True, "Odisha State Tax on Professions, Trades, Callings and Employments Act 2000", "annual", [(0, 160000, 0), (160001, 300000, 1500), (300001, None, 2500)], ["Registration (employer)", "Enrolment"], "Monthly deduction ₹125 / ₹200 (₹300 in last month) — verify", "", "verify"),
    road_tax_vehicle=road("verify", "verify", "EV: road tax & registration waiver under Odisha EV Policy (verify)"),
    other_state_levies=[lev("Mining royalty/DMF/NMET + i3MS", "Integrated Mines & Minerals Management System e-permits/ transit passes", "tax.mining.royalty"), lev("Odisha Rural Infrastructure and Socio-Economic Development (ORISED) tax", "Tax on mineral-bearing land (historic, struck down? verify)", None, "verify")],
    tcs_or_state_specific_compliance=["i3MS e-permit and e-transit pass for minerals", "Kendu leaf state monopoly; sal seed via OFDC"],
    local_billing_practices=["Pana Sankranti (Odia new year, mid-April) / Akshaya Tritiya — new ledgers ('halkhata')", "Cuttack silver filigree priced per tola + making", "Mineral invoices with grade (Fe%), royalty, DMF, NMET"],
    regional_units=[unit("Decimal (gunth? dismil)", "435.6 sq ft = 1/100 acre", "unit.cent_land"), unit("Bhari (gold)", "11.66 g (= tola)", "unit.tola", "", "regional_practice"), unit("Mana / Bati (land)", "Traditional; 1 bati = 20 mana (verify sizes)", None, "", "verify")],
    jurisdiction_and_misc=juris(["Subject to Cuttack jurisdiction", "Subject to Bhubaneswar jurisdiction"], "Orissa High Court at Cuttack; Rath Yatra (Jun/Jul) holiday in Puri.")))
