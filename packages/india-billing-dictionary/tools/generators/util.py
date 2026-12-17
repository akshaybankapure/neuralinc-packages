import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[2] / "tools/generators"))
from lib import V, r2, r0, gst_split, back_calc

v = V("utilities_electricity_water_telecom")
ELEC = "Electrical energy (HSN 2716) is exempt (Notification 2/2017-CT(R)); transmission/distribution by DISCOM/transmission utility exempt (Notification 12/2017-CT(R) entry 25). State electricity duty applies instead."
ANC = "CBIC Circular 34/8/2018-GST treated ancillary DISCOM services (application fee, meter rent, testing, shifting, duplicate bill) as taxable 18%; Gujarat HC (Torrent Power, 2025 — verify) held such services composite with exempt electricity. Verify current position."

# header
v.hf("utility_type", "Utility type", "enum", ["service", "utility"], req=True, enum=["electricity", "water", "sewerage", "piped_gas", "mobile_postpaid", "mobile_prepaid", "broadband", "landline", "dth", "cable_tv", "submeter_recovery", "water_tanker"])
v.hf("consumer_no", "Consumer / account / CA number", "code", ["consumer no", "CA no", "account no", "K no", "service no", "BP no", "customer ID", "subscriber ID", "VC no"], req=True, ex=["170012345678", "K No 2512xxxx", "BP 50012345"], al={"hi_latn": ["upbhokta sankhya", "K number"]})
v.hf("billing_unit", "Billing unit / circle / division / sub-division", "string", ["BU", "circle", "division", "section office", "zone"])
v.hf("tariff_category", "Tariff category", "enum", ["tariff", "category", "consumer category", "LT/HT"], req=True, enum=["LT_domestic", "LT_commercial_nonresidential", "LT_industrial", "LT_agriculture", "LT_public_lighting", "LT_public_water_works", "LT_ev_charging", "HT_industrial", "HT_commercial", "HT_railway_traction", "HT_bulk_residential", "temporary", "prepaid"], al={"en": ["LT-I", "LT-II", "LT-III", "LT-IV", "HT-I", "HT-II", "LTP", "LTD", "NDLT", "DLT"]})
v.hf("phase", "Supply phase / voltage", "enum", ["phase", "voltage", "supply"], enum=["1ph_230V", "3ph_415V", "11kV", "22kV", "33kV", "66kV", "110kV", "132kV", "220kV"])
v.hf("sanctioned_load_kw", "Sanctioned / connected / contracted load (kW)", "quantity", ["SL", "CL", "sanctioned load", "connected load", "contract load"], unit="unit.kw")
v.hf("contract_demand_kva", "Contract demand (kVA)", "quantity", ["CD", "contract demand", "contracted demand"], unit="unit.kva")
v.hf("billing_period", "Billing period / days", "string", ["bill period", "from-to", "billing days", "bill month"], val="monthly or bi-monthly (TN, KL, AP some categories bi-monthly)")
v.hf("bill_basis", "Bill basis", "enum", ["bill type", "reading status"], enum=["actual", "average", "provisional", "meter_faulty", "door_locked", "rdf", "assessment"], al={"en": ["RNA", "IDF", "ADF", "locked", "normal"]})
v.hf("due_date", "Due date / last date", "date", ["due date", "last date", "pay by"])
v.hf("prompt_payment_date", "Prompt payment / rebate date", "date", ["rebate date", "pay before for discount"])
v.hf("mobile_number", "Mobile / relationship number", "string", ["mobile no", "relationship no", "account mobile"])
v.hf("plan_name", "Plan / tariff plan", "string", ["plan", "tariff plan", "pack"], ex=["Postpaid 599", "Fiber 100 Mbps"])
v.hf("billing_address_state", "Billing address state (telecom POS)", "code", ["billing address", "place of supply"], val="postpaid telecom POS = billing address on record (IGST s.12(11))")

# line fields
v.fld("meter_no", "Meter number", "code", ["meter no", "meter serial", "MSN"], req=True)
v.fld("meter_type", "Meter type", "enum", ["meter"], enum=["electromechanical", "static_postpaid", "smart_postpaid", "smart_prepaid", "net_meter_bidirectional", "ct_operated", "ht_trivector", "water_mechanical", "gas_diaphragm"])
v.fld("previous_reading", "Previous reading", "quantity", ["prev reading", "PR", "old reading", "initial reading"], unit="unit.kwh", al={"hi_latn": ["pichhli reading"]})
v.fld("current_reading", "Present reading", "quantity", ["present reading", "CR", "new reading", "final reading"], unit="unit.kwh", al={"hi_latn": ["vartaman reading"]})
v.fld("multiplying_factor", "Multiplying factor (MF)", "number", ["MF", "multiplying factor", "CT ratio"], val="units = (CR - PR) * MF")
v.fld("units_kwh", "Units consumed (kWh)", "quantity", ["units", "consumption", "kWh", "units billed"], req=True, unit="unit.kwh", al={"hi_latn": ["unit", "khapat"], "mr_latn": ["vaapar"], "ta_latn": ["mega unit"], "gu_latn": ["vaprash"]})
v.fld("kvah", "kVAh consumed", "quantity", ["kVAh", "apparent energy"], unit="unit.kwh", val="kVAh >= kWh; PF = kWh/kVAh")
v.fld("recorded_md_kva", "Recorded maximum demand (kVA/kW)", "quantity", ["MD", "RMD", "max demand", "recorded demand"], unit="unit.kva")
v.fld("billing_demand_kva", "Billing demand", "quantity", ["billing demand", "BD", "chargeable demand"], unit="unit.kva", val="= max(recorded MD, min_pct * contract demand) — min_pct 50-90% by state")
v.fld("power_factor", "Average power factor", "number", ["PF", "power factor", "avg PF"], val="0 < PF ≤ 1")
v.fld("tod_zone", "ToD zone", "enum", ["ToD", "TOU", "slot", "zone"], enum=["peak", "normal", "off_peak", "solar_hours", "night"], val="peak/normal/off-peak hours notified by state commission")
v.fld("tod_units", "Units in ToD zone", "quantity", ["zone units", "peak units", "off-peak units"], unit="unit.kwh", val="sum(zone units) = total units")
v.fld("slab_from_to", "Slab range (units)", "string", ["slab", "0-100", "101-300"], ex=["0-100", "101-300", "301-500", ">500"])
v.fld("slab_rate", "Slab energy rate (₹/kWh)", "money", ["rate per unit", "energy rate", "₹/unit", "paise/unit"])
v.fld("export_kwh", "Solar exported units (net meter)", "quantity", ["export", "units exported", "generation exported"], unit="unit.kwh")
v.fld("import_kwh", "Imported units (net meter)", "quantity", ["import", "units imported"], unit="unit.kwh")
v.fld("banked_units", "Banked units carried forward", "quantity", ["banked units", "carry forward", "credit units"], unit="unit.kwh")
v.fld("arrears", "Arrears / previous balance", "money", ["arrears", "previous dues", "balance B/F", "outstanding"], al={"hi_latn": ["bakaya"], "mr_latn": ["thakbaki"], "ta_latn": ["nilluvai"]})
v.fld("security_deposit_held", "Security deposit held", "money", ["SD", "security deposit", "ACD", "additional consumption deposit"])
v.fld("water_kl", "Water consumption (kL)", "quantity", ["kL", "kilolitre", "water units"], unit="unit.kilolitre")
v.fld("connection_size_mm", "Water connection size (mm)", "enum", ["ferrule size", "pipe size"], enum=["15", "20", "25", "40", "50", "100"])
v.fld("gas_scm", "Gas consumption (SCM)", "quantity", ["SCM", "standard cubic metre", "gas units"], unit="unit.scm")
v.fld("data_used_gb", "Data used (GB/MB)", "quantity", ["data", "GB", "MB", "usage"], unit="unit.unit_generic")
v.fld("call_minutes", "Call minutes / SMS count", "quantity", ["minutes", "MOU", "SMS"], unit="unit.unit_generic")
v.fld("roaming_country", "Roaming country / zone", "string", ["IR", "roaming", "country"])
v.fld("channel_pack", "Channel / bouquet name", "string", ["pack", "bouquet", "a-la-carte", "channel"], ex=["Star Value Pack", "Zee Prime Pack", "DD Free Dish"])
v.fld("channel_count_sd", "SD channel count (NCF basis)", "quantity", ["channels", "SD channels", "HD = 2 SD"], unit="unit.unit_generic", val="1 HD channel counts as 2 SD for NCF (TRAI — verify)")
v.fld("stb_vc_no", "STB / VC / smart card number", "code", ["VC no", "STB no", "smart card"])
v.fld("trip_count", "Tanker trips", "quantity", ["trips", "loads"], unit="unit.trip")
v.fld("tanker_capacity_l", "Tanker capacity (litres)", "quantity", ["capacity", "litres", "load"], unit="unit.litre", ex=[6000, 12000])
v.fld("submeter_units", "Sub-meter units (mall/society)", "quantity", ["sub meter", "DG units", "EB units"], unit="unit.kwh")
v.fld("line_amount", "Line amount", "money", ["amount", "₹"], req=True)

