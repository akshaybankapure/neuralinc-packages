from mandi_b import *
from mylib import write

def sub(k, name, notes, specifics):
    return {"id": f"vert.{V}.{k}", "name": name, "notes": notes, "billing_specifics": specifics}

subsegments = [
 sub("grain_mandi_msp", "Grain mandi — govt procurement at MSP (wheat, paddy)", "PB/HR/MP/UP/CG/OD/TS/AP/RJ/BR procurement by FCI and state agencies through arhatiyas (PB/HR) or PACS/societies (MP/CG/OD/TS/AP).",
     ["Rate = MSP (+ state bonus); farmer gets J-form / procurement slip and DBT payment", "Arhatiya bills agency: MSP value + arhat 2.5% + market fee + RDF + mandi labour per cost sheet", "Bags supplied by agency (B-twill jute 50 kg wheat; paddy 37.5 kg PB — verify)", "FAQ specs: moisture, FM, damaged, shrivelled; relaxed norms with value cut in rain years"]),
 sub("grain_mandi_private", "Grain / oilseed / pulses mandi — private open auction (kacha & pakka arhatiya)", "Open auction (khuli boli) or tender/eNAM bidding; kacha arhatiya acts for farmer, pakka arhatiya buys on own account/for upcountry principals.",
     ["Farmer patti: net qtl × boli rate − utrai/tulai (farmer side) − advances", "Buyer bill: value + market fee + cess + arhat + hamali/bharai/silai/ladai + bardana + sutli", "Oilseeds/dried spices sold onward by registered trader at 5% GST", "Dharmada/gaushala/munimi customary lines in RJ/GJ/MP"]),
 sub("fnv_mandi", "Fruit & vegetable mandi (Azadpur, Vashi, Koyambedu, Okhla, Gaddiannaram, Bowenpally, KR Market)", "Commission agents auction per crate/box/lot; patti settlement to farmer, often same day or weekly.",
     ["Rate per crate/box/kg/lot ('daag'); auctions by open cry or 'hatha' (secret finger-under-cloth bidding)", "Commission 6–10% (deducted from farmer by custom, buyer-paid by law in DL/MH — verify)", "Patti: gross − commission − labour − crate − bhada − market fee if passed on", "Payment mostly cash/UPI, sometimes weekly 'hisaab'"]),
 sub("flower_mandi", "Flower markets (Ghazipur, Dadar, KR Market Bengaluru, Koyambedu, Mallick Ghat Kolkata)", "Per kg/bunch/100 stems; commission 10–12.5%; very perishable.",
     ["Rate per kg (marigold, jasmine 'malli'), per bunch (rose, gerbera), per 100 stems", "Commission higher than vegetables", "Daily patti"]),
 sub("spice_markets", "Spices — cardamom e-auction (KL/TN), turmeric (Erode, Nizamabad, Sangli, Basmat), chilli (Guntur, Byadgi, Warangal), cumin/fennel/isabgol (Unjha), pepper (Kochi)", "Specialised yards and Spices Board e-auctions.",
     ["Cardamom: e-auction, lots of graded capsules, auctioneer/pooling commission ≈1% (verify); dried cardamom 5% GST", "Turmeric: per qtl, 'finger/bulb' grades, Erode open auction with traders' association commission; dried turmeric 5% (fresh exempt)", "Chilli: Guntur yard per qtl by variety (Teja, 334, Byadgi), cold storage rent", "Cumin: Unjha yard, kasar/dalali, 5% on onward sale"]),
 sub("cotton_kapas", "Cotton (kapas) — CCI MSP operations and private ginners", "Kapas bought per qtl at APMC yards or ginning factories; CCI buys at MSP when prices fall below.",
     ["Moisture-based price cut (CCI: 8% norm, cut to 12%)", "Raw cotton 5% under RCM when bought from agriculturist", "Lint sold per candy (355.6 kg), bales 170 kg — see vert.agro_processing"]),
 sub("tea_auctions", "Tea auctions (Guwahati, Kolkata, Siliguri, Jalpaiguri, Coonoor, Coimbatore, Kochi)", "Brokers sell gardens' made tea by lots through e-auction; account sale to seller, invoice to buyer.",
     ["Lot = packages × net kg; price per kg", "Seller account sale: proceeds − brokerage (≈1%) − warehouse/sampling + GST 5% collected on tea", "Brokerage/warehouse 18% GST (made tea not agri produce — verify)", "Prompt day for buyer payment (~13 days — verify)"]),
 sub("coffee_rubber_arecanut", "Coffee curing/trading, natural rubber dealers, arecanut (CAMPCO/MAMCOS/TSS)", "Plantation crops sold through cooperatives, dealers, auctions.",
     ["Coffee: per 50 kg bag (cherry/parchment), out-turn ratios; raw coffee beans (verify GST)", "Rubber: RSS grades per kg, Rubber Board daily price; natural rubber 5%", "Arecanut: chali/red (rashi) per qtl, coop auctions with commission; arecanut 5% (verify)"]),
 sub("tobacco_auctions", "FCV tobacco auctions (Tobacco Board, AP & KA)", "Growers' bales sold at board platforms by e-auction to registered buyers (ITC, GPI, exporters).",
     ["Per kg by grade; bale numbers; board service charges", "RCM GST on tobacco leaves by buyer (verify rate post 1 Feb 2026)", "Penalty on unauthorised crop"]),
 sub("non_apmc_states", "Non-APMC / deregulated markets (Bihar, Kerala, NE, islands)", "Bihar repealed APMC Act in 2006; Kerala never had one; private haats, vyapar mandals, PACS procurement.",
     ["No market fee; informal 'kacha parchi'", "Commission/dalali by private agents", "PACS/vyapar mandal procurement at MSP (Bihar paddy)"]),
 sub("enam_online", "eNAM / state e-mandis (Karnataka UMP/ReMS, Haryana e-Kharid, MP e-mandi)", "Online lot creation, assaying, bidding, e-payment.",
     ["Lot ID, assaying parameters on invoice", "Payment via gateway to farmer account", "Inter-mandi trade may attract fee of selling mandi state"]),
 sub("farmer_credit_village", "Village beopari / kachha arhatiya credit (khaad-beej udhaar)", "Nano-scale buyers financing inputs, buying at harvest at farm gate.",
     ["Kacha parchi: weight, rate, dhalta, net", "Netting of udhaar + byaj at harvest", "No GST, no market fee (if outside yard or in non-APMC state)"]),
]

