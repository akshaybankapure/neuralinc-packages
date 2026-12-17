import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[2] / "tools/generators"))
from lib import V, r2, r0, gst_split, back_calc

v = V("travel_tourism_ticketing")
AIR = "Air passenger transport: economy 5% (with ITC of input services), other than economy 18% (raised from 12% by GST 2.0, 22 Sep 2025 — verify). Place of supply = place of embarkation (IGST s.12(9))."
APT = "Airport charges (UDF/DF, ASF, PSF/PHF, CUTE) are collected by airlines on behalf of airport operators/Govt and are generally excluded from the airline's taxable value as pure-agent collections; the airport operator pays GST on its own UDF supply (verify)."

# header
v.hf("pnr", "PNR / booking reference", "code", ["PNR", "booking ref", "record locator", "booking ID"], req=True, ex=["X7K9QP", "4512369870 (IRCTC PNR 10-digit)"])
v.hf("ticket_number", "Ticket number", "code", ["ticket no", "e-ticket no", "ETKT", "TKT"], val="air: 13 digits = 3-digit airline prefix + 10 serial (e.g., 098 Air India, 312 IndiGo — verify prefixes)", ex=["0982145678901"])
v.hf("airline_code", "Airline / carrier code", "code", ["carrier", "airline", "AL"], ex=["AI", "6E", "UK", "QP", "SG", "IX"])
v.hf("booking_channel", "Booking channel", "enum", ["source"], enum=["airline_direct", "ota", "travel_agent_gds", "irctc", "bus_aggregator", "cab_app", "tour_operator", "counter"])
v.hf("traveller_gstin", "Traveller / company GSTIN (for airline B2B invoice)", "code", ["GSTIN", "GST details"], val="airlines issue B2B GST invoice to the GSTIN given at booking; ITC available on economy (5%) for business travel")
v.hf("traveller_pan", "Traveller PAN (TCS on overseas tour)", "code", ["PAN"], val="higher TCS rate if PAN absent")
v.hf("agent_iata_code", "Agent IATA / TIDS code", "code", ["IATA code", "agency code", "TIDS"])
v.hf("travel_date", "Date of journey", "date", ["DOJ", "travel date", "departure date"], req=True)
v.hf("destination_country", "Destination country (outbound tour)", "code", ["country", "destination"], ex=["TH", "AE", "SG"])
v.hf("place_of_supply", "Place of supply", "code", ["POS"], val="air/rail/road passenger: place of embarkation; tour operator: depends (s.12/13 IGST)")
v.hf("invoice_type", "Invoice type", "enum", ["bill type"], enum=["airline_tax_invoice", "agent_service_invoice", "tour_operator_invoice", "eco_9_5_invoice", "irctc_eticket", "cab_ride_invoice", "visa_service_invoice"])

# line fields
v.fld("pax_name", "Passenger name", "string", ["pax", "passenger", "traveller", "guest"], req=True)
v.fld("pax_type", "Passenger type", "enum", ["ADT/CHD/INF", "pax type"], enum=["ADT", "CHD", "INF", "SRC", "STU", "ARMED_FORCES"])
v.fld("sector", "Sector / route", "string", ["route", "from-to", "origin-destination", "O&D"], req=True, ex=["DEL-BOM", "BLR-DXB-BLR"])
v.fld("flight_no", "Flight / train / bus number", "code", ["flight no", "train no", "service no"], ex=["6E 2134", "12951", "VRL 501"])
v.fld("cabin_class", "Cabin / travel class", "enum", ["class", "cabin", "coach class"], req=True, enum=["economy", "premium_economy", "business", "first", "1A", "2A", "3A", "3E", "CC", "EC", "SL", "2S", "GN", "bus_ac_sleeper", "bus_non_ac_seater", "cab_sedan", "cab_auto"])
v.fld("rbd_fare_basis", "RBD / fare basis", "code", ["RBD", "booking class", "fare basis", "FBC"], ex=["Q", "SAVER", "TJ1YIP"])
v.fld("base_fare", "Base fare", "money", ["basic fare", "base fare", "fare", "BF"], req=True)
v.fld("tax_code", "Ticket tax code", "code", ["tax code", "XT breakdown"], enum=["YQ", "YR", "K3", "IN", "P2", "WO", "YM", "G1", "JN", "F6", "ZR", "AE", "TP", "XT"], val="codes vary by carrier/airport; map via description — verify IATA code meanings")
v.fld("tax_amount", "Tax / fee amount", "money", ["tax", "taxes & fees", "surcharges"])
v.fld("total_fare", "Total fare", "money", ["total", "gross fare", "ticket amount"], val="= base + YQ + YR + K3 + airport fees")
v.fld("baggage_allowance", "Baggage allowance", "string", ["baggage", "check-in", "cabin"], ex=["15 kg", "1PC 23kg"])
v.fld("rail_quota", "Rail quota", "enum", ["quota"], enum=["GN", "TQ", "PT", "LD", "SS", "HP", "DF", "FT"], val="TQ = Tatkal, PT = Premium Tatkal")
v.fld("berth_seat", "Berth / seat no.", "string", ["seat", "berth", "coach"], ex=["B2/34 LB", "12A"])
v.fld("hotel_name", "Hotel / property", "string", ["hotel", "property", "resort", "houseboat"])
v.fld("check_in", "Check-in date", "date", ["check-in", "arrival"])
v.fld("room_nights", "Room nights", "quantity", ["nights", "RN"], unit="unit.room_night")
v.fld("package_code", "Tour package code / itinerary", "code", ["package", "tour code", "itinerary"], ex=["KER-5N6D-HB"])
v.fld("pax_count", "Number of travellers", "quantity", ["pax count", "adults", "children"], unit="unit.person")
v.fld("package_type", "Package type", "enum", ["tour type"], enum=["domestic_inbound", "outbound_international", "inbound_foreign_tourist", "pilgrimage", "adventure", "mice_corporate", "land_only", "accommodation_only"])
v.fld("visa_country_type", "Visa country / type", "string", ["visa", "visa type"], ex=["UAE 30-day tourist", "Schengen C"])
v.fld("vehicle_type_km", "Vehicle type & km (cab/tempo traveller)", "string", ["vehicle", "km", "cab type"], ex=["Innova 300 km/day", "Tempo Traveller 12 seat"])
v.fld("permit_type", "Permit / entry fee type", "string", ["permit", "ILP", "PAP", "entry fee"], ex=["Ladakh ILP + environment fee", "Sikkim Nathula permit", "Rohtang permit"])
v.fld("refund_amount", "Refund amount", "money", ["refund", "refundable"])
v.fld("cancellation_fee", "Cancellation fee", "money", ["cancellation charges", "penalty", "clerkage"])
v.fld("line_gst_rate", "GST rate %", "percent", ["GST %"], enum=["0", "5", "18"])
v.fld("line_amount", "Line amount", "money", ["amount"], req=True)