# ------ electricity charges ------
v.chg("energy_charge", "Energy charge (slab / telescopic)", "base_value", "Units × rate by slab; telescopic (each slab rate applies to units within it) in most states; some apply single rate to all units once a threshold is crossed (non-telescopic).", ["energy charges", "EC", "unit charges", "consumption charges", "variable charges"], ["energy charge", "energy charges", "units", "rate/unit"], ["tiered", "slab", "metered"], "telescopic: Σ min(max(U - lo_i,0), hi_i - lo_i) * rate_i | non-telescopic: U * rate(slab containing U)", "exempt", inv=False, notes=ELEC, conf="statutory", al={"hi": ["ऊर्जा प्रभार"], "hi_latn": ["urja prabhar", "bijli charge"], "mr_latn": ["vij aakar", "urja aakar"], "ta_latn": ["minsara kattanam"], "gu_latn": ["urja charge"], "kn_latn": ["vidyut shulka"], "bn_latn": ["bidyut mashul"]}, basis="f:units_kwh", co=["f:slab_rate", "f:tariff_category"])
v.chg("fixed_charge", "Fixed / monthly minimum / service charge (per kW or per connection)", "charge", "Fixed component per kW of sanctioned load or per connection per month.", ["fixed charges", "FC", "monthly fixed", "service charge", "customer charge", "meter & service charge"], ["fixed charge", "fixed charges", "per kw", "service charge"], ["per_unit", "flat"], "sanctioned_load_kw * rate_per_kW * months | flat per connection", "exempt", inv=False, notes=ELEC + " Fixed capacity charges are consideration for electricity supply (Circular 178/10/2022).", conf="statutory", al={"hi_latn": ["sthayi shulk", "nishchit prabhar"], "mr_latn": ["sthir aakar"]}, basis="f:billing_demand_kva")
v.chg("demand_charge", "Demand charge (₹/kVA billing demand) — HT/LT-industrial", "charge", "Billing demand × rate; billing demand = max(recorded MD, x% of contract demand).", ["demand charges", "MD charges", "kVA charges"], ["demand charge", "kva", "billing demand"], ["per_unit", "formula"], "max(RMD, min_pct*CD) * rate_per_kVA", "exempt", inv=False, notes=ELEC, conf="statutory", basis="f:billing_demand_kva", co=["f:recorded_md_kva"])
v.chg("excess_demand_penalty", "Excess demand / over-drawal penalty", "charge", "Demand recorded above contract demand (beyond tolerance e.g. 105-120%) billed at 1.5-2× demand rate.", ["excess demand", "EDC", "penal demand", "over drawal"], ["excess demand", "penal demand", "over drawal"], ["formula"], "(RMD - CD*tolerance) * rate * multiplier", "exempt", inv=False, notes=ELEC, conf="regional_practice")
v.chg("wheeling_charge", "Wheeling / distribution network charge", "charge", "Per-unit charge for use of distribution network shown separately (e.g., Maharashtra).", ["wheeling charge", "wheeling", "network charge"], ["wheeling"], ["per_unit"], "units * wheeling_rate", "exempt", inv=False, notes=ELEC, conf="regional_practice", basis="f:units_kwh")
v.chg("fuel_adjustment", "Fuel & power purchase cost adjustment (FAC/FPPCA/FPPAS/FSA/PPAC)", "charge", "Monthly automatic pass-through of fuel/power purchase cost variation (Electricity (Amendment) Rules 2022), ₹/kWh or % of energy charge.", ["FAC", "FPPCA", "FPPAS", "FPPPA", "FSA", "PPAC", "fuel surcharge", "FCA", "PPCA"], ["fac", "fppca", "fppas", "fpppa", "fsa", "ppac", "fuel adjustment", "fca"], ["per_unit", "percent_of_base"], "units * fac_rate | (energy+fixed) * ppac_pct", "exempt", inv=False, notes=ELEC + " Name varies by state.", conf="regional_practice", al={"hi_latn": ["indhan samayojan"]})
v.chg("electricity_duty", "Electricity duty / electricity tax (state)", "tax", "State duty on consumption: % of energy (+fixed) charges or paise per unit, by category; some categories exempt (agriculture, govt).", ["electricity duty", "ED", "electricity tax", "ET", "duty"], ["electricity duty", "e.d.", "electricity tax", "duty"], ["percent_of_subtotal", "per_unit"], "rate_pct * (energy + fixed + FAC [+ wheeling]) | units * paise_per_unit", "non_gst", inv=False, notes="State Electricity Duty Acts; base & rate vary — verify per state.", conf="verify", al={"hi_latn": ["vidyut shulk", "bijli kar"], "mr_latn": ["vij shulk"], "ta_latn": ["minsara vari"]}, co=["tax.state.electricity_duty"])
v.chg("tax_on_sale_electricity", "Tax on sale of electricity (TOSE) — Maharashtra", "tax", "Maharashtra Tax on Sale of Electricity Act 1963 — paise per unit on DISCOM sales.", ["TOSE", "tax on sale", "sale tax electricity"], ["tose", "tax on sale"], ["per_unit"], "units * tose_rate", "non_gst", inv=False, conf="verify")
v.chg("municipal_cess_on_electricity", "Municipal tax / cess / IDF / urban cess on electricity", "tax", "Local surcharges: Punjab municipal tax & infrastructure development fund (IDF), Rajasthan urban cess & water conservation cess, Haryana municipal tax, Delhi electricity tax (MCD), etc.", ["municipal tax", "urban cess", "IDF", "infrastructure development fund", "cow cess", "water conservation cess"], ["municipal tax", "urban cess", "idf", "cess"], ["percent_of_subtotal", "per_unit"], "pct * energy | paise * units", "non_gst", inv=False, conf="verify")
v.chg("pension_trust_surcharge", "Pension trust surcharge (Delhi)", "charge", "Surcharge for erstwhile DVB employees' pension, % on energy + fixed (Delhi DISCOMs).", ["pension trust surcharge", "PTS", "DVB pension surcharge"], ["pension trust", "pension surcharge"], ["percent_of_subtotal"], "pct * (energy + fixed)", "exempt", inv=False, notes="Part of electricity tariff (exempt).", conf="verify")
v.chg("regulatory_surcharge", "Regulatory / deficit / regulatory asset surcharge", "charge", "Surcharge approved by commission to recover past revenue gaps (e.g., 8% in Delhi).", ["regulatory surcharge", "deficit surcharge", "regulatory asset charge", "RA surcharge"], ["regulatory surcharge", "deficit", "regulatory asset"], ["percent_of_subtotal"], "pct * (energy + fixed)", "exempt", inv=False, notes=ELEC, conf="verify")
v.chg("tod_peak_surcharge", "ToD peak-hour surcharge", "charge", "Extra % on energy rate during peak hours (≥ 10-20% under Electricity (Rights of Consumers) Amendment Rules 2023).", ["peak hour charge", "ToD surcharge", "TOU peak"], ["peak", "tod", "tou"], ["percent_of_line"], "peak_units * base_rate * surcharge_pct", "exempt", inv=False, notes="ToD mandatory for C&I ≥ 10 kW from 1 Apr 2024 and most others from 1 Apr 2025 (after smart meters).", conf="statutory", basis="f:tod_units", co=["f:tod_zone"])
v.chg("tod_offpeak_rebate", "ToD off-peak / solar-hours rebate", "discount", "Lower rate in off-peak/solar hours (≥ 10-20% lower).", ["off peak rebate", "night rebate", "solar hours rebate", "ToD rebate"], ["off peak", "night", "solar hours"], ["percent_of_line"], "offpeak_units * base_rate * rebate_pct", "exempt", inv=False, conf="statutory", basis="f:tod_units")
v.chg("pf_incentive_penalty", "Power factor incentive / penalty (or kVAh billing)", "adjustment", "Incentive for PF above threshold (e.g., 0.95) and surcharge below (e.g., 0.90) as % of energy charges; states with kVAh billing build PF into units.", ["PF incentive", "PF penalty", "PF surcharge", "power factor rebate", "low PF penalty"], ["power factor", "pf incentive", "pf penalty", "pf surcharge"], ["formula"], "if PF > hi: -energy*inc_pct*(PF-hi)/0.01; if PF < lo: +energy*pen_pct*(lo-PF)/0.01", "exempt", inv=False, conf="regional_practice", basis="f:power_factor")
v.chg("load_factor_voltage_rebate", "Load-factor incentive / HT voltage rebate / bulk rebate", "discount", "Rebates for high load factor or higher supply voltage (e.g., 0.5-3% for 33 kV+).", ["load factor incentive", "voltage rebate", "HT rebate", "bulk consumption rebate"], ["load factor", "voltage rebate", "bulk rebate"], ["percent_of_base"], "energy * rebate_pct", "exempt", inv=False, conf="regional_practice")
v.chg("minimum_charge", "Minimum charges", "charge", "Billed when energy+fixed falls below a category minimum (per kW/connection).", ["minimum charges", "MMC", "monthly minimum"], ["minimum charge", "mmc"], ["minimum_charge"], "max(0, min_charge - (energy+fixed))", "exempt", inv=False, conf="regional_practice")
v.chg("meter_rent", "Meter rent / meter hire", "charge", "Monthly rent for DISCOM-provided meter (₹10-₹200 by type).", ["meter rent", "meter hire", "meter rental", "MR"], ["meter rent", "meter hire"], ["flat"], "flat per month", "own_rate", 18, sac="997319", itc="available", notes=ANC, conf="verify", al={"hi_latn": ["meter kiraya"], "mr_latn": ["meter bhade"]})
v.chg("ancillary_discom_services", "Ancillary DISCOM services (application, testing, name change, shifting, duplicate bill, reconnection)", "charge", "One-off service fees by DISCOM.", ["application fee", "meter testing fee", "name change fee", "load extension", "reconnection charges", "disconnection charges", "duplicate bill"], ["application fee", "testing fee", "name change", "reconnection", "disconnection", "duplicate bill", "load enhancement"], ["flat"], "per schedule of miscellaneous charges", "own_rate", 18, sac="998631", itc="available", notes=ANC, conf="verify")
v.chg("service_connection_charges", "Service connection / development / line charges", "charge", "New connection charges per kW, development charges, line extension (estimated cost).", ["service connection charges", "SCC", "development charges", "line charges", "supervision charges"], ["service connection", "development charge", "line charge"], ["per_unit", "actuals"], "kW * rate | estimate", "exempt", inv=False, notes="Treated as part of supply/distribution (exempt) in many rulings; verify per Circular 34/8/2018.", conf="verify")
v.chg("late_payment_surcharge", "Delayed / late payment surcharge (DPS/LPS)", "charge", "% per month on unpaid amount after due date (1.25-2% per month).", ["late payment surcharge", "LPS", "DPS", "delayed payment charges", "surcharge after due date"], ["late payment", "lps", "dps", "delayed payment", "after due date"], ["percent_of_base", "per_time"], "unpaid * rate * months (or days/30)", "exempt", inv=False, notes="Late payment surcharge forms part of value of the principal supply (sec 15(2)(d)) → follows exempt electricity (Circular 178/10/2022).", conf="statutory", al={"hi_latn": ["vilamb shulk", "surcharge"], "mr_latn": ["vilamb aakar"]}, co=["chg.late_payment_interest"])
v.chg("prompt_payment_rebate", "Prompt / early / digital payment rebate", "discount", "Rebate if paid before rebate date (e.g., 1% within 7 days) or for online/ECS payment (0.25-1%).", ["prompt payment discount", "early payment rebate", "digital payment rebate", "online rebate", "ECS rebate"], ["prompt payment", "rebate", "digital payment", "online payment discount"], ["percent_of_base"], "pct * (energy + fixed) [cap ₹]", "exempt", inv=False, conf="regional_practice")
v.chg("govt_subsidy", "State government subsidy / free units credit", "deduction", "State-funded subsidy shown as credit (e.g., Delhi zero bill up to 200 units, Punjab 300 units/month, Karnataka Gruha Jyothi up to 200 units).", ["subsidy", "govt subsidy", "free units", "Gruha Jyothi", "zero bill", "subsidy amount"], ["subsidy", "free units", "gruha jyothi", "zero bill", "govt share"], ["formula"], "eligible_bill_portion (rules per scheme: full bill if U ≤ limit; else partial/none)", "exempt", inv=False, notes="Subsidy paid by state under sec 65 Electricity Act. Not a discount by DISCOM.", conf="verify", al={"hi_latn": ["anudan", "muft bijli"], "kn_latn": ["gruha jyothi"], "pa_latn": ["muft bijli"]})
v.chg("additional_security_deposit", "Security deposit / additional consumption deposit (ACD)", "deposit", "Deposit ≈ 1-2 months' average bill; reviewed annually and ACD billed.", ["security deposit", "ACD", "additional security deposit", "ASD"], ["security deposit", "acd", "asd"], ["formula"], "avg_monthly_bill * months - deposit_held", "not_applicable", inv=False, conf="regional_practice", basis="f:security_deposit_held", co=["chg.deposit_refundable"])
v.chg("interest_on_sd", "Interest on security deposit (credit)", "adjustment", "Annual interest at bank rate credited to consumer.", ["interest on SD", "interest on deposit", "SD interest"], ["interest on sd", "interest on security deposit"], ["percent_of_base"], "deposit * bank_rate", "not_applicable", inv=False, conf="statutory")
v.chg("arrears_bf", "Arrears / previous balance brought forward", "adjustment", "Unpaid earlier bills with accumulated LPS.", ["arrears", "previous dues", "balance B/F", "outstanding"], ["arrears", "previous", "b/f", "outstanding"], ["manual"], "previous_bill - payments", "not_applicable", inv=False, basis="f:arrears", co=["chg.previous_balance"])
v.chg("net_metering_credit", "Net-metering export credit / banked units", "adjustment", "Exported solar units set off against imports; surplus banked and settled at year-end at APPC/feed-in rate.", ["net metering", "export units", "banked units", "solar credit", "net units"], ["net meter", "export", "banked", "solar"], ["metered", "formula"], "net_units = import - export - banked_bf; if < 0 carry forward; annual surplus * settlement_rate", "exempt", inv=False, notes="Gross metering instead pays feed-in tariff for all generation.", conf="regional_practice", basis="f:export_kwh", co=["f:import_kwh", "f:banked_units"])
v.chg("green_tariff_premium", "Green tariff / green energy premium", "charge", "Optional premium per kWh for 100% renewable supply (Green Energy Open Access Rules 2022).", ["green tariff", "green energy charge", "RE premium"], ["green tariff", "green energy"], ["per_unit"], "units * premium_rate", "exempt", inv=False, conf="verify")
v.chg("open_access_surcharges", "Open access: cross-subsidy surcharge, additional surcharge, transmission/wheeling, banking", "charge", "Charges for consumers buying power via open access.", ["CSS", "cross subsidy surcharge", "additional surcharge", "banking charges", "OA charges"], ["css", "cross subsidy", "additional surcharge", "open access"], ["per_unit"], "OA_units * (css + as + wheeling + transmission)", "exempt", inv=False, conf="regional_practice")
v.chg("prepaid_recharge_smart_meter", "Smart prepaid meter recharge / daily deduction", "advance", "Recharge credited to prepaid meter wallet; daily deduction of fixed + energy + duty; low-balance disconnection.", ["recharge", "prepaid balance", "daily deduction", "smart meter recharge"], ["recharge", "prepaid", "daily deduction", "balance"], ["metered"], "balance_t = balance_{t-1} + recharge - daily(fixed/30 + units*rate + duty)", "exempt", inv=False, notes="RDSS smart prepaid meters; some states give prepaid rebate (e.g., 2-5% — verify).", conf="verify")
v.chg("assessment_theft_bill", "Assessment bill (unauthorised use / theft — sec 126/135)", "charge", "Provisional/final assessment for unauthorised use at 2× tariff (sec 126) or theft (sec 135) with compounding.", ["assessment", "theft bill", "sec 126", "UUE", "pilferage"], ["assessment", "sec 126", "theft", "unauthorised use"], ["formula"], "assessed_units * tariff * 2 (sec 126)", "exempt", inv=False, conf="statutory")
v.chg("submeter_pass_through", "Sub-meter electricity recovery (mall / society / landlord)", "reimbursement", "Landlord/RWA/mall recovers electricity from tenants at actual DISCOM rates by sub-meter (EB) and DG power at cost.", ["electricity charges", "EB charges", "sub meter", "DG charges", "power backup", "common area electricity"], ["eb charges", "sub meter", "dg units", "power backup", "electricity recovery"], ["metered", "actuals"], "submeter_units * effective DISCOM rate (+ DG units * DG cost/unit)", "exempt", inv=False, notes="CBIC Circular 206/18/2023-GST: electricity charged at actuals by landlord/RWA as pure agent is not part of rent/maintenance value. Mark-up or bundling with rent → taxable with rent (verify). DG power: verify.", conf="verify", basis="f:submeter_units")