hsn_sac = [
 {"code": "1001", "description": "Wheat and meslin (unbranded, not pre-packaged labelled)", "gst_rate_pct": 0, "notes": "Pre-packaged & labelled (≤25 kg) attracted 5% from Jul 2022; GST 2.0 status verify.", "confidence": "verify"},
 {"code": "1006", "description": "Paddy / rice (unbranded)", "gst_rate_pct": 0, "notes": "Paddy (1006 10) nil. Pre-packaged labelled rice 5% (verify GST 2.0).", "confidence": "verify"},
 {"code": "1005", "description": "Maize", "gst_rate_pct": 0, "notes": "", "confidence": "statutory"},
 {"code": "1007", "description": "Jowar (sorghum)", "gst_rate_pct": 0, "notes": "", "confidence": "statutory"},
 {"code": "1008", "description": "Bajra, ragi, other millets", "gst_rate_pct": 0, "notes": "", "confidence": "statutory"},
 {"code": "1003", "description": "Barley", "gst_rate_pct": 0, "notes": "", "confidence": "statutory"},
 {"code": "0713", "description": "Dried leguminous vegetables — pulses (gram, tur, moong, urad, masoor), unbranded", "gst_rate_pct": 0, "notes": "Pre-packaged labelled 5% (verify).", "confidence": "verify"},
 {"code": "0701-0714", "description": "Fresh vegetables (potato, onion, tomato…)", "gst_rate_pct": 0, "notes": "Fresh/chilled; dried/dehydrated vegetables 5%.", "confidence": "statutory"},
 {"code": "0801-0814", "description": "Fresh fruits", "gst_rate_pct": 0, "notes": "Dried fruits/nuts mostly 5%; fresh coconut nil.", "confidence": "statutory"},
 {"code": "0603", "description": "Cut flowers, fresh", "gst_rate_pct": 0, "notes": "", "confidence": "statutory"},
 {"code": "1201", "description": "Soybean (other than for sowing)", "gst_rate_pct": 5, "notes": "Seeds for sowing nil.", "confidence": "verify"},
 {"code": "1202", "description": "Groundnut (in shell/shelled), not roasted", "gst_rate_pct": 5, "notes": "", "confidence": "verify"},
 {"code": "1205", "description": "Rapeseed / mustard (sarson)", "gst_rate_pct": 5, "notes": "", "confidence": "verify"},
 {"code": "1207", "description": "Other oilseeds (sesame/til, castor, cotton seed, niger, sunflower)", "gst_rate_pct": 5, "notes": "", "confidence": "verify"},
 {"code": "0904", "description": "Pepper; dried chillies", "gst_rate_pct": 5, "notes": "Fresh green chilli nil.", "confidence": "statutory"},
 {"code": "0908", "description": "Nutmeg, mace, cardamom (dried)", "gst_rate_pct": 5, "notes": "", "confidence": "statutory"},
 {"code": "0909", "description": "Seeds of anise, coriander, cumin, fennel", "gst_rate_pct": 5, "notes": "", "confidence": "statutory"},
 {"code": "0910", "description": "Ginger, turmeric (dried), other spices", "gst_rate_pct": 5, "notes": "Fresh ginger/turmeric nil.", "confidence": "statutory"},
 {"code": "0901", "description": "Coffee beans, not roasted", "gst_rate_pct": 0, "notes": "Unroasted coffee beans believed exempt; roasted 5% — verify.", "confidence": "verify"},
 {"code": "0902", "description": "Tea (made tea, CTC/orthodox/green)", "gst_rate_pct": 5, "notes": "Green tea leaves (unprocessed, bought leaf) nil — verify.", "confidence": "verify"},
 {"code": "0802 80", "description": "Areca nuts", "gst_rate_pct": 5, "notes": "", "confidence": "verify"},
 {"code": "1203", "description": "Copra", "gst_rate_pct": 5, "notes": "", "confidence": "verify"},
 {"code": "5201", "description": "Cotton, not carded or combed (kapas/lint)", "gst_rate_pct": 5, "notes": "RCM when supplied by agriculturist.", "confidence": "verify"},
 {"code": "4001", "description": "Natural rubber (RSS, latex)", "gst_rate_pct": 5, "notes": "", "confidence": "verify"},
 {"code": "2401", "description": "Unmanufactured tobacco; tobacco leaves", "gst_rate_pct": 40, "notes": "Unmanufactured tobacco listed at 40% from 1 Feb 2026; tobacco leaves sold by grower historically 5% under RCM — verify current entry.", "confidence": "verify"},
 {"code": "5303", "description": "Raw jute", "gst_rate_pct": 0, "notes": "Raw jute nil; JCI MSP operations.", "confidence": "verify"},
 {"code": "9961", "description": "Wholesale trade services on fee/commission (commission agent)", "gst_rate_pct": 0, "notes": "Exempt for agricultural produce; 18% otherwise.", "confidence": "verify"},
 {"code": "9986", "description": "Support services to agriculture (loading, unloading, packing, storage, warehousing, weighing of agri produce)", "gst_rate_pct": 0, "notes": "Exempt for agricultural produce (verify entry scope).", "confidence": "verify"},
 {"code": "9967", "description": "Storage and warehousing", "gst_rate_pct": 18, "notes": "Exempt for agricultural produce; 18% for processed goods/made tea.", "confidence": "verify"},
]

scale_variations = {
 "scale.nano": "Village beopari or kacha arhatiya with a bahi and a mechanical kanta: handwritten kacha parchi (weight, bhav, dhalta, net, rakam), nets khaad-beej udhaar and byaj, pays cash/UPI; no GST registration (exempt produce), no market fee if outside yard or in Bihar/Kerala. Bills in Hindi/Marwari/Gujarati script, maund or quintal.",
 "scale.micro": "Single-licence arhatiya in a yard: printed J-form/patti booklets, carbon copies, I-form to traders, market fee register; 1–2 munims; often Excel or Marg/Busy 'Mandi' modules; GST only if dealing oilseeds/spices > threshold.",
 "scale.small": "Established commission agent firm handling procurement (PB/HR) and private sales: portal J-forms (Anaaj Kharid/e-Kharid), DBT payment files, mandi software with patti printing, bank OD limits, labour gang accounting, Tally for GST on taxable lines.",
 "scale.medium": "Pakka arhatiya / trader-stockist buying across mandis, warehousing and selling to millers/exporters: GST tax invoices at 5% for oilseeds/spices, e-way bills, 194Q TDS, e-invoice above ₹5 cr, warehouse receipts and pledge finance.",
 "scale.large": "Large processors/exporters (millers, solvent plants, spice exporters) with licensed buyers in many APMCs, direct purchase centres/private market yards (where state law allows), SAP/ERP with mandi-wise fee computation, RCM self-invoices for cotton.",
 "scale.enterprise_listed": "Listed agri-businesses (ITC e-Choupal, AWL/Adani Wilmar, Cargill, Olam/ofi, LT Foods) — direct farm-gate procurement under private market licences, eNAM/e-mandi integration, digital weighbridges, contract farming, ERP-generated purchase bills with mandi fee and cess per state, farmer payment via bank APIs.",
}

