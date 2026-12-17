import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[3] / "tools/generators/bed"))
from lib import *

v = V("road_transport_gta")
c, f = v.c, v.f
T = ["role.transporter"]
TB = ["role.transporter", "role.broker"]
GTA_TT = "GTA service: 5% without ITC under RCM (recipient pays) or forward charge 5% (no ITC on goods/capital goods; ITC of GTA input services allowed) or 18% forward charge with full ITC if GTA opted via Annexure V. Exempt if not a GTA (no consignment note) or if recipient is an unregistered person other than notified categories."

# ---------------- header fields
v.hf("lr_no", "LR / GR / bilty / consignment note number", "code", req=True,
     en=["LR No", "L.R. No.", "GR No", "G.R. No", "CN No", "C/N No", "consignment note no", "docket no", "bilty no", "builty no"],
     al={"hi": ["बिल्टी नं", "जी.आर. नं"], "hi_latn": ["bilty no", "builty", "biltee", "belty"], "mr_latn": ["bilti kramank"], "gu_latn": ["bilty nambar"], "ta_latn": ["LR en"]},
     val="Unique per booking branch per FY; often branch-prefixed (e.g. DEL/24567, 0123-456789). 4-15 alphanumerics.", ex=["DEL/24567", "AMD-2026-001245", "4521"])
v.hf("lr_date", "LR / booking date", "date", req=True, en=["LR date", "GR date", "booking date", "date of booking"], al={"hi_latn": ["bilty tarikh"]})
v.hf("lr_payment_type", "Freight payment basis on LR", "enum", enum=["paid", "to_pay", "tbb", "foc"], req=True,
     en=["paid", "to pay", "topay", "TBB", "to be billed", "billing", "account", "FOC", "freight paid", "freight to pay"],
     al={"hi_latn": ["paid bilty", "to-pay bilty", "khata bilty", "udhar bilty"], "gu_latn": ["chukvel", "chukavanu baki"]},
     val="paid = consignor paid at booking; to_pay = consignee pays at delivery; tbb = billed later on freight bill to the contracted party.", ex=["To Pay", "TBB"])
v.hf("vehicle_no", "Vehicle registration number", "code", req=True, en=["vehicle no", "truck no", "lorry no", "gaadi no", "veh no"],
     al={"hi": ["गाड़ी नं", "ट्रक नं"], "hi_latn": ["gaadi number", "gadi no", "truck number"], "ta_latn": ["vandi en", "lorry en"]},
     val="Regex (?i)^[A-Z]{2}[ -]?\\d{1,2}[ -]?[A-Z]{0,3}[ -]?\\d{4}$ or BH series ^\\d{2}BH\\d{4}[A-Z]{1,2}$; first 2 letters = state RTO code.", ex=["RJ19GC4521", "MH 04 KU 7788", "22BH1234AA"])
v.hf("vehicle_type", "Vehicle type / body / capacity", "enum",
     enum=["2W_bike", "3W_tempo", "tata_ace_0.75t", "pickup_1.5t", "407_2.5t", "lcv_14ft_4t", "17ft_5t", "19ft_7t", "20ft_9t", "22ft_10t", "24ft_12t", "32ft_sxl_7t", "32ft_mxl_14_16t", "10_wheeler_16t", "12_wheeler_21t", "14_wheeler_25t", "16_wheeler_30t", "trailer_40ft_flatbed", "trailer_lowbed_odc", "container_20ft", "container_40ft", "tanker", "reefer", "bulker", "tipper"],
     en=["vehicle type", "truck type", "body type", "open body", "closed body", "container body", "taurus", "SXL", "MXL", "trailer", "half body", "full body"],
     al={"hi_latn": ["chhota hathi", "dala body", "khula gaadi", "band body", "10 chakka", "12 chakka", "14 chakka", "trala", "tralla"]}, ex=["32 ft MXL", "10 chakka", "407"])
v.hf("from_station", "Booking / origin station", "string", req=True, en=["from", "origin", "booking station", "despatch from"], al={"hi_latn": ["se", "kahan se"]})
v.hf("to_station", "Destination / delivery station", "string", req=True, en=["to", "destination", "delivery at", "station"], al={"hi_latn": ["tak", "kahan tak"]})
v.hf("consignor", "Consignor name, address, GSTIN", "string", req=True, en=["consignor", "sender", "shipper", "from party"], al={"hi_latn": ["bhejne wala", "maal bhejne wala"]})
v.hf("consignee", "Consignee name, address, GSTIN", "string", req=True, en=["consignee", "receiver", "to party"], al={"hi_latn": ["paane wala", "maal lene wala"]})
v.hf("billing_party", "Billing party (TBB party / freight payer)", "string", en=["billing party", "bill to", "party", "freight payable by"], val="For TBB, the party on the freight bill; for to-pay, the consignee.")
v.hf("gst_payable_by", "Person liable to pay GST on freight", "enum", enum=["consignor", "consignee", "transporter_forward_charge", "exempt"], req=True,
     en=["GST payable by", "service tax payable by", "tax payable by", "RCM payable by", "GST paid by"],
     val="Rule 46 / GTA practice: LR or freight bill must state who pays. If consignor/consignee is notified category and GTA has not opted forward charge → RCM by the payer of freight.", ex=["Consignee", "Transporter"])
v.hf("gta_option", "GTA tax option", "enum", enum=["rcm_5", "fcm_5", "fcm_18", "not_gta_exempt"], en=["GTA option", "GST @5% RCM", "GST @18% forward", "opted forward charge"],
     val="fcm_5/fcm_18 require Annexure V declaration for the FY; otherwise RCM 5% applies to notified recipients.")
v.hf("risk_type", "Risk", "enum", enum=["owners_risk", "carriers_risk"], en=["owner's risk", "OR", "carrier's risk", "CR", "at owner's risk", "risk"],
     al={"hi_latn": ["maalik ka risk", "transport ka risk"]}, val="Carrier's risk normally carries a risk surcharge / FOV at a higher %.")
v.hf("ewaybill_no", "E-way bill number(s)", "code", en=["EWB No", "e-way bill no", "EWB", "eway bill"], val="12 digits; Part B must carry the vehicle number; validity 1 day per 200 km (20 km for ODC).", ex=["381234567890"])
v.hf("transporter_id", "Transporter ID / GSTIN (TRANSIN)", "code", en=["transporter id", "GTA GSTIN", "TRANSIN", "transporter GSTIN"], val="GSTIN regex \\d{2}[A-Z]{5}\\d{4}[A-Z][1-9A-Z]Z[0-9A-Z] or 15-char TRANSIN for unregistered transporters.")
v.hf("freight_bill_no", "Freight bill / transport invoice number", "code", en=["freight bill no", "bill no", "invoice no", "FB No"], val="≤16 chars, unique per FY (rule 46).")
v.hf("load_type", "Load type", "enum", enum=["FTL", "PTL", "LTL", "parcel", "ODC", "container"], en=["FTL", "full truck load", "PTL", "part load", "LTL", "less than truck load", "smalls", "parcel"],
     al={"hi_latn": ["full gaadi", "poori gaadi", "part maal", "chhota maal", "parchoon"]})
v.hf("distance_km", "Distance (km)", "quantity", unit="unit.kilometre", en=["distance", "km", "kms", "approx km"], val="Used for per-km rate, e-way bill validity and diesel escalation.")
v.hf("driver_details", "Driver name, licence no, mobile", "string", en=["driver", "driver name", "DL no", "chalak"], al={"hi_latn": ["driver ka naam", "chalak"]})
v.hf("lorry_owner_pan", "Lorry owner PAN and 194C(6) declaration", "code", en=["owner PAN", "PAN of truck owner", "194C(6) declaration", "10 trucks declaration"],
     val="PAN regex [A-Z]{5}\\d{4}[A-Z]; declaration that owner held ≤10 goods carriages during the year → nil TDS.")
v.hf("broker_details", "Broker / booking agent", "string", en=["broker", "booking agent", "fleet agent", "commission agent"], al={"hi_latn": ["dalal", "aadhatiya", "munshi"]})
v.hf("pod_status", "POD received / date", "date", en=["POD", "proof of delivery", "acknowledgement", "consignee copy received"], al={"hi_latn": ["pahunch", "pavti", "receiving"]})
v.hf("contract_ref", "Rate contract / tender reference", "string", en=["rate contract", "LOI", "tender no", "work order", "agreement ref"])
v.hf("diesel_base_price", "Base diesel price for escalation", "money", en=["base diesel", "HSD base price", "diesel price at contract"], val="₹/litre at a named city/date (e.g. IOCL retail price, city)")

# ---------------- line item fields
v.lf("sr_no", "Serial no", "number", en=["S.No", "Sr", "#"])
v.lf("lr_ref", "LR / GR reference (on freight bill)", "code", req=True, en=["LR No", "GR No", "CN", "docket"], al={"hi_latn": ["bilty no"]}, val="Every freight-bill line should map to an LR.")
v.lf("lr_line_date", "LR date", "date", en=["date", "LR date"])
v.lf("vehicle_line", "Vehicle number (line)", "code", en=["vehicle", "truck no"])
v.lf("route", "From–to route", "string", en=["route", "from-to", "station"], ex=["SURAT-BHIWANDI"])
v.lf("packages", "Number of packages", "quantity", unit="unit.unit_generic", req=True, en=["pkgs", "packages", "no of articles", "articles", "qty", "nos"],
     al={"hi": ["नग"], "hi_latn": ["nag", "nug", "dabbe", "bori", "gatthe"], "mr_latn": ["nag"], "gu_latn": ["nang"], "ta_latn": ["moottai", "pettigal"]}, ex=["24 bags", "12 cartons"])
v.lf("package_type", "Packing type", "enum", enum=["bag", "box", "carton", "bundle", "bale", "drum", "loose", "pallet", "coil", "crate", "roll"], en=["packing", "method of packing"],
     al={"hi_latn": ["bori", "katta", "gaanth", "peti", "dabba", "gattha"]})
v.lf("said_to_contain", "Description (said to contain)", "string", req=True, en=["said to contain", "STC", "description", "contents", "goods"], al={"hi_latn": ["maal ka vivran", "kya maal"]})
v.lf("goods_hsn", "HSN of goods carried", "code", en=["HSN", "goods HSN"], val="Used to test RCM/exempt goods lists (agri produce, milk, salt, food grains, etc.).")
v.lf("actual_weight", "Actual weight", "quantity", unit="unit.kilogram", req=True, en=["actual wt", "act wt", "gross wt", "A/W", "dead weight"], al={"hi_latn": ["asli wajan", "wajan", "vajan", "kanta wt"]})
v.lf("charged_weight", "Charged / chargeable weight", "quantity", unit="unit.kilogram", req=True, en=["charged wt", "chg wt", "C/W", "chargeable weight"], al={"hi_latn": ["charge wajan"]},
     val="≥ actual weight; ≥ CFT weight; ≥ minimum chargeable weight per LR; rounded up to 5/10 kg.")
v.lf("dimensions", "Package dimensions L×B×H", "string", en=["dimensions", "L x B x H", "size", "measurement"], ex=["60x40x40 cm", "24x16x16 in"])
v.lf("cft", "Volume in CFT", "quantity", unit="unit.cubic_foot", en=["CFT", "cubic feet", "cu ft"], val="cm: L×B×H/28316.8; inch: L×B×H/1728")
v.lf("cft_factor", "Weight per CFT conversion", "number", en=["CFT factor", "kg per cft", "volumetric factor"], val="Typically 6-10 kg per CFT in Indian PTL (8 common)")
v.lf("rate", "Freight rate", "money", req=True, en=["rate", "freight rate", "rate per MT", "rate/kg", "rate/trip"], al={"hi_latn": ["bhaav", "bhav", "rate"]})
v.lf("rate_basis", "Rate basis", "enum", enum=["per_trip", "per_mt", "per_quintal", "per_kg", "per_km", "per_package", "per_cft", "per_container"], req=True,
     en=["per MT", "PMT", "per ton", "per trip", "per km", "per kg", "per nag", "per bag", "per qtl", "fixed"], al={"hi_latn": ["fi ton", "fi trip", "fi bori", "per chakkar"]})
v.lf("freight_amount", "Freight amount", "money", req=True, en=["freight", "basic freight", "amount"], al={"hi_latn": ["bhada", "bhaada", "kiraya"]})
v.lf("invoice_ref", "Goods invoice no / value", "string", en=["inv no", "invoice no", "bill no & value", "challan no"], val="Basis for FOV/risk % and e-way bill")
v.lf("declared_value", "Declared goods value", "money", en=["invoice value", "declared value", "value of goods", "goods value"], al={"hi_latn": ["maal ki keemat"]})
v.lf("loading_date", "Loading / reporting date-time", "date", en=["reporting", "placement", "loading date", "in time"])
v.lf("unloading_date", "Unloading / delivery date-time", "date", en=["unloading", "delivery date", "out time", "released"])
v.lf("detention_days", "Detention / halting days", "quantity", unit="unit.day", en=["detention days", "halting days", "halt"], al={"hi_latn": ["rukai din", "halting", "khada din"]})
v.lf("detention_rate", "Detention rate per day", "money", en=["detention rate", "halting per day"])
v.lf("other_charges_line", "Other charges (line)", "money", en=["other chg", "misc", "extra"], al={"hi_latn": ["upar kharcha", "futtkar"]})
v.lf("line_total", "Line total", "money", en=["total", "amount"])
v.lf("private_mark", "Private marks on packages", "string", en=["private mark", "marka", "PM"], al={"hi_latn": ["marka", "nishaan"]})
v.lf("shortage_qty", "Shortage / damage quantity at delivery", "quantity", en=["short", "shortage", "damage", "breakage"], al={"hi_latn": ["kam", "ghati", "tuta-phuta"]})

