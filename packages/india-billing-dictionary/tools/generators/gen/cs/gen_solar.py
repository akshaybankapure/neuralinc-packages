import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[4] / "tools/generators/gen/cs"))
from cslib import *

V = "solar_renewable_energy"
F = lambda s: f"fld.{V}.{s}"
CH = lambda s: f"chg.{V}.{s}"
EPC = ["role.contractor", "role.service_provider"]
SUP = ["role.manufacturer", "role.distributor", "role.dealer", "role.retailer", "role.importer"]
ALLS = ["scale.nano", "scale.micro", "scale.small", "scale.medium", "scale.large", "scale.enterprise_listed"]
BIG = ["scale.medium", "scale.large", "scale.enterprise_listed"]


def r2(x): return round(x + 1e-9, 2)


C = []
add = C.append

add(chg(V, "module_supply", "Solar PV modules (per Wp)", "base_value",
        "PV modules priced per watt-peak: qty x module Wp x ₹/Wp, or per panel. Mono PERC / TOPCon / bifacial; DCR (domestic cell) vs non-DCR; ALMM-listed makes.",
        A(["solar panel", "PV module", "solar module", "per Wp", "per watt", "DCR module", "non-DCR", "mono PERC", "TOPCon", "bifacial"],
          hi=["सोलर पैनल", "सौर पैनल"], hi_latn=["solar panel", "plate", "solar plate", "patti"], mr_latn=["solar panel", "saur patra"],
          gu_latn=["solar panel", "plate"], ta_latn=["solar thagadu", "solar panel"], te_latn=["solar palaka"], kn_latn=["solar phalaka"],
          bn_latn=["solar plate"], pa_latn=["solar plate"]),
        ["module", "panel", "wp", "watt peak", "dcr", "almm", "mono perc", "topcon", "bifacial"],
        ["calc.per_unit", "calc.per_piece"], "panels * wp_per_panel * rate_per_wp  |  panels * price_per_panel",
        "own_rate", True, rate=5, hsn="854143",
        rx=[r"(?i)\d{3}\s*w(p)?\b", r"(?i)(mono\s*perc|topcon|bifacial|poly(crystalline)?)", r"(?i)\bD\.?C\.?R\b"],
        co=[F("wp_rating"), F("module_qty")], basis=F("total_wp"), rng={"INR_per_wp_non_dcr": [13, 22], "INR_per_wp_dcr": [22, 32]},
        tnotes="Solar PV cells/modules: 12% → 5% from 22 Sep 2025 (GST 2.0 'solar power based devices'). Under a single EPC contract the 70:30 deeming applies to the whole consideration instead.",
        conf="statutory", roles=SUP + EPC, scales=ALLS, ledger="Sales — solar modules"))

add(chg(V, "inverter_supply", "Inverter / PCU (on-grid, hybrid, off-grid)", "base_value",
        "String/central inverter, hybrid inverter, off-grid PCU/solar charge controller priced per unit by kW/kVA rating.",
        A(["inverter", "PCU", "grid-tie inverter", "on-grid inverter", "hybrid inverter", "string inverter", "MPPT", "charge controller"],
          hi_latn=["inverter", "invertor", "PCU", "machine"], mr_latn=["inverter"], ta_latn=["inverter"], te_latn=["inverter"]),
        ["inverter", "pcu", "mppt", "grid tie", "on-grid", "hybrid", "string inverter", "kva"],
        ["calc.per_piece"], "units * price_per_unit (by kW)", "own_rate", True, rate=5, hsn="850440",
        rx=[r"(?i)\d+(\.\d+)?\s*k(w|va)\s*(on[-\s]?grid|hybrid|off[-\s]?grid)?\s*inverter", r"(?i)\bPCU\b"],
        tnotes="Solar inverters/PCUs supplied as part of solar power generating system or as solar power based device: 5% (verify classification; general-purpose UPS/inverters 18%).",
        conf="verify", roles=SUP + EPC, scales=ALLS))

add(chg(V, "mounting_structure", "Module mounting structure (GI / aluminium / MS HDG)", "base_value",
        "Rooftop/ground-mount structure priced per kW, per kg of steel, or lumpsum; tin-shed (short rail), RCC roof (elevated) or ground-mount.",
        A(["structure", "MMS", "mounting structure", "GI structure", "HDG structure", "aluminium rail", "stand"],
          hi_latn=["stand", "structure", "dhancha", "frame"], mr_latn=["structure", "stand"], gu_latn=["stand", "structure"],
          ta_latn=["structure"], te_latn=["stand"]),
        ["structure", "mms", "hdg", "gi", "rail", "stand", "purlin"],
        ["calc.per_unit", "calc.per_weight", "calc.flat"], "kWp * rate_per_kw | kg * rate_per_kg", "own_rate", True, rate=18, hsn="7308",
        tnotes="Standalone sale of structure 18% (7308/7610). As part of a solar power generating system/EPC it is covered by the system rate/70:30 deeming (verify).",
        conf="verify", roles=SUP + EPC, scales=ALLS))

add(chg(V, "elevated_structure_extra", "Elevated / high-rise structure extra", "charge",
        "Extra for raised structures (e.g. 6-10 ft above roof for usable terrace) or pre-fab sheds, per kW or per ft of height.",
        A(["elevated structure", "high structure", "extra height", "raised structure"], hi_latn=["oonchai extra", "uncha stand"], mr_latn=["unch stand"]),
        ["elevated", "extra height", "raised", "high rise structure", "per ft height"], ["calc.per_unit", "calc.flat"],
        "kWp * extra_per_kw | lumpsum", "follows_principal", True, rate=18, roles=EPC, scales=["scale.micro", "scale.small"],
        tnotes="Part of the EPC consideration (70:30) if billed under same contract; standalone fabrication 18%.", conf="verify"))

add(chg(V, "bos_cables_protection", "Balance of system — DC/AC cables, ACDB/DCDB, MC4, SPD, MCB", "base_value",
        "Cables (per metre), junction boxes, ACDB/DCDB with SPD/MCB/fuses, MC4 connectors, conduits.",
        A(["BOS", "balance of system", "DC cable", "AC cable", "ACDB", "DCDB", "MC4", "SPD", "junction box"],
          hi_latn=["taar", "wire", "DB box"], mr_latn=["wire", "taar"], ta_latn=["wire"], te_latn=["wire"]),
        ["bos", "dc cable", "ac cable", "acdb", "dcdb", "mc4", "spd", "junction box", "4 sq mm", "6 sq mm"],
        ["calc.per_length", "calc.per_piece", "calc.flat"], "rmt * rate + Σ items", "own_rate", True, rate=18, hsn="8544",
        tnotes="Standalone: cables 18%, switchgear 18%. Within a solar power generating system contract: covered by system/70:30 rate (verify).",
        conf="verify", roles=SUP + EPC, scales=ALLS))

add(chg(V, "earthing_lightning", "Earthing & lightning arrester", "base_value",
        "Chemical/maintenance-free earthing pits (DC, AC, LA — typically 3 pits), copper-bonded rods, LA.",
        A(["earthing", "earthing kit", "LA", "lightning arrestor", "chemical earthing", "earth pit"], hi_latn=["earthing", "arthing"], mr_latn=["arthing"]),
        ["earthing", "earth pit", "lightning", "la", "arrester", "arrestor"], ["calc.per_piece"], "pits * rate", "own_rate", True, rate=18,
        tnotes="Standalone 18%; inside EPC follows system treatment.", conf="verify", roles=EPC, scales=ALLS))

add(chg(V, "battery_storage", "Battery (lead-acid tubular / lithium-ion / BESS)", "base_value",
        "Off-grid/hybrid batteries priced per Ah or per kWh; utility BESS per MWh.",
        A(["battery", "tubular battery", "lithium battery", "LiFePO4", "BESS", "storage"], hi=["बैटरी"], hi_latn=["battery", "betri", "tubular"],
          mr_latn=["battery"], ta_latn=["battery"], te_latn=["battery"]),
        ["battery", "ah", "tubular", "lithium", "lifepo4", "bess", "kwh storage"], ["calc.per_piece", "calc.per_unit"],
        "units * price | kWh * rate_per_kwh", "own_rate", True, rate=18, hsn="8507",
        tnotes="Lithium-ion 18%; lead-acid batteries 28% → 18% from 22 Sep 2025. Not covered by 5% solar devices entry even when sold with system (verify for integrated systems).",
        conf="verify", roles=SUP + EPC, scales=ALLS))

add(chg(V, "installation_commissioning", "Installation, testing & commissioning", "charge",
        "Labour for structure erection, module mounting, wiring, earthing, testing, commissioning, DISCOM inspection support.",
        A(["installation", "I&C", "erection", "commissioning", "fitting charges", "labour"], hi_latn=["fitting", "lagwai", "majduri", "installation"],
          mr_latn=["basavne", "fitting majuri"], gu_latn=["fitting"], ta_latn=["porutthudhal"], te_latn=["amarchadam"], kn_latn=["alavadike"]),
        ["installation", "erection", "commissioning", "i&c", "fitting", "labour"], ["calc.per_unit", "calc.flat"],
        "kWp * rate_per_kw | lumpsum", "own_rate", True, rate=18, hsn="9954",
        tnotes="Standalone installation service 18%. When supplied with goods under one EPC contract: 30% of gross deemed services at 18% (70:30 rule).",
        conf="statutory", roles=EPC, scales=ALLS))

add(chg(V, "civil_foundation", "Civil work — foundations, pedestals, walkways", "charge",
        "RCC pedestals/chemical anchors on roof, ground-mount piling, walkways, cable trenches.",
        A(["civil work", "foundation", "pedestal", "piling", "walkway"], hi_latn=["civil kaam", "foundation", "pilla"], mr_latn=["paaya"]),
        ["civil", "foundation", "pedestal", "piling", "trench", "walkway"], ["calc.per_unit", "calc.flat"], "nos * rate | lumpsum",
        "follows_principal", True, rate=18, roles=EPC, scales=ALLS, conf="verify",
        tnotes="Within EPC = part of the composite contract (70:30 deeming covers gross consideration); separate civil contract = works contract 18%."))