role_variations = {
 "role.farmer_producer": "Seller: receives J-form/patti or procurement slip; pays no market fee by law (buyer-paid) but customary deductions (utrai, tulai, dharmada, F&V commission) may appear; not liable to GST registration.",
 "role.commission_agent": "Kacha arhatiya / aadhti / adatya: auctions farmer's produce, issues J-form to farmer and I-form to buyer, collects market fee & commission from buyer, often finances farmers; commission on agri produce GST-exempt.",
 "role.trader_stockist": "Pakka arhatiya / vyapari: buys on own account, pays market fee, resells with bill of supply (exempt) or tax invoice (5% items); maintains stock limits disclosures.",
 "role.wholesaler": "Upcountry wholesaler buying through pakka arhatiya on commission ('kharid aadhat'); receives bill with value + all mandi expenses ('kharcha') + commission.",
 "role.manufacturer": "Miller/processor (rice/flour/dal/oil/ginner): licensed buyer in mandi or private yard; may do custom milling for govt; pays RCM on kapas; deducts 194Q.",
 "role.exporter": "Buys through mandis/arhatiyas or direct; needs quality certificates, phytosanitary; zero-rated exports; 194Q TDS on purchases.",
 "role.retailer": "Buys F&V/grains in mandi for retail (sabzi wala, kirana); pays crate/bag-based price incl. commission; usually unregistered.",
 "role.cooperative_society": "PACS/LAMPS/vyapar mandal/marketing society procuring at MSP or pooling (cardamom, arecanut CAMPCO, cotton federations); issues token/slip; commission from agency.",
 "role.auctioneer": "Licensed auctioneer (spices e-auction, tea auction organiser/broker, Tobacco Board platform) charging % fee; account sale to seller.",
 "role.broker": "Dalal connecting buyers and sellers in grain/spice/cotton trade, earns dalali (buyer side) — exempt for agri produce.",
}

def sv(st, detail, terms, conf="verify"):
    return {"state": st, "detail": detail, "terms": terms, "confidence": conf}

state_variations = [
 sv("state.PB", "Punjab Agricultural Produce Markets Act 1961. Wheat/paddy procured by PUNGRAIN, MARKFED, PUNSUP, PSWC, FCI through ~28,000 arhtiyas. Buyer bill: MSP + arhat 2.5% + market fee 3% + RDF up to 3% (Centre reimburses less — dispute) + mandi labour per cost sheet. J-form issued online via Anaaj Kharid portal; farmer paid by DBT since RMS 2021-22. Paddy bag 37.5 kg, wheat 50 kg (verify). Basmati private trade with lower fee for some years.", ["aarhtiya", "aadhat", "kanak", "jhona", "J-form", "palledari", "boriyan", "mandi board"]),
 sv("state.HR", "Haryana: HSAMB; market fee 2% (some crops 1%), HRDF 2% (verify); e-Kharid portal and Meri Fasal Mera Byora registration mandatory for MSP sale; J-form online; Bhavantar Bharpai (price-deficiency) for vegetables/bajra. Agencies: HAFED, HSWC, Food & Supplies, FCI.", ["aadhti", "e-Kharid", "MFMB", "gate pass", "6R", "HRDF"]),
 sv("state.UP", "UP Mandi Parishad: mandi shulk reduced to 1% + development cess 0.5% in 2020 (verify current); many F&V delisted from fee; e-mandi; govt wheat/paddy purchase through food dept/PCF/UPSS centres with online registration; 'dhalta' and 'karda' disputes common.", ["aadhat", "mandi shulk", "vikas cess", "dhalta", "galla mandi", "anaj"]),
 sv("state.MP", "MP Krishi Upaj Mandi Adhiniyam 1972; mandi fee 1.5% (cut to 0.5% for a period in 2020) + nirashrit shulk ≈0.2% (verify); e-Uparjan for wheat procurement at MSP + bonus; Sauda Patrak (2020) allows farm-gate private purchase; Bhavantar Bhugtan Yojana (2017-18) for price deficiency; soybean/chana/wheat heavy.", ["sauda patrak", "e-Uparjan", "mandi shulk", "nirashrit", "dalali", "tulai"]),
 sv("state.RJ", "Rajasthan Agricultural Produce Markets Act 1961; mandi fee ≈1.6% on food grains/oilseeds (lower on some), plus Krishak Kalyan Fee 1% (0.5% on some items) from 2020 (verify); customary dharmada/gaushala; mustard, guar, cumin (Merta/Nagaur/Jodhpur), isabgol; Kota/Bundi paddy and soybean.", ["krishak kalyan fee", "dharmado", "kasar", "karda", "aadat", "mandi shulk"]),
 sv("state.GJ", "Gujarat APMC Act 1963 (amended 2020 — fee only inside market yard); market fee ≈ ₹0.5–1 per ₹100 varies by APMC (verify); Unjha (cumin, fennel, isabgol), Rajkot/Gondal (groundnut, cotton, chilli), Junagadh; terms: adat, dalali, kasar, kantan, cess; settlement often weekly with vatav.", ["aadat", "dalali", "kasar", "vatav", "cess", "kantan", "guni"]),
 sv("state.MH", "Maharashtra APMC Act 1963: market fee ≈ ₹1.05 per ₹100 (varies; verify) + supervision fee ≈0.05%; F&V and onion-potato delisted from APMC regulation (2016) but trade continues in yards; Lasalgaon onion auction; Vashi (Navi Mumbai) APMC; mathadi levy on hamali; adat (commission) on vegetables recovered from buyer post-2016 (verify).", ["adat", "hamali", "mathadi", "tolai", "mapadi", "patti", "cess", "pote"]),
 sv("state.KA", "Karnataka APMC Act 1966: market fee changed repeatedly (1.5% → 0.35% in 2020 amendment → partly restored after 2023 repeal of amendment — verify current); Unified Market Platform (ReMS) online trading; arecanut via CAMPCO/MAMCOS/TSS; FCV tobacco auctions at Mysuru/Periyapatna/Hunsur; coffee curing in Chikkamagaluru/Kodagu.", ["dalali", "UMP", "ReMS", "rashi", "chali", "kamishan"]),
 sv("state.TN", "TN Agricultural Produce Marketing (Regulation) Act 1987: market fee 1% on notified produce (verify); regulated markets under market committees; Uzhavar Sandhai farmer markets (no commission); Koyambedu wholesale F&V commission ≈10% (verify); Erode turmeric auctions; Bodinayakanur cardamom e-auction; Coonoor/Coimbatore tea auctions.", ["kamishan", "thuragu", "uzhavar sandhai", "mandi", "moottai", "elam"]),
 sv("state.KL", "Kerala: no APMC Act — no market fee; private traders and cooperatives (VFPCK swasraya karshaka samithis, Kerafed, Marketfed); Spices Board cardamom e-auctions (Puttady) with auctioneer commission; Kochi tea auction; rubber dealers by Rubber Board grades; paddy procured by Supplyco with PRS (paddy receipt sheet) and bank loans.", ["lelam", "commission", "PRS", "Supplyco", "RSS-4", "kurumulaku"]),
 sv("state.AP", "AP (Agricultural Produce & Livestock) Markets Act 1966: market fee 1%; Guntur chilli yard (Asia's largest) with commission (adithi) ≈2% from buyer; Tobacco Board FCV auctions (Prakasam/Nellore/Ongole); paddy procurement via RBKs and AP Civil Supplies Corporation.", ["adithi", "market fee", "RBK", "thookam", "bastalu", "velam"]),
 sv("state.TS", "Telangana: market fee 1%; Nizamabad turmeric, Warangal Enumamula chilli/cotton, Badepally; paddy via IKP/PACS centres of TS Civil Supplies at MSP + bonus for fine varieties (verify); CCI cotton purchase.", ["market cess", "commission", "IKP", "thema", "patti"]),
 sv("state.WB", "WB Agricultural Produce Marketing (Regulation) Act 1972 with limited regulated markets; Krishak Bazars; aratdar system; paddy procurement through CPCs; Kolkata/Siliguri/Jalpaiguri tea auctions; jute via JCI at MSP; Mallick Ghat flower market.", ["aratdar", "dalali", "bosta", "mon", "CPC", "chitha"]),
 sv("state.BR", "Bihar repealed the APMC Act in 2006: no market fee; private mandis (Gulabbagh Purnea maize, Musallahpur Patna), vyapar mandals and PACS procure paddy/wheat at MSP; makhana (Darbhanga) and litchi trade via commission agents.", ["vyapar mandal", "PACS", "dalali", "kacha parchi", "dhalta"], "statutory"),
 sv("state.OD", "Odisha APMC Act 1956; paddy procured by OSCSC via PACS/WSHGs with P-PAS token system; 'katni-chhatni' (unauthorised weight cuts by millers) is a recurring complaint; market fee on notified items (verify rate).", ["katni chhatni", "P-PAS", "token", "PACS", "mandi"]),
 sv("state.CG", "Chhattisgarh: paddy procurement through cooperative societies at MSP + state input assistance (Krishak Unnati / earlier Rajiv Gandhi Kisan Nyay — verify current ₹/qtl); mandi fee ≈2% + krishak kalyan shulk (verify).", ["samiti", "token", "dhan", "mandi shulk", "krishak kalyan"]),
 sv("state.JH", "Jharkhand: APMC fee abolished (2015) then reintroduced by Krishi Upaj aur Pashudhan Vipanan Act 2022 at ≈2% (traders protested — verify current); paddy procurement via LAMPS/PACS.", ["mandi shulk", "LAMPS", "vyapari"]),
 sv("state.AS", "Assam APMC Act (regulated markets, Assam State Agricultural Marketing Board); Guwahati Tea Auction Centre (largest CTC) via brokers; jute and vegetables via local haats.", ["haat", "dalali", "broker", "lot"]),
 sv("state.HP", "HP APMC: apple trade in Shimla/Parwanoo/Dhalli/Bhattakuffar; commission ≈6% (verify); state moved apple sale from per-box to per-kg/universal carton (2023–24 — verify); market fee ≈1% (verify).", ["peti", "universal carton", "kamishan", "laana"]),
 sv("state.JK", "J&K: fruit mandis (Sopore, Parimpora, Shopian); commission 6–10% from growers; NAFED Market Intervention Scheme for apple (2016, 2019); APMC framework post-2019 (verify).", ["fruit mandi", "commission", "peti", "MIS"]),
 sv("state.UK", "Uttarakhand Mandi Parishad; Haldwani F&V; market fee and development cess (verify).", ["mandi shulk", "aadhat"]),
 sv("state.DL", "Delhi APMC Act 1998: Azadpur (F&V, largest), Okhla, Ghazipur (flowers/fish/poultry), Narela/Najafgarh (grain); commission ≈6% to be charged from buyer as per DAMB orders, market fee ≈1% (verify).", ["kamishan", "peti", "daag", "hatha", "laana"]),
 sv("state.CH", "Chandigarh Sector-26 grain/F&V market follows Punjab Act and rates (verify).", ["aarhtiya", "J-form"]),
 sv("state.GA", "Goa APMC (Goa Agricultural Produce and Livestock Marketing Act 2007) — market fee on notified produce (verify); cashew raw nut trade (RCM).", ["market fee"]),
 sv("state.PY", "Puducherry regulated markets; market fee similar to TN (verify).", ["market fee", "kamishan"]),
 sv("state.MN", "Manipur: no APMC Act — open markets (Ima Keithel); no market fee (verify).", ["keithel"]),
 sv("state.ML", "Meghalaya: Agricultural Produce Markets Act exists; regulated markets limited; broom/ginger/turmeric trade (verify).", ["haat"]),
 sv("state.MZ", "Mizoram: Agricultural produce marketing law exists; minimal mandi infrastructure (verify).", ["bazar"]),
 sv("state.NL", "Nagaland: regulated markets limited; NSAMB (verify).", ["market"]),
 sv("state.AR", "Arunachal Pradesh: APMC Act exists but limited markets (verify).", ["market"]),
 sv("state.SK", "Sikkim: organic-state markets; APMC Act exists; large cardamom trade via Sikkim agencies (verify).", ["haat", "elaichi"]),
 sv("state.TR", "Tripura: regulated markets with TAMB; pineapple trade (verify).", ["haat"]),
 sv("state.AN", "Andaman & Nicobar: no APMC — island trade, copra/arecanut via cooperatives (verify).", ["copra"]),
 sv("state.LD", "Lakshadweep: copra procured by administration/cooperatives (verify).", ["copra"]),
 sv("state.LA", "Ladakh: apricot trade via cooperatives/local traders; no APMC fee (verify).", ["chuli"]),
 sv("state.DH", "Dadra & Nagar Haveli and Daman & Diu: no significant APMC; follows Gujarat market practices (verify).", []),
]