# charges
v.chg("air_base_fare", "Air base fare", "base_value", "Carrier's fare for the sector & RBD.", ["base fare", "basic fare", "fare", "BF"], ["base fare", "basic fare"], ["flat"], "fare per RBD/fare basis", "own_rate", 5, sac="996425", itc="available", notes=AIR, conf="verify", al={"hi_latn": ["kiraya", "bhada"]}, basis="f:base_fare", co=["f:cabin_class"])
v.chg("yq_fuel_surcharge", "YQ — carrier fuel surcharge", "charge", "Carrier-imposed surcharge (code YQ), part of airline consideration.", ["YQ", "fuel surcharge", "carrier imposed surcharge"], ["yq", "fuel surcharge"], ["flat"], "per sector by carrier", "follows_principal", 5, sac="996425", itc="available", notes="Included in K3 GST base.", conf="common_practice", co=["chg.fuel_surcharge"])
v.chg("yr_carrier_charge", "YR — carrier miscellaneous charge", "charge", "Carrier-imposed misc fee (code YR) e.g., convenience/transaction fee.", ["YR", "carrier charge", "carrier misc fee"], ["yr", "carrier imposed"], ["flat"], "per pax per sector", "follows_principal", 5, sac="996425", itc="available", notes="Typically included in GST base (verify per carrier).", conf="verify")
v.chg("k3_gst", "K3 — GST on air ticket", "tax", "GST on airline consideration shown as tax code K3 (CGST+SGST or IGST by embarkation state vs carrier's registration).", ["K3", "GST", "IGST", "CGST/SGST"], ["k3", "gst"], ["percent_of_base"], "rate * (base + YQ + YR); rate 5% economy, 18% premium/business", "own_rate", 5, sac="996425", itc="available", notes=AIR, conf="verify")
v.chg("udf", "User Development Fee / Development Fee (UDF/DF)", "charge", "Airport user fee per departing (and at some airports arriving) passenger, set by AERA per airport; codes e.g. IN/YM/UDF.", ["UDF", "user development fee", "DF", "development fee", "airport fee"], ["udf", "user development", "development fee"], ["flat"], "per pax per airport per AERA order", "follows_principal", 18, inv=False, sac="996713", itc="available", notes=APT, conf="verify")
v.chg("asf", "Aviation Security Fee (ASF)", "charge", "Per embarking passenger security fee (domestic ~₹236; international ~US$5.2 — verify), replaced PSF security component; levied by MoCA.", ["ASF", "aviation security fee", "security fee", "PSF-SC"], ["asf", "aviation security"], ["flat"], "per embarking pax", "non_gst", inv=False, notes="Govt levy; excluded from airline value (verify GST position).", conf="verify")
v.chg("psf_phf", "Passenger Service Fee — facilitation (PSF-FC/PHF)", "charge", "Passenger facilitation component at some airports.", ["PSF", "passenger service fee", "PHF", "facilitation fee"], ["psf", "passenger service fee", "phf"], ["flat"], "per pax", "follows_principal", 18, inv=False, sac="996713", itc="available", notes=APT, conf="verify")
v.chg("cute_fee", "CUTE / common user terminal fee", "charge", "Common user terminal equipment charge at airports.", ["CUTE fee", "common user terminal"], ["cute"], ["flat"], "per pax", "follows_principal", 18, inv=False, sac="996713", itc="available", notes=APT, conf="verify")
v.chg("rcs_levy", "RCS levy / regional connectivity provision", "charge", "Levy on airlines for Regional Connectivity Scheme (UDAN) — some carriers show a per-ticket RCS provision.", ["RCS", "RCS levy", "regional connectivity", "UDAN levy"], ["rcs"], ["flat"], "per departure/pax as applied by carrier", "follows_principal", 5, sac="996425", itc="available", notes="If recovered by airline as its own charge → part of fare value (verify).", conf="verify")
v.chg("foreign_departure_taxes", "Foreign airport/government taxes (international tickets)", "charge", "Departure/arrival taxes of foreign countries (e.g., UAE AE/F6/ZR, UK APD, Thailand TS) collected on ticket.", ["XT", "foreign taxes", "departure tax", "APD"], ["xt", "departure tax", "ae", "f6", "zr"], ["flat"], "per country table", "non_gst", inv=False, notes="Foreign levies, outside Indian GST.", conf="verify")
v.chg("airline_ancillary", "Airline ancillaries (seat, meal, excess baggage, fast-forward)", "charge", "Optional services sold with or after ticket.", ["seat selection", "meal", "excess baggage", "extra baggage", "fast forward", "priority check-in"], ["seat", "meal", "excess baggage", "extra baggage", "xbag", "priority"], ["flat", "per_weight"], "per item | excess_kg * rate_per_kg", "own_rate", 18, sac="996425", itc="available", notes="Treated by carriers as separate services at 18% (meals 5%? — verify); some view ancillaries as composite with fare (5%). Verify.", conf="verify")
v.chg("airline_convenience_fee", "Airline/OTA convenience fee", "charge", "Per pax per sector online booking fee.", ["convenience fee", "booking fee", "transaction fee"], ["convenience fee", "booking fee"], ["flat"], "per pax per sector", "own_rate", 18, sac="998555", itc="available", notes="By airline: may be part of fare (YR); by OTA: OTA's own service 18%.", conf="verify", co=["chg.convenience_fee"])
v.chg("airline_change_cancel_fee", "Airline cancellation / reissue / date-change / no-show fee", "charge", "Penalty on change/cancel; fare difference added on reissue.", ["cancellation fee", "change fee", "reissue charge", "date change", "no show", "fare difference"], ["cancellation", "change fee", "reissue", "date change", "no show", "fare difference"], ["flat", "percent_of_base"], "per fare rules; refund = paid - penalty - non-refundable taxes", "follows_principal", 5, sac="996425", itc="available", notes="Circular 178/10/2022: cancellation charges follow the main supply rate.", conf="statutory")
v.chg("credit_shell", "Credit shell / travel voucher", "advance", "Unused fare kept as credit for future travel.", ["credit shell", "travel credit", "future travel voucher"], ["credit shell", "travel credit"], ["manual"], "credit = refundable amount", "not_applicable", inv=False, conf="common_practice")
v.chg("agent_service_fee", "Travel agent service / booking fee", "base_value", "Agent's markup/service fee per ticket, invoiced separately.", ["service fee", "service charge", "booking charges", "agency fee", "markup"], ["service fee", "service charge", "agency fee", "markup"], ["flat", "percent_of_base"], "flat per ticket | pct of fare", "own_rate", 18, sac="998551", itc="available", notes="Option: air travel agent may instead pay GST on 5% of basic fare (domestic) / 10% (international) under CGST Rule 32(3).", conf="statutory", al={"hi_latn": ["service charge", "commission"]}, roles=["role.service_provider"])
v.chg("agent_rule_32_3_value", "Air travel agent deemed value (Rule 32(3))", "informational", "Deemed taxable value = 5% of basic fare (domestic) or 10% (international); GST 18% on that.", ["5% of basic fare", "10% of basic fare", "deemed value"], ["basic fare", "rule 32(3)"], ["percent_of_base"], "value = basic_fare * (5% dom | 10% intl); GST = value * 18%", "own_rate", 18, sac="998551", itc="available", notes="CGST Rule 32(3); option applies to air ticket bookings only.", conf="statutory", basis="f:base_fare")
v.chg("airline_commission_plb", "Airline commission / PLB / GDS incentive (agent income)", "base_value", "Commission or productivity-linked bonus from airlines; GDS segment incentives.", ["PLB", "commission", "incentive", "GDS incentive", "back-end"], ["plb", "incentive", "gds"], ["percent_of_base"], "pct of flown revenue/segments", "own_rate", 18, sac="998551", itc="available", notes="GDS incentive from foreign GDS — export of service? place of supply disputes (intermediary) — verify.", conf="verify")
v.chg("rail_fare", "Rail fare (Indian Railways)", "base_value", "Train fare by class; GST 5% on AC/first class (collected by IR), exempt for sleeper/second class/suburban.", ["fare", "ticket fare", "base fare", "reservation charge", "superfast charge"], ["fare", "reservation charge", "superfast"], ["flat"], "fare(class, distance) + reservation + superfast + tatkal", "own_rate", 5, sac="996421", itc="available", notes="Rail AC/first class 5%; SL/2S/GN exempt. ITC on input services in same line (verify).", conf="statutory", basis="f:cabin_class", al={"hi_latn": ["kiraya", "tikat"]})
v.chg("tatkal_charge", "Tatkal / premium tatkal charge", "charge", "Tatkal premium by class (min/max), dynamic for premium tatkal.", ["tatkal charges", "TQ charges", "premium tatkal"], ["tatkal", "premium tatkal"], ["slab"], "pct of base fare with min/max per class", "follows_principal", 5, sac="996421", itc="available", conf="statutory")
v.chg("irctc_convenience_fee", "IRCTC convenience fee", "charge", "Per e-ticket fee by class/payment mode (e.g., ₹15 non-AC / ₹30 AC for UPI; higher for cards — verify) + GST 18%.", ["convenience fee", "IRCTC fee", "service charge"], ["convenience fee", "irctc"], ["flat"], "per ticket by class/payment mode", "own_rate", 18, sac="998555", itc="available", conf="verify", co=["chg.convenience_fee"])
v.chg("rail_cancellation", "Rail cancellation / clerkage charges", "charge", "Flat cancellation per class (or % close to departure) and clerkage.", ["cancellation charges", "clerkage", "refund deduction"], ["cancellation", "clerkage", "tdr"], ["flat", "percent_of_base"], "per Railway Passengers (Cancellation & Refund of Fare) Rules", "follows_principal", 5, sac="996421", itc="available", notes="GST on cancellation of AC tickets at 5% (follows principal — Circular 178/10/2022).", conf="statutory")
v.chg("bus_fare_eco", "Bus fare via aggregator (sec 9(5))", "base_value", "Inter-city bus seats booked on ECO; ECO pays GST for operators (except where operator is a company — verify).", ["bus fare", "seat fare", "ticket fare"], ["bus", "seat", "sleeper", "boarding point"], ["flat"], "seat fare", "own_rate", 5, sac="996422", itc="not_available", notes="Non-AC stage/contract carriage exempt; AC omnibus 5% (no ITC). Sec 9(5): ECO liable for passenger transport by omnibus (from 1 Jan 2022) — exclusion for company-owned operators (verify).", conf="verify", roles=["role.ecommerce_operator", "role.aggregator"])
v.chg("cab_fare_eco", "Cab / auto ride fare via aggregator (sec 9(5))", "base_value", "Ride fare incl. base, per-km, per-minute, surge; ECO pays GST under 9(5).", ["ride fare", "trip fare", "base fare", "surge", "per km", "waiting charge"], ["ride fare", "trip fare", "surge", "per km", "waiting"], ["per_distance", "per_time", "formula"], "base + km*rate + min*rate × surge", "own_rate", 5, sac="996423", itc="not_available", notes="Passenger transport by motor cab 5% (no ITC) — ECO liable under 9(5). Auto-rickshaw rides via ECO: GST applicability changed 2022 (verify).", conf="verify", al={"hi_latn": ["bhada", "bhaada"]})
v.chg("cab_rental_tour", "Cab rental for tours (with driver)", "base_value", "Per-day/per-km cab hire with driver; driver allowance, night halt, tolls, parking, state permit tax.", ["cab hire", "taxi rental", "per km", "driver allowance", "night charges", "DA"], ["per km", "driver allowance", "night halt", "da", "min 250 km"], ["per_distance", "per_time"], "max(km, min_km/day*days) * rate + DA*days + tolls/parking at actuals", "own_rate", 5, sac="996601", itc="not_available", notes="Renting motor vehicle with operator: 5% no ITC or 18% with ITC (verify GST 2.0); RCM where non-body-corporate supplies to body corporate (if 5%).", conf="verify", co=["chg.toll"])
v.chg("interstate_permit_tax", "Inter-state tourist vehicle permit tax / border tax", "reimbursement", "State entry/permit tax for tourist vehicles (AITP vehicles pay centrally; others at border).", ["permit tax", "border tax", "state tax", "entry tax"], ["permit", "border tax", "state tax"], ["actuals"], "actual receipt", "non_gst", inv=False, notes="Recovered at actuals (pure agent if conditions met).", conf="regional_practice", co=["tax.state.road_tax"])
v.chg("tour_package_5", "Tour package (tour operator, 5% without ITC)", "base_value", "Bundled package (transport + stay + sightseeing); GST 5% on gross amount, no ITC on inputs (other than input tour operator services).", ["tour package", "holiday package", "package cost", "land package", "all inclusive"], ["tour package", "package", "itinerary", "land package"], ["per_unit", "flat"], "pax * package_rate (twin/triple sharing)", "own_rate", 5, sac="998552", itc="not_available", notes="Tour operator services 5% without ITC (gross value). 18% with ITC option — verify under GST 2.0. Accommodation-only bookings are not 'tour operator' service.", conf="verify", basis="f:pax_count", al={"hi_latn": ["yatra package", "tour"]})
v.chg("tour_package_18_itc", "Tour operator services at 18% (with ITC) / B2B DMC services", "base_value", "Where operator opts or doesn't meet the 5% conditions (e.g., B2B ground handling).", ["tour package with ITC", "DMC services", "ground handling"], ["dmc", "ground handling", "with itc"], ["flat"], "value", "own_rate", 18, sac="998552", itc="available", conf="verify")
v.chg("outbound_tour_value", "Outbound (foreign) tour package for Indian residents", "base_value", "Packages for travel abroad; GST and place-of-supply treatment depend on the recipient's location and where services are performed.", ["international package", "overseas tour", "foreign tour"], ["overseas", "international package", "foreign tour"], ["per_unit"], "pax * package_rate", "own_rate", 5, sac="998552", itc="not_available", notes="IGST s.13(?) / s.12 POS disputes; Indian operator billing Indian resident usually charges GST 5% (verify).", conf="verify")
v.chg("tcs_overseas_tour", "TCS on overseas tour package (206C(1G)(b) → s.394)", "tax_withholding", "Seller of overseas tour package collects TCS from buyer.", ["TCS", "tax collected at source", "TCS on tour"], ["tcs", "206c"], ["percent_of_base"], "amount * rate (Finance Act 2025: 5% up to ₹10 L, 20% above; Budget 2026-27 change — verify)", "not_applicable", inv=False, notes="it_1961: 206C(1G)(b); it_2025: 394 Table (verify sl. no.). Base incl./excl. GST — verify.", conf="verify", co=["chg.tcs_income_tax"])
v.chg("hotel_booking_commission", "Hotel booking commission (agent/OTA income)", "base_value", "Commission from hotel on room bookings (10-25%).", ["hotel commission", "booking commission", "markup on hotel"], ["hotel commission", "booking commission"], ["percent_of_base"], "room_revenue * comm_pct", "own_rate", 18, sac="998552", itc="available", notes="Hotel itself charges 5% (≤ ₹7,500/night, no ITC) or 18%. OTA as ECO under 9(5) for hotels? — 9(5) covers accommodation by unregistered/small suppliers (verify).", conf="verify")
v.chg("hotel_tariff_passthrough", "Hotel room tariff (booked by agent, pass-through)", "reimbursement", "Room charges collected by agent on behalf of hotel (pure agent) where hotel invoices guest.", ["room tariff", "hotel charges", "accommodation"], ["room tariff", "hotel charges", "accommodation"], ["actuals"], "room_nights * tariff (hotel invoice)", "not_applicable", inv=False, notes="If agent buys and resells in own name → its own supply (tour operator or accommodation booking).", conf="common_practice", basis="f:room_nights", co=["chg.reimbursement_pure_agent"])
v.chg("visa_fee", "Visa fee (embassy/consulate)", "reimbursement", "Government visa fee collected and paid to mission.", ["visa fee", "embassy fee", "consular fee"], ["visa fee", "embassy fee", "consular"], ["actuals"], "per mission schedule", "not_applicable", inv=False, notes="Pure agent; excluded from value.", conf="common_practice", basis="f:visa_country_type")
v.chg("visa_service_charge", "Visa service / VFS / agent visa processing fee", "base_value", "Processing fee by VFS/BLS-type centres and agents; courier, SMS, premium lounge.", ["VFS fee", "service charge", "visa processing", "BLS fee", "courier"], ["vfs", "service charge", "visa processing", "bls"], ["flat"], "flat per applicant", "own_rate", 18, sac="998559", itc="available", conf="common_practice")
v.chg("travel_insurance", "Travel insurance premium", "base_value", "Overseas/domestic travel cover sold with tickets/packages.", ["travel insurance", "travel protection", "trip insurance"], ["travel insurance", "travel protect"], ["flat"], "premium per plan", "own_rate", 18, sac="997139", itc="available", notes="General insurance 18% (not individual health exemption — verify).", conf="verify")
v.chg("houseboat_charge", "Houseboat cruise / stay (Kerala backwaters)", "base_value", "Per night/day cruise incl. meals; per-bedroom pricing; overnight anchoring rules.", ["houseboat", "kettuvallam", "day cruise", "overnight cruise", "shikara"], ["houseboat", "kettuvallam", "shikara", "cruise"], ["per_time", "flat"], "bedrooms * night_rate (+ AC hours)", "own_rate", 5, sac="996311", itc="not_available", notes="Treated as accommodation (≤ ₹7,500 per unit per day: 5% no ITC) or tourism transport — verify classification. Kerala houseboat registration under Kerala Inland Vessels Rules.", conf="verify", al={"ml_latn": ["kettuvallam", "vallam"]})
v.chg("ladakh_permit_fees", "Ladakh ILP / environment fee / wildlife fee / Red Cross donation", "reimbursement", "Protected-area permit with environment fee, wildlife protection fee per day and Red Cross contribution (Indians/foreigners).", ["ILP", "inner line permit", "environment fee", "wildlife fee", "Red Cross"], ["ilp", "inner line", "environment fee", "wildlife fee"], ["actuals", "per_unit"], "per person (+ per day wildlife)", "non_gst", inv=False, notes="Govt fees — pure agent; amounts verify (LAHDC).", conf="verify", co=["tax.state.tourism_levy"])
v.chg("sikkim_permits_fees", "Sikkim / NE permits & tourism fees (RAP/PAP, ILP, entry fee)", "reimbursement", "Sikkim restricted area permits (Nathula, North Sikkim), tourist entry/sustainability fee (verify), Arunachal ILP, Nagaland/Mizoram ILP.", ["permit", "RAP", "PAP", "ILP", "Nathula permit", "entry fee"], ["permit", "rap", "pap", "ilp", "nathula"], ["actuals", "per_unit"], "per person/vehicle", "non_gst", inv=False, notes="Govt fees; amounts verify.", conf="verify", co=["tax.state.tourism_levy"])
v.chg("hill_green_tax", "Green tax / congestion fee / eco-tax (HP, UK, J&K, Nilgiris)", "reimbursement", "Vehicle green tax at state/town entry (HP, Manali–Rohtang NGT permits, Uttarakhand green cess, Ooty/Kodaikanal e-pass).", ["green tax", "green cess", "Rohtang permit", "congestion fee", "eco tax", "e-pass"], ["green tax", "green cess", "rohtang", "congestion", "eco tax"], ["actuals", "per_trip"], "per vehicle entry", "non_gst", inv=False, notes="Rates verify per state/town notifications.", conf="verify", co=["tax.state.green_tax"])
v.chg("monument_entry_tickets", "Monument / park entry & activity tickets", "reimbursement", "ASI monument tickets, national park entry, safari fees, camera fees — included in packages at actuals.", ["entry ticket", "ASI ticket", "safari fee", "camera fee", "park entry"], ["entry ticket", "safari", "camera fee", "asi"], ["actuals", "per_unit"], "per person", "exempt", inv=False, notes="Admission to protected monuments (ASI) exempt; safari/activity by state forest dept — govt service exemptions vary (verify).", conf="verify")
v.chg("adventure_activity", "Adventure activities (rafting, paragliding, trekking, scuba)", "base_value", "Per person activity fee with gear, guide, permit.", ["rafting", "paragliding", "trekking", "scuba", "bungee", "skiing"], ["rafting", "paragliding", "trek", "scuba", "bungee"], ["per_unit"], "pax * rate", "own_rate", 18, sac="999652", itc="available", notes="Recreational/sporting services 18% unless part of 5% tour package (verify).", conf="verify")
v.chg("guide_escort_fee", "Guide / tour escort / tour manager fee", "charge", "Local guide per day or tour manager.", ["guide fee", "escort", "tour manager"], ["guide", "escort", "tour manager"], ["per_time"], "days * rate", "follows_principal", 5, sac="998552", itc="not_available", notes="Part of package (5%); standalone guide services 18% (verify).", conf="verify")
v.chg("pilgrimage_package", "Pilgrimage package (Haj/Umrah, Char Dham, Kailash, Amarnath)", "base_value", "Religious tour packages; Haj via Haj Committee under bilateral arrangement exempt; private operators 5% (verify).", ["Haj", "Umrah", "Char Dham", "yatra", "Kailash Mansarovar", "Amarnath"], ["haj", "umrah", "char dham", "yatra", "kailash", "amarnath"], ["per_unit"], "pax * package", "own_rate", 5, sac="998552", itc="not_available", notes="Notification 12/2017-CT(R) exemption for religious pilgrimage facilitated by MEA under bilateral arrangement (specified organisation) — private tour operators taxable (verify).", conf="verify", al={"hi_latn": ["yatra", "tirth yatra"], "ur_latn": ["hajj", "umrah"]})
v.chg("helicopter_seat_share", "Helicopter seat-share (Kedarnath, Vaishno Devi, Amarnath)", "base_value", "Per seat fare on helicopter shuttle.", ["helicopter", "heli ticket", "seat share", "heli service"], ["helicopter", "heli", "seat share"], ["per_unit"], "per seat per sector", "own_rate", 5, sac="996425", itc="available", notes="Seat-share basis 5% (CBIC clarification 2023); charter 18% (verify).", conf="verify")
v.chg("ota_platform_fee", "OTA platform / convenience fee", "charge", "OTA's own fee on ticket/hotel bookings.", ["platform fee", "convenience fee", "booking fee"], ["platform fee", "convenience fee"], ["flat"], "per booking", "own_rate", 18, sac="998555", itc="available", conf="common_practice", co=["chg.platform_fee"])
v.chg("tour_cancellation_charges", "Tour package cancellation / retention charges", "charge", "Retention slabs by days before departure (e.g., 25% > 30 days, 100% < 7 days).", ["cancellation charges", "retention", "forfeiture"], ["cancellation", "retention", "forfeit"], ["slab"], "package * slab_pct(days_before)", "follows_principal", 5, sac="998552", itc="not_available", conf="statutory")
v.chg("tour_advance", "Tour booking advance", "advance", "Advance to block package; GST at receipt for services.", ["booking amount", "advance", "deposit"], ["advance", "booking amount"], ["percent_of_base"], "pct of package", "own_rate", 5, sac="998552", itc="not_available", conf="statutory", co=["chg.advance_adjusted"])
v.chg("tds_on_agent_commission", "TDS on commission (194H → s.393)", "tax_withholding", "Airlines/hotels deduct TDS on commission paid to agents (2%); 194C on cab/bus hire for corporates.", ["TDS", "194H", "194C"], ["tds", "194h", "194c"], ["percent_of_base"], "commission * 2%", "not_applicable", inv=False, notes="it_1961: 194H/194C; it_2025: 393(1) Table (verify sl. no.). Ticket purchases by corporates: no TDS on airfare (verify).", conf="verify", co=["chg.tds_income_tax"])
v.chg("nano_counter_booking_fee", "Small booking counter fee (rail/bus agent)", "base_value", "Neighbourhood booking agent (authorised IRCTC agent / bus agent) charges ₹20-₹100 per ticket.", ["agent charge", "booking charge", "service charge"], ["agent charge", "booking charge"], ["flat"], "flat per ticket", "own_rate", 18, sac="998555", itc="available", notes="IRCTC caps authorised agent service charges (verify); most nano agents unregistered.", conf="verify", scales=["scale.nano", "scale.micro"], al={"hi_latn": ["agent ka charge", "tikat booking"]})

