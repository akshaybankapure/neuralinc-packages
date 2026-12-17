import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[3] / "tools/generators/v_industry"))
from vlib import *
from auto_fields import HEADER, LINES
from auto_charges import CH

V = 'automobile_dealership_service'
VID = f'vert.{V}'
CMP = f'comp.{V}.'
RULE = f'rule.{V}.'

# ---------------------------------------------------------------- examples
ex = []

# 1. New SUV, Mumbai, large dealer, 40% + TCS
l, t = invoice([{'desc': 'Compact SUV 1.5 Petrol MT (4.3 m, 1497 cc) – Chassis MA1TB2SX5R1234567, Engine SX15E123456', 'hsn': '87032392',
                 'qty': 1, 'unit': 'unit.piece', 'rate': 1100000, 'disc_amt': 20000, 'gst_pct': 40}], intra=True, tcs_pct=1)
ex_show = t['value_incl_gst']
road_tax = r2(ex_show * 0.12)
onroad = {
    'ex_showroom_after_discount': ex_show, 'tcs_1pct': t['tcs_income_tax'],
    'road_tax_MH_petrol_10_to_20L_individual_12pct (verify)': road_tax,
    'registration_fee + smart_card + HP endorsement (verify)': 2300,
    'insurance_1yr_OD_3yr_TP_with_zero_dep_incl_insurer_GST': 48650,
    'fastag': 500,
    'extended_warranty_4th_5th_year (separate 18% invoice)': 17700,
    'accessories (separate 18% invoice)': 23600,
}
onroad['on_road_total'] = r2(sum(onroad.values()))
t['on_road_quotation_buildup'] = onroad
ex.append(example('New SUV >4 m petrol – retail tax invoice with TCS and on-road build-up, Mumbai', 'scale.large', 'state.MH',
                  {'invoice_no': 'VS/25-26/01427', 'invoice_date': '2026-11-14', 'dealer_code': 'MH0123', 'customer_pan': 'ABCPD1234K',
                   'financier': 'HDFC Bank Ltd', 'loan_amount': 1000000, 'registration_type': 'private_individual', 'registering_rto': 'MH-02 Andheri',
                   'booking_amount_adjusted': 21000, 'irn': 'not required (B2C)'},
                  l, t, '40% because a petrol engine of 1497 cc exceeds 1200 cc and length exceeds 4 m (either alone is enough). ₹20,000 consumer offer on invoice reduces taxable value. TCS 1% on GST-inclusive value (value > ₹10 L). Road tax, registration, insurance, FASTag are pure-agent collections outside the tax invoice; extended warranty and accessories are separate 18% invoices. Balance payable = invoice_total − booking 21,000 − loan 10,00,000.'))

# 2. 2W 125cc, Lucknow UP
l, t = invoice([{'desc': '125cc scooter DLX – Frame ME4JF50AKKT123456', 'hsn': '87112019', 'qty': 1, 'unit': 'unit.piece', 'rate': 72000, 'gst_pct': 18},
                {'desc': 'Accessory kit (saree guard, floor mat, body cover)', 'hsn': '8714', 'qty': 1, 'unit': 'unit.set', 'rate': 1500, 'gst_pct': 18}], intra=True)
t['on_road_quotation_buildup'] = {
    'tax_invoice_total': t['invoice_total'],
    'road_tax_UP_2W (approx, verify)': r2(84960 * 0.07),
    'registration + smart card + HP (verify)': 1000,
    'insurance_1yr_OD_5yr_TP_plus_CPA': 6850,
    'hsrp (included by OEM — none charged)': 0,
}
t['on_road_quotation_buildup']['on_road_total'] = r2(sum(t['on_road_quotation_buildup'].values()))
ex.append(example('125 cc scooter retail – small 2W dealer, Lucknow', 'scale.small', 'state.UP',
                  {'invoice_no': 'LKO/2W/1882', 'invoice_date': '2026-10-20', 'financier': 'Hero FinCorp', 'registration_type': 'private_individual', 'registering_rto': 'UP-32 Lucknow'},
                  l, t, '2W ≤350 cc at 18% (was 28% before 22 Sep 2025). No TCS (< ₹10 L). PAN not mandatory (< ₹2 L). Long-term 5-year TP mandatory for new 2W.'))

# 3. Insurance claim two-invoice split, Bengaluru
age_note = 'vehicle age 2 y 4 m → metal depreciation 15%'
parts = [
    ('Front bumper (plastic)', '8708', 6800, 50),
    ('Headlamp assembly LH (plastic/polycarbonate)', '8512', 9500, 50),
    ('Bonnet (metal)', '8708', 8200, 15),
    ('Windshield glass', '7007', 7400, 0),
]
labour = [('R&R bumper, headlamp, bonnet, windshield', 2400, 0), ('Denting – bonnet & apron', 1800, 0), ('Painting – 3 panels (paint material 25% → 50% dep = 12.5%)', 9000, 12.5)]
ins_lines, cust_lines = [], []
for d, h, p, dep in parts:
    dv = r2(p * dep / 100)
    ins_lines.append({'desc': f'{d} – approved {p}, less dep {dep}%', 'hsn': h, 'qty': 1, 'rate': r2(p - dv), 'gst_pct': 18})
    if dv:
        cust_lines.append({'desc': f'Depreciation {dep}% on {d}', 'hsn': h, 'qty': 1, 'rate': dv, 'gst_pct': 18})
for d, amt, dep in labour:
    dv = r2(amt * dep / 100)
    ins_lines.append({'desc': d + (f' – less paint-material dep {dv}' if dv else ''), 'hsn': '9987', 'qty': 1, 'rate': r2(amt - dv), 'gst_pct': 18})
    if dv:
        cust_lines.append({'desc': 'Paint material depreciation (customer share)', 'hsn': '9987', 'qty': 1, 'rate': dv, 'gst_pct': 18})
cust_lines.append({'desc': 'Consumables (clips, sealant, grease) – non-payable', 'hsn': '8708', 'qty': 1, 'rate': 650, 'gst_pct': 18})
li, ti = invoice(ins_lines, intra=True)
lc, tc = invoice(cust_lines, intra=True, extra_nontax=[{'desc': 'Compulsory excess (≤1500 cc) collected on insurer\'s behalf – deducted from insurer payment', 'amount': 1000}])
ti['less_compulsory_excess_deducted_by_insurer'] = -1000
ti['insurer_payable'] = r2(ti['invoice_total'] - 1000)
ex.append(example('Cashless accident claim – two invoices (insurer liability / customer liability), Bengaluru authorised workshop', 'scale.medium', 'state.KA',
                  {'job_card_no': 'JC/BLR/2526/08812', 'vehicle_reg_no': 'KA03MN4521', 'date_of_first_registration': '2024-07-10', 'odometer_km': 31540,
                   'insurer_and_policy': 'XYZ General – comprehensive, no zero-dep', 'claim_no': 'MOT/26/778812', 'surveyor': 'licensed surveyor, approval 2026-11-02', 'note': age_note},
                  {'insurer_invoice': li, 'customer_invoice': lc},
                  {'insurer_invoice': ti, 'customer_invoice': tc, 'repair_total_check': r2(ti['total_taxable_value'] + tc['total_taxable_value'])},
                  'Total approved repair taxable value = 45,750 (parts 31,900 + labour 13,200 + consumables 650) = insurer 34,595 + customer 11,155. Rubber/plastic 50%, glass 0%, metal 15% at 2–3 years. Excess ₹1,000 deducted from insurer payment after GST and paid by customer at gate pass. With zero-dep cover, the customer invoice would carry only consumables (or nothing with consumables cover).'))

# 4. Used car margin scheme, Delhi
sp, pp = 510000, 420000
margin = sp - pp
tv = r2(margin / 1.18)
l, t = invoice([{'desc': 'Used hatchback 2021, 1197 cc petrol, DL8CAF1234 – sale price 5,10,000 incl. GST on margin; margin 90,000 (Rule 32(5))', 'hsn': '8703', 'qty': 1, 'amount': tv, 'gst_pct': 18}],
               intra=True, extra_nontax=[{'desc': 'Purchase-cost component of sale price (outside taxable value under margin scheme)', 'amount': pp},
                                         {'desc': 'RC transfer – RTO fee at actuals (pure agent)', 'amount': 1350}])