# ---------------- charges
FREIGHT_KW = ["freight", "bhada", "bhaada", "kiraya", "lorry freight", "truck freight"]
v.ch("freight_ftl_trip", "Freight – full truck load per trip (lump sum)", "base_value",
     "Agreed hire for the whole vehicle for a route, irrespective of weight up to permitted payload.",
     ["freight", "trip freight", "lump sum freight", "full load freight", "fixed freight", "truck hire"],
     ["freight", "per trip", "full load", "FTL", "bhada", "trip"], ["calc.per_trip", "calc.flat"], "trips * rate_per_trip",
     al={"hi": ["भाड़ा", "किराया", "गाड़ी भाड़ा"], "hi_latn": ["bhada", "bhaada", "bhara", "kiraya", "kiraaya", "gaadi bhada", "gadi bhada", "trip bhada"], "mr_latn": ["bhade", "gadi bhade"], "gu_latn": ["bhadu", "gaadi bhadu"], "pa_latn": ["bhaada"], "bn_latn": ["bhara", "lorry bhara"], "ta_latn": ["vaadagai", "lorry vaadagai"], "te_latn": ["kiraya", "baadugu"], "kn_latn": ["baadige", "lorry baadige"], "ml_latn": ["vaadaka"], "or_latn": ["bhada"]},
     rx=["(?i)\\b(trip|lump\\s*sum|full\\s*load)\\s*freight\\b", "(?i)\\bbha+da\\b"], co=[f("vehicle_no"), f("lr_no")], neg=["air freight", "ocean freight"],
     basis=f("route"), rng={"INR_per_trip_32ft_1000km": [45000, 75000], "INR_per_km_FTL": [35, 75]},
     gst="own_rate", rate=5, sac="996791", itc="none_if_5pct", tnotes=GTA_TT, conf="statutory", roles=TB, ledger="Freight Income / Freight Inward (buyer)", side="cr",
     printed=["Freight", "Lorry freight", "Bhada"], edges=["Owner-driver hiring out his truck without issuing a consignment note is not a GTA → exempt (notified exemption for road transport other than GTA/courier).", "Freight included in goods invoice by the seller is part of composite supply and takes the goods rate."])
v.ch("freight_weight_based", "Freight – per MT / quintal / kg", "base_value",
     "Rate × charged weight; used for FTL bulk (cement, steel, coal, grain) and PTL.",
     ["freight per MT", "PMT freight", "freight per ton", "per quintal", "per kg freight", "weight freight"],
     ["per MT", "PMT", "per ton", "per tonne", "per qtl", "per kg", "charged wt"], ["calc.per_weight", "calc.chargeable_weight", "calc.minimum_charge"],
     "charged_weight_mt * rate_per_mt  |  charged_weight_kg * rate_per_kg",
     al={"hi_latn": ["fi ton bhada", "ton ka bhav", "quintal bhada", "kilo bhada"], "gu_latn": ["ton bhadu"], "mr_latn": ["tonne bhade"]},
     rx=["(?i)\\b(p\\.?m\\.?t|per\\s*(mt|ton(ne)?|qtl|quintal|kg))\\b"], co=[f("charged_weight"), f("actual_weight")], basis=f("charged_weight"),
     rng={"INR_per_MT_per_100km_bulk": [180, 450], "INR_per_kg_PTL_long_haul": [6, 25]}, gst="own_rate", rate=5, sac="996791", tnotes=GTA_TT, conf="statutory", roles=TB,
     edges=["Bulk FTL billed on loaded weight (weighbridge at loading) vs unloaded weight – contract decides; shortage settled separately.", "Per MT freight with a minimum guarantee (e.g. 'min 9 MT' on a 9 MT truck)."])
v.ch("freight_per_km", "Freight – per km", "base_value", "Vehicle hired at a rate per km run (often with minimum km per day), used for dedicated/attached fleets and ODC.",
     ["per km", "per kilometre", "km basis", "running charges"], ["per km", "per kilometer", "km rate", "rate/km"], ["calc.per_distance", "calc.minimum_charge"],
     "max(actual_km, min_km_per_day * days) * rate_per_km",
     al={"hi_latn": ["kilometre bhada", "km ka rate", "per kilo meter"]}, rx=["(?i)per\\s*k\\.?m\\b", "(?i)rs\\.?\\s*\\d+\\s*/\\s*km"], basis=f("route"),
     rng={"INR_per_km_LCV": [18, 35], "INR_per_km_32ft": [45, 80]}, gst="own_rate", rate=5, sac="996791", tnotes=GTA_TT + " Vehicle hired out with driver for a period without consignment note can instead be 'renting of motor vehicle' (SAC 996601) – classification depends on control of the vehicle.", conf="verify", roles=T)
v.ch("freight_per_package", "Freight – per package / article (PTL)", "base_value", "Per bag/box/nag rate common in parcel and Transport-Nagar booking offices.",
     ["per package", "per article", "per box", "per bag", "per nag"], ["per nag", "per bag", "per box", "per pkg", "per article"], ["calc.per_piece", "calc.minimum_charge"],
     "packages * rate_per_package", al={"hi_latn": ["fi nag", "nag bhada", "bori bhada", "per dabba"], "gu_latn": ["nang bhadu"]}, rx=["(?i)per\\s*(nag|pkg|package|bag|box|article)"],
     basis=f("packages"), rng={"INR_per_bag_50kg_500km": [20, 60]}, gst="own_rate", rate=5, sac="996791", tnotes=GTA_TT, conf="statutory", roles=T)
v.ch("freight_per_cft", "Freight – per CFT / volumetric", "base_value", "Light bulky cargo charged per cubic foot or via CFT→kg conversion.", ["per CFT", "volumetric freight", "cubic feet rate"],
     ["CFT", "cubic feet", "volumetric"], ["calc.per_volume", "calc.chargeable_weight"], "cft * rate_per_cft  |  cft * cft_factor * rate_per_kg", rx=["(?i)\\bc\\.?f\\.?t\\b"],
     basis=f("cft"), gst="own_rate", rate=5, sac="996791", tnotes=GTA_TT, conf="common_practice", roles=T)
v.ch("minimum_freight", "Minimum freight / minimum chargeable weight top-up", "charge", "Top-up so freight is not below the per-LR minimum (e.g. min 20/30/50 kg or min ₹300–500 per LR; FTL min payload).",
     ["minimum freight", "min chg", "minimum charges", "min charged weight", "MCW"], ["minimum", "min freight", "min chg", "min wt"], ["calc.minimum_charge"],
     "max(0, max(min_freight_inr, min_charged_wt * rate) - computed_freight)", al={"hi_latn": ["kam se kam bhada", "minimum bhada"]}, rx=["(?i)min(imum)?\\.?\\s*(freight|chg|charges?|wt|weight)"],
     rng={"INR_min_per_LR_PTL": [200, 750], "kg_min_per_LR": [20, 50]}, gst="follows_principal", rate=5, tnotes="Part of freight value.", roles=T)
v.ch("docket_charge", "Docket / LR / bilty charge", "charge", "Per-LR documentation fee charged by PTL operators and booking offices.",
     ["docket charge", "LR charge", "GR charge", "bilty charge", "CN charge", "documentation charge", "builty charges"],
     ["docket", "LR chg", "GR chg", "bilty", "builty", "CN charge"], ["calc.flat"], "flat per LR", al={"hi": ["बिल्टी चार्ज"], "hi_latn": ["bilty charge", "builty charge", "bilti kharcha", "LR kharcha"]},
     rx=["(?i)(docket|l\\.?r\\.?|g\\.?r\\.?|c\\.?n\\.?|bilt(y|i)|builty)\\s*(chg|charges?)"], rng={"INR_per_LR": [20, 150]}, tnotes="Ancillary to GTA service → same rate as freight.", roles=T)
v.ch("statistical_charge", "Statistical charge", "charge", "Small per-LR fee for documentation/statistics at booking offices (Transport Nagar practice).",
     ["statistical charges", "stat chg", "st. ch.", "statistics charge"], ["statistical", "stat chg", "st ch"], ["calc.flat"], "flat per LR",
     al={"hi_latn": ["statical charge", "statistic charge", "stastical"]}, rx=["(?i)stat(istical|ical)?\\.?\\s*ch"], rng={"INR_per_LR": [5, 100]}, conf="regional_practice", roles=T)
v.ch("fov_owners_risk", "FOV / risk charge (owner's risk)", "charge", "Freight-on-value % of declared goods value collected by PTL carriers even at owner's risk to cover limited carrier liability.",
     ["FOV", "freight on value", "ROV", "risk on value", "value surcharge", "OR charge", "owner's risk charge"], ["FOV", "ROV", "risk", "value charge", "owner risk"],
     ["calc.percent_of_base", "calc.minimum_charge"], "max(min_fov, declared_value * fov_pct/100)", al={"hi_latn": ["risk charge", "jokhim charge", "bima charge"]},
     rx=["(?i)\\b(f|r)\\.?o\\.?v\\b", "(?i)risk\\s*(chg|charges?|surcharge)"], co=[f("declared_value")], basis=f("declared_value"), rng={"pct_of_value": [0.05, 0.3], "INR_min": [50, 250]},
     tnotes="Not insurance (no insurer); part of the GTA consideration → same rate as freight.", conf="common_practice", roles=T,
     edges=["Carrier liability under Carriage by Road Act 2007 is limited unless value declared and risk surcharge paid (verify limits in Carriage by Road Rules 2011)."])
v.ch("carriers_risk_surcharge", "Carrier's risk surcharge", "charge", "Higher % charged when carrier accepts full liability for loss/damage.",
     ["carrier's risk", "CR charge", "carrier risk surcharge", "risk surcharge"], ["carrier's risk", "carrier risk", "CR"], ["calc.percent_of_base", "calc.minimum_charge"],
     "max(min_cr, declared_value * cr_pct/100)", rx=["(?i)carrier'?s?\\s*risk"], basis=f("declared_value"), rng={"pct_of_value": [0.25, 2.0]}, tnotes="Ancillary to GTA service.", roles=T)
v.ch("door_collection", "Door collection / pickup charge", "charge", "Collection from consignor's door to booking godown.",
     ["door collection", "DC", "pickup charge", "collection charges", "local collection", "cartage inward"], ["door collection", "DC chg", "pickup", "collection"],
     ["calc.per_weight", "calc.minimum_charge", "calc.flat"], "max(min_dc, charged_weight * dc_rate_per_kg)", al={"hi_latn": ["uthai", "uthaai", "pickup kharcha"]},
     rx=["(?i)door\\s*coll(ection)?", "(?i)\\bd\\.?c\\.?\\s*(chg|charges?)"], rng={"INR_per_kg": [0.5, 3], "INR_min": [150, 500]}, roles=T)
v.ch("door_delivery", "Door delivery charge", "charge", "Delivery from destination godown to consignee door (vs godown delivery 'GD').",
     ["door delivery", "DD", "DDC", "home delivery", "local delivery", "cartage outward"], ["door delivery", "DD chg", "door dly"], ["calc.per_weight", "calc.minimum_charge", "calc.flat"],
     "max(min_dd, charged_weight * dd_rate_per_kg)", al={"hi_latn": ["ghar tak delivery", "dukaan tak", "delivery kharcha"]}, rx=["(?i)door\\s*del(ivery|y)?", "(?i)\\bd\\.?d\\.?\\s*(chg|charges?)"],
     rng={"INR_per_kg": [0.5, 3], "INR_min": [150, 500]}, roles=T)
v.ch("oda_charge", "ODA / out-of-delivery-area charge", "charge", "Delivery to pin codes beyond the carrier's serviceable network (B2B PTL: Safexpress, Delhivery, Gati, TCI, VRL).",
     ["ODA", "out of delivery area", "ODA charge", "remote area surcharge", "non-serviceable surcharge"], ["ODA", "out of delivery", "remote area"], ["calc.per_weight", "calc.minimum_charge", "calc.flat"],
     "max(min_oda, charged_weight * oda_rate_per_kg)", rx=["(?i)\\bo\\.?d\\.?a\\b"], rng={"INR_per_kg": [2, 6], "INR_min": [500, 1500]}, roles=T)
v.ch("halting_detention", "Detention / halting charge (truck)", "charge", "Per-day charge when the vehicle is held beyond free time at loading or unloading.",
     ["detention", "halting", "halting charges", "detention charges", "waiting days", "vehicle detention", "idle charges"], ["detention", "halting", "halt", "idle"], ["calc.per_time"],
     "max(0, days_held - free_days) * rate_per_day", al={"hi_latn": ["rukai", "rukaai", "khadi gaadi", "halting kharcha", "rok"], "mr_latn": ["thambavani"], "ta_latn": ["kaathiruppu"]},
     rx=["(?i)(detention|halting|halt)\\s*(chg|charges?)?"], co=[f("detention_days"), f("detention_rate")], basis=f("detention_days"),
     rng={"INR_per_day_LCV": [800, 1500], "INR_per_day_32ft_or_10W": [1500, 3500], "free_hours": [24, 48]}, tnotes="Detention by the GTA is part of the GTA service (same rate/RCM as freight) – verify; container detention by shipping line differs.", conf="common_practice", roles=TB)
v.ch("waiting_charge_hourly", "Waiting charge (hourly)", "charge", "Hourly waiting for LCV / city distribution beyond free time (often 2 hours).",
     ["waiting charges", "waiting time", "per hour waiting"], ["waiting", "per hour", "wait time"], ["calc.per_time"], "max(0, hours - free_hours) * rate_per_hour",
     al={"hi_latn": ["intezaar charge", "waiting"]}, rng={"INR_per_hour": [100, 400]}, roles=T)