data = {
    "id": "vert.travel_tourism_ticketing",
    "name": "Travel, tourism and ticketing — air, rail, bus, cabs, tour operators, visas, hotels booking",
    "sector": "services",
    "summary": "Ticketing and tour billing: air tickets build from base fare + carrier surcharges (YQ/YR) + GST (K3: 5% economy, 18% premium/business post GST 2.0) + airport/government fees (UDF/DF, ASF, PSF, CUTE) and foreign taxes; agents invoice service fees at 18% or opt for Rule 32(3) deemed value (5%/10% of basic fare); rail fares carry 5% on AC classes plus IRCTC convenience fee; bus and cab rides via aggregators fall under sec 9(5) (ECO pays GST); tour operators charge 5% without ITC on gross packages (18% with ITC option — verify); overseas tour packages attract TCS (206C(1G) → s.394, rates verify after Budget 2026-27); visas split pure-agent fees from 18% service charges; hill/protected-area permits, green taxes and monument tickets are pass-through. From neighbourhood booking counters to listed OTAs and airlines.",
    "subsegments": [
        {"id": "vert.travel_tourism_ticketing.airline", "name": "Airlines (ticket & ancillary billing)", "notes": "", "billing_specifics": ["E-ticket with tax breakdown (YQ, YR, K3, UDF, ASF…)", "B2B GST invoice per PNR to traveller's GSTIN", "Ancillary invoices (seat/meal/baggage)", "Credit shell/refund handling"]},
        {"id": "vert.travel_tourism_ticketing.travel_agent_ota", "name": "Travel agents & OTAs", "notes": "IATA agents, consolidators, OTAs (MakeMyTrip, Yatra, EaseMyTrip-type).", "billing_specifics": ["Ticket passed through at airline value", "Service fee invoice 18% or Rule 32(3) deemed value", "PLB/commission income", "Convenience/platform fee"]},
        {"id": "vert.travel_tourism_ticketing.rail_ticketing", "name": "Rail ticketing (IRCTC, authorised agents)", "notes": "", "billing_specifics": ["Fare incl. 5% GST for AC classes", "Convenience fee + GST", "Tatkal charges", "Cancellation/clerkage"]},
        {"id": "vert.travel_tourism_ticketing.bus_ticketing", "name": "Bus operators & bus aggregators", "notes": "redBus-type ECOs, state RTCs.", "billing_specifics": ["AC 5% / non-AC exempt", "ECO pays GST under 9(5) (operator-company exclusion — verify)", "State RTC tickets: govt operator"]},
        {"id": "vert.travel_tourism_ticketing.cab_aggregator", "name": "Cab aggregators & cab rental for tours", "notes": "", "billing_specifics": ["Ride invoice by ECO under 9(5) at 5%", "Platform fee separate", "Outstation per-km with min km/day, DA, tolls at actuals"]},
        {"id": "vert.travel_tourism_ticketing.tour_operator", "name": "Tour operators / DMCs (domestic, inbound, outbound)", "notes": "", "billing_specifics": ["Gross package at 5% without ITC", "Per-person twin-sharing pricing", "TCS on overseas packages", "Retention-based cancellation"]},
        {"id": "vert.travel_tourism_ticketing.pilgrimage", "name": "Pilgrimage tours (Haj/Umrah, Char Dham, Kailash, Amarnath)", "notes": "", "billing_specifics": ["Haj Committee exemption vs private operators", "Helicopter seat-share 5%", "Yatra registration/permits"]},
        {"id": "vert.travel_tourism_ticketing.visa_services", "name": "Visa facilitation", "notes": "VFS/BLS-type centres and agents.", "billing_specifics": ["Visa fee as pure agent", "Service charge 18%", "Courier/SMS add-ons"]},
        {"id": "vert.travel_tourism_ticketing.hotel_booking", "name": "Hotel booking agents & OTAs", "notes": "", "billing_specifics": ["Commission from hotels 18%", "Pass-through vs merchant model", "9(5) for certain accommodation (verify)"]},
        {"id": "vert.travel_tourism_ticketing.adventure_houseboat", "name": "Adventure, houseboats, eco-tourism", "notes": "Kerala houseboats, Rishikesh rafting, Bir paragliding, Ladakh/Sikkim/NE circuits.", "billing_specifics": ["Per-person activity fees", "Permits & environment fees pass-through", "Houseboat per bedroom per night"]},
        {"id": "vert.travel_tourism_ticketing.nano_booking_counter", "name": "Neighbourhood ticket booking counters", "notes": "Railway/bus agents, cyber cafés.", "billing_specifics": ["Agent charge ₹20-100 per ticket", "Cash/UPI, handwritten or printed e-ticket", "Unregistered"]}
    ],
    "typical_roles": ["role.service_provider", "role.commission_agent", "role.pure_agent", "role.aggregator", "role.ecommerce_operator", "role.transporter"],
    "typical_channels": ["chan.d2c_website", "chan.marketplace", "chan.walk_in_counter", "chan.tele_order", "chan.b2b_credit", "chan.institutional"],
    "hsn_sac": [
        {"code": "996425", "description": "Air passenger transport (domestic & international)", "gst_rate_pct": 5, "notes": "Economy 5%; other than economy 18% (GST 2.0 — verify)", "confidence": "verify"},
        {"code": "996421", "description": "Rail passenger transport", "gst_rate_pct": 5, "notes": "AC/first class; others exempt", "confidence": "statutory"},
        {"code": "996422", "description": "Road passenger transport (bus)", "gst_rate_pct": 5, "notes": "AC 5% no ITC; non-AC exempt", "confidence": "statutory"},
        {"code": "996423", "description": "Taxi / radio taxi services", "gst_rate_pct": 5, "notes": "No ITC; 9(5) via ECO", "confidence": "statutory"},
        {"code": "996601", "description": "Rental of motor vehicles with operator", "gst_rate_pct": 5, "notes": "18% with ITC option (verify)", "confidence": "verify"},
        {"code": "998551", "description": "Reservation services for transportation (air/rail/bus agents)", "gst_rate_pct": 18, "notes": "Rule 32(3) option for air", "confidence": "statutory"},
        {"code": "998552", "description": "Reservation for accommodation, cruises, package tours / tour operator", "gst_rate_pct": 5, "notes": "Tour operator 5% without ITC; commission 18%", "confidence": "verify"},
        {"code": "998555", "description": "Other reservation / convenience services", "gst_rate_pct": 18, "notes": "verify code", "confidence": "verify"},
        {"code": "998559", "description": "Other travel arrangement services (visa facilitation)", "gst_rate_pct": 18, "notes": "verify code", "confidence": "verify"},
        {"code": "996311", "description": "Accommodation (houseboat stays)", "gst_rate_pct": 5, "notes": "≤ ₹7,500/unit/day no ITC; > ₹7,500 18%", "confidence": "verify"},
        {"code": "996713", "description": "Airport services (UDF etc. — airport operator)", "gst_rate_pct": 18, "notes": "verify", "confidence": "verify"},
        {"code": "999652", "description": "Recreational/sporting (adventure activities)", "gst_rate_pct": 18, "notes": "verify", "confidence": "verify"}
    ],
    "billing_models": ["bm.per_head", "bm.package", "bm.per_trip", "bm.per_km", "bm.commission", "bm.per_room_night", "bm.contract_rate"],
    "uses_universal_charges": ["chg.base_price", "chg.convenience_fee", "chg.platform_fee", "chg.service_charge", "chg.fuel_surcharge", "chg.toll", "chg.reimbursement_pure_agent", "chg.advance_adjusted", "chg.coupon_discount", "chg.card_surcharge", "chg.round_off", "chg.cgst", "chg.sgst", "chg.igst", "chg.utgst", "chg.tcs_income_tax", "chg.tds_income_tax", "chg.gst_tcs"],
    "computation_order": [
        {"step": 1, "name": "Air fare components", "formula": "base_fare (RBD) + YQ + YR", "output": "airline_value"},
        {"step": 2, "name": "K3 GST", "formula": "K3 = airline_value * (5% economy | 18% premium/business); CGST+SGST if embarkation state = carrier's registered state there (airlines register in each state) — typically IGST/CGST+SGST per embarkation", "output": "k3"},
        {"step": 3, "name": "Airport & govt fees", "formula": "UDF/DF(airport) + ASF + PSF-FC + CUTE (+ foreign taxes on intl)", "output": "airport_fees"},
        {"step": 4, "name": "Ticket total", "formula": "airline_value + k3 + airport_fees (+ ancillaries with their GST)", "output": "ticket_total"},
        {"step": 5, "name": "Agent invoice", "formula": "option A: service_fee * 18%; option B (Rule 32(3)): 18% * (5% domestic | 10% international) * basic_fare", "output": "agent_gst"},
        {"step": 6, "name": "Tour package", "formula": "pax * per-person rate (+ supplements) - discounts → GST 5% (no ITC) on gross; permits/entry fees as pure-agent lines outside value", "output": "package_total"},
        {"step": 7, "name": "TCS on overseas package", "formula": "TCS = rate(slab) * amount (Budget 2026-27 rates — verify)", "output": "tcs"},
        {"step": 8, "name": "Rail", "formula": "fare(class) incl. 5% GST on AC + tatkal + IRCTC convenience fee (+18%)", "output": "rail_total"},
        {"step": 9, "name": "Cancellation/refund", "formula": "refund = paid - cancellation_fee(+GST at principal rate) - non-refundable components; taxes like UDF/ASF refundable", "output": "refund"}
    ],
    "documents": [
        {"doc": "doc.ticket_itinerary", "when": "every air/rail/bus booking (e-ticket = invoice for passenger transport where it has prescribed particulars — Rule 54(4))", "mandatory": True},
        {"doc": "doc.tax_invoice", "when": "agent service fee, tour package, airline B2B GST invoice, visa service", "mandatory": True},
        {"doc": "doc.receipt_voucher", "when": "tour/booking advance", "mandatory": True},
        {"doc": "doc.refund_voucher", "when": "refund of advance for cancelled tour", "mandatory": False},
        {"doc": "doc.credit_note", "when": "post-invoice cancellation/refund", "mandatory": False},
        {"doc": "doc.hotel_folio", "when": "hotel stays within packages", "mandatory": False},
        {"doc": "doc.tcs_certificate", "when": "TCS on overseas tour", "mandatory": False},
        {"doc": "doc.tds_certificate", "when": "commission from airlines/hotels", "mandatory": False},
        {"doc": "doc.cash_receipt", "when": "nano booking counters", "mandatory": False},
        {"doc": "doc.insurance_policy", "when": "travel insurance", "mandatory": False}
    ],
    "taxes": [
        {"tax": "tax.gst.cgst", "when": "intra-state (embarkation in supplier's registered state)", "notes": ""},
        {"tax": "tax.gst.sgst", "when": "intra-state", "notes": ""},
        {"tax": "tax.gst.igst", "when": "inter-state / international", "notes": ""},
        {"tax": "tax.gst.utgst", "when": "UTs (Ladakh, A&N, Chandigarh, DNH&DD, Lakshadweep)", "notes": ""},
        {"tax": "tax.gst.tcs_sec52", "when": "OTA collects 0.5% from registered hotels/operators (where not under 9(5))", "notes": ""},
        {"tax": "tax.it.tcs", "when": "overseas tour package (206C(1G)(b) → s.394)", "notes": "verify rates"},
        {"tax": "tax.it.tds", "when": "194H on commission; 194C on vehicle hire by businesses", "notes": "→ s.393"},
        {"tax": "tax.state.tourism_levy", "when": "state tourism/permit/environment fees (Ladakh, Sikkim, NE)", "notes": "pass-through"},
        {"tax": "tax.state.green_tax", "when": "hill-state vehicle green tax/cess", "notes": ""},
        {"tax": "tax.state.road_tax", "when": "tourist vehicle permit/border tax", "notes": ""}
    ],
    "compliance": [
        {"id": "comp.travel_tourism_ticketing.rule_32_3", "name": "Air travel agent valuation option (Rule 32(3))", "applies_when": "air ticket bookings by agents", "detail": "5% of basic fare (domestic) / 10% (international) as value; 18% GST.", "confidence": "statutory"},
        {"id": "comp.travel_tourism_ticketing.eticket_invoice", "name": "Ticket as tax invoice (Rule 54(4))", "applies_when": "passenger transport", "detail": "Ticket in any form serves as tax invoice even if not serially numbered and without recipient address.", "confidence": "statutory"},
        {"id": "comp.travel_tourism_ticketing.sec_9_5", "name": "Sec 9(5) ECO liability (passenger transport, accommodation)", "applies_when": "rides, bus seats, certain accommodation via ECO", "detail": "ECO pays GST as supplier; exclusions (company bus operators; registered accommodation suppliers) — verify.", "confidence": "verify"},
        {"id": "comp.travel_tourism_ticketing.tcs_overseas", "name": "TCS on overseas tour package", "applies_when": "selling foreign tour packages", "detail": "Collect at receipt; PAN mandatory else higher rate; quarterly TCS return; rates/threshold per latest Finance Act — verify.", "confidence": "verify"},
        {"id": "comp.travel_tourism_ticketing.dgca_refund_rules", "name": "DGCA CAR on refunds & passenger charter", "applies_when": "airline cancellations", "detail": "Refund timelines (7 days card / 30 days agent), statutory taxes refundable on no-show (verify CAR Section 3 Series M Part II).", "confidence": "verify"},
        {"id": "comp.travel_tourism_ticketing.state_tourist_trade", "name": "State tourist trade registration", "applies_when": "tour operators/guides/houseboats in Goa, Kerala, Sikkim, J&K, HP", "detail": "E.g., Goa Registration of Tourist Trade Act 1982; Kerala houseboat registration; Sikkim tourism trade registration — verify.", "confidence": "verify"},
        {"id": "comp.travel_tourism_ticketing.protected_area_permits", "name": "Protected/Restricted Area Permits", "applies_when": "foreigners and Indians in notified areas (Ladakh, Sikkim, Arunachal, Nagaland, Mizoram, A&N)", "detail": "PAP/RAP/ILP issuance and fees; operators recover at actuals.", "confidence": "statutory"},
        {"id": "comp.travel_tourism_ticketing.irctc_agent", "name": "IRCTC authorised agent rules", "applies_when": "rail booking agents", "detail": "Licensed agents only; Tatkal booking time restrictions; capped service charges (verify).", "confidence": "verify"}
    ],
    "scale_variations": {
        "scale.nano": "Cyber-café/rail-bus booking counter: prints IRCTC/bus e-ticket, charges ₹20-100 cash; no GST registration; handwritten slip.",
        "scale.micro": "Local travel agent: books via OTA B2B portals/GDS sub-agent, issues service-fee invoices, small domestic packages; often Rule 32(3) for air.",
        "scale.small": "IATA agency/consolidator, regional tour operator: GDS, BSP settlements, packages at 5%, TCS on outbound, corporate credit accounts with TDS.",
        "scale.medium": "Corporate TMCs/MICE operators: monthly statements per cost-centre, management fee model, airline GST invoice reconciliation for client ITC.",
        "scale.large": "National tour operators/DMCs, cab rental fleets: multi-state GSTINs, e-invoicing for B2B, inbound foreign-tourist export of services (where applicable).",
        "scale.enterprise_listed": "Listed OTAs, airlines, IRCTC: ECO obligations (9(5), TCS), segment GST, Ind AS 115 agent vs principal revenue.",
        "scale.government": "IRCTC, state tourism corporations (KTDC, MTDC, RTDC), state RTCs, Haj Committee: govt/PSU billing; pilgrimage exemptions; GeM procurement of travel by departments (with GST TDS where applicable)."
    },
    "role_variations": {
        "role.service_provider": "Airline/tour operator invoicing its own supply.",
        "role.commission_agent": "Agent earning commission/PLB from airlines/hotels (18%).",
        "role.pure_agent": "Agent collecting visa fees, permits, hotel tariffs on behalf of client at actuals.",
        "role.aggregator": "Cab/bus aggregator liable under 9(5).",
        "role.ecommerce_operator": "OTA collecting TCS and/or paying 9(5) GST.",
        "role.transporter": "Bus/cab operator."
    },
    "state_variations": [
        {"state": "state.KL", "detail": "Kerala backwater houseboats (Alappuzha/Kumarakom) — registration, per-bedroom tariffs, overnight halt rules; Kerala Tourism classification; KTDC packages.", "terms": ["kettuvallam", "vallam"], "confidence": "verify"},
        {"state": "state.LA", "detail": "Ladakh (UT, UTGST): ILP for certain areas (Indians may need for Nubra/Pangong etc. — rules changed 2021/2023, verify), environment fee, wildlife fee per day, Red Cross donation (LAHDC).", "terms": ["ILP", "environment fee"], "confidence": "verify"},
        {"state": "state.SK", "detail": "Sikkim: RAP/PAP for North Sikkim/Nathula; Sikkim Tourist Trade Act registration; tourist entry/sustainability fee per person (2024-25 — verify).", "terms": ["permit", "Nathula"], "confidence": "verify"},
        {"state": "state.AR", "detail": "Arunachal Pradesh ILP (e-ILP) fee per person; PAP for foreigners.", "terms": ["ILP"], "confidence": "verify"},
        {"state": "state.NL", "detail": "Nagaland ILP (extended to Dimapur 2019).", "terms": ["ILP"], "confidence": "verify"},
        {"state": "state.MZ", "detail": "Mizoram ILP.", "terms": ["ILP"], "confidence": "verify"},
        {"state": "state.MN", "detail": "Manipur ILP (since 2019).", "terms": ["ILP"], "confidence": "verify"},
        {"state": "state.HP", "detail": "HP: green tax on outside vehicles; Rohtang/Atal tunnel permits under NGT orders; Manali/Shimla congestion fees (verify).", "terms": ["green tax", "Rohtang permit"], "confidence": "verify"},
        {"state": "state.UK", "detail": "Uttarakhand: green cess on outside vehicles (2024-25 — verify); Char Dham yatra registration; Kedarnath helicopter seat-share (5%).", "terms": ["green cess", "yatra registration"], "confidence": "verify"},
        {"state": "state.JK", "detail": "J&K (UT): Amarnath Yatra registration and helicopter; Gulmarg gondola (JKCCC); shikara rates fixed by tourism dept.", "terms": ["shikara", "yatra"], "confidence": "verify"},
        {"state": "state.GA", "detail": "Goa Registration of Tourist Trade Act 1982 — hotels, travel agents, taxi operators register; Goa taxi app (GoaMiles) tariffs.", "terms": [], "confidence": "verify"},
        {"state": "state.TN", "detail": "Ooty/Kodaikanal e-pass regime for tourist vehicles (Madras HC 2024 — verify).", "terms": ["e-pass"], "confidence": "verify"},
        {"state": "state.AN", "detail": "Andaman & Nicobar (UT): RAP for foreigners relaxed for some islands; ferry tickets via govt DSS; eco-tourism fees.", "terms": [], "confidence": "verify"},
        {"state": "state.RJ", "detail": "Rajasthan: heritage hotel stays, RTDC packages; monument composite tickets.", "terms": [], "confidence": "regional_practice"}
    ],
    "regional_terms": [
        {"term": "kiraya / bhada", "lang": "hi_latn", "means": "c:air_base_fare"},
        {"term": "tikat", "lang": "hi_latn", "means": "c:rail_fare"},
        {"term": "yatra", "lang": "hi_latn", "means": "c:pilgrimage_package"},
        {"term": "kettuvallam", "lang": "ml_latn", "means": "c:houseboat_charge"},
        {"term": "Tatkal", "lang": "hi_latn", "means": "c:tatkal_charge"},
        {"term": "DA (driver allowance)", "lang": "en", "means": "c:cab_rental_tour"},
        {"term": "agent ka charge", "lang": "hi_latn", "means": "c:nano_counter_booking_fee"}
    ],
    "detection_signals": {
        "strong": ["PNR", "e-ticket number", "YQ", "K3", "UDF", "ASF", "fare basis", "sector", "train no + class + quota", "tour package per person twin sharing", "TCS on overseas tour", "visa fee + VFS", "IATA"],
        "medium": ["baggage", "boarding point", "check-in", "itinerary", "convenience fee", "Tatkal", "seat no"],
        "weak": ["travel", "trip", "booking"],
        "hsn_prefixes": ["9964", "99855", "996421", "996422", "996423", "996425", "998551", "998552", "9966", "996311"],
        "units": ["unit.person", "unit.room_night", "unit.trip", "unit.kilometre", "unit.day"],
        "negative": ["freight / cargo AWB (see air freight)", "LR / consignment note", "per kg goods", "hotel folio only (see hotels)"]
    },
    "validation_rules": [
        {"id": "rule.travel_tourism_ticketing.k3_rate", "check": "K3 = (base+YQ+YR) × 5% economy / 18% other (±₹1); 12% after 22 Sep 2025 ⇒ error", "severity": "error"},
        {"id": "rule.travel_tourism_ticketing.ticket_total", "check": "total = base + Σ taxes & fees (±₹1)", "severity": "error"},
        {"id": "rule.travel_tourism_ticketing.ticket_no_format", "check": "air ticket number 13 digits; prefix matches airline code table", "severity": "warn"},
        {"id": "rule.travel_tourism_ticketing.rule32_3", "check": "if agent uses Rule 32(3): GST = 18% × 5%/10% × basic fare (±₹0.5) and no separate service-fee GST", "severity": "error"},
        {"id": "rule.travel_tourism_ticketing.tour_no_itc", "check": "5% tour package supplier should not claim ITC except on input tour-operator services", "severity": "warn"},
        {"id": "rule.travel_tourism_ticketing.pass_through_outside_value", "check": "visa fees/permits/monument tickets at actuals excluded from taxable value only if pure-agent conditions met", "severity": "warn"},
        {"id": "rule.travel_tourism_ticketing.tcs_overseas", "check": "overseas package invoice shows TCS at applicable rate and PAN", "severity": "warn"},
        {"id": "rule.travel_tourism_ticketing.rail_gst_class", "check": "GST only on AC/first-class rail fares", "severity": "error"},
        {"id": "rule.travel_tourism_ticketing.eco_9_5", "check": "ride/bus invoices via ECO show ECO as supplier liable (9(5)) with 5% and no ITC", "severity": "info"}
    ],
    "edge_cases": [
        "Ticket booked before 22 Sep 2025, flown after, business class: GST at 12% charged at booking stands (time of supply) — don't flag.",
        "Agent bundles flight + hotel into one price: becomes tour operator package (5% no ITC) or two supplies? — decide by contract.",
        "Refund of no-show ticket: airline must refund statutory levies (UDF/ASF) even if fare non-refundable.",
        "Corporate gets airline B2B invoice (ITC on economy 5%) but agent's service fee invoice separately at 18%.",
        "Inbound tour for foreign tourists paid in forex: export of service only if place of supply outside India — usually not (performance in India) — verify.",
        "Outbound tour for Indian resident fully performed abroad: POS issues; TCS separately mandatory.",
        "Rail e-ticket printed by nano agent who adds ₹50: agent's charge outside IRCTC; cap rules may be breached.",
        "Credit shell used for new booking with fare difference: GST on difference at current rate.",
        "Houseboat booking via OTA: OTA under 9(5) for accommodation by unregistered houseboat owners? — verify.",
        "Helicopter charter (not seat-share) for pilgrims: 18%.",
        "Group Haj via private tour operator: not exempt; 5% package (verify).",
        "TCS on overseas tour: if buyer furnishes declaration of LRS exceeding threshold, rate changes — verify."
    ],
    "related_verticals": ["vert.hotels_hospitality", "vert.financial_services_nbfc", "vert.road_transport_gta", "vert.food_beverage_restaurants", "vert.advertising_media_events", "vert.ecommerce_marketplace_seller"],
    "sources_to_verify": ["GST 2.0 rate notifications for air passenger transport (economy/other) and tour operators", "CGST Rule 32(3), Rule 54(4)", "Sec 9(5) notifications (passenger transport, omnibus, accommodation)", "CBIC clarification on helicopter seat-share (2023)", "AERA airport tariff orders (UDF/DF per airport); MoCA ASF order", "DGCA CAR on refunds", "Finance Act 2025 & Budget 2026-27 — TCS on overseas tour package", "IRCTC convenience fee schedule", "State permit/green tax notifications (Ladakh, Sikkim, HP, Uttarakhand, NE ILP)", "Notification 12/2017-CT(R) pilgrimage exemption"]
}