# ------ water / gas ------
v.chg("water_charge", "Water charge (municipal / water board)", "base_value", "Per kL slabs (domestic/non-domestic) or flat by ferrule size where unmetered.", ["water charges", "water tax", "water bill", "consumption charges"], ["water charge", "kl", "water tax", "water supply"], ["tiered", "flat"], "Σ slab_kL * rate | flat(connection_size)", "exempt", inv=False, notes="Water (non-packaged) exempt goods; water supply by local authority is a 243W function — exempt.", conf="statutory", al={"hi_latn": ["pani ka bill", "jal kar"], "mr_latn": ["pani patti"], "ta_latn": ["kudineer vari"], "kn_latn": ["neeru shulka"]}, basis="f:water_kl")
v.chg("sewerage_charge", "Sewerage / drainage charge", "charge", "Usually % of water charge (e.g., 60%).", ["sewerage", "sewer charge", "drainage cess", "UGD charges"], ["sewerage", "sewer", "drainage", "ugd"], ["percent_of_base"], "water_charge * pct", "exempt", inv=False, notes="Local-authority function — exempt.", conf="statutory")
v.chg("water_meter_rent", "Water meter rent / service charge", "charge", "Monthly meter rent/service charge by water board.", ["meter rent", "service charge", "meter charges"], ["meter rent", "service charge"], ["flat"], "flat", "exempt", inv=False, notes="By local authority — exempt; private operator may be taxable (verify).", conf="verify")
v.chg("water_tanker_trip", "Water tanker per trip", "base_value", "Private/municipal tanker by capacity and distance; nano operators cash.", ["tanker", "water tanker", "trip", "load"], ["tanker", "trip", "6000 l", "12000 l"], ["per_trip"], "trips * rate(capacity, distance)", "exempt", inv=False, notes="Water itself exempt; transport by tanker treated as part of composite supply of water (verify). Several cities cap tanker prices.", conf="verify", basis="f:trip_count", al={"hi_latn": ["tanker", "pani ki gaadi"], "kn_latn": ["tanker neeru"], "ta_latn": ["lorry thanni"]}, scales=["scale.nano", "scale.micro"])
v.chg("png_gas_charge", "PNG gas consumption charge (per SCM)", "base_value", "Domestic/commercial PNG per SCM with slabs; VAT on gas.", ["gas charges", "PNG charges", "consumption charges", "SCM"], ["png", "scm", "gas charges"], ["metered", "tiered"], "SCM * rate_per_SCM (+ VAT)", "outside_scope", inv=False, notes="Natural gas is outside GST; state VAT applies (rates vary — verify).", conf="statutory", basis="f:gas_scm", co=["tax.vat.state_petroleum"])
v.chg("png_ancillary", "PNG meter rent / minimum charges / connection / late fee", "charge", "Non-gas charges on PNG bill.", ["meter rent", "minimum charges", "connection charges", "late payment charges", "reconnection"], ["meter rent", "minimum charge", "connection", "late payment"], ["flat"], "flat", "own_rate", 18, sac="9969", itc="available", notes="Treated as separate taxable services by CGD companies (18%) — verify; late fee may follow principal (outside GST).", conf="verify")
v.chg("png_security_deposit", "PNG security deposit", "deposit", "Refundable deposit at connection (₹5,000-6,000 or EMI option).", ["security deposit", "refundable deposit"], ["security deposit", "refundable"], ["flat"], "flat", "not_applicable", inv=False, conf="common_practice")