regional_terms = [
 {"term": "aadhat", "lang": "hi_latn", "means": C("arhat_commission")}, {"term": "aarhat", "lang": "pa_latn", "means": C("arhat_commission")},
 {"term": "adat", "lang": "mr_latn", "means": C("arhat_commission")}, {"term": "aadat", "lang": "gu_latn", "means": C("arhat_commission")},
 {"term": "adithi", "lang": "te_latn", "means": C("arhat_commission")}, {"term": "aratdari", "lang": "bn_latn", "means": C("arhat_commission")},
 {"term": "dami", "lang": "hi_latn", "means": C("arhat_commission")}, {"term": "mandi shulk", "lang": "hi_latn", "means": C("market_fee")},
 {"term": "bajar fee", "lang": "mr_latn", "means": C("market_fee")}, {"term": "sess", "lang": "gu_latn", "means": C("market_fee")},
 {"term": "palledari", "lang": "pa_latn", "means": C("hamali")}, {"term": "mathadi", "lang": "mr_latn", "means": C("mathadi_levy")},
 {"term": "tulai", "lang": "hi_latn", "means": C("tulai")}, {"term": "mapadi", "lang": "mr_latn", "means": C("tulai")}, {"term": "thookam", "lang": "te_latn", "means": C("tulai")},
 {"term": "bardana", "lang": "hi_latn", "means": C("bardana")}, {"term": "pote", "lang": "mr_latn", "means": C("bardana")}, {"term": "gonchi", "lang": "te_latn", "means": C("bardana")},
 {"term": "bosta", "lang": "bn_latn", "means": C("bardana")}, {"term": "sutli", "lang": "hi_latn", "means": C("sutli")},
 {"term": "bharai silai", "lang": "hi_latn", "means": C("filling_stitching")}, {"term": "ladai", "lang": "hi_latn", "means": C("loading")}, {"term": "utrai", "lang": "hi_latn", "means": C("unloading")},
 {"term": "dharmada", "lang": "hi_latn", "means": C("dharmada")}, {"term": "dharmado", "lang": "gu_latn", "means": C("dharmada")},
 {"term": "gaushala", "lang": "hi_latn", "means": C("gaushala")}, {"term": "jivdaya", "lang": "gu_latn", "means": C("gaushala")},
 {"term": "munimi", "lang": "hi_latn", "means": C("munimi")}, {"term": "dalali", "lang": "hi_latn", "means": C("dalali")}, {"term": "tharagu", "lang": "ta_latn", "means": C("dalali")},
 {"term": "nami katauti", "lang": "hi_latn", "means": C("moisture_cut")}, {"term": "bhej", "lang": "gu_latn", "means": C("moisture_cut")}, {"term": "thema", "lang": "te_latn", "means": C("moisture_cut")},
 {"term": "karda", "lang": "hi_latn", "means": C("foreign_matter_cut")}, {"term": "dhalta", "lang": "hi_latn", "means": C("dhalta")}, {"term": "katni chhatni", "lang": "or_latn", "means": C("dhalta")},
 {"term": "kasar", "lang": "gu_latn", "means": C("kasar")}, {"term": "vatav", "lang": "gu_latn", "means": C("cash_payment_discount")},
 {"term": "peshgi", "lang": "hi_latn", "means": C("advance_recovery")}, {"term": "dadan", "lang": "bn_latn", "means": C("advance_recovery")}, {"term": "upad", "lang": "gu_latn", "means": C("advance_recovery")},
 {"term": "khaad beej udhaar", "lang": "hi_latn", "means": C("input_loan_recovery")}, {"term": "byaj", "lang": "hi_latn", "means": C("interest_on_advance")}, {"term": "vaddi", "lang": "te_latn", "means": C("interest_on_advance")},
 {"term": "peti", "lang": "hi_latn", "means": C("crate_charge")}, {"term": "bhada", "lang": "hi_latn", "means": C("bhada")}, {"term": "vaadagai", "lang": "ta_latn", "means": C("bhada")},
 {"term": "sukhai", "lang": "hi_latn", "means": C("drying_charge")}, {"term": "krishak kalyan", "lang": "hi_latn", "means": C("krishak_kalyan_fee")}, {"term": "HRDF", "lang": "en", "means": C("rural_development_fee")},
 {"term": "lelam", "lang": "ml_latn", "means": C("auction_fee")}, {"term": "boli", "lang": "hi_latn", "means": C("auction_fee")},
 {"term": "jins", "lang": "hi_latn", "means": F("commodity")}, {"term": "dheri", "lang": "hi_latn", "means": F("heap_no")}, {"term": "bhav", "lang": "hi_latn", "means": F("rate_per_qtl")},
 {"term": "kanak", "lang": "pa_latn", "means": F("commodity")}, {"term": "jhona", "lang": "pa_latn", "means": F("commodity")}, {"term": "patti", "lang": "mr_latn", "means": F("patti_no")},
 {"term": "J-form", "lang": "pa_latn", "means": F("j_form_no")}, {"term": "anugya patra", "lang": "hi_latn", "means": F("gate_pass_no")}, {"term": "mann", "lang": "pa_latn", "means": F("maund_weight")},
 {"term": "kwintal", "lang": "hi_latn", "means": F("net_weight_qtl")}, {"term": "shetkari", "lang": "mr_latn", "means": F("farmer_name")}, {"term": "khedut", "lang": "gu_latn", "means": F("farmer_name")}, {"term": "raithu", "lang": "te_latn", "means": F("farmer_name")},
]