add(chg(V, "design_engineering", "Design, engineering & shadow analysis", "charge",
        "PVsyst simulation, structural design/stability certificate, SLD, layout; for C&I and utility projects.",
        A(["design", "engineering", "PVsyst", "shadow analysis", "structural stability certificate", "SLD"], hi_latn=["design"]),
        ["design", "engineering", "pvsyst", "shadow analysis", "stability certificate", "sld"], ["calc.flat", "calc.percent_of_base"],
        "lumpsum | % of project", "own_rate", True, rate=18, hsn="9983", roles=EPC, scales=BIG + ["scale.small"], conf="statutory"))

add(chg(V, "liaisoning_net_metering", "Liaisoning / net-metering processing charges (vendor)", "charge",
        "Vendor's fee for DISCOM application, CEIG approval (above threshold), net-meter installation follow-up and subsidy portal processing.",
        A(["liaisoning", "liaison charges", "net metering charges", "documentation", "approval charges", "CEIG"], hi_latn=["file charge", "net meter kharcha", "liaisoning"],
          mr_latn=["net meter file kharch"], gu_latn=["file charge"]),
        ["liaison", "liaisoning", "net metering", "approval", "ceig", "file charge"], ["calc.flat"], "lumpsum per project", "own_rate", True, rate=18,
        hsn="9983", tnotes="Vendor's own service = 18% (or part of EPC 70:30 if in same contract). DISCOM's own fees paid on consumer's behalf at actuals = pure agent (no GST by vendor).",
        conf="verify", roles=EPC, scales=ALLS))

add(chg(V, "discom_application_fee", "DISCOM net-metering application / registration fee", "reimbursement",
        "Fee charged by the distribution licensee for rooftop/net-metering application (often ₹/kW slab or flat; waived/reduced for residential in several states).",
        A(["application fee", "registration fee", "net metering fee", "DISCOM fee", "processing fee"], hi_latn=["avedan shulk", "bijli vibhag fees"],
          mr_latn=["MSEDCL arj shulk"], ta_latn=["TANGEDCO kattanam"], kn_latn=["BESCOM shulka"]),
        ["application fee", "registration fee", "discom", "processing fee", "msedcl", "bescom", "tangedco", "pvvnl", "dhbvn"],
        ["calc.flat", "calc.per_unit"], "per state tariff order: flat | ₹/kW", "own_rate", False, rate=18, hsn="9969",
        tnotes="Charged by DISCOM to consumer; DISCOM ancillary services (application, meter testing, connection) treated as taxable 18% by CBIC, but litigated — verify. If vendor pays on consumer's behalf and recovers at actuals, pure-agent reimbursement.",
        conf="verify", roles=["role.pure_agent", "role.contractor"], scales=ALLS))

add(chg(V, "bidirectional_meter", "Bi-directional / net meter (and generation meter)", "charge",
        "Net meter supplied by DISCOM (charged to consumer) or bought by consumer/vendor from DISCOM-approved list; plus separate solar generation meter in some states.",
        A(["net meter", "bi-directional meter", "bidirectional meter", "generation meter", "solar meter", "ABT meter"],
          hi_latn=["net meter", "do-tarfa meter", "solar meter"], mr_latn=["net meter", "dvidishi meter"], ta_latn=["net meter"]),
        ["net meter", "bi-directional", "bidirectional", "generation meter", "abt meter"], ["calc.per_piece", "calc.actuals"], "meter price + testing fee",
        "own_rate", True, rate=18, hsn="9028",
        tnotes="Electricity meters 18% when sold as goods. If DISCOM supplies meter and recovers cost: DISCOM service/goods 18% (verify).",
        conf="verify", roles=EPC + ["role.dealer"], scales=ALLS))

add(chg(V, "meter_testing_fee", "Meter testing / synchronisation / inspection fee", "reimbursement",
        "DISCOM lab testing of net/generation meter and site inspection/synchronisation charges.",
        A(["meter testing", "testing fee", "inspection fee", "synchronisation charges"], hi_latn=["meter testing", "janch shulk"]),
        ["meter testing", "testing fee", "inspection", "synchroni"], ["calc.flat"], "per DISCOM schedule", "own_rate", False, rate=18,
        tnotes="Same treatment as DISCOM application fee (verify).", conf="verify", roles=["role.pure_agent", "role.contractor"], scales=ALLS))

add(chg(V, "load_enhancement", "Sanctioned load enhancement / feasibility fee", "reimbursement",
        "Rooftop capacity may be capped at sanctioned load / transformer capacity; enhancement fee + security deposit paid to DISCOM.",
        A(["load enhancement", "load extension", "feasibility", "technical feasibility", "additional security deposit"], hi_latn=["load badhana", "bhaar vriddhi"],
          mr_latn=["bhaar vaadh"]),
        ["load enhancement", "load extension", "feasibility", "sanctioned load"], ["calc.per_unit", "calc.flat"], "kW_added * fee_per_kw + deposit",
        "own_rate", False, rate=18, tnotes="DISCOM charges; security deposit is not consideration. Verify.", conf="verify",
        roles=["role.pure_agent", "role.contractor"], scales=ALLS))

add(chg(V, "transport_site_delivery", "Transport / delivery to site", "charge",
        "Freight for modules/structure to site; for utility projects separate logistics contract.",
        A(["transport", "freight", "delivery", "cartage"], hi_latn=["bhada", "gaadi bhada", "transport"], mr_latn=["bhade", "vahatuk"], ta_latn=["vandi vaadagai"]),
        ["transport", "freight", "delivery", "cartage", "bhada"], ["calc.flat", "calc.per_trip"], "lumpsum | trips * rate",
        "follows_principal", True, tnotes="Delivery bundled with supply = composite, follows principal (modules 5% or EPC deemed split).",
        conf="common_practice", roles=SUP + EPC, scales=ALLS))

add(chg(V, "epc_goods_portion_70", "EPC deemed goods portion (70%)", "informational",
        "For a solar power generating system supplied with services under a single contract, 70% of gross consideration is deemed value of goods taxed at the goods rate.",
        A(["70% goods", "goods portion", "deemed supply of goods", "supply portion 70%"], hi_latn=["70 pratishat maal"]),
        ["70%", "goods portion", "deemed goods", "70:30"], ["calc.percent_of_base"], "gross_consideration * 0.70 ; tax = that * 5%",
        "own_rate", True, rate=5, hsn="8541",
        rx=[r"(?i)70\s*:\s*30", r"(?i)70\s*%\s*(goods|supply)"],
        tnotes="Deeming introduced Oct 2021 (pre-2.0: 70%@12% + 30%@18% = 13.8% effective). Post GST 2.0 the goods portion is understood to be at 5%, effective 8.9% — verify that the 70:30 explanation was retained unchanged.",
        conf="verify", roles=EPC, scales=ALLS))

add(chg(V, "epc_service_portion_30", "EPC deemed services portion (30%)", "informational",
        "Remaining 30% of the gross consideration of an SPGS EPC contract is deemed services at 18%.",
        A(["30% services", "service portion", "installation portion 30%", "deemed services"], hi_latn=["30 pratishat seva"]),
        ["30%", "service portion", "deemed services", "70:30"], ["calc.percent_of_base"], "gross_consideration * 0.30 ; tax = that * 18%",
        "own_rate", True, rate=18, hsn="9954", conf="verify", roles=EPC, scales=ALLS,
        edge=["Effective rate = 0.7*5 + 0.3*18 = 8.9%; invoices that show 5% on the whole value or 18% on the whole value both indicate misapplication."]))

add(chg(V, "pm_surya_ghar_subsidy", "PM Surya Ghar central financial assistance (memo)", "informational",
        "Central subsidy for residential rooftop: ₹30,000/kW for first 2 kW, ₹18,000 for the 3rd kW, max ₹78,000 (3 kW and above); higher in special-category states/UTs; group housing/RWA common facilities ₹18,000/kW. Credited to consumer's bank account after commissioning & net-meter installation via national portal — NOT deducted on the vendor's invoice.",
        A(["subsidy", "CFA", "central financial assistance", "PM Surya Ghar", "Muft Bijli Yojana", "MNRE subsidy"], hi=["सब्सिडी", "अनुदान"],
          hi_latn=["subsidy", "sabsidi", "anudan", "surya ghar"], mr_latn=["anudan", "subsidy"], gu_latn=["sahay", "subsidy"], ta_latn=["maaniyam"],
          te_latn=["subsidy", "rayiti"], kn_latn=["sahaya dhana"], bn_latn=["bhortuki"]),
        ["subsidy", "cfa", "surya ghar", "pm-sgmby", "mnre", "national portal"], ["calc.slab"],
        "min(kW,2)*30000 + (kW>=3 ? 18000 : max(0,kW-2)*18000)  → max 78000 (general states)", "not_applicable", False,
        rx=[r"(?i)surya\s*ghar", r"(?i)\bC\.?F\.?A\.?\b", r"(?i)subsid(y|i)"],
        tnotes="Subsidy is paid by government to the consumer, not to the supplier, so it is not a price-linked subsidy under sec 15(2)(e) of the supplier's supply and does not reduce taxable value; show as memo / 'expected subsidy' only (verify state practice where vendor-route financing applies).",
        conf="verify", roles=EPC, scales=["scale.micro", "scale.small"], printed=["memo line below total", "'subsidy amount will be credited to your account' note"]))

add(chg(V, "state_top_up_subsidy", "State top-up subsidy (memo)", "informational",
        "Additional state subsidy in some states (e.g. UP ₹15,000/kW up to ₹30,000; Odisha, Assam, Goa, Delhi schemes) — credited to consumer.",
        A(["state subsidy", "state CFA", "UPNEDA subsidy", "top-up subsidy"], hi_latn=["rajya subsidy", "UPNEDA anudan"]),
        ["state subsidy", "upneda", "oreda", "geda", "top-up"], ["calc.slab"], "per state scheme slab", "not_applicable", False,
        conf="verify", roles=EPC, scales=["scale.micro", "scale.small"]))

add(chg(V, "kusum_farmer_share", "PM-KUSUM farmer contribution / subsidy split", "informational",
        "Standalone solar pumps & feeder solarisation: typically 30% central + 30% state subsidy, farmer pays 10% (30% loanable); invoice to state nodal agency or farmer share receipt.",
        A(["KUSUM", "farmer share", "beneficiary share", "solar pump subsidy"], hi_latn=["kisan ansh", "kusum yojana"], mr_latn=["shetkari hissa"], gu_latn=["khedut falo"]),
        ["kusum", "farmer share", "beneficiary share", "solar pump"], ["calc.percent_of_base"], "system_cost * (0.10 farmer | 0.30 central | 0.30 state | 0.30 loan)",
        "not_applicable", False, conf="verify", roles=EPC, scales=["scale.small", "scale.medium"]))