# ------ telecom / broadband / DTH ------
v.chg("plan_rental", "Plan monthly rental / recurring charge", "base_value", "Postpaid/broadband plan rental incl. bundled minutes, data, OTT.", ["monthly rental", "plan charges", "recurring charges", "MRC", "rental"], ["rental", "plan charge", "monthly charges", "recurring"], ["per_time"], "plan_rental * months (pro-rata for part cycle)", "own_rate", 18, sac="998413", itc="available", conf="statutory", al={"hi_latn": ["kiraya", "plan"]})
v.chg("usage_overage", "Usage beyond plan (calls, SMS, data)", "base_value", "Charges beyond bundled allowance.", ["usage charges", "excess usage", "data overage", "call charges", "SMS charges"], ["usage", "overage", "excess data", "per mb", "per minute"], ["metered", "per_unit"], "excess_units * rate", "own_rate", 18, sac="998413", itc="available", conf="statutory", basis="f:data_used_gb")
v.chg("roaming_international", "International roaming / ISD", "base_value", "IR packs and pay-as-you-go roaming, ISD calls.", ["international roaming", "IR pack", "ISD", "roaming charges"], ["roaming", "ir pack", "isd"], ["flat", "metered"], "pack price | usage * rate", "own_rate", 18, sac="998413", itc="available", notes="Place of supply: postpaid — billing address in India (s.12(11)); so GST applies though used abroad.", conf="statutory", basis="f:roaming_country")
v.chg("vas_subscription", "Value-added services / OTT add-ons", "base_value", "Caller tunes, OTT bundles, content subscriptions.", ["VAS", "caller tune", "hello tune", "OTT", "subscription"], ["vas", "caller tune", "ott", "subscription"], ["flat"], "per pack", "own_rate", 18, sac="998439", itc="available", conf="common_practice")
v.chg("telecom_one_time", "One-time telecom charges (SIM replacement, installation, activation, plan change)", "charge", "SIM swap, broadband installation, activation, port-in fees.", ["SIM replacement", "installation charges", "activation", "one time charges", "OTC"], ["sim", "installation", "activation", "one time"], ["flat"], "flat", "own_rate", 18, sac="998413", itc="available")
v.chg("router_ont", "Router / ONT rental or refundable deposit", "charge", "CPE rental monthly or deposit; device sale taxable 18% goods.", ["router rent", "ONT", "CPE", "modem deposit", "router deposit"], ["router", "ont", "modem", "cpe"], ["flat", "per_time"], "rent/month | deposit", "own_rate", 18, sac="997315", itc="available", notes="Deposit refundable — not consideration until forfeited.", conf="common_practice")
v.chg("static_ip_addon", "Static IP / speed booster add-on", "charge", "Broadband add-ons.", ["static IP", "speed booster", "add on pack"], ["static ip", "booster", "add-on"], ["flat"], "flat per month", "own_rate", 18, sac="998422", itc="available")
v.chg("telecom_late_fee", "Late payment fee (telecom)", "charge", "Flat late fee ₹100-₹500 by outstanding slab.", ["late fee", "late payment charges", "LPC"], ["late fee", "late payment"], ["slab"], "slab(outstanding)", "follows_principal", 18, sac="998413", itc="available", notes="Part of value of the taxable telecom supply (sec 15(2)(d)).", conf="statutory")
v.chg("device_emi_bundle", "Device EMI / bundled handset instalment", "base_value", "Handset sold with plan on monthly instalments.", ["device EMI", "handset instalment", "device plan"], ["device emi", "handset"], ["per_time"], "device_price / months", "own_rate", 18, sac="8517", itc="available", notes="Mobile phones 18%.", conf="common_practice")
v.chg("ncf", "Network capacity fee (NCF) — DTH/cable", "base_value", "Distribution platform fee for carriage of channels per TRAI NTO (cap on NCF for first 200 SD channels, extra per 25 channels; caps modified by later amendments — verify).", ["NCF", "network capacity fee", "base pack fee"], ["ncf", "network capacity"], ["slab"], "ncf_cap(channel_count_sd)", "own_rate", 18, sac="998466", itc="available", notes="TRAI New Regulatory Framework 2.0; 2024 amendments forbore NCF ceiling? — verify.", conf="verify", basis="f:channel_count_sd")
v.chg("channel_pack", "Channel bouquet / à-la-carte channels (MRP)", "base_value", "Broadcaster bouquets and à-la-carte at broadcaster MRP; DPO bouquets.", ["bouquet", "a-la-carte", "channel pack", "add-on channels", "broadcaster pack"], ["bouquet", "a-la-carte", "channel pack", "pack"], ["flat"], "Σ MRP(packs)", "own_rate", 18, sac="998466", itc="available", conf="statutory", basis="f:channel_pack")
v.chg("stb_charges", "Set-top box / installation / VC charges", "charge", "STB sale or rental, installation, relocation.", ["STB", "set top box", "installation", "relocation"], ["stb", "set top box", "installation"], ["flat"], "flat", "own_rate", 18, sac="8528", itc="available", conf="common_practice")
v.chg("lco_share", "LCO share / collection commission", "base_value", "Local cable operator's share of NCF/DPO revenue (e.g., TRAI-default split of NCF between LCO and DPO — verify).", ["LCO share", "LCO commission", "operator share"], ["lco share", "operator commission"], ["percent_of_base"], "ncf * lco_pct + pack_commission", "own_rate", 18, sac="998466", itc="available", notes="LCO is DPO's partner; nano LCOs below ₹20 L are unregistered.", conf="verify", roles=["role.commission_agent"], scales=["scale.nano", "scale.micro"])
v.chg("recharge_commission", "Prepaid recharge commission / margin (retailer)", "base_value", "Retailer/distributor margin on prepaid recharges or vouchers (2-4%).", ["recharge commission", "retailer margin", "distributor margin", "e-top-up commission"], ["recharge", "commission", "margin", "e-top up"], ["percent_of_base"], "recharge_value * margin_pct", "own_rate", 18, sac="998413", itc="available", notes="Principal-to-principal distributors: discount is not a separate consideration (CBIC clarification — verify). Agent model: commission taxable 18%.", conf="verify", roles=["role.retailer", "role.distributor"], scales=["scale.nano", "scale.micro"], al={"hi_latn": ["recharge commission", "balance dalna"]})
v.chg("telecom_security_deposit", "Postpaid security deposit / credit-limit deposit", "deposit", "Refundable deposit for postpaid/IR activation.", ["security deposit", "credit limit deposit"], ["security deposit", "deposit"], ["flat"], "flat", "not_applicable", inv=False, conf="common_practice")
v.chg("license_fee_recovery_informational", "Licence fee / spectrum charges (embedded, informational)", "informational", "Telcos pay AGR licence fee (8%) and SUC to DoT — embedded in tariffs, not shown to retail customer.", ["licence fee", "AGR", "SUC"], ["licence fee", "agr"], ["percent_of_base"], "AGR * 8%", "not_applicable", inv=False, notes="DoT pays GST under RCM on licence fee/spectrum (services by govt to business) — verify.", conf="verify")