detection_signals = {
 "strong": ["J-form", "aadhat / arhat @", "market fee / mandi shulk", "RDF / HRDF", "krishak kalyan fee", "bardana + sutli + hamali", "net qtl x bhav", "patti", "MSP + arhtiya commission", "APMC licence no.", "dheri / lot / boli", "moisture % + FM %", "eNAM lot ID", "kapas + CCI", "tea auction account sale + brokerage"],
 "medium": ["quintal", "bags (bori/katta)", "dharmada", "gaushala", "tulai", "gate pass", "crate x rate", "commission 6%/8%/10%", "maund", "khaad beej udhaar"],
 "weak": ["kg", "rate", "labour", "freight", "byaj"],
 "hsn_prefixes": ["1001", "1003", "1005", "1006", "1007", "1008", "0713", "07", "08", "0603", "1201", "1202", "1203", "1205", "1207", "0901", "0902", "0904", "0908", "0909", "0910", "080280", "5201", "5303", "4001", "2401", "9961", "9986"],
 "units": ["unit.quintal", "unit.maund", "unit.kilogram", "unit.bag", "unit.katta", "unit.box", "unit.candy", "unit.bale", "unit.metric_ton"],
 "negative": ["MRP", "batch no / expiry", "IMEI", "per room night", "KOT", "HUID", "pre-packaged labelled brand 25 kg (retail FMCG)", "service charge 10% restaurant"],
}

validation_rules = [
 {"id": "rule.agri_mandi_apmc.net_weight", "check": "net_kg = gross_kg − bags×tare_per_bag − cut_kg (±0.5 kg per bag)", "severity": "error"},
 {"id": "rule.agri_mandi_apmc.amount", "check": "amount = payable_qtl × rate_per_qtl (±₹1) or crates × rate_per_crate (±₹1)", "severity": "error"},
 {"id": "rule.agri_mandi_apmc.qtl_kg", "check": "net_weight_qtl = net_weight_kg / 100 (±0.01)", "severity": "error"},
 {"id": "rule.agri_mandi_apmc.bag_fill", "check": "net_kg ≈ bags × std_bag_weight_kg (±1.5%) for procurement lots", "severity": "warn"},
 {"id": "rule.agri_mandi_apmc.market_fee_rate", "check": "market_fee / produce_value within state band (e.g. PB 3%, HR 2%, MP 1.5%, TN/AP/TS 1%; ±0.05 pp); Bihar/Kerala must be 0", "severity": "warn"},
 {"id": "rule.agri_mandi_apmc.levy_math", "check": "each %-levy (market fee, RDF, KKF, cess, arhat) = produce_value × rate (±₹1)", "severity": "error"},
 {"id": "rule.agri_mandi_apmc.msp_rate", "check": "govt procurement rate_per_qtl = MSP(crop, season, grade) + notified bonus; private purchase below MSP → info flag (PM-AASHA/Bhavantar relevance)", "severity": "warn"},
 {"id": "rule.agri_mandi_apmc.arhat_msp", "check": "PB/HR procurement: arhat = 2.5% × MSP value or capped ₹/qtl per Centre cost sheet (verify current cap)", "severity": "warn"},
 {"id": "rule.agri_mandi_apmc.moisture_limit", "check": "procurement lots: moisture ≤ crop standard (wheat 12%, paddy 17%, maize 14%) unless relaxed-norms order; else value cut must appear", "severity": "warn"},
 {"id": "rule.agri_mandi_apmc.fnv_commission_from_farmer", "check": "F&V patti in DL/MH (and other states whose rules make commission buyer-payable) showing commission deducted from farmer → flag", "severity": "warn"},
 {"id": "rule.agri_mandi_apmc.unauthorised_deductions", "check": "dharmada/gaushala/dhalta/munimi deducted from farmer where APMC rules prohibit → flag (info in non-APMC states)", "severity": "info"},
 {"id": "rule.agri_mandi_apmc.farmer_net", "check": "farmer_net = produce_value − Σ farmer deductions − Σ recoveries (±₹1 for kasar/round-off)", "severity": "error"},
 {"id": "rule.agri_mandi_apmc.buyer_total", "check": "buyer_total = produce_value + Σ levies + Σ charges + GST ± round_off (±₹1)", "severity": "error"},
 {"id": "rule.agri_mandi_apmc.gst_exempt_produce", "check": "no GST on cereals/pulses/fresh F&V lines (unbranded); GST on commission/hamali for agri produce should be 0", "severity": "error"},
 {"id": "rule.agri_mandi_apmc.gst_taxable_produce", "check": "oilseeds (1201–1207), dried spices (0904–0910), raw cotton (5201), made tea (0902), copra, arecanut, natural rubber: 5% when sold by registered person; tea brokerage/warehouse 18%", "severity": "warn"},
 {"id": "rule.agri_mandi_apmc.levies_outside_value", "check": "market fee/RDF/KKF must not be inside the GST taxable value when shown as buyer's statutory levy", "severity": "warn"},
 {"id": "rule.agri_mandi_apmc.rcm_cotton", "check": "kapas purchase from agriculturist by registered buyer → RCM 5% self-invoice expected", "severity": "warn"},
 {"id": "rule.agri_mandi_apmc.interest_rate", "check": "byaj ≤ 3% per month and months = (sale_date − advance_date)/30 (±0.1)", "severity": "info"},
 {"id": "rule.agri_mandi_apmc.purchase_tax_post_gst", "check": "purchase tax/VAT on GST goods dated after 30 Jun 2017 → error", "severity": "error"},
 {"id": "rule.agri_mandi_apmc.cotton_units", "check": "candy = 355.6 kg lint; bale = 170 kg lint; kapas priced per qtl", "severity": "info"},
]