ex = []
# 1 domestic economy
base = 4500; yq = 700; yr = 0
k3 = r2((base + yq + yr) * 0.05)
udf = 130; asf = 236
tot = r2(base + yq + yr + k3 + udf + asf)
fee = 300; fee_g = r2(fee * 0.18)
r323_val = r2(base * 0.05); r323_g = r2(r323_val * 0.18)
ex.append({"title": "Domestic economy DEL-BOM e-ticket + agent service fee (two agent options)", "scale": "scale.small", "state": "state.DL",
           "header": {"document": "doc.ticket_itinerary", "pnr": "X7K9QP", "ticket_number": "312xxxxxxxxxx", "airline_code": "6E", "travel_date": "2026-12-20", "cabin_class": "economy", "place_of_supply": "07-Delhi (embarkation)"},
           "lines": [{"code": "BF", "desc": "Base fare", "amount": base}, {"code": "YQ", "desc": "Fuel surcharge", "amount": yq},
                     {"code": "K3", "desc": "GST 5% on base+YQ", "amount": k3}, {"code": "UDF", "desc": "User development fee DEL (illustrative)", "amount": udf},
                     {"code": "ASF", "desc": "Aviation security fee", "amount": asf}],
           "totals": {"ticket_total": tot, "agent_option_A_service_fee": fee, "agent_option_A_gst_18": fee_g, "agent_option_A_customer_pays": r2(tot + fee + fee_g),
                      "agent_option_B_rule_32_3_value_5pct_of_base": r323_val, "agent_option_B_gst_18": r323_g},
           "notes": "UDF/ASF amounts illustrative — verify AERA/MoCA. K3 on base+YQ."})