data = {
    "id": "vert.utilities_electricity_water_telecom",
    "name": "Utilities — electricity, water, piped gas, telecom, broadband, DTH/cable",
    "sector": "services",
    "summary": "Metered and subscription utilities. Electricity bills (DISCOMs) stack tariff-category slab energy charges (telescopic), fixed/demand charges per kW/kVA, fuel & power purchase adjustment (FAC/FPPCA/PPAC by state), ToD surcharges/rebates, PF incentives/penalties, meter rent, electricity duty and local cesses, LPS, rebates, state subsidies (free units), arrears, net-metering credits — electricity is exempt from GST (Notification 2/2017-CT(R)) and taxed by state duty; ancillary DISCOM services are contested (Circular 34/8/2018 vs Gujarat HC). Municipal water and sewerage are exempt; piped natural gas is outside GST (state VAT) while meter rent/other charges carry 18%. Telecom, broadband, DTH/cable are 18% with place of supply = billing address (postpaid). Nano players: local cable operators, water tankers, recharge shops.",
    "subsegments": [
        {"id": "vert.utilities_electricity_water_telecom.discom_lt", "name": "DISCOM LT bills (domestic, commercial, agri, small industry)", "notes": "State DISCOMs and private (Tata Power, Adani, BSES, Torrent, CESC).", "billing_specifics": ["Monthly/bi-monthly meter reading", "Slab energy charges telescopic", "Fixed charge per kW or per connection", "FAC/FPPCA per unit", "Electricity duty % or paise/unit", "Subsidy credit & free units", "Prompt payment/digital rebate", "Spot billing (handheld) in rural"]},
        {"id": "vert.utilities_electricity_water_telecom.discom_ht", "name": "DISCOM HT / EHT bills (industrial, commercial, bulk)", "notes": "11 kV and above.", "billing_specifics": ["Contract demand & billing demand (min % of CD)", "Demand charge ₹/kVA", "ToD zone energy (peak/normal/off-peak)", "kVAh billing or PF incentive/penalty", "Voltage rebate, load factor incentive", "Excess demand penalty", "Open access charges (CSS, AS)"]},
        {"id": "vert.utilities_electricity_water_telecom.smart_prepaid", "name": "Smart prepaid meters (RDSS)", "notes": "", "billing_specifics": ["Recharge receipts", "Daily deduction statement", "Prepaid rebate", "Monthly statement instead of bill"]},
        {"id": "vert.utilities_electricity_water_telecom.rooftop_net_metering", "name": "Rooftop solar net/gross metering consumers", "notes": "PM Surya Ghar consumers.", "billing_specifics": ["Import/export registers", "Banked units carried forward", "Annual settlement at APPC/feed-in"]},
        {"id": "vert.utilities_electricity_water_telecom.submetering", "name": "Sub-metering in malls, societies, PGs, IT parks", "notes": "Landlord/RWA/maintenance agency recovering EB & DG power.", "billing_specifics": ["Sub-meter readings", "EB at actual DISCOM rate as pure agent (no GST)", "DG power per unit at cost (verify GST)", "Bundled in CAM charges if not separately at actuals → taxable"]},
        {"id": "vert.utilities_electricity_water_telecom.water_sewerage", "name": "Municipal water & sewerage", "notes": "Water boards (BWSSB, DJB, MCGM, CMWSSB).", "billing_specifics": ["Per kL slabs or flat by ferrule size", "Sewerage % of water charge", "Exempt (local authority function)"]},
        {"id": "vert.utilities_electricity_water_telecom.water_tanker", "name": "Water tankers (private/municipal)", "notes": "", "billing_specifics": ["Per trip by capacity/distance", "Cash, no bill (nano)", "City price caps in some places"]},
        {"id": "vert.utilities_electricity_water_telecom.piped_gas", "name": "Piped natural gas (PNG) — city gas distribution", "notes": "IGL, MGL, Gujarat Gas, Adani Total Gas etc.", "billing_specifics": ["SCM consumption, bi-monthly", "VAT on gas (outside GST)", "18% GST on meter rent / non-gas charges (verify)", "Security deposit"]},
        {"id": "vert.utilities_electricity_water_telecom.mobile_telecom", "name": "Mobile postpaid / prepaid", "notes": "Jio, Airtel, Vi, BSNL.", "billing_specifics": ["Postpaid monthly bill with rental, usage, add-ons", "18% GST, POS = billing address", "Prepaid: GST in recharge MRP (POS = recharge location)", "Itemised usage annexure"]},
        {"id": "vert.utilities_electricity_water_telecom.broadband_isp", "name": "Broadband / ISP / leased lines", "notes": "FTTH, cable broadband, local ISPs.", "billing_specifics": ["Monthly/6-/12-month plans in advance", "Installation, router/ONT", "Static IP", "Local ISPs often cash/UPI"]},
        {"id": "vert.utilities_electricity_water_telecom.dth_cable", "name": "DTH & cable TV (DPOs, MSOs, LCOs)", "notes": "Tata Play, Airtel DTH, Dish TV, Hathway, Den; DD Free Dish (free).", "billing_specifics": ["NCF + bouquets/à-la-carte at MRP + 18% GST (TRAI NTO)", "DPO invoices subscriber; LCO collects", "LCO commission/share"]},
        {"id": "vert.utilities_electricity_water_telecom.recharge_retail", "name": "Recharge & bill-payment retailers / BBPS agents", "notes": "Kirana shops, mobile shops.", "billing_specifics": ["Margin/commission on recharges", "BBPS convenience fee", "Nano, often unregistered"]}
    ],
    "typical_roles": ["role.service_provider", "role.distributor", "role.retailer", "role.commission_agent", "role.landlord", "role.aggregator"],
    "typical_channels": ["chan.subscription", "chan.walk_in_counter", "chan.d2c_website", "chan.door_to_door", "chan.dealer_network", "chan.b2b_credit", "chan.institutional"],
    "hsn_sac": [
        {"code": "2716", "description": "Electrical energy", "gst_rate_pct": 0, "notes": "Exempt; state electricity duty", "confidence": "statutory"},
        {"code": "996912", "description": "Electricity distribution services", "gst_rate_pct": 0, "notes": "Exempt (entry 25, Notification 12/2017-CT(R))", "confidence": "statutory"},
        {"code": "2201", "description": "Water (non-packaged, non-mineral)", "gst_rate_pct": 0, "notes": "Exempt", "confidence": "statutory"},
        {"code": "994411", "description": "Sewerage and sewage treatment", "gst_rate_pct": 0, "notes": "Exempt when by local authority; private STP O&M 18% (verify)", "confidence": "verify"},
        {"code": "2711", "description": "Natural gas (PNG)", "gst_rate_pct": 0, "notes": "Outside GST; state VAT", "confidence": "statutory"},
        {"code": "998413", "description": "Mobile telecommunications services", "gst_rate_pct": 18, "notes": "", "confidence": "statutory"},
        {"code": "998412", "description": "Fixed telephony", "gst_rate_pct": 18, "notes": "", "confidence": "statutory"},
        {"code": "998422", "description": "Internet access services (broadband)", "gst_rate_pct": 18, "notes": "", "confidence": "common_practice"},
        {"code": "998466", "description": "Home programme distribution services (DTH/cable)", "gst_rate_pct": 18, "notes": "Verify 6-digit", "confidence": "verify"},
        {"code": "998439", "description": "Other online content / VAS", "gst_rate_pct": 18, "notes": "", "confidence": "verify"},
        {"code": "998631", "description": "Support services to electricity distribution (ancillary)", "gst_rate_pct": 18, "notes": "Contested — verify", "confidence": "verify"},
        {"code": "997319", "description": "Leasing/rental of other goods (meters)", "gst_rate_pct": 18, "notes": "verify", "confidence": "verify"}
    ],
    "billing_models": ["bm.metered_usage", "bm.tariff_slab", "bm.subscription", "bm.prepaid_recharge", "bm.per_trip", "bm.commission", "bm.contract_rate"],
    "uses_universal_charges": ["chg.late_payment_interest", "chg.previous_balance", "chg.deposit_refundable", "chg.convenience_fee", "chg.cash_discount", "chg.round_off", "chg.cgst", "chg.sgst", "chg.igst", "chg.utgst", "chg.reimbursement_pure_agent", "chg.tds_income_tax", "chg.gst_tds", "chg.surcharge"],
    "computation_order": [
        {"step": 1, "name": "Units", "formula": "units = (current_reading - previous_reading) * MF; if meter faulty/locked: average of last N months (provisional) with later adjustment", "output": "units_kwh"},
        {"step": 2, "name": "Energy charge (telescopic slabs)", "formula": "EC = Σ_i rate_i * clamp(U - lo_i, 0, hi_i - lo_i)  (non-telescopic states: U * rate(slab(U))); bi-monthly bills double slab widths", "output": "energy_charge"},
        {"step": 3, "name": "ToD adjustment", "formula": "EC_tod = Σ_zone units_zone * base_rate * (1 + adj_zone) where adj_peak ≥ +10-20%, adj_offpeak ≤ -10-20%", "output": "energy_charge_tod"},
        {"step": 4, "name": "Fixed / demand charge", "formula": "LT: SL_kW * FC_rate (or flat); HT: BD = max(RMD, min_pct*CD); DC = BD * rate_kVA; excess = max(0, RMD - CD*tol) * rate * k", "output": "fixed_or_demand"},
        {"step": 5, "name": "Wheeling / FAC / regulatory surcharge / PTS", "formula": "wheeling = U*w; FAC = U*fac (or % of EC+FC); reg_surcharge = pct*(EC+FC); PTS = pct*(EC+FC)", "output": "tariff_adders"},
        {"step": 6, "name": "PF incentive/penalty, rebates", "formula": "per state formula on EC; voltage/load-factor rebates", "output": "pf_adj"},
        {"step": 7, "name": "Minimum charge check", "formula": "if EC+FC < MMC then add (MMC - (EC+FC))", "output": "mmc_topup"},
        {"step": 8, "name": "Meter rent & misc", "formula": "meter_rent + ancillary (GST 18% if taxable — verify)", "output": "misc"},
        {"step": 9, "name": "Electricity duty & cesses", "formula": "ED = ed_pct * (EC + FC + FAC [+ wheeling]) or ed_paise * U; TOSE = U*tose; municipal cess per state", "output": "duty"},
        {"step": 10, "name": "Current bill", "formula": "EC_tod + fixed_or_demand + tariff_adders + pf_adj + mmc_topup + misc + duty", "output": "current_bill"},
        {"step": 11, "name": "Subsidy / free units", "formula": "scheme rule (e.g., Delhi: U ≤ 200 → subsidy = current_bill; Punjab: U ≤ 300/month → zero; Karnataka: U ≤ eligible (avg+10%, ≤200) → zero)", "output": "subsidy"},
        {"step": 12, "name": "Net metering", "formula": "net = import - export - banked_bf; if net < 0 → bank; bill on max(net,0)", "output": "billed_units_net"},
        {"step": 13, "name": "Arrears, LPS, deposits, interest on SD", "formula": "+ arrears + LPS(rate*arrears*months) + ACD - interest_on_SD", "output": "net_payable"},
        {"step": 14, "name": "Rebates & rounding", "formula": "prompt/digital rebate if paid by rebate date; round to rupee (some round to ₹10)", "output": "amount_payable"},
        {"step": 15, "name": "Telecom / DTH", "formula": "rental (pro-rata) + usage + add-ons + one-time - discounts → GST 18% (CGST/SGST if billing address in supplier's registered state, else IGST)", "output": "telecom_total"}
    ],
    "documents": [
        {"doc": "doc.utility_bill", "when": "electricity/water/gas/telecom periodic bill", "mandatory": True},
        {"doc": "doc.tax_invoice", "when": "telecom/broadband/DTH bills (doubles as tax invoice); taxable ancillary DISCOM/CGD services", "mandatory": True},
        {"doc": "doc.bill_of_supply", "when": "exempt electricity/water if issued by registered supplier", "mandatory": False},
        {"doc": "doc.receipt_voucher", "when": "prepaid recharge / advance rentals", "mandatory": False},
        {"doc": "doc.cash_receipt", "when": "LCO cash collection, tanker", "mandatory": False},
        {"doc": "doc.statement_of_account", "when": "prepaid smart meter monthly statement; telecom account statement", "mandatory": False},
        {"doc": "doc.rent_invoice", "when": "landlord bills rent separately from sub-meter electricity", "mandatory": False},
        {"doc": "doc.credit_note", "when": "billing corrections, outage credits", "mandatory": False},
        {"doc": "doc.debit_note", "when": "supplementary/assessment bills (telecom)", "mandatory": False}
    ],
    "taxes": [
        {"tax": "tax.state.electricity_duty", "when": "every electricity bill (category-wise rates, exemptions for agri/govt in some states)", "notes": "Base: energy (+fixed, FAC) — state Acts"},
        {"tax": "tax.vat.state_petroleum", "when": "PNG/natural gas", "notes": "Natural gas outside GST — state VAT"},
        {"tax": "tax.state.water_cess", "when": "state water cess on bulk/industrial water", "notes": "verify state levies"},
        {"tax": "tax.gst.cgst", "when": "telecom/DTH/broadband intra-state; taxable ancillary", "notes": "18%"},
        {"tax": "tax.gst.sgst", "when": "intra-state", "notes": ""},
        {"tax": "tax.gst.igst", "when": "billing address in another state", "notes": "IGST s.12(11)"},
        {"tax": "tax.gst.utgst", "when": "UTs without legislature", "notes": ""},
        {"tax": "tax.gst.tds_sec51", "when": "govt departments paying taxable telecom/ancillary bills > ₹2.5 L contract (rare)", "notes": ""},
        {"tax": "tax.it.tds", "when": "B2B: no TDS on electricity purchase; telecom bills — generally no TDS (not 194C/194J — verify); sub-meter recovery none", "notes": "verify"}
    ],
    "compliance": [
        {"id": "comp.utilities_electricity_water_telecom.supply_code", "name": "State Electricity Supply Code & tariff orders", "applies_when": "all DISCOM billing", "detail": "Tariff orders by SERC (annual/MYT) fix slabs, fixed/demand charges, ToD, rebates; Supply Code governs billing, LPS, deposits, disconnection notice (15 days).", "confidence": "statutory"},
        {"id": "comp.utilities_electricity_water_telecom.consumer_rights_rules", "name": "Electricity (Rights of Consumers) Rules 2020 & amendments (2023 ToD)", "applies_when": "all consumers", "detail": "Timelines for connections, billing accuracy, compensation; ToD tariff for C&I ≥ 10 kW from 1 Apr 2024 and others from 1 Apr 2025; smart meter billing.", "confidence": "statutory"},
        {"id": "comp.utilities_electricity_water_telecom.fppas_rules", "name": "Automatic FPPAS pass-through (Electricity (Amendment) Rules 2022)", "applies_when": "monthly fuel/power purchase cost variation", "detail": "Formula-based monthly pass-through by DISCOM without fresh SERC order (within limits).", "confidence": "statutory"},
        {"id": "comp.utilities_electricity_water_telecom.trai_nto", "name": "TRAI tariff order for broadcasting & cable (NTO 2.0 and amendments)", "applies_when": "DTH/cable", "detail": "NCF, channel MRPs, bouquet rules, consumer choice; amendments 2022/2024 — verify current NCF regime.", "confidence": "verify"},
        {"id": "comp.utilities_electricity_water_telecom.telecom_billing_regs", "name": "TRAI telecom consumer protection & billing regulations", "applies_when": "telecom/broadband", "detail": "Itemised bills on request, billing complaints, tariff publication.", "confidence": "statutory"},
        {"id": "comp.utilities_electricity_water_telecom.pure_agent_electricity", "name": "Landlord/RWA electricity recovery (Circular 206/18/2023)", "applies_when": "sub-metering", "detail": "At actuals as pure agent → not part of rent/maintenance value; otherwise taxable with principal.", "confidence": "verify"},
        {"id": "comp.utilities_electricity_water_telecom.net_metering_regs", "name": "SERC net-metering / GEOA regulations", "applies_when": "rooftop solar", "detail": "Capacity limits, banking, settlement rate; Electricity (Rights of Consumers) Amendment for prosumers.", "confidence": "regional_practice"}
    ],
    "scale_variations": {
        "scale.nano": "Local cable operator (₹250-400/month cash, register/diary), water tanker (₹800-2,000/trip cash), recharge shop (2-4% margin), PG owner recovering electricity ₹8-12/unit from sub-meters (often marked-up — taxable/rent issue).",
        "scale.micro": "Small ISP/LCO with GST registration, housing society billing members electricity/water at actuals, small CGD franchisee.",
        "scale.small": "Mall/IT-park maintenance agencies with sub-meter billing software, regional ISPs, MSOs.",
        "scale.medium": "Municipal water boards, private DISCOM franchisees (input-based franchise), regional cable networks.",
        "scale.large": "State DISCOMs (millions of consumers, spot billing, smart metering), CGD companies, national DTH operators.",
        "scale.enterprise_listed": "Listed private DISCOMs (Tata Power, Adani Electricity, Torrent, CESC), listed telcos and CGD companies: e-invoicing for B2B telecom, IGST across states, Ind AS revenue.",
        "scale.government": "State DISCOMs and municipal corporations are government/PSU: subsidy accounting with state, electricity duty collection on behalf of state, BSNL/MTNL; government departments as consumers pay via treasury."
    },
    "role_variations": {
        "role.service_provider": "DISCOM/telco/ISP/CGD company billing consumers.",
        "role.distributor": "Recharge distributor; DTH distributor.",
        "role.retailer": "Recharge/bill-payment counter earning margin.",
        "role.commission_agent": "LCO collecting for DPO; BBPS agent.",
        "role.landlord": "Recovers electricity/water by sub-meter (pure agent if at actuals).",
        "role.aggregator": "Bill-payment apps charging convenience/platform fee (18%)."
    },
    "state_variations": [
        {"state": "state.MH", "detail": "MSEDCL / BEST / Tata Power / Adani (Mumbai): bill shows fixed charge, energy charge (telescopic slabs), wheeling charge per unit, FAC, electricity duty (residential ~16%, commercial higher — verify), Tax on Sale of Electricity (TOSE), prompt payment discount 1% within 7 days, digital payment rebate; Mukhyamantri Baliraja free agri power up to 7.5 HP (2024 — verify).", "terms": ["vij bill", "FAC", "TOSE", "vij aakar"], "confidence": "verify"},
        {"state": "state.DL", "detail": "BSES Rajdhani/Yamuna, Tata Power-DDL, NDMC: slabs 0-200/201-400/401-800/801-1200/>1200; fixed charge per kW; PPAC %; electricity tax 5% (MCD); pension trust surcharge ~3.8%; 8% regulatory surcharge (verify); zero bill up to 200 units, 50% subsidy 201-400 units capped ₹800 (domestic) — verify continuation.", "terms": ["PPAC", "pension trust surcharge", "zero bill"], "confidence": "verify"},
        {"state": "state.PB", "detail": "PSPCL: 300 units/month free for domestic (600 per bi-monthly bill) since Jul 2022; ED ~15%, IDF ~5%, municipal tax ~2% on energy (verify).", "terms": ["muft bijli"], "confidence": "verify"},
        {"state": "state.KA", "detail": "BESCOM/HESCOM/MESCOM/GESCOM/CESC: Gruha Jyothi free up to 200 units (eligible = avg consumption + 10%) since Aug 2023; electricity tax ~9% (domestic) — verify; FAC per unit.", "terms": ["Gruha Jyothi", "vidyut shulka"], "confidence": "verify"},
        {"state": "state.TS", "detail": "TGSPDCL/TGNPDCL: Gruha Jyothi 200 units free (domestic, from Mar 2024); ED ~6 paise/unit; customer charges per month; billing cycle monthly (verify).", "terms": ["Gruha Jyothi"], "confidence": "verify"},
        {"state": "state.TN", "detail": "TNPDCL (ex-TANGEDCO): bi-monthly domestic billing; first 100 units free (bi-monthly); telescopic slabs that change once consumption crosses 500 units (verify); electricity tax on commercial/industrial ~5%; HT industrial demand charge per kVA with peak-hour surcharge.", "terms": ["minsara kattanam", "mega unit"], "confidence": "verify"},
        {"state": "state.RJ", "detail": "JVVNL/AVVNL/JdVVNL: CM free electricity 100 units (domestic) — verify; ED ~40 paise/unit domestic, urban cess ~15 paise/unit, water conservation cess (verify); fuel surcharge per unit.", "terms": ["fuel surcharge", "urban cess"], "confidence": "verify"},
        {"state": "state.UP", "detail": "UPPCL (PVVNL, MVVNL, DVVNL, PuVVNL, KESCO): ED 5% domestic/7.5% commercial (verify); fixed charge per kW; FPPAS; large smart prepaid rollout with 2% prepaid rebate (verify).", "terms": ["bijli bill", "FPPAS"], "confidence": "verify"},
        {"state": "state.GJ", "detail": "UGVCL/DGVCL/MGVCL/PGVCL + Torrent Power (Ahmedabad/Surat): FPPPA per unit; ED ~15% residential urban? (verify) on energy+fixed; Surya Gujarat rooftop net metering.", "terms": ["FPPPA"], "confidence": "verify"},
        {"state": "state.WB", "detail": "CESC (Kolkata) / WBSEDCL: quarterly or monthly billing; ED as % of energy charges (verify); no state-wide free-units scheme known (verify); rebate for timely payment.", "terms": ["bidyut mashul"], "confidence": "verify"},
        {"state": "state.KL", "detail": "KSEB: bi-monthly billing; telescopic up to 250 units/month then non-telescopic (verify); electricity duty 10% (verify); fuel surcharge per unit; meter rent.", "terms": ["vaidyuthi charge"], "confidence": "verify"},
        {"state": "state.MP", "detail": "MP DISCOMs: Atal Griha Jyoti — up to 100 units for ₹100 for ≤150 units consumption (verify); ED % by category; agriculture flat rate.", "terms": ["Atal Griha Jyoti"], "confidence": "verify"},
        {"state": "state.BR", "detail": "NBPDCL/SBPDCL: 125 units free for domestic from Aug 2025 (verify); smart prepaid meters statewide.", "terms": ["smart meter recharge"], "confidence": "verify"},
        {"state": "state.JH", "detail": "JBVNL: 200 units free domestic (Mukhyamantri Muft Bijli, 2024 — verify).", "terms": [], "confidence": "verify"},
        {"state": "state.HP", "detail": "HPSEBL: 125 units free (2022) later restricted to one connection per family / low consumers (verify).", "terms": [], "confidence": "verify"},
        {"state": "state.HR", "detail": "UHBVN/DHBVN: ED ~10 paise/unit, municipal tax ~2% (verify); FSA per unit.", "terms": ["FSA"], "confidence": "verify"},
        {"state": "state.AP", "detail": "APSPDCL/APEPDCL/APCPDCL: customer charges, ED ~6 paise/unit, true-up/FPPCA charges (verify).", "terms": ["true-up charges", "FPPCA"], "confidence": "verify"},
        {"state": "state.GA", "detail": "Goa Electricity Department (government dept, not a company): low tariffs; bills by department.", "terms": [], "confidence": "regional_practice"}
    ],
    "regional_terms": [
        {"term": "bijli bill", "lang": "hi_latn", "means": "c:energy_charge"},
        {"term": "vij bill / vij aakar", "lang": "mr_latn", "means": "c:energy_charge"},
        {"term": "minsara kattanam", "lang": "ta_latn", "means": "c:energy_charge"},
        {"term": "sthir aakar", "lang": "mr_latn", "means": "c:fixed_charge"},
        {"term": "bakaya", "lang": "hi_latn", "means": "f:arrears"},
        {"term": "thakbaki", "lang": "mr_latn", "means": "f:arrears"},
        {"term": "muft bijli", "lang": "hi_latn", "means": "c:govt_subsidy"},
        {"term": "Gruha Jyothi", "lang": "kn_latn", "means": "c:govt_subsidy"},
        {"term": "meter kiraya", "lang": "hi_latn", "means": "c:meter_rent"},
        {"term": "pani patti", "lang": "mr_latn", "means": "c:water_charge"},
        {"term": "lorry thanni", "lang": "ta_latn", "means": "c:water_tanker_trip"},
        {"term": "cable wala", "lang": "hi_latn", "means": "c:lco_share"},
        {"term": "balance dalna", "lang": "hi_latn", "means": "c:recharge_commission"}
    ],
    "detection_signals": {
        "strong": ["consumer no + meter no + units", "previous reading / present reading", "sanctioned load kW", "contract demand kVA", "FAC / FPPCA / PPAC", "electricity duty", "tariff category LT/HT", "NCF", "postpaid bill", "SCM", "ToD"],
        "medium": ["arrears", "due date", "meter rent", "prompt payment rebate", "subsidy", "data usage", "rental", "bill cycle"],
        "weak": ["units", "consumption", "charges"],
        "hsn_prefixes": ["2716", "9969", "996912", "9984", "998413", "998422", "998466", "2711", "2201"],
        "units": ["unit.kwh", "unit.kw", "unit.kva", "unit.scm", "unit.kilolitre", "unit.month", "unit.trip", "unit.litre"],
        "negative": ["solar panel sale invoice (see solar vertical)", "electrical goods HSN 85", "diesel litres at pump (see petroleum)", "per kg", "room night"]
    },
    "validation_rules": [
        {"id": "rule.utilities_electricity_water_telecom.units_from_reading", "check": "units = (CR - PR) * MF (±1 kWh) unless bill_basis ≠ actual", "severity": "error"},
        {"id": "rule.utilities_electricity_water_telecom.slab_sum", "check": "Σ slab units = total units; Σ slab amounts = energy charge (±₹1)", "severity": "error"},
        {"id": "rule.utilities_electricity_water_telecom.tod_sum", "check": "Σ ToD zone units = total units (±1)", "severity": "error"},
        {"id": "rule.utilities_electricity_water_telecom.billing_demand", "check": "billing demand ≥ min_pct × contract demand and ≥ recorded MD (where rule applies)", "severity": "warn"},
        {"id": "rule.utilities_electricity_water_telecom.no_gst_on_energy", "check": "no GST on energy/fixed/demand/FAC/duty lines", "severity": "error"},
        {"id": "rule.utilities_electricity_water_telecom.ed_base", "check": "electricity duty = state rate × defined base (±₹1)", "severity": "warn"},
        {"id": "rule.utilities_electricity_water_telecom.pf_range", "check": "0 < PF ≤ 1; kVAh ≥ kWh", "severity": "error"},
        {"id": "rule.utilities_electricity_water_telecom.telecom_gst", "check": "telecom/DTH taxable lines × 18% = GST (±₹1); IGST if billing state ≠ supplier state", "severity": "error"},
        {"id": "rule.utilities_electricity_water_telecom.png_no_gst_on_gas", "check": "PNG gas value carries VAT not GST", "severity": "error"},
        {"id": "rule.utilities_electricity_water_telecom.submeter_rate", "check": "sub-meter rate ≤ effective DISCOM rate for pure-agent treatment; higher ⇒ taxable/flag", "severity": "warn"},
        {"id": "rule.utilities_electricity_water_telecom.payable_math", "check": "current bill + arrears + LPS - subsidy - rebates ± adjustments = amount payable (±₹1, or ±₹10 where rounded to tens)", "severity": "error"}
    ],
    "edge_cases": [
        "Average/provisional bill followed by actual: next bill shows 'adjustment units' or credit — don't double count.",
        "Bi-monthly billing (TN, KL): slab limits apply per 2 months; free 100 units in TN are per bi-monthly bill.",
        "Delhi consumer at 201 units loses full subsidy (cliff) — validate subsidy rule, not proportional.",
        "Meter replaced mid-cycle: two meter reading sets on one bill (old meter final + new meter initial).",
        "Net-metered consumer with export > import: zero energy charge but fixed charge + duty on fixed still billed.",
        "Sub-meter recovery by PG/landlord at ₹10/unit vs DISCOM ₹7: markup makes it consideration for rent → GST on rent (if rent taxable) — flag.",
        "DG power in malls billed per unit at cost-plus: taxable? (supply of electricity by non-DISCOM — exempt goods 2716) — verify.",
        "Postpaid mobile with billing address in Karnataka but user in Maharashtra: KA GST (billing address rule).",
        "Prepaid recharge bought online with no location: POS = address of recipient on records (s.12(11)(d)) — verify.",
        "LCO unregistered collecting GST-inclusive MRP: the DPO's invoice carries the GST; LCO isn't charging GST itself.",
        "Water tanker by private operator charging 'transport' separately at 18%: likely composite with exempt water — verify.",
        "Telecom bill with device EMI: device instalment taxed as goods 18% each month or at sale (verify contract).",
        "HT consumer with captive solar under open access: CSS/AS lines; ED on captive consumption varies by state."
    ],
    "related_verticals": ["vert.solar_renewable_energy", "vert.petroleum_fuel_gas", "vert.rent_leasing_property", "vert.government_supply_b2g", "vert.it_software_saas", "vert.advertising_media_events"],
    "sources_to_verify": ["Notification 2/2017-CT(R) (2716) & 12/2017-CT(R) entry 25", "CBIC Circular 34/8/2018-GST; Gujarat HC Torrent Power judgment on ancillary services", "CBIC Circular 178/10/2022-GST; Circular 206/18/2023-GST", "Current SERC tariff orders (MERC, DERC, KERC, TNERC, RERC, UPERC, GERC, WBERC, KSERC, MPERC, PSERC, TGERC, APERC, HERC, BERC, JSERC)", "State Electricity Duty Acts and current rates", "State free-electricity scheme notifications", "Electricity (Rights of Consumers) Rules 2020 and 2023 amendment (ToD)", "TRAI NTO and 2022/2024 amendments (NCF)", "IGST Act s.12(11)", "State VAT on natural gas"]
}