v.ch("toll_fastag", "Toll (FASTag) – included or reimbursed", "reimbursement", "Highway toll; either built into freight or billed at actuals with FASTag statement.",
     ["toll", "toll tax", "toll charges", "FASTag", "toll plaza"], ["toll", "fastag", "toll tax", "toll plaza"], ["calc.actuals", "calc.flat"], "sum(fastag debits for trip)",
     al={"hi_latn": ["toll tax", "tol", "naka tol"], "ta_latn": ["sungam"], "te_latn": ["toll gate"]}, rx=["(?i)\\btoll\\b", "(?i)fas\\s*tag"], gst="follows_principal",
     tnotes="Toll recovered by the GTA from its customer is part of the value of GTA service unless the strict pure-agent conditions of rule 33 are met (toll is the transporter's own cost of running the vehicle) → generally taxable at the freight rate. Toll paid to NHAI itself is exempt (access to road).", conf="verify", roles=T)
v.ch("green_tax_ecc", "Green tax / Environment Compensation Charge", "reimbursement", "City-entry environment levy for commercial vehicles (e.g. Delhi ECC collected with MCD toll at entry points).",
     ["green tax", "ECC", "environment compensation charge", "green cess", "MCD toll", "entry tax Delhi"], ["green tax", "ECC", "environment compensation"], ["calc.actuals", "calc.flat"],
     "per entry rate by vehicle class", al={"hi_latn": ["green tax", "hara kar", "MCD parchi"]}, rx=["(?i)\\be\\.?c\\.?c\\b", "(?i)green\\s*(tax|cess)"],
     tnotes="Statutory levy paid by vehicle operator; recovered from customer it normally becomes part of freight value unless billed strictly as pure agent.", conf="verify", roles=T, states=["state.DL"])
v.ch("checkpost_entry_legacy", "Entry tax / checkpost / octroi (legacy)", "informational", "Pre-GST state entry tax, octroi (Maharashtra till 2017) and commercial-tax checkposts; abolished/subsumed – appear only on old documents or mis-labels.",
     ["entry tax", "octroi", "checkpost", "naka", "chungi", "border tax", "LBT"], ["octroi", "entry tax", "chungi", "naka", "checkpost", "LBT"], ["calc.manual"],
     "historical only – flag", al={"hi": ["चुंगी", "नाका"], "hi_latn": ["chungi", "chungee", "naka", "naaka", "chauki", "barrier"], "mr_latn": ["jakat"], "gu_latn": ["jakat", "chungi"]},
     rx=["(?i)\\b(octroi|chungi|jakat|entry\\s*tax|l\\.?b\\.?t)\\b"], gst="not_applicable", inval=False,
     tnotes="Entry tax, octroi and LBT were subsumed in GST on 1 Jul 2017. RTO/transport checkposts were separately being dismantled state by state (verify current status). A current invoice line called 'chungi/naka' usually means toll or an informal payment – classify accordingly.", conf="verify", roles=T)
v.ch("rto_fine_not_billable", "RTO / traffic challan / overloading fine (not billable)", "informational", "Penalties for MV Act offences (overloading, permit, PUC, documents). Not a charge to the customer; a fine cannot be passed on as a service charge.",
     ["RTO fine", "challan", "e-challan", "penalty", "overloading fine", "traffic fine"], ["challan", "RTO fine", "e-challan", "overload fine", "penalty"], ["calc.manual"],
     "do not bill; flag if present on a freight bill", al={"hi_latn": ["chalan", "RTO kharcha", "jurmana", "danda"]}, rx=["(?i)(rto|traffic|e-?)\\s*challan", "(?i)overload(ing)?\\s*(fine|penalty)"],
     gst="not_applicable", inval=False, tnotes="Fines are not consideration for any supply; not deductible as business expense (Explanation 1 to sec 37 of the 1961 Act / equivalent in the 2025 Act).", conf="common_practice", roles=T,
     edges=["If a consignor's under-declared weight caused an overloading fine the transporter may raise a damage claim/debit note – that is compensation, not a fine pass-through."])
v.ch("mamool_informal", "Mamool / informal payments (not billable)", "informational", "Informal cash paid at checkposts, city entry, or to local muscle ('entry', 'mamool', 'hafta', 'union kharcha'). Recognise in driver trip sheets; never normalise into a billable charge.",
     ["mamool", "entry money", "hafta", "chai-pani", "kharcha-pani", "no-entry charge"], ["mamool", "mamul", "entry", "hafta", "chai pani", "setting"], ["calc.manual"],
     "exclude from invoice; flag for review", al={"hi_latn": ["mamool", "mamul", "maamul", "entry", "entri", "chai paani", "kharcha paani", "hafta", "setting"], "ta_latn": ["mamool"], "te_latn": ["mamool"]},
     rx=["(?i)\\bma+mo+l\\b", "(?i)\\bhafta\\b", "(?i)no[- ]?entry\\s*(chg|charges?)"], gst="not_applicable", inval=False,
     tnotes="Not a lawful charge; not deductible; must not appear on a tax invoice. Detect only so trip-expense sheets and kacha slips are not mis-read as freight lines.", conf="common_practice", roles=T)
v.ch("odc_permit", "ODC permit / over-dimension permit fee", "reimbursement", "Permits from MoRTH/state PWD/police for over-dimensional or overweight cargo; route survey.",
     ["ODC permit", "over dimension permit", "special permit", "route permit", "route survey"], ["ODC", "over dimensional", "permit", "route survey"], ["calc.actuals", "calc.flat"],
     "actual permit fees + service fee", rx=["(?i)\\bo\\.?d\\.?c\\b", "(?i)over\\s*dimension"], tnotes="Permit cost is part of the GTA's own input cost → normally included in taxable value; pure-agent treatment only if rule 33 conditions met.", conf="verify", roles=T)
v.ch("escort_pilot", "Escort / pilot vehicle charge", "charge", "Pilot vehicle or police escort required for ODC/hazardous loads, billed per day or per km.",
     ["escort", "pilot vehicle", "police escort", "escort charges"], ["escort", "pilot vehicle", "pilot"], ["calc.per_time", "calc.per_distance"], "days * rate_per_day  |  km * rate_per_km",
     rng={"INR_per_day": [3000, 12000]}, roles=T)
v.ch("crane_hydra", "Crane / hydra / forklift charges", "charge", "Mechanical loading/unloading for heavy lifts.", ["crane charges", "hydra", "forklift", "lifting charges"],
     ["crane", "hydra", "forklift"], ["calc.per_time", "calc.flat"], "hours * rate_per_hour", al={"hi_latn": ["crane kharcha", "hydra"]}, rng={"INR_per_hour_hydra_14t": [1200, 3000]},
     tnotes="If billed by the GTA as part of transport → freight rate; if separate hiring of crane with operator → 18% (SAC 9966/9973) – verify.", conf="verify", roles=T)
v.ch("sunday_holiday_delivery", "Sunday / holiday / night delivery surcharge", "charge", "Surcharge for delivery or pickup on Sundays, national holidays or at night.",
     ["Sunday delivery", "holiday delivery", "night delivery", "special delivery"], ["Sunday", "holiday", "night delivery"], ["calc.flat", "calc.percent_of_freight"], "flat per LR or freight * pct/100",
     rng={"INR_per_LR": [200, 1000]}, roles=T)
v.ch("appointment_delivery", "Appointment / modern-trade delivery charge", "charge", "Extra for time-slot deliveries to malls, DCs of retailers/marketplaces (appointment, GRN wait).",
     ["appointment delivery", "MT delivery", "mall delivery", "CSD delivery", "time slot delivery"], ["appointment", "mall delivery", "slot"], ["calc.flat", "calc.per_weight"], "flat per LR or per kg",
     rng={"INR_per_LR": [300, 1500]}, roles=T)
v.ch("cod_dod_charge", "COD / DOD / FOD collection charge", "charge", "Collecting the goods value (cash/DD/cheque on delivery) or freight on delivery for the consignor.",
     ["COD", "DOD", "demand draft on delivery", "cash on delivery", "FOD", "freight on delivery", "VPP"], ["COD", "DOD", "DACC", "on delivery"], ["calc.percent_of_base", "calc.minimum_charge"],
     "max(min_cod, collected_amount * pct/100)", rx=["(?i)\\b(c|d|f)\\.?o\\.?d\\b", "(?i)\\bdacc\\b"], rng={"pct": [0.5, 2], "INR_min": [100, 300]}, tnotes="Ancillary to transport → freight rate; if billed separately as collection service 18% – verify.", conf="verify", roles=T)
v.ch("dacc_charge", "DACC – delivery against consignee copy", "charge", "Charge for releasing goods against the consignee copy of the LR without the original/ID formalities (South India PTL practice).",
     ["DACC", "delivery against consignee copy", "DAC charges"], ["DACC", "consignee copy"], ["calc.flat"], "flat per LR", rx=["(?i)\\bd\\.?a\\.?c\\.?c\\b"], conf="regional_practice", roles=T, states=["state.KA", "state.TN", "state.AP", "state.TS", "state.KL", "state.MH", "state.GJ"])
v.ch("godown_demurrage", "Godown demurrage / wharfage at transporter's godown", "charge", "Storage charge when consignee does not take delivery within free days at destination godown.",
     ["godown demurrage", "demurrage", "godown charges", "wharfage", "storage", "late pickup charges"], ["demurrage", "godown", "wharfage", "storage"], ["calc.per_time", "calc.per_weight", "calc.per_piece"],
     "max(0, days - free_days) * (rate_per_pkg_per_day * packages | rate_per_kg_per_day * kg)", al={"hi_latn": ["godown bhada", "demurage", "damrej", "padav kharcha"]},
     rx=["(?i)(godown\\s*)?demurr?age", "(?i)wharfage"], rng={"free_days": [3, 7], "INR_per_pkg_per_day": [2, 10]}, tnotes="Ancillary to transport in a single LR → freight rate (verify); standalone storage → 18% warehousing.", conf="verify", roles=T)
v.ch("diesel_escalation", "Diesel price escalation / de-escalation", "adjustment", "Contract clause revising freight when HSD price moves from the base price (per ₹1/litre or % band).",
     ["diesel escalation", "fuel escalation", "HSD escalation", "diesel price variation", "PVC diesel", "fuel adjustment", "de-escalation"], ["diesel escalation", "fuel escalation", "HSD", "price variation"],
     ["calc.formula", "calc.percent_of_freight"],
     "A) base_freight * esc_pct_per_rupee/100 * (D_now - D_base)  B) base_freight * fuel_share * (D_now - D_base)/D_base  C) km * (D_now - D_base)/mileage_kmpl ; apply only if |D_now - D_base| > threshold; negative = de-escalation",
     al={"hi_latn": ["diesel badhotri", "diesel ka antar", "diesel rate difference"]}, rx=["(?i)(diesel|hsd|fuel)\\s*(price\\s*)?(escalation|variation|adjustment)"], co=[f("diesel_base_price")],
     rng={"fuel_share_of_freight": [0.35, 0.6], "pct_per_INR1_per_litre": [0.4, 1.0], "threshold_INR_per_litre": [0.5, 2]}, tnotes="Part of freight value; de-escalation via credit note or reduction on bill.", conf="common_practice", roles=TB, ledger="Freight Income", side="cr")
v.ch("lorry_hire", "Lorry hire (paid to truck owner)", "base_value", "Amount agreed by GTA/broker with the vehicle owner (market vehicle) for a trip – the cost side of the freight.",
     ["lorry hire", "truck hire", "hire charges", "market vehicle hire", "vehicle hire"], ["lorry hire", "truck hire", "hire", "LHC"], ["calc.per_trip", "calc.per_weight"], "agreed_hire (trip) | hire_rate_per_mt * mt",
     al={"hi_latn": ["gaadi bhada", "lorry bhada", "malik ka bhada", "kiraya"], "pa_latn": ["gaddi bhaada"]}, rx=["(?i)lorry\\s*hire", "(?i)\\bl\\.?h\\.?c\\b"],
     gst="exempt", tnotes="Hiring of a means of transportation of goods to a GTA is exempt (notified exemption); truck owner without consignment note → exempt. Lorry hire challan (LHC) is the document.", conf="statutory", roles=["role.transporter", "role.broker"], ledger="Lorry Hire (Direct Expense)", side="dr")
v.ch("advance_to_driver", "Advance to driver / owner (cash)", "advance", "Trip advance paid at loading (cash, bank, UPI) adjusted against lorry hire or freight.",
     ["advance", "trip advance", "driver advance", "cash advance", "adv"], ["advance", "adv", "trip advance"], ["calc.flat", "calc.percent_of_base"], "typically 70-90% of hire",
     al={"hi": ["एडवांस", "अग्रिम"], "hi_latn": ["advance", "adwance", "agrim", "peshgi", "pesgi"], "ta_latn": ["munpanam"]}, rx=["(?i)\\badv(ance)?\\b"], gst="not_applicable", inval=False,
     tnotes="Settlement, not a supply. Cash payment > ₹10,000 per person per day disallowed u/s 40A(3) (1961) – transporter limit ₹35,000 (verify 2025-Act equivalent).", conf="verify", roles=TB, ledger="Advance to Lorry Owner", side="dr")
v.ch("diesel_advance", "Diesel / fuel-card / FASTag advance", "advance", "Advance given as diesel at a tied pump, fuel card or FASTag top-up and deducted from hire.",
     ["diesel advance", "HSD advance", "fuel card", "pump slip", "fastag recharge"], ["diesel", "HSD adv", "pump", "fuel card"], ["calc.actuals"], "litres * pump_rate",
     al={"hi_latn": ["diesel advance", "tel", "pump parchi", "diesel parchi"]}, gst="not_applicable", inval=False, roles=TB, ledger="Advance to Lorry Owner", side="dr")