add(chg(V, "solar_pump_supply", "Solar water pump set (AC/DC, HP rating)", "base_value",
        "Solar pump systems priced per set by HP (3/5/7.5/10 HP) incl. panels, controller, structure.",
        A(["solar pump", "solar water pump", "submersible solar pump", "pump set"], hi_latn=["solar pump", "solar motor"], mr_latn=["saur pump", "solar pump"],
          gu_latn=["solar pump"]),
        ["solar pump", "hp", "submersible", "surface pump", "kusum"], ["calc.per_piece"], "sets * price_per_set", "own_rate", True, rate=5, hsn="8413",
        tnotes="Solar water pumps under solar power based devices: 12% → 5% (verify).", conf="verify", roles=SUP + EPC, scales=ALLS))

add(chg(V, "solar_water_heater", "Solar water heater (per LPD)", "base_value",
        "ETC/FPC solar water heaters priced per litres-per-day capacity (100/200/300 LPD) incl. installation.",
        A(["solar water heater", "SWH", "LPD", "ETC", "FPC"], hi_latn=["solar geyser", "garam pani solar"], mr_latn=["solar heater"]),
        ["solar water heater", "lpd", "etc", "fpc", "solar geyser"], ["calc.per_piece"], "units * price", "own_rate", True, rate=5, hsn="8419",
        tnotes="Solar water heater & system: 12% → 5% (verify).", conf="verify", roles=SUP + EPC, scales=ALLS))

add(chg(V, "monitoring_dongle", "Remote monitoring (Wi-Fi/GSM dongle, SCADA)", "charge",
        "Data logger / dongle for app monitoring; SCADA for MW plants; annual data subscription.",
        A(["monitoring", "wifi dongle", "data logger", "SCADA", "remote monitoring"], hi_latn=["wifi device", "app monitoring"]),
        ["monitoring", "dongle", "data logger", "scada", "wifi"], ["calc.per_piece", "calc.per_time"], "units * price | annual fee",
        "own_rate", True, rate=18, roles=EPC + SUP, scales=ALLS, conf="common_practice"))

add(chg(V, "system_insurance", "Plant / system insurance", "charge",
        "Erection all-risk during construction, operational all-risk / module breakage cover; often bundled in EPC or charged at actuals.",
        A(["insurance", "EAR", "CAR", "plant insurance", "module insurance"], hi_latn=["bima"], mr_latn=["vima"]),
        ["insurance", "ear policy", "all risk", "breakage cover"], ["calc.actuals", "calc.percent_of_base"], "premium at actuals | % of project",
        "follows_principal", True, roles=EPC, scales=BIG, conf="common_practice"))

add(chg(V, "panel_cleaning", "Module cleaning (manual / robotic / water)", "charge",
        "Per cleaning cycle per kWp or per module; robotic cleaning per MW per year.",
        A(["module cleaning", "panel cleaning", "washing", "robotic cleaning", "dry cleaning"], hi_latn=["panel safai", "dhulai"], mr_latn=["panel saaf"],
          ta_latn=["panel suththam"]),
        ["cleaning", "washing", "robotic", "per cycle", "per kwp"], ["calc.per_unit", "calc.per_time"], "kWp * cycles * rate_per_kwp",
        "own_rate", True, rate=18, hsn="9987", roles=["role.service_provider"], scales=ALLS, conf="statutory"))

add(chg(V, "om_service_fee", "O&M service fee (per kWp / per MW per year)", "charge",
        "Comprehensive or non-comprehensive O&M: preventive maintenance, inverter servicing, vegetation, security; billed monthly/quarterly per MW.",
        A(["O&M", "operation and maintenance", "CAMC", "AMC", "comprehensive O&M", "service contract"], hi_latn=["rakh-rakhav", "maintenance", "AMC"],
          mr_latn=["deakhbhal"], ta_latn=["paramarippu"], te_latn=["nirvahana"]),
        ["o&m", "operation and maintenance", "camc", "amc", "per mw", "preventive maintenance"], ["calc.per_unit", "calc.per_time"],
        "MW * rate_per_mw_year / periods", "own_rate", True, rate=18, hsn="9987", roles=["role.service_provider"], scales=ALLS, conf="statutory",
        tnotes="18%; comprehensive O&M including spares still a service (verify mixed vs composite if spares billed separately). TDS 194C (or 194J if technical — verify)."))

add(chg(V, "generation_guarantee_shortfall", "Generation guarantee / PR shortfall compensation", "adjustment",
        "EPC/O&M contractor compensates owner for energy shortfall below guaranteed kWh or performance ratio, valued at tariff ₹/kWh.",
        A(["generation guarantee", "PR guarantee", "shortfall compensation", "CUF guarantee", "LD for generation"], hi_latn=["generation kami ka harjana"]),
        ["generation guarantee", "performance ratio", "pr guarantee", "shortfall", "cuf"], ["calc.formula"],
        "(guaranteed_kwh - actual_kwh_weather_corrected) * tariff_per_kwh", "follows_principal", False,
        tnotes="Typically raised as credit note reducing O&M/EPC value (GST adjusted) or as LD (no GST per CBIC LD circular) — depends on contract wording; verify.",
        conf="verify", roles=["role.service_provider", "role.contractor"], scales=BIG))

add(chg(V, "ppa_energy_charge", "PPA / RESCO energy charge (per kWh)", "base_value",
        "Developer sells solar/wind energy to consumer (rooftop RESCO, open access, captive) at fixed ₹/kWh; units from JMR/ABT meter readings.",
        A(["energy charges", "PPA tariff", "per unit", "per kWh", "RESCO tariff", "units supplied"], hi_latn=["bijli unit", "unit dar", "per unit"],
          mr_latn=["unit dar", "vij akar"], ta_latn=["min alavu kattanam"], te_latn=["unit dhara"], kn_latn=["vidyut shulka"]),
        ["energy charges", "ppa", "tariff", "per kwh", "units", "resco", "jmr"], ["calc.metered"], "kwh_billed * tariff_per_kwh",
        "exempt", True, rate=0, hsn="2716",
        rx=[r"(?i)(rs\.?|₹)\s*\d+(\.\d+)?\s*/\s*(kwh|unit)", r"(?i)\bP\.?P\.?A\.?\b", r"(?i)\bJ\.?M\.?R\.?\b"],
        tnotes="Electrical energy (2716) is exempt from GST; no ITC on inputs attributable (developer's capex ITC blocked/lapsed). TDS 194Q (0.1%) by large buyers may apply as electricity is goods.",
        conf="statutory", roles=["role.service_provider", "role.manufacturer"], scales=BIG + ["scale.small"]))

add(chg(V, "tariff_escalation", "Tariff escalation (annual %)", "adjustment",
        "PPA tariff escalates by fixed % per year (0-3%) or fixed for 25 years.",
        A(["escalation", "tariff escalation", "yearly increase"], hi_latn=["dar vriddhi"]), ["escalation", "year-on-year", "tariff year"],
        ["calc.formula"], "tariff_year_n = base_tariff * (1+esc)^(n-1)", "exempt", True, roles=["role.service_provider"], scales=BIG, conf="common_practice"))

add(chg(V, "deemed_generation", "Deemed generation charges", "charge",
        "Payment for energy that could not be generated/evacuated due to offtaker/grid unavailability, valued at tariff.",
        A(["deemed generation", "deemed energy", "grid unavailability compensation", "curtailment compensation"], hi_latn=["deemed generation"]),
        ["deemed generation", "deemed energy", "curtailment", "grid unavailability"], ["calc.formula"], "lost_kwh_estimated * tariff",
        "exempt", True, tnotes="Whether compensation for non-offtake is consideration for electricity (exempt) or for tolerating an act (18%) — verify.",
        conf="verify", roles=["role.service_provider"], scales=BIG))

add(chg(V, "wheeling_charges", "Wheeling charges (open access)", "charge",
        "DISCOM network charge for transporting OA power (₹/kWh or % of energy); state ERC tariff order; often concessional/waived for RE for initial years.",
        A(["wheeling charges", "wheeling", "distribution network charges"], hi_latn=["wheeling"]), ["wheeling"],
        ["calc.metered", "calc.percent_of_base"], "kwh * wheeling_rate | energy * loss_pct", "exempt", False,
        tnotes="Transmission/distribution of electricity by a utility is exempt; normally billed by DISCOM to consumer, passed through in developer invoice only if contract says so.",
        conf="statutory", roles=["role.service_provider"], scales=BIG))

add(chg(V, "transmission_charges", "Transmission charges / STU-CTU charges", "charge",
        "ISTS/InSTS transmission charges (₹/MW/month or ₹/kWh); ISTS waiver for RE commissioned by specified dates (tapering).",
        A(["transmission charges", "STU charges", "CTU charges", "ISTS charges"], hi_latn=["transmission"]), ["transmission", "stu", "ctu", "ists"],
        ["calc.per_unit", "calc.metered"], "MW * rate_per_mw_month | kwh * rate", "exempt", False,
        tnotes="Exempt (transmission of electricity). ISTS waiver schedule for RE — verify current tapering.", conf="verify",
        roles=["role.service_provider"], scales=BIG))

add(chg(V, "cross_subsidy_surcharge", "Cross-subsidy surcharge (CSS)", "charge",
        "Payable by third-party OA consumers to DISCOM (₹/kWh per ERC order); exempt for captive users meeting 26% equity/51% consumption.",
        A(["CSS", "cross subsidy surcharge"], hi_latn=["cross subsidy"]), ["cross subsidy", "css"], ["calc.metered"], "kwh * css_rate",
        "non_gst", False, tnotes="Statutory surcharge under Electricity Act; outside GST.", conf="statutory", roles=["role.service_provider"], scales=BIG))

add(chg(V, "additional_surcharge", "Additional surcharge (AS)", "charge",
        "Additional surcharge on OA consumption to compensate DISCOM's stranded fixed costs (₹/kWh per ERC order).",
        A(["additional surcharge", "AS"], hi_latn=["atirikt surcharge"]), ["additional surcharge"], ["calc.metered"], "kwh * as_rate",
        "non_gst", False, conf="statutory", roles=["role.service_provider"], scales=BIG))