# 2 international business BOM-DXB
base = 32000; yq = 6500; yr = 450
k3 = r2((base + yq + yr) * 0.18)
udf = 615; asf = 450; foreign = 2100
tot = r2(base + yq + yr + k3 + udf + asf + foreign)
ex.append({"title": "International business class BOM-DXB — K3 at 18% (post GST 2.0)", "scale": "scale.enterprise_listed", "state": "state.MH",
           "header": {"document": "doc.tax_invoice", "variant": "airline B2B GST invoice to corporate GSTIN", "pnr": "AB12CD", "airline_code": "AI", "cabin_class": "business", "traveller_gstin": "27AAxxxxxxx1Z2"},
           "lines": [{"code": "BF", "amount": base}, {"code": "YQ", "amount": yq}, {"code": "YR", "amount": yr}, {"code": "K3", "desc": "IGST/CGST+SGST 18%", "amount": k3},
                     {"code": "UDF/IN", "desc": "BOM UDF international (illustrative)", "amount": udf}, {"code": "ASF", "desc": "ASF international (USD-based, illustrative)", "amount": asf},
                     {"code": "F6/ZR/AE", "desc": "UAE taxes (illustrative)", "amount": foreign}],
           "totals": {"airline_value": base + yq + yr, "k3_18": k3, "ticket_total": tot},
           "notes": "Business class 18% from 22 Sep 2025 (verify). Corporate ITC on business-class air travel: allowed unless blocked (17(5)(b) blocks only certain travel benefits to employees for personal use — verify)."})