ex = []
# 1 MSEDCL residential
U = 250
slabs = [(0, 100, 4.71), (100, 300, 10.29), (300, 500, 14.55)]
ec_lines = []
ec = 0
for lo, hi, rt in slabs:
    u = max(0, min(U, hi) - lo)
    if u:
        amt = r2(u * rt); ec = r2(ec + amt)
        ec_lines.append({"slab": f"{lo+1}-{hi}", "units": u, "rate": rt, "amount": amt})
fc = 130; wh = r2(U * 1.17); fac = r2(U * 0.25)
sub = r2(ec + fc + wh + fac)
ed = r2(sub * 0.16); tose = r2(U * 0.2604)
bill = r2(sub + ed + tose)
ppd = r2((ec + fc + wh + fac) * 0.01)
ex.append({"title": "MSEDCL LT-I residential, Pune — 250 units telescopic slabs (illustrative rates)", "scale": "scale.large", "state": "state.MH",
           "header": {"document": "doc.utility_bill", "consumer_no": "170012345678", "tariff_category": "LT_domestic (LT-I)", "phase": "1ph_230V", "sanctioned_load_kw": 3, "bill_month": "Nov-2026", "previous_reading": 18420, "current_reading": 18670, "MF": 1, "bill_basis": "actual"},
           "lines": ec_lines + [{"desc": "Fixed charge", "amount": fc}, {"desc": "Wheeling charge 250 × 1.17", "amount": wh}, {"desc": "FAC 250 × 0.25", "amount": fac},
                                {"desc": "Electricity duty 16% on (EC+FC+wheeling+FAC)", "amount": ed}, {"desc": "Tax on sale 250 × 0.2604", "amount": tose}],
           "totals": {"energy_charge": ec, "subtotal_before_duty": sub, "current_bill": bill, "rounded_bill": r0(bill), "if_paid_by_rebate_date_prompt_discount_1pct": ppd, "gst": 0},
           "notes": "All rates illustrative — verify current MERC order and ED/TOSE rates. Electricity exempt from GST."})