ex.append(example('Used car sale under margin scheme – small pre-owned dealer, Delhi', 'scale.small', 'state.DL',
                  {'invoice_no': 'PO/2526/0331', 'invoice_date': '2026-09-28', 'purchase_from': 'individual owner (unregistered) – purchase voucher + Form 29/30',
                   'purchase_price_used': pp, 'selling_price_used': sp, 'margin_value': margin, 'customer_pan': 'BQXPS4471M'},
                  l, t, 'Sale price GST-inclusive → taxable margin = 90,000/1.18. 18% on margin (verify GST 2.0 rate for used vehicles). No ITC taken on purchase; buyer gets no ITC. Invoice should carry a margin-scheme remark. Delhi: petrol vehicles >15 y / diesel >10 y cannot ply — affects resale.'))

# 5. Nano roadside mechanic, Indore
l, t = invoice([{'desc': 'Clutch cable badla – majoori', 'qty': 1, 'rate': 100, 'gst_pct': 0},
                {'desc': 'Clutch cable (bazaar se, at cost)', 'qty': 1, 'rate': 180, 'gst_pct': 0},
                {'desc': 'Engine oil 20W-40 1 L', 'qty': 1, 'rate': 380, 'gst_pct': 0},
                {'desc': 'Chain tight + plug saaf', 'qty': 1, 'rate': 50, 'gst_pct': 0}], intra=True)
ex.append(example('Roadside bike mechanic – handwritten slip, Indore', 'scale.nano', 'state.MP',
                  {'document': 'handwritten parchi / no bill', 'gstin': 'none (unregistered)', 'payment': 'UPI to personal QR'},
                  l, t, 'No GST: unregistered service provider below threshold. Oil bought from a GST-registered shop at MRP; mechanic passes it at MRP. Typical slip text: "clutch cable 180, majoori 100, oil 380, total 710".'))

# 6. EV car Hyderabad
l, t = invoice([{'desc': 'Electric SUV 40.5 kWh – VIN MAT6EVSX2R1112233, Motor No PM4521', 'hsn': '87038040', 'qty': 1, 'amount': 1714285.71, 'gst_pct': 5}], intra=True, tcs_pct=1)
t['on_road_quotation_buildup'] = {'tax_invoice_total': t['invoice_total'], 'road_tax_TS_EV (exempt under state EV policy — verify validity)': 0,
                                  'registration_fee (waived for EV in TS — verify)': 0, 'insurance_incl_insurer_GST': 52300, 'home_charger_installation (separate 18% invoice; charger itself 5% — verify)': 29500}
t['on_road_quotation_buildup']['on_road_total'] = r2(sum(t['on_road_quotation_buildup'].values()))
ex.append(example('Electric SUV retail with TCS – Hyderabad dealer', 'scale.large', 'state.TS',
                  {'invoice_no': 'HYD/EV/0912', 'invoice_date': '2026-12-02', 'customer_pan': 'AKLPR9087Q', 'registration_type': 'private_individual'},
                  l, t, 'EV at 5% regardless of size. Ex-showroom ₹18,00,000 > ₹10 L → TCS 1%. Green plate.'))

# 7. Tyre + battery shop, Coimbatore
l, t = invoice([{'desc': 'Tyre 185/65 R15 88H tubeless', 'hsn': '40111010', 'qty': 4, 'unit': 'unit.piece', 'rate': 4400, 'gst_pct': 18},
                {'desc': 'Battery 35Ah (MF) – 36+36 months warranty', 'hsn': '85071000', 'qty': 1, 'unit': 'unit.piece', 'rate': 4150, 'gst_pct': 18},
                {'desc': 'Wheel alignment (computerised)', 'hsn': '9987', 'qty': 1, 'rate': 500, 'gst_pct': 18},
                {'desc': 'Wheel balancing incl. weights', 'hsn': '9987', 'qty': 4, 'rate': 100, 'gst_pct': 18},
                {'desc': 'Nitrogen filling (complimentary)', 'hsn': '9987', 'qty': 4, 'rate': 0, 'gst_pct': 18}], intra=True,
               extra_nontax=[{'desc': 'Less: old tyre buyback 4 × 300', 'amount': -1200}, {'desc': 'Less: old battery exchange credit', 'amount': -900}])
ex.append(example('Tyre & battery dealer – tyres, battery, alignment with buyback credits, Coimbatore', 'scale.micro', 'state.TN',
                  {'invoice_no': 'TB/1427', 'invoice_date': '2026-11-30', 'vehicle_reg_no': 'TN37DK5521', 'odometer_km': 48210},
                  l, t, 'Tyres and batteries 18% after GST 2.0 (were 28%). GST charged on full price; buyback credits deducted after tax as purchases of scrap (common practice; strict view adds old item value to consideration — verify).'))

# 8. Tractor dealer, Punjab
l, t = invoice([{'desc': 'Tractor 50 HP 2WD – Chassis no. TRC50A12345, Engine no. E50-998877', 'hsn': '87019290', 'qty': 1, 'unit': 'unit.piece', 'rate': 810000, 'gst_pct': 5},
                {'desc': 'Tractor drawbar, top link & tool kit', 'hsn': '8708', 'qty': 1, 'unit': 'unit.set', 'rate': 6000, 'gst_pct': 18}], intra=True)
ex.append(example('Agricultural tractor retail – rural tractor dealer, Sangrur', 'scale.small', 'state.PB',
                  {'invoice_no': 'SGR/TR/0458', 'invoice_date': '2026-10-08', 'financier': 'State Bank of India (KCC/tractor loan)', 'registration_type': 'agricultural', 'customer_pan': 'CFXPS2210L'},
                  l, t, 'Tractor 5%; accessories that are general vehicle parts 18% unless specified tractor parts (5%) — verify classification. Below ₹10 L → no TCS. Agricultural registration: road tax concessional/nil in several states (verify Punjab).'))