# 3 outbound Thailand package
pp = 65000; pax = 2
pkg = pp * pax
g = gst_split(pkg, 5)
inc = r2(pkg + g["cgst"] + g["sgst"])
tcs = r2(inc * 0.05)
ex.append({"title": "Outbound Thailand 5N package, Ahmedabad tour operator — 5% GST + TCS", "scale": "scale.small", "state": "state.GJ",
           "header": {"document": "doc.tax_invoice", "invoice_no": "AMD/TP/26-27/219", "date": "2026-11-02", "package_code": "BKK-PTY-5N", "package_type": "outbound_international", "traveller_pan": "ABCPxxxxxK"},
           "lines": [{"desc": "Bangkok-Pattaya 5N/6D incl. flights, hotels, transfers, sightseeing (twin sharing)", "sac": "998552", "pax": pax, "rate_per_person": pp, "amount": pkg, "gst_rate": 5}],
           "totals": {"taxable": pkg, "cgst_2_5": g["cgst"], "sgst_2_5": g["sgst"], "invoice_total": inc, "tcs_5pct_on_invoice_total": tcs, "amount_collected": r2(inc + tcs)},
           "notes": "TCS rate shown at 5% (Finance Act 2025 slab up to ₹10 L) — Budget 2026-27 may have changed rate/base; verify. GST POS for outbound tours — verify."})