add(chg(V, "banking_charges", "Banking charges (energy banking)", "charge",
        "DISCOM charge for banking surplus RE energy (often % of banked energy, e.g. 2-8%, or ₹/kWh), with ToD restrictions.",
        A(["banking charges", "energy banking", "banking loss"], hi_latn=["banking"]), ["banking charges", "banked energy", "banking"],
        ["calc.percent_of_base", "calc.metered"], "banked_kwh * banking_pct | kwh * rate", "exempt", False,
        tnotes="Related to electricity distribution; generally not taxed (verify — some treat as service 18%).", conf="verify",
        roles=["role.service_provider"], scales=BIG))

add(chg(V, "sldc_scheduling_charges", "SLDC / scheduling & system operation charges, DSM deviation", "charge",
        "SLDC fees, scheduling charges, forecasting & scheduling (F&S) agency fee, DSM deviation penalties for wind/solar.",
        A(["SLDC charges", "scheduling charges", "DSM", "deviation charges", "F&S charges"], hi_latn=["SLDC"]),
        ["sldc", "scheduling", "dsm", "deviation", "forecasting"], ["calc.metered", "calc.flat"], "per ERC order / DSM regulations",
        "exempt", False, tnotes="SLDC/RLDC functions treated as part of transmission (exempt) — verify; QCA/F&S agency fee by private agency 18%.",
        conf="verify", roles=["role.service_provider"], scales=BIG))

add(chg(V, "electricity_duty_oa", "Electricity duty / tax on consumption", "tax",
        "State electricity duty on energy consumed (incl. OA/captive in many states; some exempt RE captive for years).",
        A(["electricity duty", "ED", "electricity tax", "vidyut shulk"], hi_latn=["vidyut shulk", "bijli kar"], mr_latn=["vij shulk"], ta_latn=["min vari"]),
        ["electricity duty", "e.d.", "electricity tax"], ["calc.metered", "calc.percent_of_base"], "kwh * paise_per_unit | energy_charge * ed_pct",
        "non_gst", False, tnotes="State levy outside GST (tax.state.electricity_duty).", conf="statutory", roles=["role.service_provider"], scales=BIG))

add(chg(V, "rec_sale", "Renewable energy certificates (REC) / green attributes", "base_value",
        "Sale of RECs on power exchanges (₹ per certificate = 1 MWh) or green attributes under GTAM/green tariff.",
        A(["REC", "renewable energy certificate", "green certificate", "I-REC"], hi_latn=["REC"]), ["rec", "renewable energy certificate", "i-rec"],
        ["calc.per_unit"], "certificates * price", "own_rate", True, rate=18,
        tnotes="RECs were taxed as goods (scrips) at 12% pre-reform; current rate after GST 2.0 — verify.", conf="verify",
        roles=["role.service_provider"], scales=BIG))

add(chg(V, "net_metering_export_credit", "Net-metering export credit (on DISCOM bill)", "adjustment",
        "On the consumer's electricity bill: export units offset import units; surplus banked/settled at APPC/feed-in tariff annually.",
        A(["export units", "net units", "solar credit", "banked units", "export credit", "feed-in"], hi_latn=["export unit", "solar unit jama"],
          mr_latn=["niryat unit"], ta_latn=["net feed-in"], kn_latn=["export unit"]),
        ["export", "import", "net units", "banked units", "solar generation", "feed-in tariff", "appc"], ["calc.metered", "calc.formula"],
        "net_kwh = import_kwh - export_kwh ; if negative → bank / settle at feed-in tariff", "exempt", False,
        tnotes="Electricity — outside GST; fixed charges and ED on DISCOM bill still apply.", conf="statutory",
        roles=["role.service_provider"], scales=ALLS))

add(chg(V, "wtg_supply", "Wind turbine generator (WTG) supply & erection", "base_value",
        "WTG per MW (2-3.3 MW class) supplied under split contracts: supply (goods), erection & commissioning (service), civil/BOP.",
        A(["WTG", "wind turbine", "wind electric generator", "WEG", "nacelle", "blades", "tower"], hi_latn=["pavan chakki", "wind mill"],
          ta_latn=["kaatraadi", "kaatru aalai"], gu_latn=["pavan chakki"], kn_latn=["gaali yantra"]),
        ["wtg", "wind turbine", "weg", "nacelle", "blade", "tower", "hub height"], ["calc.per_unit", "calc.flat"], "MW * price_per_mw",
        "own_rate", True, rate=5, hsn="850231",
        tnotes="Wind operated electricity generators and parts under renewable energy devices: 12% → 5% (verify); 70:30 deeming applies only to solar power generating systems (verify for wind EPC).",
        conf="verify", roles=["role.manufacturer", "role.contractor"], scales=BIG))

add(chg(V, "land_lease_row", "Land lease / right-of-way for RE plants", "charge",
        "Annual lease rent per acre for solar/wind land; ROW compensation for towers/cables.",
        A(["land lease", "lease rent", "ROW", "right of way", "land rent per acre"], hi_latn=["zameen kiraya", "patta"], mr_latn=["jamin bhade"],
          ta_latn=["nila vaadagai"], kn_latn=["bhoomi baadige"]),
        ["land lease", "lease rent", "row", "right of way", "per acre"], ["calc.per_area", "calc.per_time"], "acres * rent_per_acre_year",
        "own_rate", True, rate=18, hsn="9972",
        tnotes="Leasing of land for non-agricultural (power plant) use 18%; agricultural-use lease exempt. RCM if lessor unregistered? (commercial property RCM from 10 Oct 2024 — verify applicability to land).",
        conf="verify", roles=["role.landlord"], scales=BIG))

add(chg(V, "dcr_premium", "DCR / ALMM premium", "informational",
        "Price difference for domestic-cell (DCR) modules mandatory under PM Surya Ghar/KUSUM/govt schemes vs non-DCR modules.",
        A(["DCR premium", "domestic content", "ALMM list"], hi_latn=["DCR"]), ["dcr", "domestic content", "almm"], ["calc.per_unit"],
        "wp * (dcr_rate - non_dcr_rate)", "follows_principal", True, conf="common_practice", roles=SUP + EPC, scales=ALLS))

add(chg(V, "buyback_old_inverter", "Old battery / inverter exchange value", "adjustment",
        "Scrap value of old batteries/inverter adjusted in off-grid upgrades.",
        A(["old battery exchange", "buyback", "exchange value", "purani battery"], hi_latn=["purani battery", "exchange"], mr_latn=["juni battery"]),
        ["old battery", "exchange", "buyback"], ["calc.flat", "calc.per_piece"], "units * scrap_value", "follows_principal", True,
        tnotes="Exchange = two supplies; GST on full value of new goods, old battery from unregistered person no GST (battery scrap — check metal scrap RCM rules, verify).",
        conf="verify", roles=["role.retailer", "role.dealer"], scales=["scale.nano", "scale.micro"]))

C_UNIV = ["chg.base_price", "chg.trade_discount", "chg.cash_discount", "chg.special_discount", "chg.freight_outward", "chg.installation",
          "chg.commissioning", "chg.amc", "chg.extended_warranty", "chg.advance_adjusted", "chg.reimbursement_pure_agent", "chg.retention_money",
          "chg.liquidated_damages", "chg.late_payment_interest", "chg.tds_income_tax", "chg.gst_tds", "chg.cgst", "chg.sgst", "chg.igst",
          "chg.round_off", "chg.insurance_transit", "chg.testing_inspection", "chg.deposit_refundable", "chg.exchange_buyback", "chg.loading", "chg.unloading"]

HF = [
    fld(V, "discom_consumer_no", "DISCOM consumer / account number", "code", req=True,
        aliases=A(["consumer no", "CA no", "account no", "service connection no", "K no", "BP no"], hi_latn=["upbhokta sankhya", "K number"], ta_latn=["service number", "SC no"]),
        examples=["170012345678", "K-No 2104567891"]),
    fld(V, "discom_name", "Distribution licensee", "string", aliases=A(["DISCOM", "MSEDCL", "BESCOM", "TANGEDCO/TNPDCL", "PVVNL", "DHBVN", "JVVNL", "BSES", "Tata Power-DDL"])),
    fld(V, "sanctioned_load", "Sanctioned load / contract demand", "quantity", unit="unit.kw", aliases=A(["sanctioned load", "connected load", "contract demand"])),
    fld(V, "scheme", "Scheme", "enum", enum=["pm_surya_ghar", "pm_kusum_a", "pm_kusum_b", "pm_kusum_c", "state_scheme", "capex_private", "resco_opex", "open_access", "captive", "none"],
        aliases=A(["scheme", "yojana"], hi_latn=["yojana"])),
    fld(V, "portal_application_no", "National portal application / registration number", "code", aliases=A(["application no", "PM Surya Ghar reg no", "portal ID"])),
    fld(V, "vendor_empanelment_no", "Vendor empanelment / registration ID", "code", aliases=A(["empanelled vendor", "vendor ID", "registered vendor"])),
    fld(V, "system_capacity_kwp", "System capacity (kWp DC)", "quantity", unit="unit.kw", req=True, aliases=A(["capacity", "kWp", "plant size", "system size"], hi_latn=["kshamata"]), validation="= Σ module_qty * wp_rating / 1000"),
    fld(V, "ac_capacity_kw", "Inverter AC capacity (kW)", "quantity", unit="unit.kw", aliases=A(["AC capacity", "inverter capacity"]), validation="DC/AC ratio typically 1.0–1.4"),
    fld(V, "net_metering_agreement_no", "Net-metering agreement number / date", "string", aliases=A(["net metering agreement", "connection agreement"])),
    fld(V, "commissioning_date", "Commissioning / synchronisation date", "date", aliases=A(["COD", "commissioning date", "date of synchronisation"])),
    fld(V, "ppa_reference", "PPA / RESCO agreement reference", "string", aliases=A(["PPA no", "power purchase agreement", "energy supply agreement"])),
    fld(V, "billing_period", "Energy billing period", "string", aliases=A(["billing month", "period", "JMR date"]), examples=["01-11-2026 to 30-11-2026"]),
    fld(V, "metering_type", "Metering arrangement", "enum", enum=["net_metering", "gross_metering", "net_billing", "net_feed_in", "group_net_metering", "virtual_net_metering", "behind_the_meter"],
        aliases=A(["metering", "net metering", "gross metering", "VNM", "GNM"])),
]