v.ch("balance_on_pod", "Balance freight / hire on POD", "payment", "Remaining hire/freight released after receipt of signed POD (and after deductions).",
     ["balance", "balance freight", "balance hire", "balance on POD", "final payment"], ["balance", "bal", "POD"], ["calc.formula"],
     "hire - advances - munshiana - TDS - shortage/damage - late POD penalty", al={"hi_latn": ["baki", "baaki bhada", "bakaya", "balance"]}, gst="not_applicable", inval=False, roles=TB)
v.ch("pod_late_penalty", "Late POD submission penalty", "deduction", "Deduction from lorry owner/transporter for POD received after agreed days.",
     ["late POD", "POD penalty", "POD late fine"], ["late POD", "POD penalty"], ["calc.per_time", "calc.flat"], "days_late * rate_per_day",
     al={"hi_latn": ["POD late kata", "pod der"]}, rng={"INR_per_day": [100, 500]}, gst="not_applicable", inval=False, tnotes="Reduction of consideration; if treated as separate penalty for tolerating an act GST view varies (CBIC circular on liquidated damages 2024 – verify).", conf="verify", roles=TB)
v.ch("shortage_claim", "Shortage claim deduction", "deduction", "Deduction for goods short at destination beyond allowed transit loss tolerance.",
     ["shortage", "short", "shortage claim", "transit loss", "short receipt"], ["shortage", "short", "transit loss"], ["calc.formula"], "max(0, short_qty - tolerance_qty) * goods_rate",
     al={"hi_latn": ["kami", "ghati", "kam maal", "short maal", "katauti"], "mr_latn": ["ghat"]}, co=[f("shortage_qty")], rng={"transit_loss_tolerance_pct": [0.1, 0.5]},
     gst="not_applicable", inval=False, tnotes="Compensation for loss is generally not consideration for a supply; usually done by debit note without GST (verify for contractual LD).", conf="verify", roles=TB, ledger="Freight Payable / Claims Recoverable", side="dr")
v.ch("damage_claim", "Damage / breakage claim deduction", "deduction", "Deduction for goods damaged in transit (wet, broken, leaked).", ["damage", "breakage", "damage claim", "leakage", "wet damage"],
     ["damage", "breakage", "leakage", "wet"], ["calc.actuals"], "surveyed loss (or invoice value of damaged units) - salvage", al={"hi_latn": ["tuta", "tut-foot", "nuksan", "bhiga maal"]},
     gst="not_applicable", inval=False, tnotes="Compensation; insurer survey where carrier's risk/insurance. Carrier liability limited under Carriage by Road Act 2007 unless value declared.", conf="verify", roles=TB)
v.ch("late_delivery_penalty", "Late delivery / transit-time penalty", "deduction", "Penalty under rate contract for delivery beyond committed transit time.",
     ["late delivery penalty", "LD", "delay penalty", "TAT penalty"], ["late delivery", "delay", "TAT", "penalty"], ["calc.per_time", "calc.percent_of_freight"], "days_late * pct * freight",
     rng={"pct_of_freight_per_day": [1, 5]}, gst="not_applicable", inval=False, tnotes="Treated as reduction in consideration by most shippers via debit note; see CBIC LD circular (verify).", conf="verify", roles=TB)
v.ch("munshiana", "Munshiana (booking clerk charge deducted from hire)", "deduction", "Fixed deduction from truck owner's hire by the booking agent/GTA for clerical/booking work (North India).",
     ["munshiana", "munshi charges", "booking charges", "office charges"], ["munshiana", "munshi", "munshyana"], ["calc.flat"], "flat per trip",
     al={"hi": ["मुंशियाना"], "hi_latn": ["munshiana", "munshiyana", "munsiana", "munshyana", "munshi kharcha"], "pa_latn": ["munshiana"]}, rx=["(?i)munsh(i|y)?(y)?ana"], rng={"INR_per_trip": [100, 1000]},
     gst="own_rate", rate=18, inval=False, tnotes="Economically commission retained by broker; strictly a supply by broker to owner at 18% (goods transport brokerage SAC 996792) but rarely invoiced – verify.", conf="verify", roles=["role.broker", "role.transporter"], states=["state.DL", "state.HR", "state.PB", "state.UP", "state.RJ", "state.MP", "state.UK", "state.HP"])
v.ch("broker_commission", "Truck broker commission (dalali)", "charge", "Commission earned by truck broker / fleet agent per truck arranged (flat per truck or % of freight), from shipper or owner.",
     ["brokerage", "commission", "broker commission", "agency commission", "booking commission"], ["commission", "brokerage", "dalali", "per truck"], ["calc.flat", "calc.percent_of_freight"],
     "flat_per_truck | freight * pct/100", al={"hi": ["दलाली", "कमीशन"], "hi_latn": ["dalali", "dallali", "commission", "kamishan", "aadhat"], "gu_latn": ["dalali"], "mr_latn": ["dalali"], "ta_latn": ["commission", "taragu"]},
     rx=["(?i)\\bdal+ali\\b", "(?i)broker(age)?"], rng={"INR_per_truck": [500, 3000], "pct_of_freight": [2, 6]}, gst="own_rate", rate=18, sac="996792",
     tnotes="Pure brokerage (not issuing LR) = goods transport brokerage 18%; broker issuing own LR becomes GTA. TDS 194H 2% (it_2025: 393 table – commission, verify sl. no.).", conf="verify", roles=["role.broker", "role.commission_agent"], ledger="Commission Income", side="cr")
v.ch("tarpaulin_rope", "Tarpaulin / rope / lashing charges", "charge", "Covering and lashing material for open-body trucks.", ["tarpaulin", "tirpal", "rope", "lashing", "chocking"],
     ["tarpaulin", "tirpal", "rope", "lashing"], ["calc.flat"], "flat per trip", al={"hi_latn": ["tirpal", "tarpal", "rassi", "rassa", "dori"]}, rng={"INR_per_trip": [200, 1500]}, roles=T)
v.ch("multi_point", "Multi-point pickup / drop charge", "charge", "Extra per additional loading or unloading point on an FTL trip.", ["extra point", "multi drop", "additional drop", "multi-point delivery"],
     ["extra point", "multi drop", "2nd point", "additional point"], ["calc.flat"], "extra_points * rate_per_point", al={"hi_latn": ["extra point", "doosra point"]}, rng={"INR_per_point": [500, 3000]}, roles=T)
v.ch("empty_return", "Empty return / one-way empty running charge", "charge", "Return leg charge when no back-load (ODC, dedicated, hilly/NE routes).", ["empty return", "return empty", "back haul", "empty running"],
     ["empty return", "khali wapsi", "return trip"], ["calc.per_distance", "calc.percent_of_freight"], "return_km * rate | freight * pct/100", al={"hi_latn": ["khali wapsi", "khali gaadi wapas"]}, roles=T)
v.ch("ewaybill_service", "E-way bill generation / service charge", "charge", "Fee when the transporter generates or updates e-way bill / Part B for the consignor.",
     ["e-way bill charges", "EWB charge", "eway bill generation"], ["e-way bill charge", "EWB chg"], ["calc.flat"], "flat per EWB", rng={"INR_per_EWB": [20, 100]}, roles=T)
v.ch("heavy_piece_surcharge", "Heavy / odd-size piece handling surcharge", "charge", "Per-piece surcharge for packages above weight/size limits that need manual or mechanical handling.",
     ["heavy piece surcharge", "overweight package", "odd size", "non-conveyable", "bulky surcharge"], ["heavy piece", "odd size", "non-conveyable", "bulky"], ["calc.per_piece", "calc.per_weight"],
     "pieces_over_limit * rate", rng={"kg_threshold": [50, 100]}, roles=T)
v.ch("redelivery_charge", "Re-delivery / re-attempt charge", "charge", "Second delivery attempt after consignee refusal/closure.", ["redelivery", "re-delivery", "reattempt", "second attempt"],
     ["redelivery", "reattempt", "re-attempt"], ["calc.flat", "calc.per_weight"], "flat or per kg with min", roles=T)
v.ch("diversion_rebooking", "Diversion / re-booking / address change charge", "charge", "Change of destination or consignee after booking; may include fresh freight for extra distance.",
     ["diversion", "re-booking", "address change", "change of destination"], ["diversion", "rebooking", "address change"], ["calc.flat", "calc.per_distance"], "admin fee + extra_km * rate", roles=T)
v.ch("to_pay_collection_charge", "To-pay service charge", "charge", "Extra charged on to-pay LRs for collecting freight at destination.", ["to pay charges", "topay charge", "freight collect fee"],
     ["to pay", "topay"], ["calc.flat", "calc.percent_of_freight"], "flat per LR or freight * pct/100", al={"hi_latn": ["to-pay kharcha"]}, rng={"INR_per_LR": [20, 100]}, roles=T)
v.ch("hazardous_surcharge", "Hazardous / DG surcharge", "charge", "Surcharge for dangerous goods (flammables, gases, chemicals) needing TREM card, trained driver, placards (CMVR hazardous goods rules).",
     ["hazardous surcharge", "DG surcharge", "dangerous goods", "HAZ", "inflammable"], ["hazardous", "DG", "inflammable", "HAZ"], ["calc.percent_of_freight", "calc.per_weight"], "freight * pct/100",
     rng={"pct_of_freight": [10, 50]}, roles=T)
v.ch("reefer_surcharge", "Reefer / temperature-controlled surcharge", "charge", "Premium for refrigerated trucks (genset fuel, temperature logging).", ["reefer", "temperature controlled", "cold chain surcharge", "genset"],
     ["reefer", "cold chain", "temp controlled", "genset"], ["calc.per_trip", "calc.per_time"], "trip premium or genset hours * rate", roles=T)
v.ch("container_trailer_movement", "Container trailer movement (port/CFS/ICD)", "base_value", "Per-container trip charges for moving import/export containers between port, CFS, ICD and factory; includes empty return.",
     ["container movement", "trailer charges", "port to factory", "CFS to factory", "empty return", "transportation 20ft/40ft"], ["trailer", "container movement", "20'", "40'", "empty return"],
     ["calc.per_container", "calc.per_trip"], "containers * rate_per_container (by size, distance slab, weight slab)", rx=["(?i)\\b(20|40)\\s*(ft|'|gp|hc)\\b"], rng={"INR_per_20ft_JNPT_to_Bhiwandi": [12000, 22000]},
     gst="own_rate", rate=5, sac="996791", tnotes=GTA_TT + " Transport of export goods from factory to port is domestic GTA service (no export zero-rating).", conf="statutory", roles=T)
v.ch("weight_difference_debit", "Weight difference / under-declaration debit", "adjustment", "Extra freight when re-weighment at hub shows higher weight than declared.",
     ["weight difference", "excess weight", "re-weighment difference", "under declaration"], ["weight difference", "excess weight", "re-weigh"], ["calc.per_weight"], "(reweighed_kg - declared_kg) * rate",
     al={"hi_latn": ["wajan farak", "vajan fark"]}, roles=T)
v.ch("driver_bhatta", "Driver bhatta / khuraki (in dedicated hire)", "charge", "Driver daily allowance/food billed separately in dedicated vehicle or per-km contracts.",
     ["driver allowance", "driver bata", "DA", "batta", "night halt"], ["bhatta", "bata", "batta", "driver allowance", "khuraki"], ["calc.per_time"], "days * rate_per_day",
     al={"hi_latn": ["bhatta", "bhatta kharcha", "khuraki", "khoraki"], "ta_latn": ["bata", "batta"], "te_latn": ["bata"], "kn_latn": ["bata"]}, rng={"INR_per_day": [300, 800]}, roles=T)
v.ch("union_labour_charge", "Union labour / mathadi levy", "charge", "Loading/unloading by registered headload/mathadi/union workers with board levy (Maharashtra Mathadi Board, Kerala headload workers).",
     ["mathadi", "mathadi levy", "union charges", "headload charges", "board levy", "loading union"], ["mathadi", "headload", "union", "levy"], ["calc.per_weight", "calc.per_piece", "calc.percent_of_base"],
     "wages_per_tonne_or_bag * qty * (1 + board_levy_pct/100)", al={"mr": ["माथाडी"], "mr_latn": ["mathadi", "mathaadi", "hamal"], "ml_latn": ["chumattu kooli", "headload kooli"], "hi_latn": ["union kharcha", "palledari"]},
     rx=["(?i)\\bmath(a|aa)di\\b", "(?i)head\\s*load"], gst="follows_principal", tnotes="If paid to the Board/workers and recovered at actuals, pure-agent possible; if built into transport charge → freight rate. Loading/unloading of agricultural produce is exempt.", conf="regional_practice", roles=T, states=["state.MH", "state.KL"])
v.ch("nokkukooli_not_billable", "Nokkukooli ('gawking wages') – not billable", "informational", "Kerala practice of union workers demanding wages for loading they did not do; prohibited by state order and courts. Flag; never normalise.",
     ["nokkukooli", "gawking wages", "idle union wages"], ["nokkukooli", "nokku kooli"], ["calc.manual"], "exclude", al={"ml": ["നോക്കുകൂലി"], "ml_latn": ["nokkukooli", "nokku kooli"]}, gst="not_applicable", inval=False,
     tnotes="Banned in Kerala (state order 2018; High Court directions – verify).", conf="verify", roles=T, states=["state.KL"])