# ---------------------------------------------------------------- module
data = {
    'id': VID,
    'name': 'Automobile dealerships, service workshops, spares, tyres, batteries, used vehicles and EV charging',
    'sector': 'mixed',
    'summary': 'Covers authorised 3S dealers (sales, service, spares) for cars, two-wheelers, tractors, commercial vehicles and EVs; used-vehicle dealers under the margin scheme; authorised and independent workshops including cashless insurance-claim billing; spare-parts distributors/retailers in auto markets (Kashmere Gate, Lamington Road/Grant Road, Ritchie Street, Narayanaguda, Kurla, Sion etc.); tyre and battery dealers; roadside mechanics; public EV charging. Post GST 2.0 (22 Sep 2025): small cars/2W ≤350 cc/CVs/parts/tyres/batteries 18%, large cars & bikes >350 cc 40%, EVs and tractors 5%; compensation cess gone. Vehicle invoices carry chassis/engine numbers, TCS 1% above ₹10 L and feed Form 21/VAHAN; road tax and insurance are pure-agent pass-throughs in the on-road price.',
    'subsegments': [
        {'id': f'{VID}.new_car_dealer', 'name': 'New passenger-car dealer (3S/4S)', 'notes': 'OEM-authorised; DMS (e.g. OEM dealer management systems) generates all invoices.',
         'billing_specifics': ['One tax invoice per vehicle with chassis/engine/key no., colour, mfg month', 'GST 18% or 40% decided by cc + length + fuel; EV 5%', 'TCS 1% when value > ₹10 L', 'Separate invoices for accessories, extended warranty, service packages', 'On-road quotation/proforma lists road tax, registration, insurance, FASTag, HSRP for loan sanction', 'Form 21 sale certificate + Form 22 roadworthiness issued with invoice', 'OEM schemes passed via on-invoice discount; later credit notes from OEM']},
        {'id': f'{VID}.two_wheeler_dealer', 'name': 'Two-wheeler dealer and authorised sub-dealer (ASD/rural outlet)', 'notes': 'High volume, small tickets; ASDs buy from main dealer.',
         'billing_specifics': ['≤350 cc 18%; >350 cc (premium bikes) 40%; e-2W 5%', '5-year TP + 1-year OD insurance bundled', 'Helmet: two helmets required at sale in many states (verify)', 'ASD invoices from main dealer (B2B, e-invoice if main dealer AATO > ₹5 cr)']},
        {'id': f'{VID}.tractor_dealer', 'name': 'Tractor & farm-equipment dealer', 'notes': 'Rural; credit through banks/NBFCs, KCC; seasonal (rabi/kharif).',
         'billing_specifics': ['Tractors 5%; specified tractor parts 5%; implements (rotavator, harrow) 5% as farm machinery (verify heading)', 'Agricultural vs commercial registration changes road tax', 'Trailers/trolleys separate line (rate depends on classification — verify)']},
        {'id': f'{VID}.commercial_vehicle_dealer', 'name': 'Commercial vehicle dealer (trucks, buses, LCVs, 3W)', 'notes': 'Fleet/B2B buyers take ITC; body building is a separate supply.',
         'billing_specifics': ['Goods vehicles/buses/3W 18%', 'Chassis invoice + separate body-builder invoice (body building on customer chassis: job work / 18% — verify)', 'AIS-140 VLTD, speed governor, reflective tapes as fitments', 'Transport registration, permit, fitness certificate fees as pure agent', 'TCS when > ₹10 L; e-invoice for B2B']},
        {'id': f'{VID}.ev_dealer', 'name': 'EV dealer / OEM experience centre', 'notes': 'Many EV brands sell D2C with dealers as agents or "experience centres".',
         'billing_specifics': ['5% GST on vehicle; charger supplied with vehicle part of composite (5%) — standalone charger 5%/installation 18% (verify)', 'Central/state subsidies shown as deduction with e-voucher reference', 'Road tax/registration waivers by state policy', 'Battery-as-a-service/subscription invoices at 18%']},
        {'id': f'{VID}.used_vehicle_dealer', 'name': 'Used / pre-owned vehicle dealer and aggregator', 'notes': 'OEM certified pre-owned arms, organised platforms, and roadside "car bazaars".',
         'billing_specifics': ['Margin scheme Rule 32(5): GST on selling − purchase price, no ITC', 'Purchase voucher from individual; no RCM', 'RC transfer Form 29/30, NOC Form 28, HP termination Form 35', 'TCS 1% if sale value > ₹10 L (verify for used)', 'Warranty/refurbishment packages separate 18%']},
        {'id': f'{VID}.authorised_workshop', 'name': 'Authorised service workshop / body shop', 'notes': 'Job card → estimate → approval → invoice → gate pass.',
         'billing_specifics': ['Labour by flat-rate hours × labour rate (op codes)', 'Parts with OEM part numbers at MRP-based prices', 'Free service labour claimed from OEM; warranty parts zero-value', 'Insurance claims: two invoices (insurer/customer) or one invoice + DO', 'Prepaid package redemptions shown at zero']},
        {'id': f'{VID}.independent_garage', 'name': 'Independent / multi-brand garage and franchise service chain', 'notes': 'Bosch Car Service, myTVS, GoMechanic-type franchises and local garages.',
         'billing_specifics': ['Package pricing (basic/standard/comprehensive service)', 'Aftermarket/OES parts with lower prices', 'Many micro garages composition or unregistered — but composition is not available to service providers above ₹50 L', 'Insurance claims mostly reimbursement (customer pays, claims later)']},
        {'id': f'{VID}.spares_distributor_retailer', 'name': 'Spare-parts distributor / wholesaler / counter retailer', 'notes': 'Auto-parts markets in every city; mechanics are core customers.',
         'billing_specifics': ['MRP-based billing with mechanic discount', 'Counter cash memos; B2B credit to garages with monthly statement', 'HSN-wise lines (8708, 8714, 8511, 8421, 4016, 8482)', 'Composition dealers issue bill of supply', 'Online marketplace sales with TCS 0.5%']},
        {'id': f'{VID}.tyre_dealer', 'name': 'Tyre dealer / tyre & wheel care centre', 'notes': 'Brand-exclusive or multi-brand; truck tyre dealers also do retreading.',
         'billing_specifics': ['Per tyre with size/DOT/serial', 'Alignment, balancing, nitrogen, puncture lines', 'Old tyre buyback credit', 'Pro-rata warranty replacement', 'Retreading of customer casing: service 18% (verify)']},
        {'id': f'{VID}.battery_dealer', 'name': 'Automotive battery dealer', 'notes': 'Exchange-driven business.',
         'billing_specifics': ['Battery serial and warranty months on bill', 'Old battery exchange credit', 'Pro-rata replacement', 'EPR: used batteries to registered recyclers']},
        {'id': f'{VID}.roadside_mechanic', 'name': 'Roadside mechanic / puncture shop', 'notes': 'Nano, cash/UPI, often no bill.',
         'billing_specifics': ['Handwritten slip with labour lump sum', 'Parts at cost from nearby shop', 'No GST (unregistered)', 'Doorstep/jump-start/towing calls ₹100–₹500 call-out']},
        {'id': f'{VID}.ev_charging', 'name': 'Public EV charging point operator', 'notes': 'App-based billing; per kWh + idle fee.',
         'billing_specifics': ['Metered kWh × tariff', 'Session/idle/parking fees', 'GST 18% on charging service (verify)', 'Wallet top-ups are advances']},
    ],
    'typical_roles': ['role.dealer', 'role.sub_dealer', 'role.distributor', 'role.wholesaler', 'role.retailer', 'role.repairer', 'role.service_provider', 'role.franchisee', 'role.commission_agent', 'role.broker', 'role.aggregator', 'role.manufacturer', 'role.importer', 'role.pure_agent', 'role.ecommerce_seller'],
    'typical_channels': ['chan.walk_in_counter', 'chan.dealer_network', 'chan.b2c_retail', 'chan.b2b_credit', 'chan.institutional', 'chan.csd_canteen', 'chan.gem_portal', 'chan.b2g_tender', 'chan.marketplace', 'chan.d2c_website', 'chan.exhibition_fair', 'chan.auction', 'chan.consignment'],
    'hsn_sac': [
        {'code': '8703', 'description': 'Motor cars – petrol/CNG/LPG ≤1200 cc & ≤4000 mm; diesel ≤1500 cc & ≤4000 mm', 'gst_rate_pct': 18, 'notes': 'Small cars', 'confidence': 'statutory'},
        {'code': '8703', 'description': 'Motor cars, SUVs, MUVs above small-car limits', 'gst_rate_pct': 40, 'notes': 'Demerit rate; no cess after GST 2.0', 'confidence': 'statutory'},
        {'code': '870380', 'description': 'Electric cars', 'gst_rate_pct': 5, 'notes': '', 'confidence': 'statutory'},
        {'code': '8711', 'description': 'Motorcycles/scooters ≤350 cc', 'gst_rate_pct': 18, 'notes': '', 'confidence': 'statutory'},
        {'code': '8711', 'description': 'Motorcycles >350 cc', 'gst_rate_pct': 40, 'notes': '', 'confidence': 'statutory'},
        {'code': '871160', 'description': 'Electric two-wheelers', 'gst_rate_pct': 5, 'notes': '', 'confidence': 'statutory'},
        {'code': '8701', 'description': 'Agricultural tractors (excluding road tractors for semi-trailers of higher cc)', 'gst_rate_pct': 5, 'notes': 'Road tractors for semi-trailers >1800 cc taxed 18% (verify)', 'confidence': 'verify'},
        {'code': '8702', 'description': 'Buses (10+ persons)', 'gst_rate_pct': 18, 'notes': 'Electric buses 5%', 'confidence': 'statutory'},
        {'code': '8704', 'description': 'Goods vehicles (trucks, LCVs, pick-ups)', 'gst_rate_pct': 18, 'notes': 'Electric goods vehicles 5%', 'confidence': 'statutory'},
        {'code': '8703 / 8704 (3W)', 'description': 'Three-wheelers (auto-rickshaw, cargo 3W)', 'gst_rate_pct': 18, 'notes': 'E-3W/e-rickshaw 5%', 'confidence': 'verify'},
        {'code': '8708', 'description': 'Parts & accessories of motor vehicles', 'gst_rate_pct': 18, 'notes': 'Specified tractor parts 5%', 'confidence': 'statutory'},
        {'code': '8714', 'description': 'Parts of motorcycles and cycles', 'gst_rate_pct': 18, 'notes': 'Bicycle parts 5%', 'confidence': 'verify'},
        {'code': '4011', 'description': 'New pneumatic tyres', 'gst_rate_pct': 18, 'notes': 'Tractor/agri tyres 5%; bicycle tyres 5% (verify)', 'confidence': 'verify'},
        {'code': '4013', 'description': 'Inner tubes', 'gst_rate_pct': 18, 'notes': 'Tractor tubes 5% (verify)', 'confidence': 'verify'},
        {'code': '4012', 'description': 'Retreaded / used tyres, flaps', 'gst_rate_pct': 18, 'notes': '', 'confidence': 'verify'},
        {'code': '8507', 'description': 'Accumulators/batteries (lead-acid, Li-ion)', 'gst_rate_pct': 18, 'notes': 'Was 28% for lead-acid before GST 2.0', 'confidence': 'statutory'},
        {'code': '2710', 'description': 'Lubricating oils, greases', 'gst_rate_pct': 18, 'notes': 'Petrol/diesel themselves outside GST', 'confidence': 'statutory'},
        {'code': '3819 / 3820', 'description': 'Brake fluid / antifreeze-coolant', 'gst_rate_pct': 18, 'notes': '', 'confidence': 'statutory'},
        {'code': '8511 / 8512', 'description': 'Spark plugs, starters, alternators / lighting, horns, wipers', 'gst_rate_pct': 18, 'notes': '', 'confidence': 'statutory'},
        {'code': '8421', 'description': 'Oil/air/fuel filters', 'gst_rate_pct': 18, 'notes': '', 'confidence': 'statutory'},
        {'code': '8482 / 8483', 'description': 'Bearings / transmission shafts, clutches', 'gst_rate_pct': 18, 'notes': '', 'confidence': 'statutory'},
        {'code': '7007', 'description': 'Safety glass (windshields)', 'gst_rate_pct': 18, 'notes': '', 'confidence': 'statutory'},
        {'code': '8310', 'description': 'Number plates (HSRP)', 'gst_rate_pct': 18, 'notes': '', 'confidence': 'verify'},
        {'code': '8504', 'description': 'EV chargers (static converters)', 'gst_rate_pct': 5, 'notes': 'GST 2.0 concession for EV charging equipment — verify heading scope', 'confidence': 'verify'},
        {'code': '9987 (998714)', 'description': 'Maintenance and repair of motor vehicles (labour, packages, washing, alignment)', 'gst_rate_pct': 18, 'notes': 'Exact 6-digit SAC for motor vehicles verify', 'confidence': 'verify'},
        {'code': '9971', 'description': 'Insurance/finance agency commission received by dealer', 'gst_rate_pct': 18, 'notes': 'Insurance agent services: RCM on insurer (verify for corporate agents)', 'confidence': 'verify'},
        {'code': '9967', 'description': 'Towing / vehicle recovery', 'gst_rate_pct': 18, 'notes': '', 'confidence': 'verify'},
        {'code': '9985', 'description': 'RTO agency / documentation services (dealer\'s own fee)', 'gst_rate_pct': 18, 'notes': '', 'confidence': 'verify'},
        {'code': '9987 / 9969', 'description': 'EV charging service', 'gst_rate_pct': 18, 'notes': '', 'confidence': 'verify'},
    ],
    'billing_models': ['bm.per_piece', 'bm.mrp_based', 'bm.margin_scheme', 'bm.time_based', 'bm.package', 'bm.metered_usage', 'bm.barter_exchange', 'bm.emi_instalment', 'bm.subscription', 'bm.commission', 'bm.contract_rate', 'bm.consignment_sale'],
    'header_fields': HEADER,
    'line_item_fields': LINES,
    'charge_elements': CH,
    'uses_universal_charges': ['chg.base_price', 'chg.mrp', 'chg.trade_discount', 'chg.cash_discount', 'chg.scheme_discount', 'chg.special_discount', 'chg.festive_offer_discount', 'chg.turnover_discount', 'chg.rate_difference',
                               'chg.exchange_buyback', 'chg.extended_warranty', 'chg.amc', 'chg.installation', 'chg.delivery_charge', 'chg.handling', 'chg.insurance_transit', 'chg.freight_inward',
                               'chg.registration_fee', 'chg.reimbursement_pure_agent', 'chg.advance_adjusted', 'chg.credit_note_adjusted', 'chg.card_surcharge', 'chg.emi_processing_fee', 'chg.late_payment_interest',
                               'chg.round_off', 'chg.cgst', 'chg.sgst', 'chg.utgst', 'chg.igst', 'chg.compensation_cess_legacy', 'chg.tcs_income_tax', 'chg.tds_income_tax', 'chg.gst_tds', 'chg.gst_tcs', 'chg.tax_inclusive_adjustment'],
    'computation_order': [
        {'step': 1, 'name': 'Classify vehicle & rate', 'formula': 'rate = EV→5 | tractor→5 | goods/bus/3W→18 | car: (petrol/CNG/LPG ≤1200cc or diesel ≤1500cc) and length ≤4000mm →18 else 40 | 2W: ≤350cc→18 else 40', 'output': 'gst_rate'},
        {'step': 2, 'name': 'Vehicle taxable value', 'formula': 'basic = ex_showroom_list / (1 + gst_rate/100); taxable = basic - (consumer offer + corporate + exchange bonus + loyalty + scrappage + dealer discount) [only on-invoice]', 'output': 'vehicle_taxable_value'},
        {'step': 3, 'name': 'GST', 'formula': 'intra: CGST = SGST = taxable * rate/200; inter-state (delivery outside dealer state): IGST = taxable * rate/100', 'output': 'gst'},
        {'step': 4, 'name': 'Invoice value (ex-showroom after discounts)', 'formula': 'taxable + gst', 'output': 'invoice_value'},
        {'step': 5, 'name': 'TCS', 'formula': 'if invoice_value > 1000000: tcs = round(invoice_value * 1%, 2) [206C(1F) / 2025 Act s.394]', 'output': 'tcs'},
        {'step': 6, 'name': 'Round off and advances', 'formula': 'invoice_total = round(invoice_value + tcs); balance = invoice_total - booking_amount - loan_DO', 'output': 'balance_payable'},
        {'step': 7, 'name': 'On-road build-up (outside tax invoice)', 'formula': 'on_road = invoice_total + road_tax(state slab * vehicle_cost) + cess + registration + HP + HSRP(if separate) + FASTag + insurance(OD+TP+add-ons+CPA) + accessories invoice + EW invoice + service package', 'output': 'on_road_price'},
        {'step': 8, 'name': 'Workshop invoice', 'formula': 'labour = Σ FRT * rate; parts = Σ qty * MRP/(1+g) - disc; + consumables + sublet; GST 18% (5% tractor/EV-specific parts); round off', 'output': 'service_invoice_total'},
        {'step': 9, 'name': 'Insurance claim split', 'formula': 'for each part: dep = price * dep%(material, age); insurer += price - dep; customer += dep; labour → insurer except paint-material dep; non-payables → customer; insurer_payable = insurer_invoice_total - compulsory_excess - voluntary_excess - salvage', 'output': 'insurer_invoice, customer_invoice'},
        {'step': 10, 'name': 'Used vehicle margin', 'formula': 'margin = max(0, SP - PP); taxable = margin/(1+rate/100) if SP inclusive; GST on taxable', 'output': 'margin_tax'},
    ],
    'documents': [
        {'doc': 'doc.quotation', 'when': 'on-road price quotation / proforma for loan sanction', 'mandatory': False},
        {'doc': 'doc.proforma_invoice', 'when': 'bank/NBFC requires proforma for disbursement (DO)', 'mandatory': False},
        {'doc': 'doc.receipt_voucher', 'when': 'booking amount / advance received', 'mandatory': True},
        {'doc': 'doc.tax_invoice', 'when': 'every vehicle, accessory, spare and service sale by registered dealer', 'mandatory': True},
        {'doc': 'doc.e_invoice_irn', 'when': 'AATO > ₹5 cr on B2B invoices (fleet, sub-dealers, OEM claims)', 'mandatory': True},
        {'doc': 'doc.form_21_vehicle', 'when': 'sale certificate for registration of every new vehicle (with Form 22 roadworthiness from OEM, Form 20 application)', 'mandatory': True},
        {'doc': 'doc.insurance_policy', 'when': 'before registration/delivery (TP mandatory)', 'mandatory': True},
        {'doc': 'doc.tcs_certificate', 'when': 'TCS collected on vehicle > ₹10 L (quarterly certificate)', 'mandatory': True},
        {'doc': 'doc.e_way_bill', 'when': 'OEM → dealer, dealer → sub-dealer, branch transfers, delivery to customer beyond showroom where value > limit', 'mandatory': True},
        {'doc': 'doc.stock_transfer_challan', 'when': 'vehicle moved between dealer\'s own outlets in same state', 'mandatory': False},
        {'doc': 'doc.delivery_challan', 'when': 'demo/test-drive vehicles, vehicles sent to body builder or for display at melas', 'mandatory': True},
        {'doc': 'doc.job_card', 'when': 'every workshop visit (complaints, km, fuel level, inventory, customer signature)', 'mandatory': False},
        {'doc': 'doc.estimate_kacha_bill', 'when': 'repair estimate for customer/surveyor approval', 'mandatory': False},
        {'doc': 'doc.service_invoice', 'when': 'workshop invoice on job closure', 'mandatory': True},
        {'doc': 'doc.insurance_claim_invoice', 'when': 'cashless claim – invoice to insurer for insurer liability', 'mandatory': False},
        {'doc': 'doc.gate_pass', 'when': 'vehicle release after payment', 'mandatory': False},
        {'doc': 'doc.warranty_card', 'when': 'vehicle, battery, tyre sale', 'mandatory': False},
        {'doc': 'doc.cash_memo', 'when': 'spares counter / nano workshops', 'mandatory': False},
        {'doc': 'doc.bill_of_supply', 'when': 'composition spares dealer or exempt supplies', 'mandatory': True},
        {'doc': 'doc.purchase_bill_urd', 'when': 'purchase of used vehicle / old battery / tyre from unregistered person', 'mandatory': False},
        {'doc': 'doc.credit_note', 'when': 'OEM scheme support, price drops, returns, post-sale discount', 'mandatory': False},
        {'doc': 'doc.debit_note', 'when': 'warranty claims to OEM, price increase, short-charged TCS', 'mandatory': False},
        {'doc': 'doc.pos_receipt', 'when': 'EV charging app receipts / POS card swipes', 'mandatory': False},
        {'doc': 'doc.statement_of_account', 'when': 'monthly credit statement to garages and fleets', 'mandatory': False},
    ],
    'taxes': [
        {'tax': 'tax.gst.cgst', 'when': 'intra-state supply', 'notes': ''},
        {'tax': 'tax.gst.sgst', 'when': 'intra-state supply', 'notes': ''},
        {'tax': 'tax.gst.utgst', 'when': 'supply within UT without legislature (CH, DH, LD, AN, LA)', 'notes': ''},
        {'tax': 'tax.gst.igst', 'when': 'inter-state supply (e.g. vehicle delivered to buyer outside dealer\'s state, OEM → dealer inter-state)', 'notes': 'Place of supply for goods = where movement terminates; showroom delivery to an out-of-state buyer is intra-state'},
        {'tax': 'tax.gst.compensation_cess', 'when': 'legacy only: vehicles invoiced before 22 Sep 2025 (1–22% cess); abolished for all goods from 1 Feb 2026', 'notes': 'Dealers\' closing-stock cess credit issue at transition (verify CBIC treatment)'},
        {'tax': 'tax.gst.rcm', 'when': 'insurance agent commission (insurer pays), GTA freight for vehicle inward if 5% RCM option, legal services, sponsorship', 'notes': ''},
        {'tax': 'tax.gst.tds_sec51', 'when': 'govt/PSU purchase of vehicles or AMC > ₹2.5 L', 'notes': '2% TDS deducted by govt buyer'},
        {'tax': 'tax.gst.tcs_sec52', 'when': 'spares/accessories sold via e-commerce operators', 'notes': '0.5%'},
        {'tax': 'tax.it.tcs', 'when': 'motor vehicle value > ₹10 L', 'notes': 'it_1961: 206C(1F) 1%; it_2025: 394 (verify table entry)'},
        {'tax': 'tax.it.tds', 'when': 'dealer purchases from OEM > ₹50 L/yr if dealer turnover > ₹10 cr (194Q 0.1%); insurance commission received (194D); bank/NBFC payout (194H 2%); workshop paying sublet contractors (194C)', 'notes': 'it_1961: 194Q/194D/194H/194C; it_2025: 393(1) table (verify sl. nos.). 194D: 2% non-company / 10% company (verify)'},
        {'tax': 'tax.state.road_tax', 'when': 'registration of every vehicle', 'notes': 'Pure-agent collection; state rates in state_variations'},
        {'tax': 'tax.state.registration_fee', 'when': 'RC issue, HP endorsement, transfer', 'notes': 'CMVR fees'},
        {'tax': 'tax.state.green_tax', 'when': 'renewal of old vehicles, some states on new registration', 'notes': ''},
        {'tax': 'tax.customs.bcd', 'when': 'imported CBU cars/bikes and imported spares (importer/distributor)', 'notes': 'CBU car duty slabs revised in recent budgets — verify'},
        {'tax': 'tax.customs.igst_import', 'when': 'imports', 'notes': ''},
    ],
    'compliance': [
        {'id': CMP + 'form21_form22', 'name': 'Form 21 sale certificate and Form 22 roadworthiness', 'applies_when': 'every new vehicle sale', 'detail': 'Dealer issues Form 21 with invoice; OEM Form 22 (emission/safety compliance); dealer-point registration on VAHAN in most states.', 'confidence': 'statutory'},
        {'id': CMP + 'tcs_206c1f', 'name': 'TCS on motor vehicle > ₹10 lakh', 'applies_when': 'value > ₹10 L per vehicle', 'detail': 'Collect 1%, deposit by 7th, quarterly return and certificate; it_1961 206C(1F), it_2025 s.394.', 'confidence': 'statutory'},
        {'id': CMP + 'trade_certificate', 'name': 'Trade certificate', 'applies_when': 'dealer moving unregistered vehicles (test drives, transfer)', 'detail': 'Issued by RTO under CMVR; trade plates/numbers on vehicles in transit.', 'confidence': 'statutory'},
        {'id': CMP + 'hsrp', 'name': 'High security registration plates', 'applies_when': 'new vehicles since Apr 2019; older vehicles per state deadlines', 'detail': 'Fitted by dealer; cost inclusion in ex-showroom per MoRTH (verify).', 'confidence': 'verify'},
        {'id': CMP + 'motor_insurance', 'name': 'Mandatory TP insurance and CPA', 'applies_when': 'before registration', 'detail': 'MV Act sec 146; new cars 3-yr TP, new 2W 5-yr TP; CPA ₹15 L owner-driver for individuals.', 'confidence': 'statutory'},
        {'id': CMP + 'puc_emission', 'name': 'PUC certificate & BS-VI compliance', 'applies_when': 'new vehicle PUC valid 1 year; workshops issue PUC if authorised', 'detail': 'PUC centre fees state-fixed.', 'confidence': 'verify'},
        {'id': CMP + 'margin_scheme', 'name': 'Used vehicle margin scheme conditions', 'applies_when': 'dealer in second-hand vehicles', 'detail': 'Rule 32(5): no ITC on purchase; negative margin ignored; records of purchase price; GST 2.0 rate on margin (verify).', 'confidence': 'verify'},
        {'id': CMP + 'warranty_gst', 'name': 'Warranty replacement GST', 'applies_when': 'free replacement under OEM warranty', 'detail': 'No GST on free replacement; no ITC reversal (verify Circular 195/07/2023-GST).', 'confidence': 'verify'},
        {'id': CMP + 'battery_epr', 'name': 'Battery Waste Management Rules 2022 – EPR', 'applies_when': 'battery dealers/OEMs/importers', 'detail': 'Collect used batteries and hand to registered recyclers; producers hold EPR targets on CPCB portal.', 'confidence': 'statutory'},
        {'id': CMP + 'tyre_epr', 'name': 'Waste tyre EPR', 'applies_when': 'tyre producers/importers; dealers as collection channel', 'detail': 'EPR for waste tyres under Hazardous & Other Wastes Rules (2022 amendment) — verify current rules.', 'confidence': 'verify'},
        {'id': CMP + 'used_oil', 'name': 'Used oil / hazardous waste disposal', 'applies_when': 'workshops generating used oil, batteries, filters', 'detail': 'Sell only to SPCB-authorised re-refiners; maintain records; consent to operate from SPCB for larger workshops.', 'confidence': 'verify'},
        {'id': CMP + 'legal_metrology_mrp', 'name': 'MRP on packaged spares and lubricants', 'applies_when': 'retail sale of pre-packaged parts', 'detail': 'Cannot sell above MRP; MRP inclusive of all taxes.', 'confidence': 'statutory'},
        {'id': CMP + 'handling_charges_ban', 'name': 'Prohibition of handling/logistics charges over ex-showroom', 'applies_when': 'new vehicle sales in states with Transport Commissioner orders', 'detail': 'Collecting extra handling charges may lead to trade certificate suspension (verify state orders).', 'confidence': 'verify'},
        {'id': CMP + 'scrappage_cod', 'name': 'Vehicle scrapping – certificate of deposit', 'applies_when': 'buyer surrenders old vehicle to RVSF', 'detail': 'Road-tax concession on new vehicle (up to 25% non-transport/15% transport, state adoption varies — verify) and OEM discount.', 'confidence': 'verify'},
        {'id': CMP + 'vlt_speed_governor', 'name': 'AIS-140 VLTD / speed governor for transport vehicles', 'applies_when': 'public service and goods transport vehicles', 'detail': 'Dealer fits approved devices before registration (state notifications vary — verify).', 'confidence': 'verify'},
        {'id': CMP + 'e_invoice', 'name': 'E-invoice and 6-digit HSN', 'applies_when': 'AATO > ₹5 cr', 'detail': 'IRN on B2B invoices; HSN 6-digit above ₹5 cr AATO.', 'confidence': 'statutory'},
        {'id': CMP + 'pan_cash_limits', 'name': 'PAN and cash limits', 'applies_when': 'vehicle sales', 'detail': 'PAN required > ₹2 L; cash receipt ≥ ₹2 L from one person in a transaction prohibited (269ST / 2025 Act equivalent).', 'confidence': 'statutory'},
        {'id': CMP + 'ev_subsidy_docs', 'name': 'EV subsidy documentation', 'applies_when': 'subsidised EV sale', 'detail': 'Aadhaar-authenticated e-voucher signed by buyer and dealer; photo of buyer with vehicle uploaded to scheme portal (verify current scheme).', 'confidence': 'verify'},
    ],
    'scale_variations': {
        'scale.nano': 'Roadside mechanic / puncture wala / single-bay garage: no GSTIN, handwritten parchi or nothing; labour lump sum ("majoori 150"), parts bought from nearby shop at cost; UPI to personal QR; credit (udhaar) noted in a diary for regular auto-rickshaw/taxi drivers.',
        'scale.micro': 'Small garage or spares/tyre shop (₹20 L–₹2 cr): GST-registered (or composition for spares trading), billing in Tally/Vyapar/mobile app or pre-printed bill book; MRP back-calculation; mechanic discount; job card on paper; insurance work mostly reimbursement claims, cashless only via insurer-tied network garages.',
        'scale.small': 'Two-wheeler dealer, rural tractor dealer, multi-brand workshop, used-car lot: OEM DMS for sales and service; separate series for vehicle/service/spares; financiers\' DOs; TCS rarely triggered (2W) except premium bikes; RTO work via in-house agent.',
        'scale.medium': 'Car dealer with 1–3 outlets + body shop: full DMS, e-invoice for B2B (AATO > ₹5 cr), on-road quotations, insurance desk (corporate agent tie-up), finance desk payouts (194H/194D income), cashless claims with two-invoice split, OEM claims for free service/warranty/scheme support via debit notes.',
        'scale.large': 'Multi-outlet, multi-brand dealer group across cities: centralised billing, IRN for all B2B, 6-digit HSN, GST TDS on govt fleet sales, CSD/GeM sales, used-car arm (margin scheme), branch transfers across states treated as distinct persons (tax invoice), 194Q TDS on OEM purchases.',
        'scale.enterprise_listed': 'Listed OEMs and listed dealer groups/tyre & battery majors: OEM invoices to dealers with e-way bills and IRN, dealer trade discounts and turnover credit notes, D2C online booking, Ind-AS revenue split (vehicle vs. free services vs. extended warranty as separate performance obligations), EPR filings, sec 52 TCS on marketplace spares.',
    },
    'role_variations': {
        'role.manufacturer': 'OEM invoices dealers (ex-factory price + freight/insurance to dealer), issues credit notes for schemes/price protection; D2C EV makers invoice consumers directly with dealers earning commission.',
        'role.dealer': 'Authorised 3S dealer: vehicle retail invoices, accessories, EW, service, spares; collects road tax/insurance as pure agent; earns OEM incentives and insurer/financier commissions.',
        'role.sub_dealer': 'ASD/rural outlet buys vehicles from main dealer on B2B invoice; sells at OEM ex-showroom; thin margin; may lack DMS.',
        'role.distributor': 'Spare-parts/lubricant/tyre/battery distributor: B2B invoices to retailers and garages at dealer price, schemes, turnover discounts, credit 15–60 days.',
        'role.wholesaler': 'Auto-parts market wholesaler: bulk aftermarket parts, MRP-less discount, cash/credit, e-way bills for inter-state dispatch.',
        'role.retailer': 'Counter retailer: MRP-based bills with mechanic discount; tyre/battery shops with buyback credits.',
        'role.repairer': 'Workshop/garage: job card, labour + parts invoice, insurance claim billing; nano mechanics unregistered.',
        'role.franchisee': 'Branded multi-brand service franchise: franchisor-prescribed package prices, royalty to franchisor (18%).',
        'role.commission_agent': 'Dealer acting as insurance corporate agent/POSP or finance DSA: invoices commission to insurer/bank at 18% (or RCM for insurance agent — verify).',
        'role.broker': 'Used-car broker: brokerage on facilitation (18% if registered), RC transfer agent fees; no title to vehicle.',
        'role.aggregator': 'Used-car platform buying and reselling under margin scheme; or marketplace model charging commission.',
        'role.importer': 'CBU importer/distributor: customs duty pass-through in price; IGST on import as ITC.',
        'role.pure_agent': 'Dealer paying road tax, registration, insurance on customer\'s behalf at actuals — excluded from value under Rule 33 when conditions met.',
        'role.service_provider': 'EV charging point operator / RSA provider: metered or subscription billing at 18%.',
        'role.ecommerce_seller': 'Spares/accessories sold on marketplaces; TCS 0.5% by operator; 194O TDS 0.1%.',
    },
    'state_variations': [
        {'state': 'state.MH', 'detail': 'Lifetime road tax on private cars (individual): petrol ~11% (≤₹10 L), 12% (₹10–20 L), 13% (>₹20 L); diesel +2%; CNG/LPG lower; company-registered ~20%; 2W ~11%; EVs exempt under state EV policy; increases announced in 2025 for higher-value vehicles. Handling charges declared illegal by Transport Commissioner. Term "passing" for RTO registration.', 'terms': ['passing', 'RTO passing'], 'confidence': 'verify'},
        {'state': 'state.KA', 'detail': 'Lifetime tax with cess: cars ~13% (≤₹5 L), 14% (₹5–10 L), 17% (₹10–20 L), 18% (>₹20 L) plus 11% cess on tax; 2W ~10–12%; among the highest in India — historically led to cross-state (Puducherry) registrations. EV exemption narrowed for high-value EVs from 2025. "Tinkering" for denting.', 'terms': ['life tax', 'tinkering'], 'confidence': 'verify'},
        {'state': 'state.DL', 'detail': 'One-time road tax: petrol cars ~4% (≤₹6 L), 7% (₹6–10 L), 10% (>₹10 L); diesel 25% higher; lower for women owners; 2W 2–8% by price; EVs exempt from road tax and registration under Delhi EV policy; one-time parking charge collected at registration; age limits (10-yr diesel / 15-yr petrol) shape used-car market.', 'terms': ['one time tax', 'OTT'], 'confidence': 'verify'},
        {'state': 'state.TN', 'detail': 'Life tax revised in Nov 2023: 2W ~10% (≤₹1 L) / 12% (>₹1 L); cars ~12% (≤₹5 L) to 20% (>₹20 L) — verify slabs; EV road-tax exemption under state policy (verify validity).', 'terms': ['saalai vari', 'velai kooli'], 'confidence': 'verify'},
        {'state': 'state.KL', 'detail': 'One-time tax on private cars by price slabs (~9% to 21%); 2W ~10–12%; EV concession (5% tax for EVs — verify); strong opposition to handling charges (MVD orders).', 'terms': ['ottathavana nikuthi'], 'confidence': 'verify'},
        {'state': 'state.GJ', 'detail': 'Low lifetime tax ~6% for cars and 2W (individual); company ~12%; EV road-tax concession.', 'terms': [], 'confidence': 'verify'},
        {'state': 'state.RJ', 'detail': 'Lifetime tax by cc/price ~6–10% cars, 2W ~4–10%; EV exemption under state policy (verify).', 'terms': [], 'confidence': 'verify'},
        {'state': 'state.UP', 'detail': 'Cars ~8% (≤₹10 L) / 10% (>₹10 L); 2W ~7% (≤₹1 L) / 10% (>₹1 L); EVs exempt till policy end; strong hybrids road-tax waived (2024 order — verify).', 'terms': [], 'confidence': 'verify'},
        {'state': 'state.HR', 'detail': 'Cars ~5% (≤₹6 L), 8% (₹6–20 L), 10% (>₹20 L); 2W ~4–8%; NCR buyers compare with Delhi.', 'terms': [], 'confidence': 'verify'},
        {'state': 'state.PB', 'detail': 'Cars ~9% (≤₹15 L) / 11% (>₹15 L) plus cess; 2W ~8%; agricultural tractors registered in agricultural category with concessional/nil tax (verify).', 'terms': [], 'confidence': 'verify'},
        {'state': 'state.TS', 'detail': 'Life tax: 2W ~12–14%, cars ~13–18% by price; company-owned higher; 100% road-tax and registration fee exemption for EVs under state EV policy from Nov 2024 (verify end date).', 'terms': ['life tax'], 'confidence': 'verify'},
        {'state': 'state.AP', 'detail': 'Life tax: 2W ~12–13%, cars ~12–18% by price; similar terminology to Telangana.', 'terms': ['life tax'], 'confidence': 'verify'},
        {'state': 'state.WB', 'detail': 'One-time tax by cc/price slabs; Kolkata 2W/car rates lower than South Indian states.', 'terms': [], 'confidence': 'verify'},
        {'state': 'state.BR', 'detail': 'One-time tax ~8–12% by price for cars, 2W ~8–12%.', 'terms': [], 'confidence': 'verify'},
        {'state': 'state.MP', 'detail': 'Lifetime tax cars ~8% (≤₹10 L) / 10% (>₹10 L); 2W ~5–10%; EV concession.', 'terms': [], 'confidence': 'verify'},
        {'state': 'state.CG', 'detail': 'Lifetime tax ~5–9% by vehicle cost; EV concession.', 'terms': [], 'confidence': 'verify'},
        {'state': 'state.OD', 'detail': 'One-time tax ~6–10% by price; EV exemption under state policy.', 'terms': [], 'confidence': 'verify'},
        {'state': 'state.GA', 'detail': 'One-time tax ~9–11% for cars by price; 2W lower.', 'terms': [], 'confidence': 'verify'},
        {'state': 'state.CH', 'detail': 'UT: UTGST instead of SGST; relatively low one-time tax; buyers from Punjab/Haryana tricity compare rates.', 'terms': [], 'confidence': 'verify'},
        {'state': 'state.PY', 'detail': 'UT with legislature (SGST applies); historically very low lifetime tax — cross-state registrations from Karnataka/TN challenged by those states.', 'terms': [], 'confidence': 'verify'},
        {'state': 'state.JH', 'detail': 'One-time tax ~6–9% by price.', 'terms': [], 'confidence': 'verify'},
        {'state': 'state.UK', 'detail': 'One-time tax ~8–10% for cars; hill-state dealers.', 'terms': [], 'confidence': 'verify'},
        {'state': 'state.HP', 'detail': 'Lower one-time tax for residents; special-category GST threshold ₹20 L for goods; tourist/taxi permit-heavy CV market.', 'terms': [], 'confidence': 'verify'},
        {'state': 'state.JK', 'detail': 'UT with legislature; one-time tax by price; special-category thresholds.', 'terms': [], 'confidence': 'verify'},
        {'state': 'state.AS', 'detail': 'One-time tax by cc/price, lower than South Indian states; NE states special-category GST thresholds.', 'terms': [], 'confidence': 'verify'},
        {'state': 'state.LA', 'detail': 'UT without legislature: UTGST.', 'terms': [], 'confidence': 'verify'},
    ],
    'regional_terms': [
        {'term': 'on-road', 'lang': 'en', 'means': f'fld.{V}.ex_showroom_price'},
        {'term': 'passing', 'lang': 'mr_latn', 'means': f'chg.{V}.registration_fee_rto'},
        {'term': 'life tax', 'lang': 'te_latn', 'means': f'chg.{V}.road_tax'},
        {'term': 'saalai vari', 'lang': 'ta_latn', 'means': f'chg.{V}.road_tax'},
        {'term': 'majoori', 'lang': 'hi_latn', 'means': f'chg.{V}.roadside_labour_majoori'},
        {'term': 'majuri', 'lang': 'gu_latn', 'means': f'chg.{V}.labour_charges'},
        {'term': 'mazuri', 'lang': 'mr_latn', 'means': f'chg.{V}.labour_charges'},
        {'term': 'kooli', 'lang': 'ta_latn', 'means': f'chg.{V}.labour_charges'},
        {'term': 'mojuri', 'lang': 'bn_latn', 'means': f'chg.{V}.labour_charges'},
        {'term': 'tinkering', 'lang': 'kn_latn', 'means': f'chg.{V}.denting_painting'},
        {'term': 'thoka-thaki', 'lang': 'hi_latn', 'means': f'chg.{V}.denting_painting'},
        {'term': 'panchar', 'lang': 'hi_latn', 'means': f'chg.{V}.puncture_repair'},
        {'term': 'mobil', 'lang': 'hi_latn', 'means': f'chg.{V}.lubricants_oil'},
        {'term': 'saman', 'lang': 'hi_latn', 'means': f'chg.{V}.spare_parts'},
        {'term': 'mistri discount', 'lang': 'hi_latn', 'means': f'chg.{V}.mechanic_discount'},
        {'term': 'purani battery', 'lang': 'hi_latn', 'means': f'chg.{V}.old_battery_exchange_credit'},
        {'term': 'naam transfer', 'lang': 'hi_latn', 'means': f'chg.{V}.rc_transfer_charges'},
        {'term': 'bima', 'lang': 'hi_latn', 'means': f'chg.{V}.insurance_od_premium'},
        {'term': 'bayana', 'lang': 'hi_latn', 'means': f'chg.{V}.booking_amount'},
        {'term': 'zero dep', 'lang': 'en', 'means': f'chg.{V}.insurance_addons'},
        {'term': 'MGP / MGA / HGP', 'lang': 'en', 'means': f'fld.{V}.genuine_or_aftermarket'},
        {'term': 'local maal / duplicate', 'lang': 'hi_latn', 'means': f'fld.{V}.genuine_or_aftermarket'},
        {'term': 'gaadi number', 'lang': 'hi_latn', 'means': f'fld.{V}.vehicle_reg_no'},
        {'term': 'chesis number', 'lang': 'hi_latn', 'means': f'fld.{V}.vin_chassis_no'},
    ],
    'detection_signals': {
        'strong': ['chassis no + engine no', 'VIN', 'ex-showroom', 'Form 21', 'hypothecation', 'TCS u/s 206C(1F)', 'job card / RO no + KM reading', 'insurance liability / customer liability', 'depreciation % on parts', 'compulsory excess', 'margin scheme Rule 32(5)', 'labour + spares + consumables', 'wheel alignment / balancing', 'kWh + charger ID'],
        'medium': ['road tax', 'RTO', 'HSRP', 'FASTag', 'extended warranty', 'zero dep', 'part no', 'MRP less %', 'tyre size pattern 185/65 R15', 'battery Ah', 'odometer', 'vehicle registration number pattern'],
        'weak': ['service', 'oil', 'accessories', 'fitting', 'washing'],
        'hsn_prefixes': ['8701', '8702', '8703', '8704', '8711', '8708', '8714', '4011', '4012', '4013', '8507', '2710', '3819', '3820', '8511', '8512', '8421', '8482', '8483', '7007', '8310', '9987', '9971', '9967'],
        'units': ['unit.piece', 'unit.set', 'unit.pair', 'unit.litre', 'unit.millilitre', 'unit.gram', 'unit.hour', 'unit.kwh'],
        'regex': [r'\bM[A-Z][A-Z0-9][A-HJ-NPR-Z0-9]{14}\b', r'\b[A-Z]{2}[ -]?\d{1,2}[ -]?[A-Z]{0,3}[ -]?\d{4}\b', r'\b\d{2}\s?BH\s?\d{4}\s?[A-Z]{1,2}\b', r'\b\d{3}/\d{2}\s?Z?R\s?\d{2}\b', r'(?i)\b\d{1,2}W-?\d{2}\b'],
        'negative': ['per night', 'room tariff', 'LR no + freight per MT', 'per bag', 'mandi', 'per litre petrol/diesel at nozzle (fuel vertical)', 'fabric', 'per sq ft'],
    },
    'validation_rules': [
        {'id': RULE + 'gst_category', 'check': 'Vehicle GST rate consistent with category: EV/tractor 5; car 18 only if (petrol/CNG/LPG ≤1200 cc or diesel ≤1500 cc) and length ≤4000 mm, else 40; 2W 18 if ≤350 cc else 40; CV/bus/3W 18', 'severity': 'error'},
        {'id': RULE + 'no_old_slabs', 'check': 'Invoice dated ≥ 2025-09-22 must not carry 28% or compensation cess; ≥ 2026-02-01 no cess at all', 'severity': 'error'},
        {'id': RULE + 'ex_showroom_math', 'check': 'ex_showroom = taxable + CGST + SGST (or IGST) ± ₹1', 'severity': 'error'},
        {'id': RULE + 'tcs_trigger', 'check': 'If vehicle invoice value > ₹10,00,000 then TCS = 1% of value (±₹1) present, unless buyer is govt/embassy; if ≤ ₹10 L, TCS absent', 'severity': 'error'},
        {'id': RULE + 'pan_required', 'check': 'Customer PAN present when invoice value > ₹2,00,000 or TCS collected', 'severity': 'warn'},
        {'id': RULE + 'vin_format', 'check': 'VIN/chassis 17 chars, no I/O/Q (older/tractor/2W frame nos may differ — warn only)', 'severity': 'warn'},
        {'id': RULE + 'engine_no_present', 'check': 'Every new-vehicle line has chassis and engine/motor number', 'severity': 'error'},
        {'id': RULE + 'discount_reduces_value', 'check': 'Σ on-invoice discounts ≤ basic price; taxable = basic − discounts (±₹1)', 'severity': 'error'},
        {'id': RULE + 'pure_agent_outside_value', 'check': 'Road tax, registration, insurance premium lines carry no GST on dealer invoice; if they carry GST, flag mis-classification', 'severity': 'warn'},
        {'id': RULE + 'handling_flag', 'check': 'Presence of handling/logistics/PDI charges on new-vehicle bills → flag (possible state violation)', 'severity': 'warn'},
        {'id': RULE + 'labour_math', 'check': 'labour line = flat_rate_hours × labour_rate_per_hour (±₹1)', 'severity': 'error'},
        {'id': RULE + 'mrp_ceiling', 'check': 'Per-unit price incl. GST ≤ MRP for packaged spares/lubricants/tyres/batteries', 'severity': 'error'},
        {'id': RULE + 'depreciation_slab', 'check': 'depreciation_pct matches material class and vehicle age (metal: <6m 0, ≤1y 5, ≤2y 10, ≤3y 15, ≤4y 25, ≤5y 35, ≤10y 40, >10y 50; plastic/rubber/tyre/battery/airbag 50; fibreglass 30; glass 0); zero-dep policy → 0', 'severity': 'warn'},
        {'id': RULE + 'claim_split_sum', 'check': 'insurer_share + customer_share = approved line amount (±₹1); Σ insurer invoice + Σ customer invoice taxable = total repair taxable', 'severity': 'error'},
        {'id': RULE + 'excess_after_tax', 'check': 'Compulsory/voluntary excess is deducted from insurer payable, not from taxable value', 'severity': 'warn'},
        {'id': RULE + 'margin_non_negative', 'check': 'Margin-scheme taxable value = max(0, SP − PP) (÷(1+rate) if inclusive); no ITC claimed on that vehicle; no GST shown separately as ITC-eligible', 'severity': 'error'},
        {'id': RULE + 'buyback_after_tax', 'check': 'Old tyre/battery/vehicle credit not deducted from taxable value of new item (unless treated as discount by policy)', 'severity': 'warn'},
        {'id': RULE + 'ev_kwh_math', 'check': 'EV charging amount = kWh × rate + idle_minutes × idle_rate + session fee (±₹0.50)', 'severity': 'error'},
        {'id': RULE + 'reg_no_format', 'check': 'Registration number matches state-code pattern or BH pattern; state code consistent with RTO', 'severity': 'info'},
        {'id': RULE + 'round_off', 'check': '|round_off| ≤ ₹0.50', 'severity': 'error'},
    ],
    'example_invoices': ex,
    'edge_cases': [
        'Car length exactly 4,000 mm vs 3,995 mm and engine 1,197 vs 1,199 cc decide 18% vs 40% — length measured without accessories (tow hook/roof rails added by dealer do not change OEM homologated length; verify).',
        'Vehicles in dealer stock on 22 Sep 2025 bought at 28% + cess but sold at 18%/40%: accumulated cess credit and price-reduction pass-through issues; cess fully abolished 1 Feb 2026 (verify CBIC transition treatment).',
        'Buyer from another state takes delivery at showroom → intra-state CGST+SGST; dealer delivers to buyer\'s state → IGST and e-way bill.',
        'Company buyer wants GST input on a car: blocked u/s 17(5)(a) unless used for further supply, passenger transport, or driving training; for CVs ITC is available — header GSTIN alone does not imply ITC.',
        'TCS on ₹10,00,001 vehicle: threshold is per vehicle value; multiple cheaper vehicles to one buyer do not aggregate. Whether value includes GST is a long-running practice question (most dealers include) — verify.',
        'Discount given as "free insurance" or "free accessories": the insurer still bills full premium; dealer pays it — treat as dealer expense/discount; GST implications for free accessories debated.',
        'OEM post-sale scheme support (credit notes to dealer) after vehicle invoiced: does not reduce dealer\'s output GST unless credit note to customer; dealer\'s receipt from OEM not a supply if pure price reduction (CBIC 2025 clarification — verify).',
        'Insurance claim where customer has zero-dep but exhausted the yearly zero-dep claim count: depreciation reappears on the customer invoice.',
        'Total loss / constructive total loss: insurer pays IDV minus salvage; workshop bills only towing/parking/dismantling charges.',
        'Reimbursement claims (non-cashless): single invoice in customer\'s name for full amount; customer pays and claims from insurer; insurer cannot take ITC.',
        'Used car purchased from a registered business that charged GST: dealer may either take ITC and charge full GST, or forgo ITC and use margin scheme — not both.',
        'Used vehicle sold below purchase price: negative margin → zero GST, but invoice still mandatory; loss cannot be set off against other vehicles\' margin.',
        'Demo/test-drive vehicles capitalised by dealer and sold later as "demo car": if ITC was claimed, full GST on sale value; else margin scheme possible (verify).',
        'Free service coupon redeemed at a different dealer than the selling dealer: claim goes to OEM by servicing dealer.',
        'Accessories fitted before invoicing and included in a single vehicle price at 40%: GST rises from 18% to 40% on accessory value — bill separately.',
        'Battery exchange where the old battery is from a different vehicle/brand: credit by weight; scrap lead batteries are hazardous waste — only authorised dealers may collect.',
        'Roadside mechanic who crosses ₹20 L turnover (common in busy highway dhaba belts) must register; often unaware — detection should not assume nano mechanics are compliant or non-compliant.',
        'EV home charger: bundled free with vehicle (composite, 5%) vs sold separately (charger 5% — verify) with installation service 18%.',
        'Road tax refund when vehicle is re-registered in another state: pro-rata refund claim from original state; new state levies tax on depreciated value.',
        'BH-series vehicles pay tax for 2 years; dealer collects only 2-year tax — on-road price looks lower than lifetime-tax states.',
    ],
    'related_verticals': ['vert.petroleum_fuel_gas', 'vert.financial_services_nbfc', 'vert.repair_maintenance_amc', 'vert.equipment_rental_hire', 'vert.road_transport_gta', 'vert.steel_metals_scrap', 'vert.import_export_trade', 'vert.ecommerce_marketplace_seller', 'vert.government_supply_b2g', 'vert.solar_renewable_energy', 'vert.utilities_electricity_water_telecom', 'vert.industrial_machinery_spares', 'vert.agri_inputs', 'vert.consumer_electronics_mobile'],
    'sources_to_verify': [
        'CBIC GST rate notifications of Sep 2025 implementing GST 2.0 (09/2025-CTR series) — vehicle, parts, tyres, batteries, EV, tractor entries',
        'Status of the 2018 old-and-used-vehicles concessional rate notification after GST 2.0',
        'CGST Rules 2017 – Rule 32(5) margin scheme; Rule 33 pure agent',
        'CBIC circular on warranty replacement (195/07/2023-GST — verify)',
        'CBIC 2024 clarification on ITC for insurers in cashless motor claims; 2025 clarification on post-sale discounts',
        'Income-tax Act 1961 s.206C(1F) and Income-tax Act 2025 s.394 TCS table',
        'Central Motor Vehicles Rules – fee schedule (Rule 81), trade certificate, Form 20/21/22/34/35/28/29/30',
        'State Motor Vehicles Taxation Acts and latest schedules (MH, KA, DL, TN, KL, GJ, UP, TS, AP, etc.)',
        'MoRTH BH-series registration notification (2021) and amendments',
        'MoRTH HSRP orders; FASTag annual pass notification (2025)',
        'IRDAI/legacy India Motor Tariff depreciation schedule and compulsory deductibles; long-term TP mandate (2018)',
        'PM E-DRIVE scheme guidelines (Ministry of Heavy Industries) and state EV policies',
        'Battery Waste Management Rules 2022; EPR for waste tyres',
        'Ministry of Power guidelines for public EV charging infrastructure (tariff/service charge caps)',
    ],
}

if __name__ == '__main__':
    write_vertical(V, data)