LF = [
    fld(V, "item_category", "Item category", "enum", req=True, enum=["module", "inverter", "structure", "bos", "earthing", "battery", "installation", "civil", "meter", "liaison", "om", "energy"],
        aliases=A(["category", "item"])),
    fld(V, "module_make_model", "Module make / model", "string", aliases=A(["make", "brand", "model"]), examples=["540 Wp mono PERC DCR", "580 Wp TOPCon bifacial"]),
    fld(V, "wp_rating", "Module rating (Wp)", "number", unit="unit.unit_generic", req=True, aliases=A(["Wp", "watt", "watt peak", "panel watt"], hi_latn=["watt"]), validation="300–720 Wp typical"),
    fld(V, "module_qty", "Number of modules", "quantity", unit="unit.piece", req=True, aliases=A(["nos", "panels", "qty"], hi_latn=["plate sankhya"])),
    fld(V, "total_wp", "Total watt-peak", "quantity", aliases=A(["total Wp", "total watts"]), validation="= module_qty * wp_rating"),
    fld(V, "rate_per_wp", "Rate per Wp", "money", aliases=A(["₹/Wp", "per watt", "rate/Wp"], hi_latn=["watt ka rate"]), validation="₹13–₹60/Wp depending on scope"),
    fld(V, "module_technology", "Cell technology", "enum", enum=["mono_perc", "topcon", "hjt", "polycrystalline", "bifacial", "thin_film"], aliases=A(["technology", "cell type"])),
    fld(V, "dcr_flag", "Domestic content (DCR) module", "boolean", aliases=A(["DCR", "domestic cell", "non-DCR"])),
    fld(V, "almm_listed", "ALMM listed model", "boolean", aliases=A(["ALMM", "approved list"])),
    fld(V, "inverter_rating_kw", "Inverter rating (kW/kVA)", "quantity", unit="unit.kw", aliases=A(["inverter kW", "kVA", "PCU rating"])),
    fld(V, "inverter_type", "Inverter type", "enum", enum=["on_grid_string", "central", "hybrid", "off_grid_pcu", "micro_inverter"], aliases=A(["on-grid", "hybrid", "off-grid", "string"])),
    fld(V, "battery_spec", "Battery Ah / voltage / kWh", "string", aliases=A(["Ah", "battery capacity", "kWh"]), examples=["150 Ah 12 V tubular", "5.12 kWh LiFePO4"]),
    fld(V, "structure_type", "Structure type & height", "string", aliases=A(["structure", "elevated", "tin shed", "RCC roof"]), examples=["GI HDG elevated 6 ft", "Aluminium short rail on tin shed"]),
    fld(V, "structure_weight_kg", "Structure weight (kg)", "quantity", unit="unit.kilogram", aliases=A(["structure kg", "steel weight"])),
    fld(V, "cable_length_m", "Cable length (m) & size (sq mm)", "quantity", unit="unit.metre", aliases=A(["DC cable m", "AC cable m", "4 sq mm", "6 sq mm"])),
    fld(V, "hsn_code", "HSN / SAC", "code", aliases=A(["HSN", "SAC"]), examples=["854143", "850440", "7308", "8507", "9954", "9987", "2716"]),
    fld(V, "goods_portion_pct", "Deemed goods portion %", "percent", aliases=A(["70%", "goods share"]), validation="70 for SPGS EPC (verify)"),
    fld(V, "service_portion_pct", "Deemed service portion %", "percent", aliases=A(["30%", "service share"]), validation="30 for SPGS EPC (verify)"),
    fld(V, "gross_consideration", "Gross EPC consideration (pre-tax)", "money", aliases=A(["contract value", "system price", "project cost"])),
    fld(V, "kwh_billed", "Energy billed (kWh)", "quantity", unit="unit.kwh", aliases=A(["units", "kWh", "energy supplied", "JMR units"], hi_latn=["unit"])),
    fld(V, "tariff_per_kwh", "Tariff (₹/kWh)", "money", aliases=A(["tariff", "rate per unit", "₹/kWh"], hi_latn=["unit ka rate"])),
    fld(V, "meter_reading_import", "Import reading (kWh)", "quantity", unit="unit.kwh", aliases=A(["import", "kWh imp"])),
    fld(V, "meter_reading_export", "Export reading (kWh)", "quantity", unit="unit.kwh", aliases=A(["export", "kWh exp"])),
    fld(V, "cuf_pct", "CUF / performance ratio", "percent", aliases=A(["CUF", "PR", "capacity utilisation factor"]), validation="rooftop CUF 14–20% India"),
    fld(V, "degradation_pct", "Annual degradation guarantee", "percent", aliases=A(["degradation", "performance warranty"]), examples=["first year 2%, then 0.55%/yr"]),
    fld(V, "warranty_years", "Product / performance warranty (years)", "number", aliases=A(["warranty", "guarantee"], hi_latn=["warranty", "guarantee"]), examples=["12 product / 25-30 performance"]),
    fld(V, "om_period", "O&M / AMC period", "string", aliases=A(["AMC period", "O&M term"]), examples=["5 years CMC (PM Surya Ghar vendor obligation)"]),
    fld(V, "capacity_mw", "Plant capacity (MW)", "quantity", aliases=A(["MW", "MWp", "MWac"])),
]

# --------------------------------------------------------- examples
# 1. PM Surya Ghar 3.3 kWp, UP
n1, wp1, rate1 = 6, 550, 54.50
twp = n1 * wp1
gross1 = r2(twp * rate1)
goods1 = r2(gross1 * 0.70); serv1 = r2(gross1 - goods1)
g_c = r2(goods1 * 0.025); s_c = r2(serv1 * 0.09)
tot1 = r2(gross1 + 2 * g_c + 2 * s_c)
rt1 = float(round(tot1)); ro1 = r2(rt1 - tot1)
kw = twp / 1000
cfa = 30000 * 2 + 18000 if kw >= 3 else min(kw, 2) * 30000 + max(0, kw - 2) * 18000
state_sub = min(15000 * kw, 30000)
ex1 = {
    "title": "PM Surya Ghar residential rooftop 3.3 kWp (6 x 550 Wp DCR), Lucknow — empanelled vendor tax invoice with 70:30 split",
    "scale": "scale.micro", "state": "state.UP",
    "header": {"doc": "doc.tax_invoice", "scheme": "pm_surya_ghar", "discom_name": "MVVNL (illustrative)", "discom_consumer_no": "XXXXXXXX12",
               "system_capacity_kwp": kw, "ac_capacity_kw": 3.0, "metering_type": "net_metering", "place_of_supply": "state.UP"},
    "lines": [
        {"item": "Solar PV module 550 Wp mono PERC DCR, ALMM", "qty": n1, "wp_rating": wp1, "total_wp": twp, "hsn": "854143", "note": "bundled"},
        {"item": "3 kW on-grid string inverter", "qty": 1, "hsn": "850440", "note": "bundled"},
        {"item": "GI elevated structure, DC/AC cables, ACDB/DCDB, 3 earthing pits + LA", "qty": 1, "note": "bundled"},
        {"item": "Installation, testing & commissioning; net-meter liaison; 5-year CMC", "qty": 1, "note": "bundled"},
        {"item": "Turnkey SPGS price 3,300 Wp x ₹54.50/Wp", "amount": gross1}],
    "totals": {"gross_consideration": gross1, "deemed_goods_70pct": goods1, "cgst_2_5pct_on_goods": g_c, "sgst_2_5pct_on_goods": g_c,
               "deemed_services_30pct": serv1, "cgst_9pct_on_services": s_c, "sgst_9pct_on_services": s_c,
               "total_gst": r2(2 * g_c + 2 * s_c), "effective_gst_pct": r2((2 * g_c + 2 * s_c) / gross1 * 100), "invoice_total": tot1,
               "round_off": ro1, "invoice_total_rounded": rt1,
               "memo_central_cfa_expected": cfa, "memo_up_state_subsidy_expected_verify": state_sub,
               "memo_net_cost_to_consumer_after_subsidies": r2(rt1 - cfa - state_sub)},
    "notes": "Subsidies are memo only — credited to the consumer's bank account after DISCOM inspection & net-meter installation; GST is on the full ₹1,79,850. Net-meter and DISCOM fees paid by consumer directly (or by vendor as pure agent at actuals). Effective GST 8.9% = 0.7x5% + 0.3x18% (verify 70:30 retention post GST 2.0). UP state top-up ₹15,000/kW max ₹30,000 — verify current."}

# 2. Nano kacha estimate, Rajasthan off-grid
l2 = [("Solar plate 545 W (non-DCR)", 2, 13500.0), ("1 kVA solar PCU (inverter)", 1, 12500.0), ("150 Ah tubular battery", 2, 13000.0),
      ("Stand (lohe ka dhancha), taar, DB, earthing", 1, 6500.0), ("Fitting majduri", 1, 2500.0)]
lines2 = []; t2 = 0.0
for d, q, r in l2:
    a = r2(q * r); t2 += a
    lines2.append({"item": d, "qty": q, "rate": r, "amount": a})
t2 = r2(t2)
disc2 = 1000.0
net2 = r2(t2 - disc2)
adv2 = 20000.0
ex2 = {
    "title": "Kacha estimate — 1 kW off-grid solar with battery for a dhani, Barmer (local electrician-dealer, unregistered)",
    "scale": "scale.nano", "state": "state.RJ",
    "header": {"doc": "doc.estimate_kacha_bill", "printed_as": "hand-written estimate on shop pad, Hindi", "supplier_gstin": None, "customer": "farmer household"},
    "lines": lines2,
    "totals": {"kul": t2, "kam kiya (discount)": disc2, "net": net2, "advance (bayana) liya": adv2, "baaki on fitting": r2(net2 - adv2), "gst": 0},
    "notes": "No GST charged (unregistered, turnover under ₹40 L). If registered: modules 5%, solar PCU 5% (verify), batteries 18%, structure/wires 18%, labour 18% — or 70:30 if sold as an installed system under one contract. Words seen: 'plate', 'patti', 'betri', 'stand', 'fitting', 'bayana', 'baaki'."}