# ---------------- examples (computed) ----------------
examples = []

# Ex1 Punjab J-form wheat MSP
bags = 125; std = 50; net_kg = bags * std; net_q = net_kg / 100; msp = 2585
val = r2(net_q * msp)
examples.append({"title": "Punjab J-form — wheat sold at MSP through arhtiya (Khanna mandi, RMS 2026-27)", "scale": "scale.small", "state": "state.PB",
 "document": "doc.mandi_sale_bill",
 "header": {"mandi": "Anaj Mandi Khanna (Ludhiana)", "arhtiya": "M/s Gurdev Singh Harjit Singh, Commission Agents, Licence KHN/CA/2187", "j_form_no": "J-04418", "date": "2026-04-18",
            "farmer": "Balwinder Singh S/o Kartar Singh, Vill. Rasulra", "farmer_registration": "Anaaj Kharid farmer ID (masked)", "agency": "PUNGRAIN", "gate_pass": "GE/2026/045612", "payment": "DBT to farmer a/c XXXX4421 via PFMS"},
 "lines": [{"commodity": "Wheat (kanak) HD-3086, FAQ", "bags": bags, "std_bag_kg": std, "net_kg": net_kg, "net_qtl": net_q, "moisture_pct": 11.2, "rate_per_qtl": msp, "amount": val}],
 "totals": {"produce_value": val, "farmer_deductions": 0, "net_payable_to_farmer": val, "gst": 0},
 "notes": "Farmer pays no market fee/RDF/commission on MSP sale; bags supplied by agency. MSP ₹2,585/qtl for RMS 2026-27 — verify. Payment directly to farmer's bank account; arhtiya cannot net advances on this J-form."})

# Ex2 Arhtiya bill to agency for same lot
arhat = r2(val * 0.025); mf = r2(val * 0.03); rdf = r2(val * 0.03)
lab_clean = r2(net_q * 3.40); lab_fill = r2(bags * 4.20); lab_load = r2(bags * 2.80)
labour = r2(lab_clean + lab_fill + lab_load)
tot = r2(val + arhat + mf + rdf + labour)
examples.append({"title": "Arhtiya's bill to procurement agency (I-form type) — same Khanna wheat lot", "scale": "scale.small", "state": "state.PB",
 "document": "doc.mandi_purchase_form",
 "header": {"from": "M/s Gurdev Singh Harjit Singh (CA)", "to": "PUNGRAIN, Khanna centre", "ref_j_form": "J-04418", "date": "2026-04-18"},
 "lines": [
   {"item": "Wheat MSP value", "basis": f"{net_q} qtl x ₹{msp}", "amount": val},
   {"item": "Arhat commission @2.5% of MSP value", "amount": arhat},
   {"item": "Market fee @3% (to Punjab Mandi Board)", "amount": mf},
   {"item": "RDF @3% (to Punjab Mandi Board)", "amount": rdf},
   {"item": "Mandi labour — cleaning @₹3.40/qtl", "amount": lab_clean},
   {"item": "Filling + stitching + weighing @₹4.20/bag", "amount": lab_fill},
   {"item": "Loading into truck @₹2.80/bag", "amount": lab_load}],
 "totals": {"produce_value": val, "statutory_levies": r2(mf + rdf), "commission": arhat, "labour": labour, "bill_total": tot, "gst": 0, "rounded": round(tot)},
 "notes": "All lines GST-exempt (agri produce; commission & labour for agri produce exempt — verify). Labour rates illustrative (season cost-sheet notified). Centre's cost sheet may allow RDF/market fee at 2% and commission at a capped ₹/qtl — difference is the Punjab–Centre dispute; verify."})

# Ex3 Rajasthan mustard private auction: farmer patti + buyer bill
bags = 42; gross = 4212.0; tare_pb = 0.60; tare = r2(bags * tare_pb)
after_tare = r2(gross - tare); karda = r2(after_tare * 0.5 / 100)  # 0.5 kg per qtl
net = r2(after_tare - karda); netq = r2(net / 100); rate = 6480
pv = r2(netq * rate)
tulai = bags * 2; utrai = bags * 3; dharm = r2(pv * 0.10 / 100)
farmer_net = r2(pv - tulai - utrai - dharm)
mfee = r2(pv * 1.6 / 100); kkf = r2(pv * 1.0 / 100); arh = r2(pv * 2.0 / 100); hamb = bags * 6
buyer_total = r2(pv + mfee + kkf + arh + hamb)
examples.append({"title": "Rajasthan mustard (sarson) open auction — farmer patti and trader bill (Bharatpur)", "scale": "scale.micro", "state": "state.RJ",
 "document": "doc.mandi_sale_bill",
 "header": {"mandi": "Krishi Upaj Mandi Samiti, Bharatpur", "kacha_arhatiya": "M/s Shyam Sundar Ramesh Chand", "farmer": "Hari Singh, Vill. Kumher", "buyer": "M/s Ganpati Oil Traders (GSTIN 08XXXXX)", "date": "2026-03-21", "patti_no": "1187"},
 "lines": [{"commodity": "Mustard (sarson), 42% oil", "bags": bags, "gross_kg": gross, "tare_per_bag_kg": tare_pb, "tare_kg": tare, "karda_kg_0.5_per_qtl": karda, "net_kg": net, "net_qtl": netq, "rate_per_qtl": rate, "amount": pv}],
 "totals": {"farmer_patti": {"produce_value": pv, "tulai_42x2": tulai, "utrai_42x3": utrai, "dharmada_0.10pct": dharm, "net_to_farmer": farmer_net, "paid": round(farmer_net)},
            "buyer_bill": {"produce_value": pv, "mandi_fee_1.6pct": mfee, "krishak_kalyan_fee_1pct": kkf, "aadhat_2pct": arh, "hamali_bharai_silai_ladai_42x6": hamb, "total": buyer_total, "rounded": round(buyer_total)},
            "gst": 0},
 "notes": "Mandi fee 1.6% and KKF 1% are illustrative (verify current RJ rates for oilseeds). Mustard is 5% GST when the trader resells; the kacha arhatiya selling for the agriculturist does not charge GST (agent of non-taxable agriculturist — verify CBIC circular). Dharmada deduction from farmer is customary and may be disallowed by mandi rules (rule.agri_mandi_apmc.unauthorised_deductions)."})