v.ch("gst_gta_rcm_note", "GST on GTA payable by recipient (RCM legend)", "tax", "LR/freight bill shows no GST but states that tax is payable by consignor/consignee under reverse charge at 5%.",
     ["GST payable under reverse charge", "RCM", "tax payable by recipient", "GST @5% payable by consignee"], ["reverse charge", "RCM", "payable by consignee", "payable by consignor"], ["calc.percent_of_subtotal"],
     "taxable_freight * 5/100 (paid by recipient in cash, ITC available to recipient)", rx=["(?i)reverse\\s*charge", "(?i)\\bR\\.?C\\.?M\\b"], gst="rcm", rate=5, inval=False, sac="996791",
     tnotes="Recipient (factory, society, co-op, registered person, body corporate, partnership/LLP, registered casual person) pays IGST or CGST+SGST in cash and may take ITC. Invoice total excludes this tax.", conf="statutory", roles=T)
v.ch("gst_gta_forward", "GST charged by GTA (forward charge 5% / 18%)", "tax", "GTA that opted forward charge charges GST on the bill: 5% (no ITC) or 18% (with ITC).",
     ["CGST", "SGST", "IGST", "GST @5%", "GST @18%", "forward charge"], ["CGST", "SGST", "IGST", "GST"], ["calc.percent_of_subtotal"], "taxable_value * (5 | 18)/100 split CGST+SGST intra-state else IGST",
     gst="own_rate", rate=5, inval=False, sac="996791", tnotes="Requires Annexure V declaration for the FY (verify current filing window). The 12% with-ITC option was replaced by 18% from 22 Sep 2025.", conf="verify", roles=T)
v.ch("tds_194c", "TDS on freight (194C / 2025 Act s.393)", "tax_withholding", "Payer deducts 1% (individual/HUF transporter) or 2% (others) on freight excl. GST; nil for transporters owning ≤10 goods carriages who furnish PAN declaration.",
     ["TDS", "TDS 194C", "TDS on freight", "TDS @1%", "TDS @2%"], ["TDS", "194C", "393"], ["calc.percent_of_subtotal"], "freight_excl_gst * (1 | 2)/100 unless 194C(6) declaration or below ₹30,000 single / ₹1,00,000 aggregate",
     al={"hi_latn": ["TDS kata", "tds katauti"]}, rx=["(?i)t\\.?d\\.?s", "(?i)194\\s*c"], gst="not_applicable", inval=False,
     tnotes="it_1961: 194C (194C(6) exemption for ≤10 goods carriages with PAN declaration); it_2025: section 393(1) Table – contractor payments, exemption carried as a condition/note (verify sl. no. and wording). TDS on value excluding GST when GST shown separately (CBDT Circular 23/2017).", conf="verify", roles=["role.transporter"], ledger="TDS Receivable (transporter) / TDS Payable (payer)", side="dr")
v.ch("gst_tds_sec51", "GST TDS 2% by Govt/PSU recipient", "tax_withholding", "Govt departments/PSUs deduct 2% GST-TDS on taxable contract value > ₹2.5 lakh (not where GTA tax is under RCM).",
     ["GST TDS", "TDS under GST", "section 51"], ["GST TDS", "sec 51"], ["calc.percent_of_subtotal"], "taxable_value * 2/100 (1% CGST + 1% SGST or 2% IGST)", gst="not_applicable", inval=False,
     tnotes="Not applicable when the supply is under RCM; GTA services to govt bodies registered only for TDS are exempt (verify).", conf="verify", roles=T, scales=["scale.small", "scale.medium", "scale.large", "scale.enterprise_listed"])