# 3. C&I 500 kWp EPC milestone invoice, MH
wp3, rate3 = 500000, 38.00
cv3 = r2(wp3 * rate3)
m_pct = 60
inv3 = r2(cv3 * m_pct / 100)
g3 = r2(inv3 * 0.70); s3 = r2(inv3 - g3)
g3c = r2(g3 * 0.025); s3c = r2(s3 * 0.09)
tot3 = r2(inv3 + 2 * g3c + 2 * s3c)
tds3 = r2(inv3 * 0.02)
ret3 = 0.0
ex3 = {
    "title": "500 kWp factory rooftop EPC (capex) — milestone 2 invoice (60% on material delivery), Chakan, Pune",
    "scale": "scale.large", "state": "state.MH",
    "header": {"doc": "doc.tax_invoice", "e_invoice": "doc.e_invoice_irn", "system_capacity_kwp": 500, "contract_value": cv3, "rate_per_wp": rate3,
               "metering_type": "net_metering", "discom_name": "MSEDCL", "place_of_supply": "state.MH",
               "milestones": "10% advance / 60% material delivery / 20% mechanical completion / 10% commissioning & PR test"},
    "lines": [{"item": f"Milestone 2 — {m_pct}% of contract value ₹{cv3:,.0f} (500,000 Wp x ₹38/Wp)", "amount": inv3}],
    "totals": {"taxable_value": inv3, "deemed_goods_70pct": g3, "cgst_2_5pct": g3c, "sgst_2_5pct": g3c, "deemed_services_30pct": s3,
               "cgst_9pct": s3c, "sgst_9pct": s3c, "invoice_total": tot3, "buyer_tds_194C_2pct_on_taxable_memo": tds3,
               "net_receivable": r2(tot3 - tds3)},
    "notes": "70:30 applied to each milestone pro rata (common practice; verify). E-way bills for each truck of modules/structure reference this contract. TDS: many buyers deduct 194C 2% on full taxable value; some deduct 194Q 0.1% on goods portion — contract-dependent (2025 Act sec 393). Net-metering above 1 MW / CEIG approval rules state-specific."}

# 4. Open access PPA monthly, KA
kwh4, tar4 = 1200000, 4.10
en4 = r2(kwh4 * tar4)
dg_kwh = 18000
dg4 = r2(dg_kwh * tar4)
sub4 = r2(en4 + dg4)
rebate4 = r2(sub4 * 0.01)
tds4 = r2(sub4 * 0.001)
ex4 = {
    "title": "Third-party open-access solar PPA — monthly energy invoice, Karnataka (developer to industrial consumer)",
    "scale": "scale.enterprise_listed", "state": "state.KA",
    "header": {"doc": "doc.bill_of_supply", "ppa_reference": "PPA dated 01-04-2025, 25 yrs, fixed tariff ₹4.10/kWh", "billing_period": "01-11-2026 to 30-11-2026",
               "metering_type": "net_billing", "jmr": "joint meter reading at injection point, ABT meter, after banking & losses"},
    "lines": [{"item": "Energy delivered at consumer end (post wheeling/banking losses)", "kwh": kwh4, "tariff": tar4, "amount": en4},
              {"item": "Deemed generation — 18,000 kWh grid unavailability (verify GST view)", "kwh": dg_kwh, "tariff": tar4, "amount": dg4}],
    "totals": {"total": sub4, "gst": 0, "prompt_payment_rebate_1pct_if_paid_in_7_days_memo": rebate4, "buyer_tds_194Q_0_1pct_memo": tds4,
               "net_if_rebate_and_tds": r2(sub4 - rebate4 - tds4)},
    "notes": "Electricity (2716) exempt → bill of supply, no GST. Wheeling, transmission, CSS, additional surcharge, banking charges are billed by DISCOM on the consumer's HT bill, not here. TDS 194Q 0.1% where buyer turnover > ₹10 cr and purchases from the seller exceed ₹50 L in the year (2025 Act sec 393; verify)."}

# 5. O&M quarterly, TS
amc5 = r2(1.0 * 350000 / 4)
cl5 = r2(2 * 1000 * 6)
tv5 = r2(amc5 + cl5)
c5 = r2(tv5 * 0.09)
tot5 = r2(tv5 + 2 * c5)
tds5 = r2(tv5 * 0.02)
ex5 = {
    "title": "O&M quarterly invoice — 1 MWp ground-mount plant, Telangana",
    "scale": "scale.small", "state": "state.TS",
    "header": {"doc": "doc.tax_invoice", "sac": "998719 (verify)", "om_period": "Q3 FY 2026-27", "capacity_mw": 1.0},
    "lines": [{"item": "Comprehensive O&M ₹3,50,000 per MW per year — quarterly", "amount": amc5},
              {"item": "Additional module cleaning cycles 2 x 1,000 kWp x ₹6/kWp", "amount": cl5}],
    "totals": {"taxable_value": tv5, "cgst_9pct": c5, "sgst_9pct": c5, "invoice_total": tot5, "buyer_tds_194C_2pct_memo": tds5,
               "net_receivable": r2(tot5 - tds5)},
    "notes": "O&M services 18%. PR shortfall compensation for the quarter (if any) issued as separate credit note."}