# 4 Kerala domestic package with houseboat
pkg = 42000; permits = 0; entry = 600
g = gst_split(pkg, 5)
inc = r2(pkg + g["cgst"] + g["sgst"] + entry)
ex.append({"title": "Kerala 4N package (Munnar 3N + Alleppey houseboat 1N), Kochi DMC — 5% no ITC + pass-through entry tickets", "scale": "scale.micro", "state": "state.KL",
           "header": {"document": "doc.tax_invoice", "invoice_no": "KCH/26/0788", "date": "2026-12-01", "pax_count": 2, "package_type": "domestic_inbound"},
           "lines": [{"desc": "Package: Innova cab 4 days, 3N Munnar hotel (CP), 1N premium houseboat (AP)", "sac": "998552", "amount": pkg, "gst_rate": 5},
                     {"desc": "Eravikulam NP entry tickets (at actuals, pure agent)", "amount": entry, "gst": 0}],
           "totals": {"taxable": pkg, "cgst_2_5": g["cgst"], "sgst_2_5": g["sgst"], "pass_through": entry, "total": inc},
           "notes": "Entry ticket amount illustrative. Houseboat cost is inside package (no separate GST line)."})
# 5 IRCTC 3A
fare = 1845.00
fare_t, fare_g = back_calc(fare, 5)
cf = 30; cf_g = r2(cf * 0.18)
ex.append({"title": "IRCTC e-ticket 3A Mumbai-Delhi + convenience fee", "scale": "scale.enterprise_listed", "state": "state.MH",
           "header": {"document": "doc.ticket_itinerary", "pnr": "45123xxxxx", "train": "12951", "class": "3A", "quota": "GN"},
           "lines": [{"desc": "Ticket fare (incl. 5% GST on AC class)", "amount": fare, "taxable_backcalc": fare_t, "gst_5": fare_g}, {"desc": "IRCTC convenience fee (UPI)", "amount": cf, "gst_18": cf_g}],
           "totals": {"total_paid": r2(fare + cf + cf_g)}, "notes": "Railways' fare amount is shown inclusive of GST on ticket; convenience fee amounts verify."})
# 6 nano bus counter
fare = 900; agent = 50
ex.append({"title": "Bus booking counter, Indore — sleeper ticket + agent charge (nano)", "scale": "scale.nano", "state": "state.MP",
           "header": {"document": "doc.cash_receipt", "registered": False},
           "lines": [{"desc": "Indore-Pune non-AC sleeper (operator ticket)", "amount": fare, "gst": 0, "note": "non-AC bus exempt"}, {"desc": "Agent charge", "amount": agent, "gst": 0}],
           "totals": {"collected_cash": fare + agent}, "notes": "Counter unregistered; non-AC passenger transport exempt."})
data["example_invoices"] = ex
v.write(data)