# Ex4 Bihar nano maize, village beopari, udhaar + byaj
gross = 846.0; dh = r2(gross * 1 / 100); net = r2(gross - dh); netq = r2(net / 100); rate = 2100
pv = r2(netq * rate); udh = 6200.0; months = 4; byaj = r2(udh * 2 / 100 * months)
due = r2(pv - udh - byaj); paid = int(due // 10 * 10); kasar = r2(due - paid)
examples.append({"title": "Village beopari kacha parchi — maize with khaad-beej udhaar settled at harvest (Purnea, Bihar)", "scale": "scale.nano", "state": "state.BR",
 "document": "doc.estimate_kacha_bill",
 "header": {"buyer": "Mahesh Sah (gaon ka beopari, unregistered)", "seller": "Ramdeo Mandal, Vill. Dhamdaha", "date": "2026-06-05", "kanta": "village dial scale"},
 "lines": [{"commodity": "Makka (maize), loose", "gross_kg": gross, "dhalta_1kg_per_qtl": dh, "net_kg": net, "net_qtl": netq, "bhav_per_qtl": rate, "rakam": pv}],
 "totals": {"rakam": pv, "less_khaad_beej_udhaar": udh, "less_byaj_2pct_x_4_months": byaj, "baki_dena": due, "nagad_diya": paid, "kasar": kasar, "gst": 0, "market_fee": 0},
 "notes": "Bihar has no APMC Act (repealed 2006) — no market fee. Udhaar = 2 bags DAP + urea + spray given at sowing (Feb). Byaj 2%/month simple. Dhalta is customary and unregulated here. Rounded down to ₹10 with kasar."})

# Ex5 Azadpur tomato patti
c1, r1, c2, r2_ = 100, 450, 80, 390
gross_v = c1 * r1 + c2 * r2_; comm = r2(gross_v * 0.06); lab = (c1 + c2) * 5; bh = 12000.0
net_p = r2(gross_v - comm - lab - bh)
examples.append({"title": "Azadpur F&V patti — tomato from Solan (HP) grower", "scale": "scale.small", "state": "state.DL",
 "document": "doc.mandi_sale_bill",
 "header": {"mandi": "Azadpur Mandi, Delhi", "commission_agent": "M/s Rajinder Kumar & Sons, Shop C-214", "grower": "Sunil Thakur, Solan", "date": "2026-07-14", "patti_no": "7781"},
 "lines": [{"commodity": "Tomato (hybrid), 25 kg crates, lot A", "crates": c1, "rate_per_crate": r1, "amount": c1 * r1},
           {"commodity": "Tomato, lot B (softer)", "crates": c2, "rate_per_crate": r2_, "amount": c2 * r2_}],
 "totals": {"gross": gross_v, "commission_6pct": comm, "labour_5_per_crate": lab, "bhada_truck_Solan_Delhi": bh, "net_to_grower": net_p, "gst": 0},
 "notes": "Commission deducted from grower by custom although Delhi rules require it from buyer — rule.agri_mandi_apmc.fnv_commission_from_farmer flags it (verify current DAMB order). Market fee ≈1% is charged to buyer on his bill, not on patti. Fresh tomato exempt; commission/labour/transport for agri produce exempt."})

# Ex6 Unjha cumin trader tax invoice inter-state
bagsj = 200; kgj = 50; q = bagsj * kgj / 100; rj = 23150
vj = r2(q * rj); bard = bagsj * 18.0; load = bagsj * 5.0
tv = r2(vj + bard + load); igst = r2(tv * 0.05); totj = r2(tv + igst)
examples.append({"title": "Unjha cumin (jeera) — registered trader's tax invoice to Mumbai exporter (inter-state)", "scale": "scale.medium", "state": "state.GJ",
 "document": "doc.tax_invoice",
 "header": {"seller": "M/s Patel Jeera Traders, APMC Unjha (GSTIN 24XXXXXXXXXX1Z5)", "buyer": "Spice exporter, Navi Mumbai (GSTIN 27XXXXXXXXXX1Z3)", "invoice_no": "PJT/26-27/0412", "date": "2026-05-09", "place_of_supply": "27-Maharashtra", "e_way_bill": "yes", "irn": "if AATO > ₹5 cr"},
 "lines": [{"commodity": "Cumin seeds (jeera) Europe quality, 99% purity", "hsn": "0909 31", "bags": bagsj, "kg_per_bag": kgj, "qty_qtl": q, "rate_per_qtl": rj, "amount": vj},
           {"item": "New PP bags with liner", "qty": bagsj, "rate": 18.0, "amount": bard},
           {"item": "Loading", "qty": bagsj, "rate": 5.0, "amount": load}],
 "totals": {"taxable_value": tv, "igst_5pct": igst, "invoice_total": totj, "rounded": round(totj), "tds_194Q_note": "buyer deducts 0.1% once cumulative purchases from seller exceed ₹50 L in FY (it_1961 194Q / it_2025 s.393)"},
 "notes": "Bags and loading follow the principal supply (5%). Market fee was paid by the trader when buying in Unjha yard and is a cost, not shown here. Cumin 5% (0909)."})

# Ex7 Guwahati tea auction account sale (large)
lots = [("Lot 1021 CTC BOP", 40, 30, 285.0), ("Lot 1022 CTC BP", 35, 30, 312.0), ("Lot 1023 CTC PD", 20, 32, 248.0)]
lines = []; gross_t = 0; pk = 0; kg_tot = 0
for name, p, k, pr in lots:
    kg = p * k; amt = r2(kg * pr); gross_t += amt; pk += p; kg_tot += kg
    lines.append({"lot": name, "packages": p, "net_kg_per_pkg": k, "net_kg": kg, "price_per_kg": pr, "amount": amt})
gross_t = r2(gross_t); gst_tea = r2(gross_t * 0.05)
brok = r2(gross_t * 0.01); brok_gst = r2(brok * 0.18); wh = r2(pk * 45.0); wh_gst = r2(wh * 0.18)
net_t = r2(gross_t + gst_tea - brok - brok_gst - wh - wh_gst)
examples.append({"title": "Guwahati Tea Auction — broker's account sale to tea estate (made tea, e-auction)", "scale": "scale.large", "state": "state.AS",
 "document": "doc.statement_of_account",
 "header": {"broker": "Tea broker, Guwahati (registered with Tea Board)", "seller": "XYZ Tea Estate, Dibrugarh (GSTIN 18XXXXX)", "sale_no": "Sale 31", "auction_date": "2026-08-04", "prompt_date": "2026-08-17 (verify prompt norm)"},
 "lines": lines,
 "totals": {"gross_proceeds": gross_t, "gst_5pct_collected_from_buyers_for_seller": gst_tea, "less_brokerage_1pct": brok, "less_gst_18pct_on_brokerage": brok_gst,
            "less_warehouse_handling_45_per_pkg": wh, "less_gst_18pct_on_warehouse": wh_gst, "net_remitted_to_seller": net_t, "total_kg": kg_tot},
 "notes": "Made tea 5% GST invoiced on seller's behalf to buyers; seller discharges output GST. Brokerage 1% and warehouse charges at 18% (made tea not agri produce — verify). Rates illustrative."})

edge_cases = [
 "Same lot generates two documents: J-form (farmer) and I-form/buyer bill — never double-count produce_value when merging.",
 "Kacha arhatiya vs pakka arhatiya: kacha acts as farmer's agent (commission from buyer); pakka buys on own account or as buying agent for upcountry principal (commission 'kharid aadhat' charged to principal) — the bill layout is nearly identical; detect by who appears as 'bechne wala'.",
 "Procurement J-form shows zero deductions but arhatiya's khata still recovers advances off-record after DBT — reconciliation shows payment from farmer to arhatiya same day.",
 "Weight in maund: Punjab/old Bengal mann ≈37.32 kg; Gujarat 'man' = 20 kg; F&V 'dhadi' (5 seer) in some markets — always convert to kg before validation.",
 "F&V lots sold per crate where crate weight differs (tomato 25 kg nominal but 22–28 actual); HP apple moved from per-box to per-kg sale — older bills per box (verify).",
 "Moisture cut applied both as weight cut and as price cut on the same lot = double deduction — flag.",
 "Bihar/Kerala: 'market fee' on a bill is invalid (no APMC); a 'mandi shulk' line there is likely a private market's service fee (taxable 18% if registered).",
 "Oilseeds bought from farmer through commission agent: no GST on that leg, but onward sale by trader at 5% — ITC for buyer only on second leg; registered buyer does not pay RCM on oilseeds.",
 "Raw cotton bought from farmer → RCM 5% self-invoice by ginner; same cotton bought from a registered trader → forward charge 5%.",
 "Unbranded but pre-packaged labelled (≤25 kg) wheat/rice/pulses sold by traders in retail packs became taxable from Jul 2022 — check GST 2.0 status (verify) and whether 'mandi' bag (50 kg) is outside.",
 "Market fee rate changes mid-season (2020 ordinances, 2021 repeal, Karnataka 2020/2023 changes) — apply rate by bill date.",
 "Tea auction: GST 5% on tea collected by broker for seller looks like an addition, while brokerage GST is a deduction — net remittance must account for both.",
 "Dharmada/gaushala shown as % 'per ₹100' (e.g. '0.10 per 100') — parse as 0.10%.",
 "Byaj computed on 30-day months by bahi convention vs actual days — tolerance ±1 day.",
]

related_verticals = ["vert.agri_inputs", "vert.agro_processing", "vert.warehousing_cold_storage_3pl", "vert.road_transport_gta", "vert.dairy_poultry_fisheries_meat", "vert.import_export_trade", "vert.financial_services_nbfc", "vert.tobacco_pan_masala", "vert.government_supply_b2g"]

sources_to_verify = [
 "State APMC Acts and rules (PB 1961, HR 1961, RJ 1961, MP 1972, MH 1963, GJ 1963, KA 1966, TN 1987, AP 1966, WB 1972, OD 1956, DL 1998) — current market fee/cess notifications per commodity",
 "GST exemption notification for services (agricultural produce: commission agent, loading/unloading, storage, APMC) and CBIC circulars on agricultural produce and commission agents (verify numbers)",
 "GST goods rate schedules under GST 2.0 (22 Sep 2025) for oilseeds, spices, cotton, tea, coffee, arecanut, tobacco leaves; RCM goods notification",
 "GoI MSP announcements: RMS 2026-27 and KMS 2025-26/2026-27 (CCEA press releases)",
 "FCI uniform specifications for wheat/paddy/rice for the season; relaxed-norm orders",
 "Centre's provisional cost sheet for procurement incidentals (arhat cap, market fee/RDF allowed)",
 "Punjab Anaaj Kharid / Haryana e-Kharid portal rules on J-form and DBT payment",
 "Delhi Agricultural Marketing Board orders on commission from buyers; Maharashtra 2016 delisting of F&V",
 "Rajasthan Krishak Kalyan Fee notification and rates; MP nirashrit cess; UP mandi shulk 2020 reduction",
 "Tea Board e-auction rules and brokerage norms; Spices Board cardamom auction licence conditions; Tobacco Board auction service charges",
 "Income-tax Act 2025 s.393 table serials for 194Q/194H equivalents; Rule 6DD-equivalent cash payment exception for cultivators",
 "CCI cotton procurement norms (moisture-based price cut) for current cotton season",
]

obj = {
 "id": f"vert.{V}", "name": "Agricultural produce markets — APMC mandis, auctions and procurement", "sector": "trading",
 "summary": "First-sale trade of farm produce in India: regulated APMC mandis (grain, oilseed, pulses, F&V, flowers, spices, cotton), commodity auctions (tea, cardamom, tobacco, arecanut, rubber), govt procurement at MSP and eNAM. Billing revolves around net quintals × auction rate with statutory levies on the buyer (market fee, RDF, Krishak Kalyan fee, cess), arhatiya commission, per-bag labour and packing (hamali, tulai, bardana, sutli, bharai-silai, ladai), quality cuts (moisture, karda, dhalta) and farmer-side settlement (J-form/patti netting of advances, khaad-beej udhaar and byaj). Most produce is GST-exempt; oilseeds, dried spices, raw cotton, made tea are 5%.",
 "subsegments": subsegments,
 "typical_roles": ["role.farmer_producer", "role.commission_agent", "role.trader_stockist", "role.wholesaler", "role.broker", "role.auctioneer", "role.cooperative_society", "role.manufacturer", "role.exporter", "role.retailer"],
 "typical_channels": ["chan.auction", "chan.walk_in_counter", "chan.b2b_credit", "chan.b2b_cash", "chan.b2g_tender", "chan.consignment", "chan.institutional", "chan.export"],
 "hsn_sac": hsn_sac,
 "billing_models": ["bm.weight_based", "bm.auction", "bm.commission", "bm.consignment_sale", "bm.running_account", "bm.per_piece", "bm.barter_exchange", "bm.contract_rate"],
 "header_fields": header_fields, "line_item_fields": line_item_fields, "charge_elements": charges,
 "uses_universal_charges": uses_universal, "computation_order": computation_order, "documents": documents, "taxes": taxes, "compliance": compliance,
 "scale_variations": scale_variations, "role_variations": role_variations, "state_variations": state_variations, "regional_terms": regional_terms,
 "detection_signals": detection_signals, "validation_rules": validation_rules, "example_invoices": examples, "edge_cases": edge_cases,
 "related_verticals": related_verticals, "sources_to_verify": sources_to_verify,
}
write(obj)
print("charges", len(charges), "hdr", len(header_fields), "line", len(line_item_fields), "ex", len(examples))