data = {
    "id": f"vert.{V}",
    "name": "Solar and renewable energy",
    "sector": "mixed",
    "summary": "Rooftop solar (residential PM Surya Ghar, C&I capex), off-grid kits sold by village electricians, solar pumps (PM-KUSUM), water heaters, utility-scale solar/wind EPC, O&M, and energy sale (RESCO/open-access PPA per kWh). Key billing quirks: per-Wp pricing, GST 2.0 5% on solar devices, 70:30 goods/services deeming for EPC (effective 8.9%), subsidies credited to consumer (memo only), DISCOM fees as pure-agent reimbursements, exempt electricity with non-GST surcharges.",
    "subsegments": [
        sub(V, "rooftop_residential", "Residential rooftop (PM Surya Ghar)", "1-10 kW on-grid net-metered systems by empanelled vendors.",
            ["turnkey ₹/Wp or per-kW price incl. 5-year CMC", "single invoice with 70:30 deemed split", "DCR ALMM modules mandatory for subsidy",
             "subsidy shown as memo; credited to consumer", "DISCOM application/meter fees separately"]),
        sub(V, "rooftop_ci_capex", "Commercial & industrial rooftop (capex)", "10 kW-5 MW for factories, hospitals, institutions.",
            ["milestone billing (advance/delivery/installation/commissioning)", "split supply & installation contracts or single EPC (70:30)",
             "e-way bills per consignment", "PR/generation guarantees", "TDS 194C/194Q by buyer", "accelerated depreciation interest for owner"]),
        sub(V, "resco_ppa", "RESCO / OPEX rooftop and open-access PPA", "Developer owns plant and sells kWh.",
            ["monthly kWh x ₹/kWh bill of supply (exempt)", "escalation per year", "deemed generation", "late payment surcharge, prompt payment rebate",
             "DISCOM OA charges on consumer's bill"]),
        sub(V, "utility_scale_ipp", "Utility-scale IPPs (SECI/NTPC/state auctions)", "MW-scale solar, wind, hybrid, FDRE, BESS.",
            ["energy invoices to SECI/DISCOMs at auction tariff", "EPC split into supply (goods), services, civil", "LDs for delay, CUF shortfall penalties",
             "ISTS waiver, DSM charges, REC/GTAM"]),
        sub(V, "offgrid_retail", "Off-grid kits & component retail", "Village/town electricians and dealers selling panels, PCUs, batteries, lights.",
            ["per-panel or per-item pricing", "kacha estimates", "battery exchange", "mixed GST rates (5% panels, 18% batteries/wires) when registered"]),
        sub(V, "solar_pumps_kusum", "Solar pumps and PM-KUSUM", "Standalone pumps (component B), feeder solarisation/farmer plants (A, C).",
            ["invoice to state agency with farmer share receipt", "pump by HP", "5% GST on solar pump systems (verify)"]),
        sub(V, "solar_thermal", "Solar water heaters", "ETC/FPC by LPD.", ["per unit incl. installation", "5% (verify)"]),
        sub(V, "wind", "Wind energy (WTG OEM, EPC, O&M)", "2-3 MW turbines; Tamil Nadu, Gujarat, Karnataka, Maharashtra, Rajasthan.",
            ["supply/erection/civil split contracts", "per MW pricing", "O&M per MW per year with availability guarantee", "land lease per acre"]),
        sub(V, "om_services", "O&M service providers", "Preventive/corrective maintenance, cleaning, monitoring.",
            ["per kWp/MW per year, billed monthly/quarterly at 18%", "PR shortfall credit notes"]),
    ],
    "typical_roles": ["role.manufacturer", "role.importer", "role.distributor", "role.dealer", "role.retailer", "role.contractor", "role.sub_contractor",
                      "role.service_provider", "role.landlord", "role.pure_agent", "role.govt_supplier"],
    "typical_channels": ["chan.dealer_network", "chan.b2b_credit", "chan.b2c_retail", "chan.b2g_tender", "chan.gem_portal", "chan.walk_in_counter", "chan.marketplace"],
    "hsn_sac": [
        hsn("854143", "Photovoltaic cells assembled in modules / panels", 5, "12% → 5% from 22 Sep 2025.", "statutory"),
        hsn("854142", "Photovoltaic cells not assembled in modules", 5, "5% (verify).", "verify"),
        hsn("850440", "Static converters — solar inverters / PCU", 5, "5% when solar power based device / part of SPGS; general inverters/UPS 18% (verify).", "verify"),
        hsn("8541", "Solar power generating system (SPGS) under EPC — 70% deemed goods portion", 5, "70:30 deeming; effective 8.9% with 30% services at 18% — verify post GST 2.0.", "verify"),
        hsn("9954", "SPGS EPC — 30% deemed services portion / standalone installation", 18, "", "statutory"),
        hsn("8507", "Batteries — lithium-ion / lead-acid", 18, "Lead-acid 28% → 18% from 22 Sep 2025.", "statutory"),
        hsn("7308", "Mounting structures (steel) standalone", 18, "", "statutory"),
        hsn("8544", "Cables and wires", 18, "", "statutory"),
        hsn("8536", "Switchgear, MCB, SPD, connectors", 18, "", "statutory"),
        hsn("9028", "Electricity meters (net/generation)", 18, "", "statutory"),
        hsn("8413", "Solar water pumps", 5, "As solar power based device (verify).", "verify"),
        hsn("8419", "Solar water heaters and systems", 5, "12% → 5% (verify).", "verify"),
        hsn("850231", "Wind operated electricity generators and parts", 5, "Renewable energy devices 12% → 5% (verify).", "verify"),
        hsn("2716", "Electrical energy", 0, "Exempt.", "statutory"),
        hsn("9987", "O&M, repair and maintenance services", 18, "", "statutory"),
        hsn("9983", "Design / engineering / liaisoning", 18, "", "statutory"),
        hsn("9972", "Land lease for RE plant (non-agricultural use)", 18, "", "verify"),
    ],
    "billing_models": ["bm.per_piece", "bm.milestone", "bm.contract_rate", "bm.metered_usage", "bm.tariff_slab", "bm.subscription", "bm.time_based", "bm.lease_rental"],
    "header_fields": HF,
    "line_item_fields": LF,
    "charge_elements": C,
    "uses_universal_charges": C_UNIV,
    "computation_order": [
        step(1, "System size", "total_wp = Σ module_qty * wp_rating ; kWp = total_wp/1000", "system_capacity_kwp"),
        step(2, "Gross consideration", "turnkey: total_wp * rate_per_wp  |  itemised: Σ components (modules, inverter, structure, BOS, earthing, installation, liaison)", "gross_consideration"),
        step(3, "Classify contract", "single SPGS EPC contract → 70:30 deeming; separate goods sales → item HSN rates; batteries/meters at own rates", "tax_basis"),
        step(4, "Deemed split", "goods = gross * 0.70 ; services = gross * 0.30", "goods_value, service_value"),
        step(5, "GST", "goods * 5% + services * 18% (CGST/SGST halves intra; IGST inter) — effective 8.9%", "gst"),
        step(6, "Pass-through", "+ DISCOM fees at actuals as pure agent (outside taxable value)", "reimbursements"),
        step(7, "Invoice total", "gross + gst + reimbursements; round off", "invoice_total"),
        step(8, "Memo subsidy", "CFA = slab(kW); state top-up; net effective cost = invoice_total - subsidies (not deducted on invoice)", "memo_net_cost"),
        step(9, "Buyer withholdings", "TDS 194C / 194Q (2025 Act sec 393); GST TDS 2% if govt buyer; retention per contract", "net_receivable"),
        step(10, "Energy invoice (PPA)", "kwh_billed * tariff (+ deemed generation) - rebates + LPS; GST nil (exempt)", "energy_bill_total"),
    ],
    "documents": [
        doc("doc.quotation", "techno-commercial offer with ₹/Wp, BOM and warranties"),
        doc("doc.proforma_invoice", "for bank loan / advance (PM Surya Ghar loan via portal)", False),
        doc("doc.tax_invoice", "registered vendor sale/EPC/O&M"),
        doc("doc.bill_of_supply", "energy sale (exempt) and composition dealers"),
        doc("doc.estimate_kacha_bill", "village electricians / unregistered dealers", False),
        doc("doc.e_way_bill", "modules/structures moved > ₹50,000"),
        doc("doc.e_invoice_irn", "AATO > ₹5 cr"),
        doc("doc.delivery_challan", "material dispatched to site before invoice / under EPC", False),
        doc("doc.warranty_card", "module (12/25-30 yr), inverter (5-10 yr), battery warranty"),
        doc("doc.test_certificate", "module flash test report, IEC/BIS certificates, ALMM/DCR certificate"),
        doc("doc.utility_bill", "DISCOM bill showing import/export/net units"),
        doc("doc.receipt_voucher", "advance received for EPC services portion", False),
        doc("doc.credit_note", "PR shortfall, price revision, returns", False),
        doc("doc.work_order", "C&I / utility EPC and O&M contracts", False),
        doc("doc.tds_certificate", "buyer TDS", False),
    ],
    "taxes": [
        tax("tax.gst.cgst", "intra-state supplies"), tax("tax.gst.sgst", "intra-state"), tax("tax.gst.igst", "inter-state module/inverter sales; imports (via customs IGST)"),
        tax("tax.customs.bcd", "imported cells/modules (BCD 20%/40% on cells/modules since 2022 — verify current)"),
        tax("tax.customs.igst_import", "imports"),
        tax("tax.customs.anti_dumping", "anti-dumping/safeguard history on Chinese solar glass/cells (verify current)"),
        tax("tax.gst.tds_sec51", "govt/PSU buyer contracts > ₹2.5 L"),
        tax("tax.it.tds", "194C contractor / 194Q goods purchase / 194J technical (2025 Act sec 393)"),
        tax("tax.state.electricity_duty", "on energy consumed incl. captive/OA in many states"),
    ],
    "compliance": [
        comp(V, "almm", "ALMM (Approved List of Models & Manufacturers) — modules; List-II for cells from June 2026", "govt-supported, net-metered and many open-access projects",
             "Module make/model must be on MNRE ALMM; cell ALMM List-II effective date for projects — verify.", "verify"),
        comp(V, "dcr", "Domestic Content Requirement certificate", "PM Surya Ghar, PM-KUSUM, CPSU scheme", "DCR cell + module; certificate per serial number.", "statutory"),
        comp(V, "bis_qco", "BIS compulsory registration (Solar PV, inverters, storage)", "all modules/inverters/batteries sold", "R-number on product; QCO under MeitY CRS.", "statutory"),
        comp(V, "pmsg_vendor", "Vendor registration on national rooftop portal & 5-year CMC", "PM Surya Ghar vendors", "Empanelled/registered vendors only; CMC obligation; quality inspection by DISCOM.", "verify"),
        comp(V, "ceig", "Electrical Inspector (CEIG) approval", "installations above state threshold (e.g. > 10 kW / HT)", "Safety approval before synchronisation.", "verify"),
        comp(V, "net_metering_reg", "State ERC net/gross metering regulations", "grid-connected rooftop", "Capacity limits (% of sanctioned load / transformer), settlement rate for surplus (APPC/feed-in), banking period.", "regional_practice"),
        comp(V, "e_way", "E-way bill for module consignments", "value > ₹50,000", "Vehicle no., HSN 854143; EPC dispatches under delivery challan when invoice raised later (verify).", "statutory"),
    ],
    "scale_variations": {
        "scale.nano": "Village electrician / battery-inverter shop: sells 1-2 panels, PCU, tubular batteries; hand-written kacha estimate with per-piece prices, 'fitting' labour, bayana advance; unregistered; no subsidy paperwork.",
        "scale.micro": "Registered rooftop vendor on the PM Surya Ghar portal: Excel/Vyapar quotes in ₹/kW, single tax invoice with 70:30 split, subsidy memo, DISCOM fee receipts attached; Instagram/WhatsApp leads; bank-loan proformas.",
        "scale.small": "Rooftop EPC 10-500 kW: Tally/Zoho, milestone invoices, e-way bills, PVsyst reports, PR guarantee; O&M contracts at 18%; dealers of module brands with scheme discounts.",
        "scale.medium": "C&I EPC & RESCO developers (0.5-20 MW): ERP, project-wise cost sheets, split supply/service contracts, monthly kWh bills of supply, TDS 194Q/194C reconciliation, CEIG approvals.",
        "scale.large": "Utility-scale EPC and IPPs: SAP; supply/service/civil contract split; LC payments; LDs; SECI/DISCOM energy invoices with JMR; DSM, ISTS, REC accounting.",
        "scale.enterprise_listed": "Listed module/cell manufacturers and IPPs: e-invoicing at scale, export invoices under LUT, PLI and ALMM compliance, multi-state GSTINs, green-bond reporting; energy sales exempt → ITC reversal tracking.",
    },
    "role_variations": {
        "role.manufacturer": "Module/cell/inverter OEM: invoices per Wp/unit at 5% (inverter verify), batteries 18%; dealer price lists, volume discounts, warranty provisions.",
        "role.distributor": "Brand distributors: per-Wp/per-unit B2B invoices, schemes, credit periods; inter-state IGST.",
        "role.dealer": "Local dealers/installers: mix of component sales and turnkey systems; often both retail kits and PM Surya Ghar vendor work.",
        "role.retailer": "Counter sales of panels/batteries/lights; per-piece MRP-based pricing.",
        "role.contractor": "EPC: turnkey invoices with 70:30 or split contracts; milestone billing; retention; guarantees.",
        "role.service_provider": "O&M providers (18%) and RESCO/IPPs selling kWh (exempt).",
        "role.landlord": "Landowners leasing land for plants (per acre per year).",
        "role.pure_agent": "Vendor paying DISCOM fees on consumer's behalf and recovering at actuals.",
        "role.importer": "Imports of cells/modules/inverters with BCD, IGST; ALMM limits on use.",
    },
    "state_variations": [
        stv("state.MH", "MERC net-metering regulations: net metering for residential; for others net billing/gross metering above thresholds (verify 2024-25 amendments); MSEDCL portal; group & virtual net metering for housing societies; ToD-based settlement.", ["MSEDCL", "GNM", "VNM"], "verify"),
        stv("state.GJ", "Gujarat: residential net metering without capacity cap relative to sanctioned load (verify); surplus bought at fixed rate; strong rooftop market via GEDA/DISCOMs (UGVCL, MGVCL, DGVCL, PGVCL); open access with banking charges.", ["GEDA", "Surya Gujarat"], "verify"),
        stv("state.KA", "BESCOM/HESCOM net & gross metering; KERC generic tariff for rooftop surplus; open-access banking and wheeling per KERC orders; big OA solar market (Pavagada park).", ["BESCOM", "KERC", "gross metering"], "verify"),
        stv("state.TN", "TNERC network/grid support charges on rooftop for HT consumers (litigated); net feed-in (net billing) for domestic; wind banking rules; TANGEDCO now TNPDCL.", ["net feed-in", "network charges", "TANGEDCO"], "verify"),
        stv("state.DL", "Delhi Solar Policy 2023: generation-based incentive ₹/kWh for residential/RWA (verify rates), virtual and group net metering, BSES/Tata Power-DDL processes.", ["GBI", "VNM"], "verify"),
        stv("state.UP", "UPNEDA state subsidy ₹15,000/kW up to ₹30,000 for residential on top of PM Surya Ghar (verify); UPERC net metering; DISCOMs MVVNL/PVVNL/DVVNL/PuVVNL/KESCO.", ["UPNEDA", "PVVNL", "MVVNL"], "verify"),
        stv("state.RJ", "Rajasthan: RRECL; large utility-scale (Bhadla) and OA; JVVNL/AVVNL/JdVVNL net metering; off-grid kits in western districts sold by local dealers.", ["RRECL", "JVVNL"], "verify"),
        stv("state.PB", "PEDA; PSPCL net metering; KUSUM-C feeder solarisation.", ["PEDA", "PSPCL"], "verify"),
        stv("state.HR", "HAREDA state subsidies for solar pumps (high state share under KUSUM); UHBVN/DHBVN net metering; Haryana mandates rooftop for larger plots.", ["HAREDA", "DHBVN"], "verify"),
        stv("state.KL", "KSEB net metering; ANERT; high residential uptake; settlement at KSERC rate.", ["KSEB", "ANERT"], "verify"),
        stv("state.TS", "TSREDCO; TGSPDCL/TGNPDCL net metering; utility solar in Mahbubnagar.", ["TSREDCO", "TGSPDCL"], "verify"),
        stv("state.AP", "NREDCAP; APSPDCL/APEPDCL; large wind & solar parks; PM Surya Ghar push with DISCOM-led model.", ["NREDCAP"], "verify"),
        stv("state.MP", "MPUVN; Rewa solar park (benchmark tariff); MP DISCOM net metering.", ["MPUVN", "Rewa"], "verify"),
        stv("state.OD", "OREDA; state top-up subsidy for residential rooftop (verify amounts).", ["OREDA"], "verify"),
        stv("state.AS", "Special-category CFA (higher PM Surya Ghar rates, verify) for north-eastern states, J&K, Ladakh, HP, UK, islands.", ["APDCL"], "verify"),
        stv("state.HP", "Special-category CFA rates; HIMURJA.", ["HIMURJA"], "verify"),
        stv("state.UK", "Special-category CFA; UREDA.", ["UREDA"], "verify"),
        stv("state.JK", "Special-category CFA; JAKEDA.", ["JAKEDA"], "verify"),
        stv("state.GA", "Goa state top-up subsidy and GEDA (Goa) net metering — verify.", ["GEDA Goa"], "verify"),
        stv("state.WB", "WBREDA; WBSEDCL net metering with relatively lower uptake; CESC in Kolkata.", ["WBSEDCL", "CESC"], "verify"),
        stv("state.BR", "BREDA; NBPDCL/SBPDCL; pre-paid smart meters with net metering.", ["BREDA"], "verify"),
        stv("state.CG", "CREDA solar pumps (Saur Sujala) model.", ["CREDA"], "verify"),
    ],
    "regional_terms": [
        term("plate", "hi_latn", CH("module_supply")), term("solar plate", "hi_latn", CH("module_supply")), term("patti", "hi_latn", CH("module_supply")),
        term("betri", "hi_latn", CH("battery_storage")), term("tubular", "hi_latn", CH("battery_storage")),
        term("stand", "hi_latn", CH("mounting_structure")), term("dhancha", "hi_latn", CH("mounting_structure")),
        term("fitting", "hi_latn", CH("installation_commissioning")), term("lagwai", "hi_latn", CH("installation_commissioning")),
        term("sabsidi", "hi_latn", CH("pm_surya_ghar_subsidy")), term("anudan", "hi_latn", CH("pm_surya_ghar_subsidy")),
        term("sahay", "gu_latn", CH("pm_surya_ghar_subsidy")), term("maaniyam", "ta_latn", CH("pm_surya_ghar_subsidy")),
        term("net meter", "en", CH("bidirectional_meter")), term("export unit", "hi_latn", CH("net_metering_export_credit")),
        term("pavan chakki", "hi_latn", CH("wtg_supply")), term("kaatraadi", "ta_latn", CH("wtg_supply")),
        term("kisan ansh", "hi_latn", CH("kusum_farmer_share")), term("khedut falo", "gu_latn", CH("kusum_farmer_share")),
        term("file charge", "hi_latn", CH("liaisoning_net_metering")), term("panel safai", "hi_latn", CH("panel_cleaning")),
        term("solar geyser", "hi_latn", CH("solar_water_heater")),
    ],
    "detection_signals": {
        "strong": ["Wp", "kWp", "per watt", "solar module", "PV module", "DCR", "ALMM", "on-grid inverter", "net metering", "PM Surya Ghar", "70:30", "70% goods", "CFA", "PPA", "₹/kWh", "MNRE"],
        "medium": ["mono PERC", "TOPCon", "bifacial", "ACDB", "DCDB", "MC4", "earthing", "LA", "structure", "PCU", "MPPT", "KUSUM", "LPD", "CUF", "PR", "JMR", "wheeling", "banking"],
        "weak": ["inverter", "battery", "panel", "kW", "units"],
        "hsn_prefixes": ["8541", "854143", "850440", "8507", "8502", "850231", "8419", "8413", "2716", "9987"],
        "units": ["unit.kw", "unit.kwh", "unit.piece", "unit.set", "unit.metre", "unit.kilogram", "unit.acre"],
        "negative": ["home UPS inverter only with no solar", "car battery", "electrical contractor wiring per point without solar"],
    },
    "validation_rules": [
        rule(V, "kwp_sum", "system_capacity_kwp = Σ module_qty * wp_rating / 1000 (±0.01 kWp)", "error", "0.01 kWp"),
        rule(V, "wp_amount", "module/turnkey amount = total_wp * rate_per_wp (±₹1)", "error", "₹1"),
        rule(V, "split_70_30", "goods_value = 0.70 * gross_consideration and service_value = 0.30 * gross (±₹1) when SPGS EPC", "error", "₹1"),
        rule(V, "effective_rate", "total GST / gross ≈ 8.9% for 70:30 at 5%/18% (13.8% for pre-22-Sep-2025 invoices at 12%/18%)", "warn", "0.05 pp"),
        rule(V, "subsidy_not_deducted", "subsidy (CFA/state) must not reduce taxable value; appears only as memo", "error"),
        rule(V, "cfa_cap", "CFA ≤ 30,000*min(kW,2) + 18,000*min(max(kW-2,0),1) and ≤ 78,000 (general category)", "warn"),
        rule(V, "dc_ac_ratio", "kWp / inverter kW between 0.9 and 1.4", "warn"),
        rule(V, "dcr_for_subsidy", "scheme = pm_surya_ghar or KUSUM ⇒ dcr_flag = true and almm_listed = true", "warn"),
        rule(V, "battery_rate", "batteries at 18% (not 5%) even on solar invoices, unless integrated system classification proven", "warn"),
        rule(V, "energy_amount", "energy_charge = kwh_billed * tariff_per_kwh (±₹1); GST on energy = 0", "error", "₹1"),
        rule(V, "net_units", "net_kwh = import - export; banked units carry forward per state regulation", "warn"),
        rule(V, "cuf_plausible", "monthly kWh / (kWp * hours_in_month) between 0.08 and 0.28", "info"),
        rule(V, "price_band", "turnkey rooftop ₹40-80/Wp residential, ₹30-45/Wp C&I; outside band flag", "info"),
    ],
    "example_invoices": [ex1, ex2, ex3, ex4, ex5],
    "edge_cases": [
        "70:30 deeming applies only where the SPGS is supplied along with services under a single contract; split contracts (supply + installation) by the same group may be recharacterised as a composite EPC (AAR history) — check both invoices together.",
        "Invoices straddling 22 Sep 2025: goods portion at 12% before, 5% after (time-of-supply rules); advance received before at old rate.",
        "Subsidy shown as a deduction on the invoice ('less subsidy ₹78,000') — taxable value must still be the full price; flag as presentation error.",
        "Batteries in hybrid systems: vendors sometimes bundle at 5%; batteries have their own 18% rate unless the whole is classified as one solar device (verify).",
        "DISCOM fees collected by vendor in lump 'net metering charges ₹8,000' with no DISCOM receipt — cannot be pure agent; taxable at 18% as vendor's service.",
        "RESCO developer selling kWh (exempt) cannot claim ITC on the plant; if it also does taxable EPC, ITC apportionment (rule 42/43) needed.",
        "Deemed generation / take-or-pay compensation GST treatment disputed (exempt electricity vs 18% service).",
        "Wind EPC: 70:30 deeming text refers to solar power generating systems; wind contracts usually split supply/service — verify.",
        "Imported modules not on ALMM cannot be used for net-metered/govt projects; invoices for such projects listing non-ALMM makes are a red flag.",
        "Group/virtual net metering for housing societies: energy credits split among members — not a GST supply.",
        "Solar on a builder's under-construction project: forms part of works contract (18%) or of the 1%/5% apartment price, not 8.9%.",
        "Kacha estimates use 'plate' and 'watt' loosely (e.g. '2 plate 545') — parse plate count x Wp.",
    ],
    "related_verticals": ["vert.utilities_electricity_water_telecom", "vert.construction_contracting_real_estate", "vert.consumer_electronics_mobile",
                          "vert.industrial_machinery_spares", "vert.import_export_trade", "vert.repair_maintenance_amc", "vert.agri_inputs", "vert.government_supply_b2g",
                          "vert.steel_metals_scrap"],
    "sources_to_verify": [
        "CBIC goods rate notifications effective 22 Sep 2025 — entry for solar power based devices / SPGS and the 70:30 explanation",
        "MNRE PM Surya Ghar: Muft Bijli Yojana operational guidelines (CFA slabs, special-category rates, vendor/CMC norms)",
        "MNRE ALMM orders (List-I modules, List-II cells effective date)",
        "State ERC net-metering / gross-metering / green energy open access regulations (MERC, KERC, TNERC, GERC, UPERC, DERC, etc.)",
        "CBIC clarification on GST on ancillary services by DISCOMs (application, meter rent, testing)",
        "CBIC circular on liquidated damages / compensation (sec 7) for deemed generation & PR shortfall",
        "Customs tariff for cells/modules (BCD) and current anti-dumping/safeguard notifications",
        "Income-tax Act 2025 section 393 TDS table (194C, 194Q equivalents)",
        "State subsidy schemes: UPNEDA, OREDA, Goa, Delhi GBI, Assam",
    ],
}

if __name__ == "__main__":
    sys.exit(write(data, V))