# ---------------- assemble
data = {
 "id": "vert.road_transport_gta",
 "name": "Road transport – goods transport agencies (GTA), fleet owners, truck brokers, PTL/FTL carriers",
 "sector": "services",
 "summary": "Billing for carriage of goods by road in India: from a single owner-driver's handwritten bilty and a Transport-Nagar booking office to fleet owners, truck brokers and national PTL/FTL carriers with TMS-generated LRs and freight bills. Key decisions: is the supplier a GTA (issues consignment note) or not (exempt); FTL vs PTL pricing (trip / per MT / per km / per kg / per package with minimums and CFT-based chargeable weight); LR payment basis (paid / to-pay / TBB); GST option (5% RCM, 5% forward, 18% forward with ITC); accessorial charges (docket, FOV, DC/DD, ODA, detention, hamali, toll); and settlement mechanics with market vehicles (lorry hire, advance, balance on POD, munshiana, TDS 194C(6) exemption, shortage/damage deductions).",
 "subsegments": [
  {"id": "vert.road_transport_gta.owner_driver", "name": "Single-truck owner / owner-driver", "notes": "1–2 trucks, often unregistered; hires vehicle to traders or GTAs.",
   "billing_specifics": ["No consignment note → not a GTA → exempt from GST", "Kacha parchi or handwritten bilty book from local stationer", "Trip rate negotiated per load; advance in cash/diesel at loading, balance on delivery", "Gives PAN + 194C(6) declaration so no TDS", "Driver's diary holds toll, mamool, food – not on the bill"]},
  {"id": "vert.road_transport_gta.fleet_owner_ftl", "name": "Fleet owner – FTL contract carrier", "notes": "10–500 trucks; contracts with manufacturers (cement, steel, FMCG, auto).",
   "billing_specifics": ["Monthly freight bill listing LR-wise trips with tonnage", "Rate per MT per route or per trip by vehicle type; diesel escalation clause", "GST 5% RCM is default for corporate customers; some opt 18% forward to claim ITC on trucks/tyres", "Detention after 24/48 h free time; shortage tolerance per contract", "Exempt from e-invoice as GTA (verify) even if AATO > ₹5 cr"]},
  {"id": "vert.road_transport_gta.ptl_network", "name": "PTL / LTL network carrier (surface express)", "notes": "Hub-and-spoke B2B part-load (VRL, TCI Freight, Safexpress, Gati, Delhivery B2B, Rivigo-type).",
   "billing_specifics": ["Per-kg rate by origin–destination zone with minimum chargeable weight per LR (20–50 kg)", "Chargeable weight = max(actual, CFT × kg/CFT)", "Docket, FOV/ROV, fuel surcharge %, ODA, DC/DD, appointment, COD/DOD", "TMS-generated docket with barcode; consolidated monthly invoice for TBB customers", "Often opt 18% forward charge for ITC"]},
  {"id": "vert.road_transport_gta.transport_nagar_booking", "name": "Transport-Nagar booking agency / parcel booking office", "notes": "Booking office in a transport hub consolidating smalls for a route, using attached/market trucks.",
   "billing_specifics": ["Bilty book with paid/to-pay/TBB columns; per nag or per quintal rate", "Hamali, bilty charge, statistical charge, godown demurrage after 3–7 days", "Lorry hire challan to market truck with munshiana and advance", "Mix of registered GTA (5% RCM) and unregistered small booking offices"]},
  {"id": "vert.road_transport_gta.truck_broker", "name": "Truck broker / fleet agent / load aggregator", "notes": "Arranges market trucks for shippers or GTAs; earns commission or spread; digital freight marketplaces at enterprise end.",
   "billing_specifics": ["Commission (dalali) per truck or % of freight; 18% GST as brokerage if no LR issued", "If broker issues own LR → becomes GTA (5%/18% options)", "Pays owner advance + balance on POD; deducts munshiana, late POD penalty", "TDS 194H on commission received from shipper (verify 2025-Act sl. no.)"]},
  {"id": "vert.road_transport_gta.odc_project", "name": "ODC / project cargo / heavy haul", "notes": "Hydraulic axles, low-bed trailers; permits and escorts.",
   "billing_specifics": ["Lump-sum or per km per axle; route survey, permits, escort, crane at actuals or bundled", "E-way bill validity 20 km/day for ODC", "Detention per day per trailer high (₹10k+)"]},
  {"id": "vert.road_transport_gta.container_trailer", "name": "Container trailer / port haulage", "notes": "Port–CFS–ICD–factory container movements.",
   "billing_specifics": ["Per container by size (20/40) and weight slab; empty return to yard included or separate", "Detention at factory per day; toll and port entry fees", "GTA 5% RCM typical"]},
  {"id": "vert.road_transport_gta.dedicated_fleet", "name": "Dedicated / attached fleet on monthly hire", "notes": "Vehicles attached to a customer for a month with minimum km.",
   "billing_specifics": ["Fixed monthly + per km beyond minimum + driver bhatta", "Classification GTA vs renting of goods carriage with operator (SAC 996601, 18%) depends on consignment note & control – verify"]},
  {"id": "vert.road_transport_gta.tanker_bulk", "name": "Tanker / bulker / tipper", "notes": "Liquids, LPG, cement bulkers, mining tippers.",
   "billing_specifics": ["Per MT or per KL per km; transit loss tolerance (e.g. 0.1–0.5%)", "Hazardous surcharge; tipper per trip in mines (royalty/transit pass with goods, not freight)"]},
  {"id": "vert.road_transport_gta.reefer", "name": "Reefer / cold-chain trucking", "notes": "Pharma, dairy, frozen food.", "billing_specifics": ["Trip rate + genset charge; temperature logs; transport of milk exempt by GTA"]},
  {"id": "vert.road_transport_gta.intra_city_lcv", "name": "Intra-city LCV / mini-truck (tempo, Tata Ace, 407)", "notes": "Hourly/trip pricing; app aggregators.",
   "billing_specifics": ["Base fare + per km + waiting per minute/hour + loading help", "Aggregator platform fee 18%; driver-partner usually not a GTA"]}
 ],
 "typical_roles": ["role.transporter", "role.broker", "role.commission_agent", "role.aggregator", "role.service_provider", "role.contractor", "role.sub_contractor", "role.freight_forwarder"],
 "typical_channels": ["chan.b2b_credit", "chan.b2b_cash", "chan.b2g_tender", "chan.gem_portal", "chan.institutional"],
 "hsn_sac": [
  {"code": "9965", "description": "Goods transport services", "gst_rate_pct": 5, "notes": "GTA: 5% (RCM or forward, no ITC) or 18% forward with ITC.", "confidence": "statutory"},
  {"code": "996511", "description": "Road transport services of goods (trucks, trailers, refrigerated vehicles, man/animal drawn)", "gst_rate_pct": 0, "notes": "Exempt when not by a GTA/courier (owner-driver without consignment note); else GTA rates.", "confidence": "common_practice"},
  {"code": "996791", "description": "Goods transport agency services for road transport", "gst_rate_pct": 5, "notes": "Most common SAC on GTA bills; 18% if opted with ITC.", "confidence": "common_practice"},
  {"code": "996792", "description": "Goods transport brokerage services", "gst_rate_pct": 18, "notes": "Broker not issuing consignment note.", "confidence": "verify"},
  {"code": "996601", "description": "Rental services of road vehicles (incl. trucks) with or without operator", "gst_rate_pct": 18, "notes": "Renting goods carriage with operator to non-GTA; exempt when hired to a GTA. Verify any 5% option post GST 2.0.", "confidence": "verify"},
  {"code": "996719", "description": "Other cargo and baggage handling (loading/unloading)", "gst_rate_pct": 18, "notes": "Standalone loading/unloading; agri produce handling exempt.", "confidence": "common_practice"},
  {"code": "996729", "description": "Other storage and warehousing", "gst_rate_pct": 18, "notes": "Standalone godown storage by transporter.", "confidence": "common_practice"},
  {"code": "996813", "description": "Local delivery services", "gst_rate_pct": 18, "notes": "Intra-city delivery apps that are not GTA.", "confidence": "verify"}
 ],
 "billing_models": ["bm.per_trip", "bm.per_km", "bm.weight_based", "bm.chargeable_weight", "bm.per_piece", "bm.volume_based", "bm.contract_rate", "bm.commission", "bm.time_based", "bm.running_account", "bm.percentage_of_value"],
 "header_fields": v.hfields,
 "line_item_fields": v.lfields,
 "charge_elements": v.charges,
 "uses_universal_charges": ["chg.base_price", "chg.loading", "chg.unloading", "chg.hamali_labour", "chg.handling", "chg.fuel_surcharge", "chg.toll", "chg.insurance_transit", "chg.weighment", "chg.detention", "chg.demurrage", "chg.cod_fee", "chg.documentation_fee", "chg.surcharge", "chg.damage_deduction", "chg.shortage_deduction", "chg.liquidated_damages", "chg.advance_adjusted", "chg.previous_balance", "chg.credit_note_adjusted", "chg.reimbursement_pure_agent", "chg.brokerage_commission", "chg.late_payment_interest", "chg.round_off", "chg.cgst", "chg.sgst", "chg.utgst", "chg.igst", "chg.tds_income_tax", "chg.gst_tds"],
 "computation_order": steps(
  ("Classify supplier", "consignment_note_issued ? GTA : (vehicle hired with driver to GTA ? exempt_hire : not_GTA_exempt)", "is_gta"),
  ("Volume (PTL)", "cft = Σ(L_cm×B_cm×H_cm)/28316.8  (inches: /1728)", "cft"),
  ("Chargeable weight (PTL)", "round_up(max(actual_kg, cft × cft_factor, min_charged_kg_per_LR), 5 or 10 kg)", "charged_weight", "cft_factor typically 6–10 kg/CFT; FTL uses vehicle min guarantee"),
  ("Base freight", "FTL: trips × trip_rate | per MT: charged_mt × rate | per km: max(km, min_km) × rate | PTL: charged_kg × zone_rate | per package: pkgs × rate", "base_freight"),
  ("Minimum freight", "freight = max(base_freight, min_freight_per_LR)", "freight"),
  ("Diesel escalation", "freight × esc_pct_per_₹1/100 × (D_now − D_base) when |ΔD| > threshold (or fuel_share × ΔD/D_base)", "escalation"),
  ("Fuel surcharge (PTL)", "freight × fsc_pct/100", "fsc"),
  ("Value-based charges", "FOV = max(min_fov, declared_value × fov_pct/100); carrier's risk similarly", "fov"),
  ("Per-LR fixed charges", "docket + statistical + e-way bill service + to-pay charge", "fixed_chg"),
  ("Accessorials", "DC + DD + ODA + hamali/mathadi + appointment + Sunday + COD/DOD + heavy-piece + multi-point + tarpaulin", "accessorials"),
  ("Time-based", "detention = max(0, days − free_days) × rate/day; waiting = max(0, hrs − free_hrs) × rate/hr; godown demurrage = max(0, days − free) × rate", "time_charges"),
  ("Reimbursements", "toll/green tax/permits: inside taxable value unless rule-33 pure-agent conditions met", "reimb"),
  ("Taxable value", "freight + escalation + fsc + fov + fixed_chg + accessorials + time_charges + taxable reimb", "taxable_value"),
  ("GST", "exempt → 0 | RCM → 0 on bill, recipient pays 5% | FCM5 → 5% | FCM18 → 18%; CGST+SGST if origin state = recipient POS state (POS = recipient location if registered, else place where goods handed over), else IGST", "gst"),
  ("Invoice total", "taxable_value + gst (forward) + pure-agent reimbursements ± round_off", "invoice_total"),
  ("Payer withholding", "TDS = taxable_value × 1%/2% (nil with 194C(6) declaration); GST-TDS 2% for govt payers on forward-charge bills > ₹2.5 L", "tds"),
  ("Claims", "shortage = max(0, short − tolerance) × goods_rate; damage; late delivery; late POD", "deductions"),
  ("Net payable", "invoice_total − tds − deductions − advances", "net_payable"),
  ("Lorry-hire settlement (cost side)", "balance_to_owner = lorry_hire − cash_adv − diesel_adv − munshiana − TDS_if_any − late_POD − shortage", "owner_balance")
 ),
 "documents": [
  {"doc": "doc.tax_invoice", "when": "Consignor's goods invoice that travels with the goods; also GTA's freight invoice under forward charge", "mandatory": True},
  {"doc": "doc.e_way_bill", "when": "Goods value > ₹50,000 inter-state (intra-state limit per state); Part A by consignor/consignee/transporter, Part B vehicle no. by transporter", "mandatory": True},
  {"doc": "doc.consignment_note", "when": "Issued by GTA for every consignment – its issue is what makes the supplier a GTA", "mandatory": True},
  {"doc": "doc.lorry_receipt", "when": "Same document called LR/GR/bilty; 3–4 copies (consignor, consignee, driver/lorry, office)", "mandatory": True},
  {"doc": "doc.loading_slip", "when": "Vehicle placement/loading memo with seal no., weight, time-in/out", "mandatory": False},
  {"doc": "doc.weighbridge_slip", "when": "Bulk FTL billed on weight; tare/gross at dharam kanta", "mandatory": False},
  {"doc": "doc.pod", "when": "Signed & stamped consignee copy / e-POD – triggers balance payment and TBB billing", "mandatory": True},
  {"doc": "doc.freight_bill", "when": "Periodic bill for TBB customers listing LRs; carries RCM/forward legend and SAC", "mandatory": True},
  {"doc": "doc.payment_voucher", "when": "Lorry hire challan / hire slip to market vehicle owner (advance + balance)", "mandatory": False},
  {"doc": "doc.self_invoice_rcm", "when": "Recipient paying RCM to an unregistered GTA issues self-invoice (rule 46 / sec 31(3)(f))", "mandatory": False},
  {"doc": "doc.debit_note", "when": "Shipper raises for shortage/damage/late delivery claims", "mandatory": False},
  {"doc": "doc.credit_note", "when": "GTA issues for de-escalation or rate revision", "mandatory": False},
  {"doc": "doc.cash_receipt", "when": "To-pay freight collected at destination godown", "mandatory": False},
  {"doc": "doc.delivery_challan", "when": "Goods moved without sale (stock transfer, job work, approval) travel with challan + e-way bill", "mandatory": False},
  {"doc": "doc.insurance_policy", "when": "Marine-inland transit policy (shipper's open policy or carrier's)", "mandatory": False},
  {"doc": "doc.insurance_claim_invoice", "when": "Claim against insurer for transit loss", "mandatory": False},
  {"doc": "doc.tds_certificate", "when": "Form 16A equivalent to transporter for TDS deducted", "mandatory": False},
  {"doc": "doc.statement_of_account", "when": "Monthly ledger reconciliation with TBB customers", "mandatory": False},
  {"doc": "doc.gate_pass", "when": "Factory exit/entry for vehicles", "mandatory": False},
  {"doc": "doc.e_invoice_irn", "when": "Not required for GTA services (GTA excluded from e-invoicing – verify); required for goods invoices of AATO > ₹5 cr consignors", "mandatory": False}
 ],
 "document_flows": [
  {"name": "FTL contract load (registered shipper)", "flow": ["doc.purchase_order", "doc.tax_invoice", "doc.e_way_bill", "doc.consignment_note", "doc.loading_slip", "doc.weighbridge_slip", "doc.pod", "doc.freight_bill", "doc.debit_note", "doc.tds_certificate"]},
  {"name": "Market vehicle via broker", "flow": ["doc.consignment_note", "doc.payment_voucher", "doc.pod", "doc.payment_voucher"], "notes": "Lorry hire challan with advance; balance voucher after POD with deductions."},
  {"name": "PTL to-pay parcel", "flow": ["doc.tax_invoice", "doc.e_way_bill", "doc.lorry_receipt", "doc.cash_receipt", "doc.pod"]},
  {"name": "Stock transfer by own fleet", "flow": ["doc.delivery_challan", "doc.e_way_bill", "doc.pod"], "notes": "No freight bill – own vehicle; e-way bill transporter id = own GSTIN."}
 ],
 "taxes": [
  {"tax": "tax.gst.rcm", "when": "GTA (not opted forward) supplies to factory, society, co-op, registered person, body corporate, partnership firm, registered casual person", "notes": "5%; recipient pays in cash; ITC available to recipient."},
  {"tax": "tax.gst.cgst", "when": "Forward-charge GTA, intra-state (POS = recipient location if registered)", "notes": "2.5% or 9%"},
  {"tax": "tax.gst.sgst", "when": "Forward-charge GTA, intra-state", "notes": "2.5% or 9%"},
  {"tax": "tax.gst.utgst", "when": "Intra-UT supply", "notes": ""},
  {"tax": "tax.gst.igst", "when": "Inter-state forward-charge GTA or RCM by recipient in another state", "notes": "5% or 18%"},
  {"tax": "tax.gst.tds_sec51", "when": "Govt/PSU recipients, forward-charge bills > ₹2.5 L", "notes": "2%"},
  {"tax": "tax.it.tds", "when": "Payments to transporters/brokers", "notes": "it_1961: 194C (1%/2%; 194C(6) nil for ≤10 goods carriages with PAN declaration), 194H (2% commission); it_2025: section 393(1) Table entries (verify sl. nos.)"},
  {"tax": "tax.state.green_tax", "when": "City-entry environment charges (Delhi ECC) / state green tax on old vehicles", "notes": "Paid by vehicle operator; recovered within freight"},
  {"tax": "tax.state.road_tax", "when": "Vehicle owner's motor vehicle tax / permit fees", "notes": "Owner's cost, never a separate invoice line except dedicated hire"}
 ],
 "compliance": v.comps,
 "scale_variations": {
  "scale.nano": "Owner-driver or 1–3 truck owner, unregistered: no GST (not a GTA if no consignment note, or turnover below threshold), handwritten bilty from a stationer's book or a WhatsApp photo of a kacha parchi showing 'bhada', 'advance', 'baki'. Trip rate only; hamali paid in cash by consignor; toll and mamool in driver's diary. Paid via UPI/cash; PAN + 194C(6) declaration given to corporate payers. Freight often settled by broker who deducts munshiana.",
  "scale.micro": "Transport-Nagar booking agency or 5–20 truck fleet, GST registered as GTA, default 5% RCM. Pre-printed LR book in triplicate with paid/to-pay/TBB boxes; Tally or Busy for freight bills; per nag/per quintal rates with hamali, bilty, statistical charges; lorry hire challans to market trucks. E-way bill Part B updated on portal/app.",
  "scale.small": "Regional fleet owner / contract carrier (20–100 trucks): monthly LR-wise freight bills, rate contract per MT/route with diesel escalation, detention after free time, shortage tolerance. May opt 18% forward charge to recover ITC on trucks/tyres. GPS/FASTag statements; TMS-lite software.",
  "scale.medium": "Multi-state PTL/FTL operator (100–500 trucks plus market vehicles): TMS-generated barcoded dockets, zone-wise per-kg rates with CFT conversion, docket/FOV/FSC/ODA/DC/DD; consolidated monthly invoice per customer; e-POD; GST forward 18% common; TDS reconciliation via 26AS/AIS.",
  "scale.large": "National carrier/3PL: ERP+TMS, API e-way bill and e-POD, customer portals, multi-GSTIN registrations, contract rate engines with fuel indices, SLA-based penalties, auto debit notes; GTA services excluded from e-invoicing (verify) though many still generate IRN-like structured invoices.",
  "scale.enterprise_listed": "Listed logistics companies (e.g. TCI, VRL, Gati, Delhivery, Mahindra Logistics-type) and digital freight marketplaces: segment-level billing (express, FTL, contract logistics), Ind-AS revenue recognition per POD, centralised billing, RCM vs FCM decided per customer & GSTIN, audit trails, related-party disclosures; shipper side uses freight audit & pay platforms."
 },
 "role_variations": {
  "role.transporter": "GTA issues consignment note and freight bill; chooses RCM/FCM option yearly; pays lorry hire to market vehicles (exempt).",
  "role.broker": "Arranges trucks, earns commission/spread; 18% on brokerage if no LR; deducts munshiana and late-POD penalty from owner; pays balance on POD.",
  "role.commission_agent": "Booking agent at a Transport Nagar for a carrier, earns % commission on bookings (18%, TDS 194H).",
  "role.manufacturer": "As consignor: generates e-way bill, pays freight (paid/TBB) and RCM; deducts TDS 194C; raises shortage debit notes.",
  "role.wholesaler": "As consignee on to-pay LRs: pays freight at godown; must pay RCM if registered and GTA not on forward charge.",
  "role.aggregator": "Freight marketplace/app: platform fee 18%; may act as GTA by issuing LRs; collects from shipper, pays carriers.",
  "role.freight_forwarder": "Buys road legs from GTAs as part of multimodal/export moves; GTA service received by forwarder is input.",
  "role.sub_contractor": "GTA subcontracting to another GTA: GTA-to-GTA service – forward-charge GTA can take ITC of such input service even at 5%.",
  "role.contractor": "Dedicated fleet/logistics contractor under a works or service contract with monthly bills."
 },
 "state_variations": [
  sv("state.DL", "Sanjay Gandhi Transport Nagar (SGTN), Azadpur, Okhla – largest North India booking hubs. ECC/green tax + MCD toll at Delhi entry points for commercial vehicles; no-entry hours for trucks. Munshiana and per-nag bilty common.", ["munshiana", "ECC", "MCD toll", "SGTN"]),
  sv("state.MH", "Mathadi workers (Maharashtra Mathadi, Hamal and Other Manual Workers Act 1969) handle loading/unloading in notified markets/areas with board levy; Bhiwandi, Kalamboli, Wadala truck terminal, Nagpur transport hub; octroi/LBT legacy until 2017 (invoices may still show 'jakat').", ["mathadi", "hamali", "jakat", "bhade"]),
  sv("state.GJ", "Surat/Ahmedabad (Narol, Aslali) textile parcel transporters bill per bundle/gaanth; Kandla/Mundra container trailers; RTO checkposts closed (verify).", ["bhadu", "gaanth", "majuri"]),
  sv("state.RJ", "Kishangarh marble/granite and Jaipur Transport Nagar; 'palledari' for loading labour; per-ton rates for stone; owner-driver heavy.", ["palledari", "bhada"]),
  sv("state.PB", "Ludhiana/Jalandhar transport nagars; truck unions (cartel 'union' booking) were dissolved by state order in 2017 but legacy 'union charges' appear in quotes – verify; Mandi Gobindgarh steel per MT freight.", ["truck union", "bhaada"], "verify"),
  sv("state.HP", "Truck operators' unions historically controlled cement plant freight (Darlaghat, Barmana) with union-fixed per-tonne-km rates – disputes and govt-fixed rates (verify current position).", ["truck union", "per tonne km"], "verify"),
  sv("state.UK", "Hilly-route surcharge and empty return; Rudrapur/Haridwar SIDCUL industrial loads.", ["pahadi rate"]),
  sv("state.UP", "Kanpur, Lucknow, Agra transport nagars; per-quintal parcel rates; mandi produce movements (GTA transport of agri produce exempt).", ["bhada", "palledari"]),
  sv("state.KL", "Headload Workers Act and welfare board – registered headload workers' wages; nokkukooli banned (verify); border with KA/TN via Walayar.", ["chumattu kooli", "nokkukooli"]),
  sv("state.TN", "Namakkal and Sankagiri lorry hubs (body building, owner-drivers, LPG tanker fleets); 'lorry vaadagai'; Chennai Madhavaram truck terminal; Tamil Nadu Lorry Owners' Federation rate guidelines.", ["vaadagai", "coolie", "bata"]),
  sv("state.KA", "Bengaluru Yeshwanthpur/Peenya transport hubs; DACC practice by southern PTL carriers; 'baadige', 'hamali'.", ["baadige", "hamali", "DACC"]),
  sv("state.AP", "Vijayawada Autonagar – large truck repair and booking hub; 'kiraya'.", ["kiraya", "coolie"]),
  sv("state.TS", "Hyderabad Autonagar; intra-state e-way bill threshold per state notification (see 06_states).", ["kiraya"]),
  sv("state.WB", "Kolkata Strand Road/Posta booking offices; Dankuni, Siliguri gateway to NE; 'bhara', 'kuli'.", ["bhara", "kuli"]),
  sv("state.AS", "Guwahati (Amingaon/Jalukbari) gateway; NE freight premium and empty return; Inner Line Permit needed for drivers entering AR, NL, MZ, MN.", ["ILP", "NE surcharge"]),
  sv("state.AR", "Inner Line Permit for non-local drivers/crews; hill road restrictions; high per-km rates.", ["ILP"]),
  sv("state.NL", "Inner Line Permit; freight premium; local 'taxes' by non-state groups are informal and not billable.", ["ILP"]),
  sv("state.MZ", "Inner Line Permit; long single-route haul from Silchar.", ["ILP"]),
  sv("state.MN", "ILP extended to Manipur (2019); highway blockades → detention claims common.", ["ILP"]),
  sv("state.TR", "Single NH link via Assam; freight premium.", []),
  sv("state.ML", "Coal/limestone trucking; per-trip rates; checkgate fees (verify).", [], "verify"),
  sv("state.SK", "Mountain routes via Siliguri; NH10 closures cause detention.", []),
  sv("state.JK", "Lakhanpur entry (toll on goods historically – verify current status); winter Jawahar tunnel/Zojila closures; special-category state.", ["Lakhanpur toll"], "verify"),
  sv("state.LA", "Seasonal road access via Zojila/Manali; very high freight; NE/J&K-type special zone in carrier tariffs.", []),
  sv("state.MP", "Indore Transport Nagar & Lohamandi; MP transport checkposts (being replaced – verify); 'palledari'.", ["palledari"], "verify"),
  sv("state.CG", "Raipur/Bhilai steel & coal per-MT trucking; union-linked loading at plants.", []),
  sv("state.JH", "Coal belt (Dhanbad) tipper/truck per-MT; mining transit pass accompanies goods.", ["transit pass"]),
  sv("state.OD", "Mining trucking (iron ore, Keonjhar/Joda) per MT with weighbridge; strict overloading enforcement.", []),
  sv("state.BR", "Patna/Muzaffarpur booking; lower e-way intra-state threshold history (verify in 06_states).", [], "verify"),
  sv("state.HR", "Gurugram/Manesar auto cluster milk-runs, Kundli; munshiana practice similar to Delhi.", ["munshiana"]),
  sv("state.CH", "Transport Area, Chandigarh – booking offices for Punjab/HP routes.", []),
  sv("state.GA", "Mining-ban legacy for ore trucks; tourism-season restrictions.", []),
  sv("state.AN", "Goods move by ship from Chennai/Kolkata/Vizag; road leg only on islands.", []),
  sv("state.LD", "No road freight market; sea/air only.", []),
  sv("state.PY", "Low-tax Union Territory; trucks registered in Puducherry common in TN routes (road tax arbitrage – verify).", [], "verify"),
  sv("state.DH", "Silvassa/Daman industrial cluster to Mumbai/Gujarat routes.", []),
  sv("state.OT", "Not applicable.", [])
 ],
 "regional_terms": [
  rt("bhada / bhaada / bhara", "hi_latn", c("freight_ftl_trip")), rt("kiraya", "hi_latn", c("freight_ftl_trip")), rt("gaadi bhada", "hi_latn", c("lorry_hire")),
  rt("bilty / builty / biltee", "hi_latn", "doc.lorry_receipt"), rt("GR (goods receipt)", "en", "doc.lorry_receipt", "North India name for LR"), rt("challan (lorry hire challan)", "hi_latn", c("lorry_hire")),
  rt("hamali", "hi_latn", "chg.hamali_labour"), rt("palledari", "hi_latn", "chg.hamali_labour", "Rajasthan/MP/UP"), rt("mathadi", "mr_latn", c("union_labour_charge")),
  rt("chungi", "hi_latn", c("checkpost_entry_legacy"), "Octroi/toll legacy; today may mean toll or informal"), rt("naka", "hi_latn", c("checkpost_entry_legacy")),
  rt("jakat", "mr_latn", c("checkpost_entry_legacy"), "Octroi in Maharashtra/Gujarat (legacy)"), rt("mamool / mamul", "hi_latn", c("mamool_informal"), "Informal; never billable"),
  rt("munshiana", "hi_latn", c("munshiana")), rt("dalali", "hi_latn", c("broker_commission")), rt("rukai / halting", "hi_latn", c("halting_detention")),
  rt("bhatta / khuraki", "hi_latn", c("driver_bhatta")), rt("tirpal", "hi_latn", c("tarpaulin_rope")), rt("nag", "hi_latn", f("packages")),
  rt("bori / katta", "hi_latn", f("package_type")), rt("gaanth", "gu_latn", f("package_type"), "bale/bundle"), rt("dharam kanta", "hi_latn", "doc.weighbridge_slip"),
  rt("kanta parchi", "hi_latn", "doc.weighbridge_slip"), rt("pahunch / pavti", "hi_latn", "doc.pod", "receipt/acknowledgement"), rt("baki / bakaya", "hi_latn", c("balance_on_pod")),
  rt("peshgi", "hi_latn", c("advance_to_driver")), rt("vaadagai", "ta_latn", c("freight_ftl_trip")), rt("baadige", "kn_latn", c("freight_ftl_trip")),
  rt("bhade", "mr_latn", c("freight_ftl_trip")), rt("bhadu", "gu_latn", c("freight_ftl_trip")), rt("bata / batta", "ta_latn", c("driver_bhatta")),
  rt("chumattu kooli", "ml_latn", c("union_labour_charge")), rt("nokkukooli", "ml_latn", c("nokkukooli_not_billable")), rt("khali wapsi", "hi_latn", c("empty_return")),
  rt("to-pay / topay", "en", f("lr_payment_type")), rt("TBB", "en", f("lr_payment_type"), "to be billed"), rt("chhota hathi", "hi_latn", f("vehicle_type"), "Tata Ace mini-truck"),
  rt("10 chakka / 12 chakka", "hi_latn", f("vehicle_type"), "10/12-wheeler"), rt("trala", "hi_latn", f("vehicle_type"), "trailer"), rt("wajan / vajan", "hi_latn", f("actual_weight")),
  rt("kata / katauti", "hi_latn", c("shortage_claim"), "deduction"), rt("diesel parchi", "hi_latn", c("diesel_advance"))
 ],
 "detection_signals": {
  "strong": ["LR No / GR No / bilty no", "consignor + consignee + vehicle no on one document", "GST payable by consignor/consignee", "said to contain", "owner's risk / carrier's risk", "freight to pay / TBB", "lorry hire challan", "munshiana", "SAC 996791", "e-way bill Part B vehicle number"],
  "medium": ["per MT", "PMT", "detention", "halting", "hamali", "docket charges", "FOV", "door delivery", "charged weight", "transport nagar", "bhada", "advance / balance"],
  "weak": ["freight", "transport", "truck", "km", "toll"],
  "hsn_prefixes": ["9965", "996511", "996791", "996792", "996601", "996719"],
  "units": ["unit.metric_ton", "unit.quintal", "unit.kilogram", "unit.trip", "unit.truckload", "unit.kilometre", "unit.cubic_foot", "unit.day", "unit.container_20", "unit.container_40"],
  "regex": {
   "vehicle_no": "(?i)\\b[A-Z]{2}[ -]?\\d{1,2}[ -]?[A-Z]{0,3}[ -]?\\d{4}\\b",
   "vehicle_no_bh": "\\b\\d{2}\\s?BH\\s?\\d{4}\\s?[A-Z]{1,2}\\b",
   "lr_no": "(?i)\\b(?:L\\.?R|G\\.?R|C\\.?N|bilty|builty|docket)\\s*(?:no\\.?|#|number)?\\s*[:\\-]?\\s*([A-Z0-9][A-Z0-9/\\-]{2,15})",
   "ewaybill_no": "(?i)(?:e-?way\\s*bill|EWB)\\s*(?:no\\.?)?\\s*[:\\-]?\\s*(\\d{12})",
   "gstin": "\\b\\d{2}[A-Z]{5}\\d{4}[A-Z][1-9A-Z]Z[0-9A-Z]\\b",
   "pan": "\\b[A-Z]{3}[PCHFATBLJG][A-Z]\\d{4}[A-Z]\\b",
   "rate_pmt": "(?i)(?:rs\\.?|₹)?\\s*\\d+(?:\\.\\d+)?\\s*(?:/|per)\\s*(?:mt|ton|tonne|qtl|kg|trip|km)"
  },
  "negative": ["passenger", "per seat", "ticket", "PNR", "fare per person", "airway bill", "bill of lading", "container freight station"]
 },
 "validation_rules": v.rules,
 "example_invoices": [],
 "edge_cases": [
  "Owner-driver who issues no consignment note is outside GTA – exempt; but if he prints 'bilty' or LR he becomes a GTA (registration threshold ₹20 L still applies).",
  "GTA under RCM supplying to an unregistered individual/HUF (e.g. household goods) – exempt; to an unregistered proprietor shop that is not a factory/body corporate/partnership – exempt (verify current entry).",
  "Same LR has consignor (registered) and consignee (unregistered): the person who pays freight is the RCM payer; for to-pay LRs to unregistered consignee, check whether consignor is liable (as 'person paying freight' rules) – verify.",
  "Transport of exempt goods (agri produce, milk, salt, food grains incl. flour/pulses/rice, organic manure, newspapers, relief material, defence equipment) by GTA is exempt; also consignments where freight in one carriage ≤ ₹1,500 or for a single consignee ≤ ₹750 (verify).",
  "GTA opted 18% forward charge but bills a customer who expects RCM – customer must not self-assess RCM again; check bill legend.",
  "Freight shown inside a supplier's goods invoice ('freight extra @ ₹2/kg') is composite with goods and taxed at goods rate, not 5%.",
  "Diesel escalation computed on base freight only, not on detention/hamali; de-escalation months produce credit notes.",
  "Toll recovered separately at actuals on a 5% RCM freight bill: usually still part of GTA value (recipient pays RCM on it too) unless pure-agent conditions met.",
  "Market-vehicle owner's PAN declaration under 194C(6) must be held by the payer; without it TDS 1%/2% applies; under the 2025 Act check the equivalent condition wording.",
  "Cash payments to truck owners above the 40A(3) limit (₹35,000 per day for plying/hiring goods carriages under the 1961 Act) are disallowed – verify 2025-Act equivalent.",
  "Shortage within tolerance (e.g. 0.25% cement, 0.5% grains) is not deductible; beyond tolerance at invoice rate – disputes over 'loaded weight vs received weight'.",
  "E-way bill expired in transit due to breakdown: transporter must extend within 8 hours of expiry; detention due to tax detention (sec 129) is a dispute – usually not billable to consignee unless contract says.",
  "Driver's trip sheet lines like 'entry', 'mamool', 'RTO 500' must be excluded from freight value and from expense claims shown on invoices.",
  "PTL docket shows 'Chg Wt 380' while actual 220 kg because of CFT conversion – valid; flag if chargeable < actual.",
  "Interstate GTA with registrations in multiple states issues freight bill from booking state; POS for registered recipient = recipient's location (sec 12(8)) – IGST vs CGST/SGST mismatches common."
 ],
 "related_verticals": ["vert.courier_express_parcel", "vert.rail_freight_multimodal", "vert.warehousing_cold_storage_3pl", "vert.packers_movers", "vert.ocean_shipping_freight_forwarding", "vert.air_freight_cargo", "vert.import_export_trade", "vert.cement_building_materials", "vert.steel_metals_scrap", "vert.agri_mandi_apmc", "vert.fmcg_distribution", "vert.petroleum_fuel_gas", "vert.equipment_rental_hire", "vert.mining_coal_minerals"],
 "sources_to_verify": [
  "CBIC Notification 11/2017-CTR (rates) as amended incl. GST 2.0 rate notifications of Sep 2025 – GTA 5%/18% options",
  "CBIC Notification 12/2017-CTR – exemptions for road transport other than GTA/courier, GTA exemptions (agri produce, milk, salt, food grain, ₹1,500/₹750 thresholds, unregistered recipients), hiring of vehicle to GTA",
  "CBIC Notification 13/2017-CTR – RCM on GTA and list of notified recipients",
  "Annexure V / Annexure VI GTA option declarations – current filing window on GST portal",
  "Rule 138 CGST Rules – e-way bill, Part B, validity, ODC 20 km/day; state intra-state thresholds",
  "E-invoice exclusion list for GTA (CBIC notification on e-invoicing exemptions)",
  "Income-tax Act 2025 section 393 table – contractor payments and the ≤10 goods carriages exemption; section 40A(3)-equivalent cash limit",
  "CBDT Circular 23/2017 – TDS on amount excluding GST",
  "Carriage by Road Act 2007 and Carriage by Road Rules 2011 – common carrier registration, consignment note, liability limits",
  "Maharashtra Mathadi, Hamal and Other Manual Workers Act 1969 – board levy rates",
  "Delhi ECC rates for commercial vehicles (Supreme Court orders / EPCA / CAQM)",
  "CBIC circular on liquidated damages / compensation (2024) for shortage and late-delivery deductions"
 ]
}