# 2 Delhi zero bill
U = 180; ec = r2(U * 3.00); fc = 2 * 20 + 1 * 50  # illustrative: 20/kW up to 2kW, 50/kW next
base = r2(ec + fc); ppac = r2(base * 0.08); pts = r2(base * 0.038); et = r2(base * 0.05)
cur = r2(base + ppac + pts + et)
ex.append({"title": "BSES domestic, Delhi — 180 units, full state subsidy (zero bill) (illustrative rates)", "scale": "scale.large", "state": "state.DL",
           "header": {"document": "doc.utility_bill", "consumer_no": "CA 15xxxxxxx", "tariff_category": "LT_domestic", "sanctioned_load_kw": 3, "bill_month": "Oct-2026"},
           "lines": [{"desc": "Energy 0-200 @ ₹3.00", "units": U, "amount": ec}, {"desc": "Fixed charge (3 kW, illustrative)", "amount": fc},
                     {"desc": "PPAC 8% (illustrative)", "amount": ppac}, {"desc": "Pension trust surcharge 3.8%", "amount": pts}, {"desc": "Electricity tax 5%", "amount": et},
                     {"desc": "GNCTD subsidy", "amount": -cur}],
           "totals": {"current_bill": cur, "subsidy": cur, "amount_payable": 0},
           "notes": "Zero bill because consumption ≤ 200 units (scheme continuation — verify). At 201+ units only partial subsidy applies."})