# compliance
v.comp("gta_option_declaration", "GTA forward-charge option (Annexure V) / revert (Annexure VI)", "GTA wanting to charge GST itself at 5% or 18%",
       "Declaration filed for the financial year (by 31 March of the preceding FY; new GTAs within 45 days of starting/registration – verify window); option continues unless reverted via Annexure VI.", "verify")
v.comp("rcm_payment", "RCM payment by notified recipients", "Registered recipient/factory/body corporate/partnership/society/co-op receives GTA service under RCM",
       "Pay 5% in cash in GSTR-3B table 3.1(d); ITC in 4A(3); self-invoice if GTA unregistered; payment voucher on payment.", "statutory")
v.comp("consignment_note_contents", "Consignment note particulars", "Every GTA consignment",
       "Serial no., names of consignor & consignee, registration no. of vehicle, details of goods, place of origin & destination, GSTIN of person liable to pay tax (consignor/consignee/GTA).", "common_practice")
v.comp("eway_bill", "E-way bill Part A/B", "Movement of goods > ₹50,000 (state intra-state limits vary)",
       "Transporter updates Part B (vehicle) before movement; Part B not needed for movement up to 50 km within state from consignor's place to transporter's place (verify); validity 200 km/day normal, 20 km/day ODC; extension within 8 hours of expiry; consolidated EWB for multiple consignments in one vehicle.", "statutory")
v.comp("common_carrier_registration", "Common carrier registration (Carriage by Road Act 2007)", "Persons engaged in common-carrier business",
       "Registration with state transport authority; issue goods forwarding note/consignment note; liability rules (verify limits).", "verify")
v.comp("tds_194c_declaration", "TDS 194C and ≤10 goods carriage declaration", "Payer pays transporter/owner beyond threshold",
       "Deduct 1%/2% (it_1961 194C; it_2025 s.393 Table – verify sl. no.); nil if owner furnishes PAN and declaration of owning ≤10 goods carriages; report PAN in TDS return.", "verify")
v.comp("permits", "National permit / goods carriage permit / fitness / PUC", "Vehicles plying commercially", "Owner obligations under MV Act 1988; not invoice lines but checked for attached vehicles.", "statutory")
v.comp("odc_permit", "ODC / overweight permit", "Cargo exceeding legal dimensions/axle loads", "MoRTH/state permits; escort; e-way bill 20 km/day validity.", "verify")
v.comp("hazardous_goods", "Hazardous goods transport (CMVR)", "Transport of dangerous goods", "TREM card, trained driver, placards, emergency info panel under Central Motor Vehicles Rules hazardous goods provisions.", "statutory")
v.comp("e_invoice_exclusion", "E-invoice exclusion for GTA", "GTA with AATO > ₹5 cr", "GTA supplies of road transport services are excluded from e-invoicing (verify the exclusion still applies); goods invoices of consignor still need IRN.", "verify")
v.comp("msme_45_days", "MSME payment within 45 days", "Transporter registered as micro/small enterprise (Udyam)", "Payer must pay within 45 days; else interest 3× bank rate and 43B(h) disallowance (1961 Act; verify 2025-Act equivalent).", "statutory")

# validation rules
v.rule("chargeable_ge_actual", "charged_weight ≥ actual_weight and ≥ min_charged_weight_per_LR", "error")
v.rule("cft_weight", "If dimensions given: cft = Σ L×B×H/28316.8 (cm) ; charged_weight ≥ cft × cft_factor (±1 kg)", "warn")
v.rule("freight_arith", "freight_amount = rate × quantity(basis) (± ₹1) and ≥ minimum_freight", "error")
v.rule("detention_arith", "detention = max(0, days − free_days) × rate_per_day", "error")
v.rule("fov_arith", "FOV = max(min_fov, declared_value × fov_pct/100)", "warn")
v.rule("fsc_on_freight", "fuel surcharge = base_freight × fsc_pct/100 (not on docket/FOV/GST)", "warn")
v.rule("diesel_esc", "escalation = base_freight × pct_per_₹1 × ΔD (or fuel_share × ΔD/D_base); sign matches ΔD", "warn")
v.rule("rcm_no_tax_on_bill", "If gst_payable_by ∈ {consignor, consignee} then GST amount on freight bill = 0 and RCM legend present", "error")
v.rule("fcm_rate", "If gta_option = fcm_5 → tax 5%; fcm_18 → 18%; no 12% after 22 Sep 2025", "error")
v.rule("igst_vs_cgst", "Registered recipient: POS = recipient state; IGST if supplier state ≠ POS else CGST+SGST", "error")
v.rule("ewb_required", "If declared_value > ₹50,000 (inter-state) → ewaybill_no present (12 digits)", "warn")
v.rule("ewb_validity", "EWB validity days ≥ ceil(distance_km/200) (ODC: /20)", "info")
v.rule("vehicle_regex", "vehicle_no matches Indian registration or BH-series pattern", "warn")
v.rule("tds_base", "TDS computed on taxable value excluding GST; 0 if 194C(6) declaration on file", "warn")
v.rule("owner_balance", "balance_to_owner = lorry_hire − advances − munshiana − TDS − deductions (± ₹1)", "error")
v.rule("no_fines_on_invoice", "Lines matching RTO fine / challan / mamool / entry money must not be in taxable value", "error")
v.rule("lr_maps_invoice", "Every freight-bill line has an LR no.; no LR billed twice across freight bills", "warn")
v.rule("shortage_tolerance", "shortage deduction only on qty beyond tolerance; amount = excess_short × goods_rate", "warn")

data["validation_rules"] = v.rules
data["compliance"] = v.comps

data["example_invoices"] = [
 {"title": "Owner-driver kacha bilty – marble slabs Kishangarh → Ahmedabad (exempt, not a GTA)", "scale": "scale.nano", "state": "state.RJ",
  "header": {"document": "handwritten parchi (no consignment note)", "vehicle_no": "RJ01GB4521", "vehicle_type": "10_wheeler_16t", "from_station": "Kishangarh", "to_station": "Ahmedabad (Narol)", "hirer": "marble trader (registered, GJ)", "owner_pan_declaration_194C6": "yes – owns 1 truck", "gst": "none – owner-driver without consignment note (exempt)"},
  "lines": [
   {"charge": c("freight_ftl_trip"), "desc": "Trip bhada Kishangarh–Ahmedabad, 16 MT slabs", "amount": 28000},
   {"charge": c("halting_detention"), "desc": "1 din rukai at unloading (free 24 h exceeded)", "qty": 1, "rate": 1500, "amount": 1500},
   {"charge": c("advance_to_driver"), "desc": "Cash advance at loading", "amount": -10000},
   {"charge": c("diesel_advance"), "desc": "Diesel parchi at pump (paid by trader)", "amount": -8000}],
  "totals": {"gross_hire": 29500, "advances": 18000, "tds": 0, "balance_paid_on_delivery_upi": 11500},
  "notes": "Hamali ₹1,200 paid by trader directly to loaders (not on parchi). Driver diary showed toll ₹3,400 and 'entry 500' – toll included in trip bhada, 'entry' is informal (not billable). If the owner had issued a printed bilty he would be a GTA but still below ₹20 L threshold."},
 {"title": "Fleet owner FTL bill – Surat → Bhiwandi textiles, GST 5% under RCM", "scale": "scale.micro", "state": "state.GJ",
  "header": {"freight_bill_no": "SRT/26-27/0412", "date": "2026-11-18", "lr_no": "SRT-8812", "lr_payment_type": "tbb", "vehicle_no": "GJ05BX7788", "vehicle_type": "32ft_mxl_14_16t", "consignor": "Surat weaving mill (GSTIN 24…)", "consignee/billing_party": "Bhiwandi processor Pvt Ltd (GSTIN 27…)", "gst_payable_by": "consignee", "gta_option": "rcm_5", "sac": "996791", "ewaybill_no": "241234567890", "distance_km": 290},
  "lines": [
   {"charge": c("freight_ftl_trip"), "desc": "Freight 32 ft MXL Surat–Bhiwandi (toll included)", "qty": 1, "rate": 38000, "amount": 38000},
   {"charge": c("halting_detention"), "desc": "Detention at Bhiwandi 2 days beyond 24 h free", "qty": 2, "rate": 2000, "amount": 4000}],
  "totals": {"taxable_value": 42000, "gst_on_bill": 0, "invoice_total": 42000, "rcm_igst_payable_by_recipient_5pct": 2100, "tds_194c_2pct_by_recipient": 840, "net_paid_to_gta": 41160},
  "notes": "Legend: 'GST payable by recipient under reverse charge @5%'. Inter-state (GJ→MH) so recipient pays IGST ₹2,100 under RCM and claims ITC. Fleet > 10 trucks so 194C(6) not available; recipient is a company paying a firm → 2%."},
 {"title": "PTL docket – Gurugram → Bengaluru, 12 cartons, GTA forward charge 18%", "scale": "scale.large", "state": "state.HR",
  "header": {"docket_no": "GGN5521890", "date": "2026-12-02", "lr_payment_type": "tbb", "load_type": "PTL", "consignor": "Gurugram electronics distributor (GSTIN 06…)", "consignee": "Bengaluru dealer (GSTIN 29…)", "billing_party": "Bengaluru dealer – consignee on TBB account", "gta_option": "fcm_18", "risk_type": "owners_risk", "declared_value": 450000, "ewaybill_no": "061234567890", "destination_pin_status": "ODA"},
  "lines": [
   {"field": f("cft"), "desc": "12 × (60×40×40 cm) = 12 × 3.390 CFT", "value": 40.68},
   {"field": f("charged_weight"), "desc": "max(actual 380, 40.68 CFT × 8 kg = 325.4, min 30)", "value": 380},
   {"charge": c("freight_weight_based"), "desc": "380 kg × ₹14/kg", "amount": 5320},
   {"charge": c("docket_charge"), "amount": 100},
   {"charge": c("fov_owners_risk"), "desc": "0.1% × ₹4,50,000 (min ₹100)", "amount": 450},
   {"charge": "chg.fuel_surcharge", "desc": "15% of basic freight", "amount": 798},
   {"charge": c("oda_charge"), "desc": "380 kg × ₹3 (min ₹750)", "amount": 1140},
   {"charge": c("door_delivery"), "desc": "380 kg × ₹1.5 (min ₹300)", "amount": 570},
   {"charge": c("appointment_delivery"), "amount": 500}],
  "totals": {"taxable_value": 8878, "igst_18pct": 1598.04, "round_off": -0.04, "invoice_total": 10476},
  "notes": "GTA opted 18% with ITC (Annexure V on file). POS = location of the registered recipient (KA) ≠ supplier state (HR) → IGST. Payer deducts TDS 2% (₹177.56) only once aggregate payments in the year cross ₹1 L."},
 {"title": "Lorry hire challan – Delhi (SGTN) broker to market truck, Delhi → Kolkata steel coils", "scale": "scale.small", "state": "state.DL",
  "header": {"lhc_no": "LHC/2026/7741", "date": "2026-11-05", "vehicle_no": "HR55AC1122", "vehicle_type": "trailer_40ft_flatbed", "owner": "single-truck owner (PAN ABCPK1234L, 194C(6) declaration – 1 vehicle)", "party_freight_billed_by_gta": 102000, "gst_on_lorry_hire": "exempt – hiring of goods carriage to a GTA"},
  "lines": [
   {"charge": c("lorry_hire"), "desc": "Hire Delhi–Kolkata, 25 MT", "amount": 95000},
   {"charge": c("advance_to_driver"), "desc": "Cash advance at loading", "amount": -20000},
   {"charge": c("diesel_advance"), "desc": "Fuel card", "amount": -56000},
   {"charge": c("munshiana"), "desc": "Munshiana", "amount": -500},
   {"charge": c("pod_late_penalty"), "desc": "POD received 3 days late × ₹200", "amount": -600}],
  "totals": {"hire": 95000, "advances": 76000, "deductions": 1100, "tds": 0, "balance_paid_neft": 17900, "gta_margin_on_trip": 7000},
  "notes": "The GTA separately bills the Delhi consignor ₹1,02,000 under RCM; supplier and registered recipient both in Delhi → consignor self-assesses CGST 2.5% + SGST 2.5% = ₹5,100 and takes ITC."},
 {"title": "Monthly contract freight bill with diesel escalation & shortage – Chennai cement, GTA forward 5%", "scale": "scale.medium", "state": "state.TN",
  "header": {"freight_bill_no": "MAA/FB/26-27/0098", "period": "Nov 2026", "contract_ref": "RC-2026-14", "billing_party": "cement company depot (GSTIN 33…)", "gta_option": "fcm_5", "diesel_base_price": 90.00, "diesel_current_price": 92.50, "escalation_clause": "0.6% of freight per ₹1/litre change"},
  "lines": [
   {"charge": c("freight_weight_based"), "desc": "10 trips × 30 MT × ₹1,150/MT (LR-wise annexure)", "qty_mt": 300, "rate": 1150, "amount": 345000},
   {"charge": c("diesel_escalation"), "desc": "₹2.50 × 0.6% = 1.5% of ₹3,45,000", "amount": 5175}],
  "totals": {"taxable_value": 350175, "cgst_2_5": 8754.38, "sgst_2_5": 8754.38, "round_off": 0.24, "invoice_total": 367684, "tds_194c_2pct": 7004, "shortage_debit_note": 1800, "net_payable": 358880},
  "notes": "Shortage: 0.9 MT short vs tolerance 0.2% of 300 MT = 0.6 MT → 0.3 MT × ₹6,000/MT = ₹1,800 via debit note (no GST). TDS on value excluding GST (₹3,50,175 × 2% = ₹7,003.50 → ₹7,004)."}
]

ver = write("road_transport_gta", data)
print("\n".join(ver))