# 3 HT industrial TN
CD = 500; RMD = 430; BD = max(RMD, 0.9 * CD); dc_rate = 600
dc = r2(BD * dc_rate)
base_rate = 7.50
normal, peak, off = 120000, 40000, 20000
ec_n = r2(normal * base_rate); ec_p = r2(peak * base_rate * 1.25); ec_o = r2(off * base_rate * 0.95)
ec = r2(ec_n + ec_p + ec_o)
pf = 0.98; pf_inc = r2(-ec * 0.005 * round((pf - 0.95) / 0.01))
et = r2(ec * 0.05)
tot = r2(dc + ec + pf_inc + et)
ex.append({"title": "HT-I industrial 11 kV, Coimbatore — billing demand, ToD, PF incentive, electricity tax (illustrative)", "scale": "scale.medium", "state": "state.TN",
           "header": {"document": "doc.utility_bill", "consumer_no": "HT-0xxx", "tariff_category": "HT_industrial", "phase": "11kV", "contract_demand_kva": CD, "recorded_md_kva": RMD, "billing_demand_rule": "max(RMD, 90% of CD)", "power_factor": pf},
           "lines": [{"desc": f"Demand charge {BD:.0f} kVA × ₹{dc_rate}", "amount": dc},
                     {"desc": "Energy normal 120,000 kWh × 7.50", "amount": ec_n}, {"desc": "Energy peak 40,000 kWh × 9.375 (+25%)", "amount": ec_p},
                     {"desc": "Energy off-peak 20,000 kWh × 7.125 (-5%)", "amount": ec_o},
                     {"desc": "PF incentive 0.5% per 0.01 above 0.95 (3 steps)", "amount": pf_inc},
                     {"desc": "Electricity tax 5% on energy charges", "amount": et}],
           "totals": {"billing_demand_kva": BD, "energy_charges": ec, "total": tot, "gst": 0},
           "notes": "All tariff numbers, PF rule and ET base are illustrative — verify TNERC tariff order and TN Electricity (Taxation on Consumption) Act."})
# 4 Postpaid Bengaluru
items = [("Plan rental 599", 599.00), ("Family add-on (1)", 150.00), ("Data add-on 10GB", 101.00), ("ISD usage", 45.60), ("Caller tune VAS", 49.00)]
taxable = r2(sum(a for _, a in items))
g = gst_split(taxable, 18)
tot = r2(taxable + g["cgst"] + g["sgst"])
ex.append({"title": "Mobile postpaid bill, Bengaluru billing address — 18% GST", "scale": "scale.enterprise_listed", "state": "state.KA",
           "header": {"document": "doc.tax_invoice", "variant": "postpaid bill cum tax invoice", "relationship_no": "1-xxxxxxx", "bill_cycle": "2026-11-05 to 2026-12-04", "billing_address_state": "29-Karnataka"},
           "lines": [{"desc": d, "sac": "998413", "amount": a} for d, a in items],
           "totals": {"taxable": taxable, "cgst_9": g["cgst"], "sgst_9": g["sgst"], "total": tot, "previous_balance": 0, "amount_due": tot},
           "notes": "POS = billing address (s.12(11)). Not rounded (telco practice varies)."})
# 5 Cable LCO nano
ncf = 130; bouquet = 160; mrp_total = ncf + bouquet
gst_c = r2(mrp_total * 0.18)
coll = r2(mrp_total + gst_c)
ex.append({"title": "Local cable operator, Howrah — monthly cash collection (nano)", "scale": "scale.nano", "state": "state.WB",
           "header": {"document": "doc.cash_receipt", "variant": "LCO receipt book; DPO invoice generated in MSO system", "subscriber_id": "VC 0123xxxx", "lco_registered_gst": False},
           "lines": [{"desc": "NCF (up to 200 SD channels)", "sac": "998466", "amount": ncf}, {"desc": "Broadcaster bouquet (MRP)", "sac": "998466", "amount": bouquet}],
           "totals": {"mrp_total": mrp_total, "gst_18_charged_by_DPO": gst_c, "collected_cash": coll, "rounded_collected": r0(coll)},
           "notes": "NCF amount illustrative (TRAI caps — verify). LCO keeps its share per interconnect agreement; LCO below threshold, unregistered."})
# 6 water tanker nano
trips = 2; rate = 1200
ex.append({"title": "Private water tanker, Whitefield Bengaluru — 2 × 6,000 L (nano, cash)", "scale": "scale.nano", "state": "state.KA",
           "header": {"document": "none", "registered": False, "payment": "cash/UPI"},
           "lines": [{"desc": "6,000 L tanker within 5 km", "trips": trips, "rate_per_trip": rate, "amount": trips * rate}],
           "totals": {"total": trips * rate, "gst": 0}, "notes": "City price cap for tankers announced in 2024 (verify). Water exempt."})
data["example_invoices"] = ex
v.write(data)
