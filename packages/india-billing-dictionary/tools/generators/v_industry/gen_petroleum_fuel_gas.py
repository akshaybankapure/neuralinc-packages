import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[3] / "tools/generators/v_industry"))
from vlib import *  # noqa

V = 'petroleum_fuel_gas'
c = Ch(V)
f = Fl(V)
P = 'chg.' + V + '.'
F = 'fld.' + V + '.'

RET = ['role.dealer', 'role.retailer', 'role.franchisee']
LPGR = ['role.distributor']
ALLS = ['scale.nano', 'scale.micro', 'scale.small', 'scale.medium', 'scale.large', 'scale.enterprise_listed']

# ---------------------------------------------------------------- subsegments
subsegments = [
    {'id': 'vert.petroleum_fuel_gas.retail_outlet_ms_hsd', 'name': 'Petrol pump / retail outlet (MS, HSD, premium fuels)',
     'notes': 'Dealer of an OMC (IOCL, BPCL, HPCL) or private retailer (Nayara, Jio-bp, Shell). Formats: COCO (company owned company operated), CODO (company owned dealer operated), DODO (dealer owned dealer operated), Kisan Seva Kendra (rural low-volume ROs).',
     'billing_specifics': [
         'Petrol (MS) and diesel (HSD) are outside GST: the sale slip shows product, nozzle/DU number, rate per litre, volume (2 decimals), amount, often density at 15°C, and "inclusive of all taxes"; no GST is charged.',
         'Retail selling price (RSP) already contains central excise (BED + SAED + Road & Infrastructure Cess + AIDC), dealer commission and state VAT/cess; nothing is added at the pump.',
         'Customer can preset by amount (₹500) or volume (10 L); preset-by-amount makes volume the derived figure (rounded to 0.01 L).',
         'Printed DU/automation slip (receipt) for walk-ins; handwritten cash memo or "parchi" at rural outlets; VAT retail invoice only on request.',
         'Lubricants, greases, coolant, AdBlue/DEF are GST goods (18%) — billed on a separate GST tax invoice or a separate GST section of the same receipt.',
         'Free air (and nitrogen at extra cost at many outlets), drinking water, toilets and first-aid are mandatory amenities under OMC marketing discipline guidelines — never billed.',
         'Prices revised daily at 06:00 under dynamic pricing (practically stable for long periods); rate on slip must match the outlet display board for that day.'
     ]},
    {'id': 'vert.petroleum_fuel_gas.fleet_credit_transporter', 'name': 'Fleet cards and transporter credit accounts',
     'notes': 'Transporters, bus operators, construction and mining fleets buy on credit against slips/indents, OMC fleet cards (prepaid/postpaid), or via fuel-management apps.',
     'billing_specifics': [
         'Driver signs a credit slip/indent ("parchi", "coupon", "indent book") with vehicle number, odometer reading and quantity; slips accumulate in a running account.',
         'Fortnightly or monthly statement of account lists slips vehicle-wise; lubes on a separate GST tax invoice; cash advances given to drivers added to the account.',
         'Dealer-level volume discount (₹ per litre from dealer margin) or OMC fleet-card loyalty points shown as a credit on the statement.',
         'Fleet-card transactions are settled by the OMC to the dealer; the card statement (OMC portal) is the customer\'s record, not the dealer\'s slip.',
         'Overdue interest (often 18–24% p.a.) charged by larger dealers; cheque bounce charges; credit limit per vehicle/account.'
     ]},
    {'id': 'vert.petroleum_fuel_gas.lubricants_distribution', 'name': 'Lubricants and specialities (OMC brands, Castrol, Shell, Gulf, Valvoline, local blenders)',
     'notes': 'Sold at pumps, by lube distributors to garages/retailers, and by industrial lube distributors in drums/barrels.',
     'billing_specifics': [
         'MRP-based packs (0.5 L to 20 L buckets, 50 L / 210 L barrels); GST 18%; retailer/mechanic discount off MRP.',
         'Distributor schemes: quantity slab discounts, target incentives by credit note, free gifts (e.g., 1 L free on 10 L), mechanic loyalty coupons inside packs.',
         'Industrial: per litre/kg pricing, barrel deposit or barrel cost, oil analysis service.'
     ]},
    {'id': 'vert.petroleum_fuel_gas.lpg_domestic_distribution', 'name': 'LPG distributor — domestic (14.2 kg, 5 kg) and NDEC',
     'notes': 'OMC-appointed distributor (Indane, Bharatgas, HP Gas) serving households; Pradhan Mantri Ujjwala Yojana (PMUY) connections; Rajiv Gandhi Gramin LPG Vitarak (RGGLV) in rural areas.',
     'billing_specifics': [
         'Refill cash memo printed from OMC software at booking; RSP per cylinder is GST-inclusive at 5%; home delivery within the free delivery radius is included.',
         'Cash & carry rebate when the consumer collects from the godown/showroom (verify current rebate).',
         'Subsidy (DBTL/PAHAL) is not deducted on the bill — consumer pays the market RSP and eligible subsidy (now mainly PMUY targeted subsidy) is credited to the bank account.',
         'New connection: Subscription Voucher (SV) with refundable cylinder and regulator security deposits, DGCC (blue book) charge, installation/demo charge, Suraksha hose; optional hot plate (stove) sale.',
         'Mandatory periodic safety inspection charge (every 5 years — verify); transfer voucher on relocation; Termination Voucher (TV) on surrender refunds deposits.',
         'Delivery authentication code (DAC/OTP) given to consumer at booking and quoted to delivery person (verify current scope).'
     ]},
    {'id': 'vert.petroleum_fuel_gas.lpg_commercial', 'name': 'LPG — commercial / industrial (19 kg, 47.5 kg, 425 kg jumbo, bulk)',
     'notes': 'Restaurants, hotels, dhabas, caterers, industries; also parallel marketers (private LPG) and bulk LPG in tankers.',
     'billing_specifics': [
         'GST tax invoice at 18% (no subsidy); B2B buyers want GSTIN on invoice for ITC.',
         'Price revised on the 1st of each month by OMCs; distributor-level discount on commercial cylinders is common in competitive markets.',
         'Cylinder security deposit per cylinder held; jumbo/425 kg cylinders and manifold installations may carry cylinder rental.',
         'Bulk LPG supplied by weight (MT) through tankers with weighbridge slips; tank installations at customer site.'
     ]},
    {'id': 'vert.petroleum_fuel_gas.auto_lpg', 'name': 'Auto LPG dispensing station (ALDS)',
     'notes': 'LPG sold as automotive fuel by litre through dispensers; GST applies (LPG is a GST good).',
     'billing_specifics': ['Rate per litre GST-inclusive at 18% (verify); slip shows litres and amount like a petrol DU slip but tax is GST, not VAT.']},
    {'id': 'vert.petroleum_fuel_gas.cng_station', 'name': 'CNG station (CGD company owned or DODO/OMC outlet)',
     'notes': 'CNG (compressed natural gas) is natural gas — outside GST; state VAT applies; sold per kg.',
     'billing_specifics': [
         'Dispenser slip shows kg, rate/kg, amount; no GST.',
         'Dealer/OMC outlet earns commission per kg from the CGD entity; dispenser cascade/compressor charges are internal.',
         'Fleet CNG cards and auto-rickshaw/taxi heavy usage; long queues; cash-heavy.'
     ]},
    {'id': 'vert.petroleum_fuel_gas.png_city_gas', 'name': 'Piped natural gas (PNG) — domestic, commercial, industrial',
     'notes': 'City gas distribution (CGD) entities authorised by PNGRB (e.g., IGL, MGL, Gujarat Gas, Adani Total Gas, GAIL Gas).',
     'billing_specifics': [
         'Domestic: bimonthly/monthly meter-reading bill in SCM × slab/flat rate (gas value outside GST, state VAT included or added); connection/registration/meter related charges attract GST 18%.',
         'Refundable security deposit at connection; EMI option for connection charges; late payment charges; minimum charges in some tariffs.',
         'Industrial: billing in MMBTU or SCM corrected to GCV; take-or-pay / minimum guaranteed offtake; transportation/marketing margin; VAT varies by state.'
     ]},
    {'id': 'vert.petroleum_fuel_gas.bulk_hsd_industrial', 'name': 'Bulk diesel / industrial fuels (HSD, LDO, furnace oil, LSHS, bitumen)',
     'notes': 'Direct sales by OMCs to industrial/institutional consumers (bulk/direct consumers), dealer-to-consumer barrel/tanker supply, doorstep diesel delivery via mobile dispensers.',
     'billing_specifics': [
         'Invoice in KL at 15°C (volume corrected), with density and temperature; basic price + central excise + state VAT/cess shown separately on OMC invoices.',
         'Bulk/institutional prices can be higher than retail (non-retail price) — verify price basis.',
         'LDO, furnace oil, bitumen, petroleum coke are GST goods (18% — verify individual items); HSD stays non-GST.',
         'Doorstep delivery/mobile dispenser operators charge a delivery fee per litre or per trip (GST treatment — verify).'
     ]},
    {'id': 'vert.petroleum_fuel_gas.pds_kerosene', 'name': 'Kerosene — PDS (SKO) and non-PDS',
     'notes': 'Superior kerosene oil through ration shops/kerosene agents and hawkers; many states are now kerosene-free under PDS.',
     'billing_specifics': ['PDS kerosene at notified issue price, GST 5%; non-PDS kerosene 18% (verify); ration card number recorded; small quantities in litres.']},
    {'id': 'vert.petroleum_fuel_gas.aviation_fuel', 'name': 'Aviation turbine fuel (ATF) and aviation gasoline',
     'notes': 'Sold by OMCs/private into-plane operators at airports to airlines, charter operators and flying clubs.',
     'billing_specifics': [
         'ATF value outside GST (central excise + state VAT; many states levy low VAT for regional connectivity flights — verify).',
         'Into-plane service charge and fuel throughput/infrastructure charges billed separately with GST 18% (verify).',
         'Price revised monthly; quantity in KL at 15°C; international flights uplift without excise/VAT under bond conditions (verify).'
     ]},
]

# ---------------------------------------------------------------- hsn
hsn = [
    {'code': '2709', 'description': 'Petroleum crude', 'gst_rate_pct': None, 'notes': 'Outside GST (sec 9(2) CGST Act levy deferred); central excise + cess, state VAT/CST.', 'confidence': 'statutory'},
    {'code': '27101241', 'description': 'Motor spirit (petrol) — also 27101242/27101243 for other grades', 'gst_rate_pct': None, 'notes': 'Outside GST. Central excise + state VAT. Verify 8-digit split.', 'confidence': 'verify'},
    {'code': '27101930', 'description': 'High speed diesel (HSD)', 'gst_rate_pct': None, 'notes': 'Outside GST. Central excise + state VAT.', 'confidence': 'verify'},
    {'code': '27101920', 'description': 'Aviation turbine fuel (ATF)', 'gst_rate_pct': None, 'notes': 'Outside GST. Verify 8-digit code.', 'confidence': 'verify'},
    {'code': '27101910', 'description': 'Superior kerosene oil (SKO)', 'gst_rate_pct': 5, 'notes': '5% for kerosene sold under PDS; non-PDS kerosene 18% (verify).', 'confidence': 'verify'},
    {'code': '271019', 'description': 'Other medium/heavy oils: light diesel oil (LDO), furnace oil, LSHS, lubricating base oils', 'gst_rate_pct': 18, 'notes': 'GST goods (not in the non-GST five). Verify item-wise.', 'confidence': 'verify'},
    {'code': '27101980', 'description': 'Lubricating oils (engine oil, gear oil, hydraulic oil) — 2710 19 8x range', 'gst_rate_pct': 18, 'notes': 'Verify 8-digit; 4/6-digit 2710/271019 enough for most dealers.', 'confidence': 'verify'},
    {'code': '2711', 'description': 'Petroleum gases: LPG (271112 propane, 271113 butane, 271119 LPG), natural gas (271111 LNG, 271121 gaseous)', 'gst_rate_pct': None, 'notes': 'Natural gas (PNG, CNG, LNG) outside GST; LPG is GST (see rows below).', 'confidence': 'statutory'},
    {'code': '271119', 'description': 'LPG supplied to household domestic consumers and non-domestic exempted category (NDEC) customers', 'gst_rate_pct': 5, 'notes': 'Domestic 14.2 kg / 5 kg refills, PMUY.', 'confidence': 'statutory'},
    {'code': '271119', 'description': 'LPG — commercial, industrial, auto LPG, parallel marketers', 'gst_rate_pct': 18, 'notes': 'All LPG other than domestic/NDEC.', 'confidence': 'statutory'},
    {'code': '271121', 'description': 'Natural gas in gaseous state — CNG, PNG', 'gst_rate_pct': None, 'notes': 'Outside GST; state VAT. Ancillary connection/meter services taxable at 18%.', 'confidence': 'statutory'},
    {'code': '271111', 'description': 'Liquefied natural gas (LNG)', 'gst_rate_pct': None, 'notes': 'Natural gas — outside GST at supply; verify import IGST position.', 'confidence': 'verify'},
    {'code': '2713', 'description': 'Petroleum coke, petroleum bitumen', 'gst_rate_pct': 18, 'notes': 'Verify.', 'confidence': 'verify'},
    {'code': '2715', 'description': 'Bituminous mixtures (cut-back, emulsion)', 'gst_rate_pct': 18, 'notes': 'Verify.', 'confidence': 'verify'},
    {'code': '3403', 'description': 'Lubricating preparations, greases (not mainly petroleum)', 'gst_rate_pct': 18, 'notes': '', 'confidence': 'common_practice'},
    {'code': '3811', 'description': 'Fuel/lube additives, anti-knock preparations', 'gst_rate_pct': 18, 'notes': '', 'confidence': 'common_practice'},
    {'code': '3819', 'description': 'Hydraulic brake fluid', 'gst_rate_pct': 18, 'notes': '', 'confidence': 'common_practice'},
    {'code': '3820', 'description': 'Anti-freeze / radiator coolant', 'gst_rate_pct': 18, 'notes': '', 'confidence': 'common_practice'},
    {'code': '3824', 'description': 'Diesel exhaust fluid (AdBlue/DEF) — classification debated (3102 vs 3824)', 'gst_rate_pct': 18, 'notes': 'Verify classification and rate.', 'confidence': 'verify'},
    {'code': '3826', 'description': 'Biodiesel', 'gst_rate_pct': 5, 'notes': 'Verify rate post GST 2.0 and whether supply to OMC for blending differs.', 'confidence': 'verify'},
    {'code': '220720', 'description': 'Denatured ethanol supplied to OMCs for Ethanol Blended Petrol programme', 'gst_rate_pct': 5, 'notes': 'Verify.', 'confidence': 'verify'},
    {'code': '7311', 'description': 'LPG cylinders (steel containers for compressed gas)', 'gst_rate_pct': 18, 'notes': 'Cylinder sale (not deposit). Verify rate.', 'confidence': 'verify'},
    {'code': '8481', 'description': 'LPG pressure regulator (if sold, not deposited)', 'gst_rate_pct': 18, 'notes': '', 'confidence': 'verify'},
    {'code': '4009', 'description': 'Rubber hose (Suraksha LPG hose)', 'gst_rate_pct': 18, 'notes': 'Verify.', 'confidence': 'verify'},
    {'code': '7321', 'description': 'LPG stove / hot plate', 'gst_rate_pct': 18, 'notes': 'Verify post GST 2.0.', 'confidence': 'verify'},
    {'code': '9967', 'description': 'Supporting services in transport — into-plane fuelling, doorstep fuel delivery service', 'gst_rate_pct': 18, 'notes': 'Verify SAC and whether delivery is part of a composite supply of non-GST fuel.', 'confidence': 'verify'},
    {'code': '9973', 'description': 'Leasing/rental of cylinders, tanks, dispensing equipment', 'gst_rate_pct': 18, 'notes': 'Rate follows the goods leased under GST 2.0 — verify.', 'confidence': 'verify'},
    {'code': '9987', 'description': 'Maintenance/repair services (oil change labour, service bay at outlet)', 'gst_rate_pct': 18, 'notes': '', 'confidence': 'common_practice'},
    {'code': '9969', 'description': 'Electricity, gas, water distribution services — PNG connection, meter, service charges', 'gst_rate_pct': 18, 'notes': 'Verify SAC used by CGD entities (some use 9954/9983).', 'confidence': 'verify'},
]

# ---------------------------------------------------------------- header fields
header_fields = [
    f('ro_code', 'Retail outlet code (OMC SAP / customer code)', 'code', required=False,
      aliases=A(['RO code', 'outlet code', 'SAP code', 'dealer code', 'RO no'], hi_latn=['pump code']), examples=['RO 123456', '0000234567']),
    f('omc_brand', 'Oil marketing company / brand', 'enum', enum=['IOCL/IndianOil', 'BPCL/Bharat Petroleum', 'HPCL/HP', 'Nayara', 'Jio-bp', 'Shell', 'MRPL', 'Essar (legacy)', 'Indane', 'Bharatgas', 'HP Gas', 'IGL', 'MGL', 'Gujarat Gas', 'GAIL Gas', 'Adani Total Gas', 'Other CGD', 'Private parallel marketer'],
      aliases=A(['company', 'brand', 'OMC']), examples=['IOCL', 'Bharatgas']),
    f('outlet_format', 'Outlet format', 'enum', enum=['COCO', 'CODO', 'DODO', 'KSK', 'ALDS', 'CNG online', 'CNG daughter booster', 'LPG distributor', 'RGGLV', 'Direct consumer (bulk)'],
      aliases=A(['format', 'type of RO']), notes='Determines who issues the bill and who earns the margin.'),
    f('vat_tin', 'State VAT registration (TIN)', 'code', aliases=A(['TIN', 'VAT no', 'VAT TIN', 'MVAT TIN', 'KVAT']), validation='11-digit state TIN; first two digits = state code', examples=['27123456789V']),
    f('gstin', 'GSTIN of seller', 'code', aliases=A(['GSTIN', 'GST no']), validation='15 chars; mandatory if any taxable supply (lubes, LPG) and aggregate turnover incl. non-GST fuel exceeds threshold'),
    f('receipt_no', 'Receipt / cash memo / transaction number', 'code', required=True, aliases=A(['receipt no', 'txn no', 'bill no', 'memo no', 'slip no', 'trans id'], hi_latn=['parchi no', 'rasid']), examples=['TXN0045123', 'CM/24-25/0981']),
    f('txn_datetime', 'Transaction date and time', 'date', required=True, aliases=A(['date/time', 'dt', 'time']), validation='Must fall within outlet\'s RSP validity window (06:00 to 05:59 next day)'),
    f('vehicle_no', 'Vehicle registration number', 'code', aliases=A(['vehicle no', 'veh no', 'truck no', 'gaadi no'], hi_latn=['gadi number', 'gaadi no']), validation='Regex ^[A-Z]{2}[0-9]{1,2}[A-Z]{0,3}[0-9]{4}$ (also BH series)', examples=['MH15EF9012', '22BH1234AA'],
      notes='Mandatory on credit/fleet slips; optional for walk-ins.'),
    f('customer_account', 'Credit customer / fleet account number', 'code', aliases=A(['party code', 'a/c no', 'customer id', 'fleet a/c', 'CCN'], hi_latn=['khata no'])),
    f('fleet_card_no', 'Fleet / loyalty card number (masked)', 'code', aliases=A(['card no', 'XTRAPOWER', 'SmartFleet', 'DriveTrack', 'Petromiles', 'XTRAREWARDS']), validation='Mask all but last 4 digits'),
    f('billing_period', 'Billing period (credit statement)', 'string', aliases=A(['period', 'bill period', 'from-to', 'fortnight'], hi_latn=['mahina'])),
    f('lpg_consumer_no', 'LPG consumer number', 'code', aliases=A(['consumer no', 'CN', 'customer no', 'LPG ID', '17-digit LPG ID'], hi_latn=['upbhokta sankhya', 'gas number']),
      validation='Distributor-level consumer no + national 17-digit LPG ID (verify format)'),
    f('lpg_distributor_code', 'LPG distributor code / name', 'code', aliases=A(['distributor code', 'agency code', 'gas agency'], hi_latn=['gas agency'])),
    f('booking_ref', 'Refill booking reference / order no', 'code', aliases=A(['booking no', 'order no', 'IVRS ref', 'cash memo no'])),
    f('dac_otp', 'Delivery authentication code (DAC)', 'code', aliases=A(['DAC', 'OTP', 'delivery code']), notes='Verify scope of mandatory DAC delivery.'),
    f('png_bp_no', 'PNG customer / BP number', 'code', aliases=A(['BP no', 'CA no', 'customer ID', 'consumer no']), examples=['5000123456']),
    f('bill_cycle', 'Gas bill cycle / reading dates', 'string', aliases=A(['billing cycle', 'reading date', 'bimonthly'])),
    f('delivery_location', 'Delivery location / site (bulk, doorstep)', 'string', aliases=A(['site', 'ship to', 'delivery at', 'project site'])),
    f('tank_lorry_no', 'Tank lorry / tanker number', 'code', aliases=A(['TL no', 'tanker no', 'TT no', 'bowser no'])),
    f('aircraft_reg', 'Aircraft registration / flight number (ATF)', 'code', aliases=A(['VT-', 'tail no', 'flight no']), examples=['VT-ABC', '6E 2134']),
    f('document_regime', 'Document regime', 'enum', enum=['VAT retail invoice (non-GST fuel)', 'GST tax invoice', 'GST bill of supply', 'Combined receipt (VAT + GST sections)', 'Statement of account', 'Utility bill (PNG)'],
      aliases=A(['invoice type'])),
]

# ---------------------------------------------------------------- line fields
line_item_fields = [
    f('product', 'Product', 'enum', required=True,
      enum=['MS (petrol)', 'HSD (diesel)', 'Premium petrol (XP95/XP100/Power/Speed/Speed 97)', 'Premium diesel (XtraGreen/Turbojet/HiQ)', 'E20 petrol', 'CNG', 'Auto LPG', 'LPG 14.2 kg domestic', 'LPG 5 kg FTL/domestic', 'LPG 19 kg commercial', 'LPG 47.5 kg', 'LPG 425 kg jumbo', 'Bulk LPG', 'PNG', 'ATF', 'AvGas', 'SKO (kerosene)', 'LDO', 'Furnace oil', 'Lubricant', 'Grease', 'Coolant', 'AdBlue/DEF', 'Bitumen'],
      aliases=A(['product', 'item', 'fuel', 'grade'], hi=['पेट्रोल', 'डीज़ल', 'मिट्टी का तेल'], hi_latn=['petrol', 'dijal', 'deezal', 'diesal', 'mitti tel'], gu_latn=['dijal', 'ghaslet'], mr_latn=['rockel', 'dijel'], ta_latn=['petrol', 'deesal', 'mannennai'], kn_latn=['seemeyenne'], ml_latn=['mannenna'], te_latn=['kirosin'], bn_latn=['kerosin tel']),
      validation='MS/HSD/ATF/CNG/PNG lines must carry no GST'),
    f('nozzle_no', 'Nozzle number', 'code', aliases=A(['nozzle', 'NZ', 'noz', 'N0.'], hi_latn=['nozal']), examples=['3', 'N-2']),
    f('du_no', 'Dispensing unit / pump number', 'code', aliases=A(['DU', 'MPD', 'pump no', 'dispenser', 'FP no']), examples=['DU-2', 'MPD 4']),
    f('rate_per_litre', 'Rate per litre (RSP)', 'money', unit='unit.litre', required=True, aliases=A(['rate', 'rate/ltr', 'price/L', 'Rs/Ltr', 'RSP'], hi_latn=['bhav', 'rate'], gu_latn=['bhav']), examples=['94.77', '87.67'],
      validation='Within ±0.5% of published RSP for outlet/date (warn)'),
    f('volume_litres', 'Volume dispensed (litres)', 'quantity', unit='unit.litre', required=True, aliases=A(['volume', 'vol', 'qty', 'ltrs', 'L'], hi_latn=['litre', 'leetar']), examples=['21.68', '50.00']),
    f('amount', 'Amount (₹)', 'money', required=True, aliases=A(['amount', 'amt', 'sale', 'value'], hi_latn=['rakam', 'raqam'])),
    f('preset_mode', 'Preset mode', 'enum', enum=['amount', 'volume', 'fill/full tank'], aliases=A(['preset', 'full tank'], hi_latn=['tanki full'])),
    f('density_15c', 'Density at 15°C (kg/m³)', 'number', aliases=A(['density', 'den@15', 'density 15C', 'D15']), validation='MS ≈ 720–775; HSD ≈ 815–845 (BS-VI) — verify BIS limits', examples=['742.5', '832.0']),
    f('observed_density_temp', 'Observed density and temperature', 'string', aliases=A(['obs density', 'temp', 'ambient temp']), examples=['738.2 @ 31.5°C']),
    f('totalizer_open', 'Totalizer opening reading', 'number', aliases=A(['opening totaliser', 'open meter', 'opening reading'])),
    f('totalizer_close', 'Totalizer closing reading', 'number', aliases=A(['closing totaliser', 'close meter', 'closing reading'])),
    f('odometer_km', 'Odometer reading (km)', 'number', aliases=A(['KM reading', 'odo', 'meter reading', 'kms'])),
    f('payment_mode', 'Payment mode', 'enum', enum=['cash', 'UPI', 'card', 'fleet card', 'credit slip', 'loyalty points', 'wallet'], aliases=A(['mode', 'MOP', 'paid by'], hi_latn=['nakad', 'udhaar'])),
    f('slip_no', 'Credit slip / indent number', 'code', aliases=A(['slip no', 'indent no', 'coupon no', 'parchi no'], hi_latn=['parchi']), notes='Driver-signed; used to reconcile monthly statement'),
    f('cylinder_type', 'Cylinder type / size', 'enum', enum=['14.2 kg domestic', '5 kg domestic', '5 kg FTL', '10 kg composite', '19 kg commercial', '47.5 kg', '425 kg jumbo'], unit='unit.kilogram',
      aliases=A(['cyl', 'cylinder', 'size'], hi=['सिलेंडर', 'टंकी'], hi_latn=['silendar', 'tanki', 'tanky'], mr_latn=['taki'], ta_latn=['cylinder'])),
    f('cylinder_count', 'Number of cylinders', 'quantity', unit='unit.piece', aliases=A(['nos', 'qty', 'cyl'], hi_latn=['nag'])),
    f('cylinder_test_due', 'Cylinder test due code', 'code', aliases=A(['test due', 'A-27', 'B-28']), validation='Quarter letter A–D + year; cylinder past due must not be delivered', examples=['C-27']),
    f('gross_weight_kg', 'Gross weight (cylinder)', 'quantity', unit='unit.kilogram', aliases=A(['gross wt', 'GW'])),
    f('tare_weight_kg', 'Tare weight (stamped on cylinder)', 'quantity', unit='unit.kilogram', aliases=A(['tare', 'TW'])),
    f('net_weight_kg', 'Net LPG weight', 'quantity', unit='unit.kilogram', aliases=A(['net wt', 'NW', 'gas weight'], hi_latn=['gas ka wazan'])),
    f('meter_prev', 'Previous meter reading (SCM)', 'number', unit='unit.scm', aliases=A(['previous reading', 'last reading', 'prev rdg'])),
    f('meter_curr', 'Current meter reading (SCM)', 'number', unit='unit.scm', aliases=A(['present reading', 'current rdg'])),
    f('consumption_scm', 'Gas consumption (SCM)', 'quantity', unit='unit.scm', aliases=A(['units', 'SCM', 'consumption', 'qty SCM'])),
    f('gcv_kcal_scm', 'Gross calorific value (kcal/SCM)', 'number', aliases=A(['GCV', 'calorific value']), examples=['9,500', '10,000']),
    f('energy_mmbtu', 'Energy (MMBTU)', 'quantity', unit='unit.mmbtu', aliases=A(['MMBTU', 'mmbtu'])),
    f('cng_kg', 'CNG quantity (kg)', 'quantity', unit='unit.kilogram', aliases=A(['kg', 'qty kg'])),
    f('qty_kl_15c', 'Quantity in KL at 15°C', 'quantity', unit='unit.kilolitre', aliases=A(['KL@15', 'qty at 15 deg', 'std volume'])),
    f('qty_kl_ambient', 'Quantity in KL at ambient temperature', 'quantity', unit='unit.kilolitre', aliases=A(['KL ambient', 'gross volume', 'obs volume'])),
    f('vcf', 'Volume correction factor', 'number', aliases=A(['VCF', 'CTL']), validation='0.97–1.01 typical; KL@15 = KL ambient × VCF'),
    f('lube_grade', 'Lubricant grade / spec', 'string', aliases=A(['grade', 'SAE', 'API', 'viscosity']), examples=['15W-40 CI-4', '20W-50', 'EP 90', 'MP3 grease']),
    f('pack_size', 'Pack size', 'string', aliases=A(['pack', 'size']), examples=['900 ml', '1 L', '7.5 L', '20 L', '210 L barrel']),
    f('mrp', 'MRP per pack', 'money', aliases=A(['MRP'])),
    f('hsn', 'HSN / SAC', 'code', aliases=A(['HSN', 'SAC'])),
    f('gst_rate', 'GST rate', 'percent', aliases=A(['GST %', 'tax %']), enum=['0', '5', '18'], validation='Must be blank/0 for non-GST fuels'),
    f('vat_rate', 'State VAT rate on fuel', 'percent', aliases=A(['VAT %', 'sales tax'])),
    f('ration_card_no', 'Ration card number (PDS kerosene)', 'code', aliases=A(['ration card', 'RC no'], hi_latn=['rashan card'])),
]

# ---------------------------------------------------------------- charges
ch = []
ch += [
    c('fuel_value', 'Fuel value (volume × RSP)', 'base_value', 'Value of MS/HSD/premium fuel dispensed at the retail selling price, which is inclusive of central excise, dealer commission and state VAT/cess.',
      A(['amount', 'sale value', 'petrol', 'diesel', 'MS', 'HSD', 'fuel'], hi=['पेट्रोल', 'डीज़ल'], hi_latn=['petrol', 'dijal', 'tel'], gu_latn=['petrol', 'dijal'], mr_latn=['petrol', 'dijel'], ta_latn=['petrol', 'deesal'], te_latn=['petrol', 'diesel'], kn_latn=['petrol', 'dijel'], pa_latn=['tel', 'dijal']),
      ['petrol', 'diesel', 'HSD', 'MS', 'nozzle', 'rate/ltr', 'volume'], rx=['(?i)\\b(MS|HSD|petrol|diesel)\\b', '(?i)rs\\.?\\s*/\\s*l(tr|itre)?'],
      methods=['calc.per_volume'], formula='volume_litres * rate_per_litre (preset-amount: volume = round(amount / rate, 2))', basis=F + 'volume_litres',
      rng={'INR_per_litre_petrol': [82, 110], 'INR_per_litre_diesel': [78, 98]}, gst='non_gst', hsn='2710',
      notes='Outside GST (sec 9(2) CGST Act). Value is non-taxable supply for GST but counts in aggregate turnover and as exempt supply for ITC reversal (Rule 42/43).', conf='statutory',
      roles=RET, ledger='Sales — Petroleum products (VAT)', side='cr', printed=['DU slip line', 'cash memo line', 'statement line'],
      co=[F + 'nozzle_no', F + 'rate_per_litre', F + 'density_15c'], neg=['edible oil', 'cooking oil', 'mustard oil']),
    c('central_excise_embedded', 'Central excise in RSP (informational)', 'informational', 'Central excise components per litre embedded in petrol/diesel RSP: basic excise duty, special additional excise duty, Road & Infrastructure Cess, Agriculture Infrastructure & Development Cess.',
      A(['excise', 'ED', 'BED', 'SAED', 'RIC', 'AIDC', 'road cess', 'central tax'], hi_latn=['utpad shulk', 'excise']),
      ['excise duty', 'RIC', 'AIDC', 'SAED'], methods=['calc.per_volume'], formula='qty_litres * excise_per_litre (petrol ≈ ₹21.90/L, diesel ≈ ₹17.80/L after April 2025 increase — verify)',
      gst='non_gst', taxable=False, notes='Shown only on OMC invoices to dealers/bulk consumers and PPAC price build-up; retail slips say "incl. of all taxes". Rates verify.', conf='verify',
      roles=['role.manufacturer', 'role.dealer', 'role.institutional_supplier'], printed=['OMC invoice column', 'price build-up']),
    c('state_vat_fuel', 'State VAT / sales tax on fuel', 'tax', 'State VAT on petrol, diesel, ATF, natural gas (CNG/PNG); ad valorem %, or ₹/L, or "whichever is higher" formulas; levied on value including central excise and dealer commission.',
      A(['VAT', 'sales tax', 'ST', 'MVAT', 'KVAT', 'TNVAT', 'state tax'], hi_latn=['vat', 'bikri kar'], gu_latn=['vat', 'vero'], mr_latn=['vat', 'kar'], ta_latn=['vat', 'vari']),
      ['VAT', 'sales tax', 'VAT @'], rx=['(?i)vat\\s*@?\\s*\\d+(\\.\\d+)?\\s*%'], methods=['calc.percent_of_base', 'calc.per_volume', 'calc.formula'],
      formula='max(vat_pct * (base_price + freight + excise + dealer_commission), vat_per_litre * litres) [+ fixed ₹/L additional tax] — state-specific',
      gst='non_gst', taxable=False, notes='Mostly collected at first point of sale (OMC depot) in many states; dealer\'s resale treated as tax-paid — verify per state.', conf='verify',
      roles=['role.manufacturer', 'role.dealer', 'role.institutional_supplier'], ledger='Duties & Taxes — VAT payable', printed=['OMC invoice column', 'bulk invoice line', 'not on DU slip']),
    c('state_fuel_cess', 'State cess / additional tax on fuel', 'tax', 'State-specific per-litre levies over VAT: e.g., Kerala social security cess, Andhra Pradesh road development cess, Gujarat/MP percentage cess, Maharashtra additional tax in certain cities.',
      A(['cess', 'additional tax', 'road development cess', 'social security cess', 'green cess', 'surcharge'], ml_latn=['cess'], te_latn=['road cess']),
      ['cess', 'additional tax', 'addl tax'], methods=['calc.per_volume', 'calc.percent_of_base'], formula='litres * cess_per_litre | value * cess_pct',
      gst='non_gst', taxable=False, notes='Embedded in RSP; shown separately on OMC/bulk invoices.', conf='verify', roles=['role.manufacturer', 'role.institutional_supplier']),
    c('dealer_commission', 'Dealer commission / margin (informational)', 'informational', 'Per-litre margin earned by the RO dealer, fixed by OMC and embedded in RSP (part ₹/KL fixed, part % of billing price).',
      A(['dealer margin', 'commission', 'DC', 'dealer commission'], hi_latn=['kamishan', 'margin']),
      ['dealer commission', 'dealer margin'], methods=['calc.per_volume'], formula='litres * margin_per_litre (petrol ≈ ₹3.9–4.5/L, diesel ≈ ₹2.5–3.1/L — verify)',
      gst='non_gst', taxable=False, notes='Margin on resale, not a commission service; TDS 194H generally not applied by OMCs — verify. LPG distributor commission likewise embedded in refill RSP.', conf='verify', roles=['role.dealer', 'role.distributor']),
    c('premium_fuel_differential', 'Premium / branded fuel price differential', 'informational', 'Higher RSP for branded additive fuels (XP95, XP100, Power, Speed, Speed 97, XtraGreen, Turbojet) over regular MS/HSD.',
      A(['premium', 'XP95', 'XP100', 'Power', 'Speed', 'Speed97', 'XtraGreen', 'Turbojet', 'HiQ']),
      ['XP95', 'XP100', 'power petrol', 'speed', 'xtragreen'], methods=['calc.per_volume'], formula='litres * (premium_rsp - regular_rsp)', gst='non_gst', taxable=False,
      notes='Still motor spirit/HSD — outside GST.', conf='common_practice', roles=RET),
]
ch += [
    c('preset_rounding', 'Preset-amount rounding difference', 'adjustment', 'Difference between preset amount and volume × rate when the DU rounds volume to 0.01 L.',
      A(['round off', 'preset diff']), ['preset', 'amount preset'], methods=['calc.formula'], formula='preset_amount - round(round(preset_amount / rate, 2) * rate, 2)  (|diff| ≤ rate × 0.005)',
      gst='non_gst', taxable=False, conf='common_practice', roles=RET, edges=['₹2,000 preset at ₹92.25 → 21.68 L; 21.68 × 92.25 = 1,999.98; slip shows ₹2,000.00.']),
    c('fleet_volume_discount', 'Dealer volume discount / cash-back to transporter', 'discount', 'Per-litre discount a dealer gives to large credit or fleet customers out of his margin, credited monthly.',
      A(['discount', 'cash back', 'rebate', 'per litre discount', 'scheme'], hi_latn=['chhoot', 'chhut', 'kat', 'commission wapas'], gu_latn=['vatav', 'kasar'], mr_latn=['sut'], pa_latn=['chhoot']),
      ['discount per ltr', 'cash back', 'rebate'], methods=['calc.per_volume', 'calc.slab'], formula='monthly_litres * discount_per_litre (₹0.25–1.00/L by slab)',
      rng={'INR_per_litre': [0.2, 1.0]}, gst='non_gst', taxable=False, notes='On non-GST fuel the discount has no GST effect; if given as credit note against lube purchases, GST credit-note rules apply.', conf='common_practice',
      roles=['role.dealer'], scales=['scale.small', 'scale.medium'], ledger='Discount allowed', side='dr'),
    c('fleet_card_loyalty', 'Fleet card / loyalty points credit (OMC programme)', 'discount', 'Reward points on OMC fleet cards and retail loyalty programmes (XTRAPOWER, XTRAREWARDS, SmartFleet, PETROMILES, DriveTrack Plus, HP Pay) redeemed as fuel value.',
      A(['reward points', 'loyalty', 'points redeemed', 'XTRAREWARDS', 'PETROMILES', 'redemption']), ['points', 'loyalty', 'redeemed', 'reward'],
      methods=['calc.formula'], formula='points_redeemed * value_per_point', gst='non_gst', taxable=False,
      notes='Funded by OMC; dealer receives full value from OMC settlement.', conf='common_practice', roles=RET),
    c('credit_slip_amount', 'Credit slip / indent value', 'informational', 'Value of fuel drawn against a driver-signed slip or indent, later aggregated in the monthly statement.',
      A(['slip', 'indent', 'coupon', 'credit'], hi=['पर्ची', 'उधार'], hi_latn=['parchi', 'udhaar', 'udhar', 'khata'], gu_latn=['udhar', 'chitthi'], mr_latn=['udhari', 'chitthi'], ta_latn=['kadan'], te_latn=['appu'], kn_latn=['saala']),
      ['slip', 'indent', 'parchi', 'udhaar', 'credit'], methods=['calc.per_volume'], formula='litres * RSP on date of drawal', gst='non_gst', taxable=False, conf='common_practice', roles=['role.dealer']),
    c('driver_cash_advance', 'Cash advance paid to driver (added to account)', 'adjustment', 'Cash handed to a transporter\'s driver at the pump on the transporter\'s authority, debited to the transporter\'s fuel account.',
      A(['cash advance', 'cash given', 'driver cash', 'nakad diya'], hi_latn=['naqad', 'cash diya', 'advance'], pa_latn=['cash']),
      ['cash advance', 'cash to driver', 'cash given'], methods=['calc.actuals'], formula='sum(cash advances on authorised slips)', gst='not_applicable', taxable=False,
      notes='Not a supply; pure financing. Watch IT 269SS/269T and 40A(3) cash limits; some dealers recover a "cash commission" which is a taxable financial charge — verify.', conf='verify', roles=['role.dealer'],
      edges=['Cash advance mixed with fuel on one slip inflates "fuel" spend; split for audit.']),
    c('cash_advance_commission', 'Commission on cash advance', 'charge', 'Small % some dealers add for giving cash to drivers (informal).',
      A(['cash commission', 'service charge on cash'], hi_latn=['cash kamishan']), ['cash commission'], methods=['calc.percent_of_base'], formula='cash_advance * pct (0.5–2%)',
      gst='own_rate', rate=18, hsn='9971', itc='available', notes='If charged, consideration for a financial service; GST position (interest vs fee) — verify.', conf='verify', roles=['role.dealer'], scales=['scale.micro', 'scale.small']),
    c('volume_correction_15c', 'Temperature / volume correction to 15°C', 'adjustment', 'Bulk deliveries billed at standard temperature: ambient volume × VCF; differences between ambient and standard volume shown on OMC/bulk invoices.',
      A(['VCF', 'temperature correction', 'qty at 15°C', 'std qty']), ['VCF', '15°C', 'at 15 deg', 'standard volume'], methods=['calc.formula'],
      formula='kl_15 = kl_ambient * VCF(density_15, temp)  (ASTM D1250 tables)', gst='not_applicable', taxable=False, conf='common_practice',
      roles=['role.manufacturer', 'role.dealer', 'role.institutional_supplier']),
    c('tank_lorry_shortage', 'Tank lorry receipt shortage claim', 'deduction', 'Shortage found on dip at receipt beyond allowed tolerance, claimed from OMC/transporter by dealer or bulk consumer.',
      A(['shortage', 'transit loss', 'short receipt', 'dip shortage'], hi_latn=['kami', 'ghat', 'shortage']), ['shortage', 'transit loss', 'dip'], methods=['calc.per_volume'],
      formula='max(0, invoiced_kl15 - received_kl15 - tolerance) * rate', gst='non_gst', taxable=False, notes='Debit/credit note outside GST for MS/HSD.', conf='common_practice',
      roles=['role.dealer', 'role.institutional_supplier'], ledger='Claims receivable', side='dr'),
    c('evaporation_loss', 'Evaporation / handling loss allowance (dealer books)', 'informational', 'Allowed % loss for petrol stock (evaporation) and handling; used in stock reconciliation and OMC marketing discipline audits.',
      A(['evaporation loss', 'EL', 'stock loss', 'variation'], hi_latn=['bhaap loss', 'ghatt']), ['evaporation', 'stock variation'], methods=['calc.percent_of_base'],
      formula='allowed_loss = sales_litres * allowance_pct (petrol higher than diesel — verify current %)', gst='not_applicable', taxable=False, conf='verify', roles=['role.dealer']),
]
ch += [
    c('lubricant_sale', 'Lubricant / grease sale', 'base_value', 'Engine oil, gear oil, coolant, grease, brake fluid sold at pump or by lube distributor; MRP-based packs or per-litre bulk.',
      A(['lube', 'lubes', 'engine oil', 'mobil', 'oil', 'grease', 'coolant', '2T oil'], hi_latn=['mobil', 'mobil oil', 'injan oil', 'greese'], gu_latn=['mobil'], ta_latn=['engine oil'], te_latn=['mobil'], pa_latn=['mobil']),
      ['engine oil', '15W-40', '20W-40', '2T', 'grease', 'lube'], rx=['(?i)\\b\\d{1,2}W-?\\d{2}\\b', '(?i)\\bSAE\\s*\\d+'], methods=['calc.per_unit', 'calc.back_calculated_from_mrp'],
      formula='qty * rate (taxable) | MRP / 1.18 when billed MRP-inclusive', gst='own_rate', rate=18, hsn='2710', itc='available',
      notes='GST 18% even when sold on the same receipt as non-GST fuel; HSN 2710 19 / 3403 / 3820.', conf='statutory',
      roles=['role.dealer', 'role.distributor', 'role.retailer'], ledger='Sales — Lubricants (GST 18%)'),
    c('mrp_retailer_discount', 'Retailer / mechanic discount on lubes', 'discount', 'Discount off MRP given to garages, mechanics and sub-retailers by lube distributors.',
      A(['mechanic discount', 'retailer margin', 'trade discount', 'less'], hi_latn=['mistri discount', 'chhoot']), ['mechanic', 'retailer discount', 'less %'],
      methods=['calc.percent_of_base'], formula='MRP_ex_GST * disc_pct (15–35%)', gst='follows_principal', rate=18, itc='available', notes='Pre-supply discount on invoice reduces taxable value (sec 15(3)).', conf='statutory',
      roles=['role.distributor', 'role.super_stockist'], ledger='Discount allowed', side='dr'),
    c('lube_scheme_credit_note', 'Lube target / scheme credit note', 'discount', 'Post-sale incentive for volume targets, issued as credit note (with or without GST) by distributor/OMC.',
      A(['scheme', 'target incentive', 'QPS', 'credit note', 'CN'], hi_latn=['scheme', 'inaam']), ['scheme', 'target', 'QPS', 'credit note'], methods=['calc.slab', 'calc.percent_of_base'],
      formula='eligible_litres * ₹/L by slab | purchases * pct', gst='follows_principal', rate=18, notes='GST credit note only if linked to invoices and agreed beforehand (sec 15(3)(b)/34); else financial credit note without GST.', conf='statutory',
      roles=['role.distributor', 'role.retailer']),
    c('lube_free_goods', 'Free lube pack / gift with purchase', 'discount', 'Free 1 L / gift item with bulk lube purchase; mechanic coupon inside packs.',
      A(['free', 'FOC', 'gift', 'coupon'], hi_latn=['muft', 'free']), ['free', 'FOC', 'coupon'], methods=['calc.per_piece'], formula='free_qty * 0 (value disclosed)',
      gst='follows_principal', rate=18, notes='Free supply under a scheme with no separate consideration: no GST on the free item, ITC need not be reversed if part of the deal (CBIC circular on schemes — verify).', conf='verify',
      roles=['role.distributor']),
    c('oil_change_labour', 'Oil change / service bay labour', 'charge', 'Labour for oil change, top-up, filter change at outlets with service bays (e.g., "Quick lube").',
      A(['labour', 'service charge', 'oil change'], hi_latn=['mazdoori', 'labour']), ['oil change', 'labour', 'service'], methods=['calc.flat', 'calc.per_piece'], formula='flat per vehicle',
      rng={'INR': [50, 300]}, gst='own_rate', rate=18, hsn='9987', itc='available', conf='common_practice', roles=RET),
    c('adblue_def_sale', 'AdBlue / diesel exhaust fluid sale', 'base_value', 'DEF for BS-VI diesel vehicles sold loose by litre from dispenser or in 10/20 L packs.',
      A(['AdBlue', 'DEF', 'urea solution']), ['adblue', 'DEF'], methods=['calc.per_volume', 'calc.back_calculated_from_mrp'], formula='litres * rate', gst='own_rate', rate=18, hsn='3824',
      notes='Classification/rate verify.', conf='verify', roles=RET),
    c('nitrogen_air', 'Nitrogen tyre inflation', 'charge', 'Nitrogen filling per tyre (ordinary air is free and mandatory).',
      A(['nitrogen', 'N2', 'nitrogen air'], hi_latn=['nitrogen hawa'], ta_latn=['nitrogen kaathu']), ['nitrogen', 'N2 filling'], methods=['calc.per_piece'], formula='tyres * rate (₹10–50/tyre)',
      gst='own_rate', rate=18, hsn='9987', conf='common_practice', roles=RET, neg=['free air']),
    c('free_amenities', 'Free air / water / toilet (mandatory, not billable)', 'informational', 'Outlet amenities that must be provided free under OMC guidelines; any charge is a complaint ground.',
      A(['free air', 'free water', 'toilet'], hi_latn=['muft hawa', 'pani']), ['free air', 'drinking water'], methods=['calc.flat'], formula='0', gst='not_applicable', taxable=False, conf='common_practice', roles=RET),
    c('car_wash', 'Vehicle wash at outlet', 'charge', 'Car/truck wash by outlet or franchisee on premises.',
      A(['washing', 'car wash', 'foam wash'], hi_latn=['dhulai', 'washing']), ['wash', 'washing'], methods=['calc.flat'], formula='flat per vehicle by type', gst='own_rate', rate=18, hsn='9987', conf='common_practice', roles=RET),
    c('convenience_store_sale', 'Convenience store / non-fuel retail sale', 'informational', 'Store items (In & Out, Happy Shop, etc.) billed on separate POS at their own GST rates.',
      A(['store', 'In & Out', 'Happy Shop', 'non fuel']), ['in & out', 'happy shop', 'store'], methods=['calc.per_unit'], formula='item-wise', gst='own_rate', notes='Item-wise GST; separate invoice series.', conf='common_practice', roles=RET, scales=['scale.medium', 'scale.large', 'scale.enterprise_listed']),
]
ch += [
    c('lpg_domestic_refill', 'Domestic LPG refill (14.2 kg / 5 kg)', 'base_value', 'Refill of domestic cylinder at OMC-notified RSP for the market, GST 5% inclusive; home delivery within free zone included.',
      A(['refill', 'cylinder', 'gas', 'domestic cylinder', 'cash memo'], hi=['गैस', 'सिलेंडर', 'टंकी'], hi_latn=['gas', 'silendar', 'tanki', 'gas tanki'], mr_latn=['gas', 'taki'], gu_latn=['gas no batlo', 'baatlo'], ta_latn=['gas', 'cylinder'], te_latn=['gas banda'], kn_latn=['gas'], ml_latn=['gas kutti'], bn_latn=['gas', 'silindar']),
      ['refill', '14.2', 'domestic', 'cash memo', 'Indane', 'Bharatgas', 'HP Gas'], rx=['(?i)14\\.2\\s*kg', '(?i)\\bdom(estic)?\\b.*cyl'], methods=['calc.back_calculated_from_mrp', 'calc.per_piece'],
      formula='taxable = RSP / 1.05; CGST = SGST = taxable * 2.5%', basis=F + 'cylinder_count', rng={'INR_per_14.2kg': [800, 960]}, gst='own_rate', rate=5, hsn='271119', itc='available',
      notes='5% for household domestic and NDEC customers. Subsidy not netted on bill.', conf='statutory', roles=LPGR, ledger='Sales — LPG domestic (5%)',
      co=[F + 'lpg_consumer_no', F + 'cylinder_type'], neg=['gas stove repair only']),
    c('lpg_commercial_refill', 'Commercial / industrial LPG refill (19 / 47.5 / 425 kg)', 'base_value', 'Non-domestic LPG at monthly revised RSP, GST 18%.',
      A(['commercial cylinder', 'comm cyl', '19 kg', 'NDNE', 'hotel cylinder'], hi_latn=['commercial gas', 'neeli tanki', 'hotel wala silendar']), ['19 kg', 'commercial', '47.5', '425'],
      rx=['(?i)19\\s*kg', '(?i)47\\.5\\s*kg'], methods=['calc.per_piece', 'calc.back_calculated_from_mrp'], formula='cylinders * taxable_rate; taxable_rate = RSP / 1.18',
      rng={'INR_per_19kg': [1550, 2000]}, gst='own_rate', rate=18, hsn='271119', itc='available', conf='statutory', roles=LPGR, ledger='Sales — LPG commercial (18%)'),
    c('bulk_lpg_value', 'Bulk LPG by weight (tanker)', 'base_value', 'Bulk LPG delivered to industrial storage in MT, weighed on weighbridge.',
      A(['bulk LPG', 'propane', 'butane', 'per MT']), ['bulk LPG', 'MT', 'weighbridge', 'propane'], methods=['calc.per_weight'], formula='net_MT * rate_per_MT',
      gst='own_rate', rate=18, hsn='271119', itc='available', conf='statutory', roles=['role.manufacturer', 'role.distributor']),
    c('auto_lpg_value', 'Auto LPG (per litre)', 'base_value', 'LPG dispensed as automotive fuel at ALDS.',
      A(['auto LPG', 'autogas', 'ALDS']), ['auto lpg', 'autogas'], methods=['calc.per_volume'], formula='litres * rate (GST-inclusive)', gst='own_rate', rate=18, hsn='271119',
      notes='Verify rate (non-domestic LPG → 18%).', conf='verify', roles=RET),
    c('cylinder_security_deposit', 'Cylinder security deposit (SV)', 'deposit', 'Refundable deposit per cylinder taken under Subscription Voucher at new connection or additional cylinder (DBC).',
      A(['security deposit', 'SD', 'deposit', 'SV', 'cylinder deposit'], hi_latn=['jamanat', 'deposit', 'amanat'], gu_latn=['dipozit'], mr_latn=['anamat']), ['security deposit', 'SV', 'cylinder deposit'],
      methods=['calc.per_piece'], formula='cylinders * deposit (14.2 kg ≈ ₹2,200; 5 kg ≈ ₹800 — verify; commercial differs)', gst='not_applicable', taxable=False,
      notes='Refundable deposit is not consideration (sec 2(31) proviso) unless forfeited/applied; refunded on Termination Voucher at original value.', conf='verify', roles=LPGR,
      ledger='Liabilities — Consumer deposits', side='cr'),
    c('regulator_deposit', 'Pressure regulator deposit', 'deposit', 'Refundable deposit for the OMC pressure regulator issued at connection.',
      A(['regulator deposit', 'PR deposit'], hi_latn=['regulator jamanat']), ['regulator'], methods=['calc.flat'], formula='₹250 per regulator (verify)', gst='not_applicable', taxable=False, conf='verify', roles=LPGR),
    c('dgcc_booklet', 'DGCC / blue book charge', 'charge', 'Domestic Gas Consumer Card booklet (blue book) issued at connection.',
      A(['DGCC', 'blue book', 'consumer card', 'passbook'], hi_latn=['gas card', 'neeli kitaab']), ['DGCC', 'blue book'], methods=['calc.flat'], formula='flat ₹25–60 (verify)',
      gst='own_rate', rate=18, notes='GST rate on booklet charge as separate supply — verify; some treat as part of connection supply.', conf='verify', roles=LPGR),
    c('installation_demo_charge', 'Installation / demonstration charge', 'charge', 'Charge for installing the connection and safety demonstration at the consumer\'s kitchen.',
      A(['installation', 'demo charge', 'fitting'], hi_latn=['fitting charge', 'lagai']), ['installation', 'demo'], methods=['calc.flat'], formula='flat ₹100 + GST (verify)',
      gst='own_rate', rate=18, hsn='9987', conf='verify', roles=LPGR),
    c('mandatory_inspection', 'Mandatory safety inspection charge', 'charge', 'Periodic safety check of the consumer installation (hose, regulator, stove) by distributor mechanic.',
      A(['mandatory inspection', 'MI', 'safety check', 'hot plate inspection'], hi_latn=['jaanch', 'inspection']), ['inspection', 'safety check'], methods=['calc.flat'],
      formula='flat ₹200–250 incl. GST every 5 years (verify)', gst='own_rate', rate=18, hsn='9987', conf='verify', roles=LPGR,
      edges=['Distributors pushing inspection with every refill is a common complaint; charge only when due.']),
    c('suraksha_hose', 'Suraksha LPG hose sale', 'base_value', 'BIS-marked rubber hose sold at connection or replacement.',
      A(['suraksha hose', 'hose pipe', 'rubber tube', 'pipe'], hi_latn=['pipe', 'gas pipe']), ['suraksha', 'hose'], methods=['calc.back_calculated_from_mrp'], formula='MRP / 1.18',
      gst='own_rate', rate=18, hsn='4009', conf='verify', roles=LPGR),
    c('hot_plate_sale', 'Hot plate / gas stove sale', 'base_value', 'LPG stove sold by distributor (free under PMUY in some schemes).',
      A(['hot plate', 'stove', 'chulha'], hi=['चूल्हा'], hi_latn=['chulha', 'gas chula'], mr_latn=['shegdi'], ta_latn=['aduppu'], te_latn=['poyyi'], kn_latn=['oleh']), ['hot plate', 'stove', 'chulha'],
      methods=['calc.per_piece', 'calc.back_calculated_from_mrp'], formula='MRP / (1 + GST%)', gst='own_rate', rate=18, hsn='7321', conf='verify', roles=LPGR),
    c('cash_carry_rebate', 'Cash & carry rebate', 'discount', 'Rebate per refill when consumer collects cylinder from godown instead of home delivery.',
      A(['cash and carry', 'C&C rebate', 'godown pickup rebate'], hi_latn=['godown se le jaane par chhoot']), ['cash & carry', 'rebate'], methods=['calc.per_piece'], formula='cylinders * rebate (verify current value)',
      gst='follows_principal', rate=5, notes='Reduces taxable value of domestic refill.', conf='verify', roles=LPGR),
    c('extra_delivery_charge', 'Delivery charge beyond free delivery zone', 'charge', 'Additional charge where consumer lives beyond the distributor\'s free delivery radius (as per OMC slab).',
      A(['delivery charges', 'transport', 'extra delivery'], hi_latn=['bhada', 'gaadi bhada', 'delivery charge']), ['delivery charge', 'beyond'], methods=['calc.slab', 'calc.per_distance'],
      formula='slab by distance from showroom (verify OMC slab)', gst='follows_principal', rate=5, notes='Part of composite supply of domestic LPG (principal: LPG) — verify.', conf='verify', roles=LPGR,
      edges=['Delivery person demanding tip/"extra" over cash memo is not a valid charge; flag as overcharging.']),
    c('dbtl_subsidy', 'DBTL / PAHAL / PMUY subsidy (informational)', 'informational', 'Government subsidy credited to consumer\'s bank account after delivery; not deducted on cash memo.',
      A(['subsidy', 'DBTL', 'PAHAL', 'Ujjwala subsidy', 'DBT'], hi_latn=['subsidy', 'sabsidi']), ['subsidy', 'DBTL', 'PAHAL', 'PMUY'], methods=['calc.per_piece'],
      formula='eligible_refills * subsidy_per_cylinder (PMUY targeted ≈ ₹300 for up to a capped number of refills/year — verify)', gst='not_applicable', taxable=False,
      notes='GST is charged on full RSP; subsidy is not a discount.', conf='verify', roles=LPGR),
    c('termination_refund', 'Termination voucher refund', 'adjustment', 'Refund of cylinder/regulator deposits on surrender of connection (TV).',
      A(['termination voucher', 'TV', 'deposit refund', 'surrender'], hi_latn=['connection band', 'deposit wapas']), ['termination', 'TV', 'surrender'], methods=['calc.actuals'],
      formula='deposit as per SV - deductions for missing/damaged regulator', gst='not_applicable', taxable=False, conf='common_practice', roles=LPGR),
    c('cylinder_rental', 'Cylinder / tank rental (jumbo, manifold, bulk tank)', 'charge', 'Rental for jumbo cylinders, customer-site bulk tanks or vaporiser installations (often parallel marketers).',
      A(['cylinder rent', 'tank rent', 'hire charges'], hi_latn=['kiraya']), ['cylinder rent', 'tank rental'], methods=['calc.per_time', 'calc.per_piece'], formula='cylinders * rent_per_month',
      gst='own_rate', rate=18, hsn='9973', itc='available', notes='TDS on rent for plant/equipment 2%: it_1961 194I(a); it_2025 393(1) Table — rent (verify sl. no.).', conf='verify', roles=['role.distributor', 'role.rental_provider']),
]
ch += [
    c('cng_value', 'CNG value (kg × rate)', 'base_value', 'CNG dispensed in kg at the CGD-notified price, VAT-inclusive, no GST.',
      A(['CNG', 'gas', 'compressed natural gas'], hi_latn=['CNG', 'gas'], gu_latn=['CNG']), ['CNG', 'per kg', 'kg'], rx=['(?i)\\bCNG\\b'], methods=['calc.per_weight'], formula='kg * rate_per_kg',
      rng={'INR_per_kg': [70, 95]}, gst='non_gst', hsn='271121', notes='Natural gas outside GST; state VAT varies (verify).', conf='statutory', roles=RET + ['role.manufacturer']),
    c('png_gas_charges', 'PNG gas consumption charges', 'base_value', 'SCM consumed × tariff (flat or slab), domestic or commercial; industrial in MMBTU.',
      A(['gas charges', 'consumption charges', 'PNG', 'piped gas'], hi_latn=['paip gas']), ['SCM', 'consumption', 'PNG', 'gas charges'], rx=['(?i)\\bSCM\\b', '(?i)MMBTU'],
      methods=['calc.metered', 'calc.slab'], formula='(curr - prev) * rate_per_SCM | MMBTU = SCM * GCV / 252,000 × rate_per_MMBTU', gst='non_gst', hsn='271121',
      notes='Outside GST; VAT included in or added to tariff by state.', conf='statutory', roles=['role.manufacturer', 'role.service_provider']),
    c('png_vat', 'VAT on PNG / CNG', 'tax', 'State VAT on natural gas sold by CGD entity.',
      A(['VAT on gas', 'VAT']), ['VAT'], methods=['calc.percent_of_base'], formula='gas_value * vat_pct (state-specific, e.g. low single digits to 15% — verify)', gst='non_gst', taxable=False, conf='verify',
      roles=['role.manufacturer']),
    c('png_fixed_service_charge', 'PNG meter / fixed / service charges', 'charge', 'Meter rent, fixed monthly charge, bill-reprint, reconnection, service visit charges by CGD.',
      A(['meter rent', 'fixed charge', 'service charge', 'reconnection']), ['meter rent', 'fixed charge', 'reconnection'], methods=['calc.flat', 'calc.per_time'], formula='flat per bill/visit',
      gst='own_rate', rate=18, hsn='9969', conf='verify', roles=['role.manufacturer', 'role.service_provider']),
    c('png_connection_charge', 'PNG connection / registration charge (incl. EMI)', 'charge', 'Non-refundable connection charge, often in EMIs added to bills, plus refundable security deposit.',
      A(['connection charge', 'registration', 'EMI', 'installation']), ['connection', 'registration', 'EMI'], methods=['calc.flat'], formula='EMI per bill × n',
      gst='own_rate', rate=18, hsn='9969', notes='Refundable security deposit part not taxable; non-refundable charge taxable.', conf='verify', roles=['role.manufacturer']),
    c('png_minimum_charge', 'Minimum charge / take-or-pay shortfall', 'charge', 'Minimum monthly bill (domestic/commercial) or industrial take-or-pay for shortfall against contracted quantity.',
      A(['minimum charges', 'MGO', 'take or pay', 'shortfall charges']), ['minimum charge', 'take or pay', 'shortfall'], methods=['calc.minimum_charge', 'calc.formula'],
      formula='max(0, contracted_qty * top_pct - actual_qty) * price', gst='own_rate', rate=18,
      notes='Whether take-or-pay is consideration for "tolerating an act" (18%) or part of non-GST gas value — disputed; verify.', conf='verify', roles=['role.manufacturer']),
    c('gcv_adjustment', 'GCV / calorific value adjustment', 'adjustment', 'Industrial gas billed on energy; volume adjusted for actual GCV vs base GCV.',
      A(['GCV adjustment', 'calorific correction']), ['GCV', 'calorific'], methods=['calc.formula'], formula='billed_SCM = actual_SCM * actual_GCV / base_GCV',
      gst='non_gst', taxable=False, conf='common_practice', roles=['role.manufacturer']),
    c('atf_value', 'ATF value', 'base_value', 'Aviation turbine fuel uplifted, KL at 15°C × price (excise + VAT applicable; outside GST).',
      A(['ATF', 'jet fuel', 'Jet A-1', 'uplift']), ['ATF', 'uplift', 'Jet A-1'], methods=['calc.per_volume'], formula='kl_15 * price_per_KL', gst='non_gst', hsn='27101920', conf='statutory', roles=['role.manufacturer']),
    c('into_plane_charge', 'Into-plane / fuel throughput charges', 'charge', 'Into-plane service fee and airport fuel infrastructure/throughput fee billed with ATF.',
      A(['ITP', 'into-plane', 'throughput charge', 'FTC', 'fuel infrastructure charge']), ['into-plane', 'throughput', 'ITP'], methods=['calc.per_volume'], formula='kl * rate_per_KL',
      gst='own_rate', rate=18, hsn='9967', notes='Separate supply from non-GST ATF — verify.', conf='verify', roles=['role.service_provider', 'role.manufacturer']),
    c('pds_kerosene_value', 'PDS kerosene value', 'base_value', 'Kerosene issued under PDS at state issue price to ration card holders.',
      A(['kerosene', 'SKO', 'mitti tel'], hi=['मिट्टी का तेल'], hi_latn=['mitti ka tel', 'mitti tel', 'kerosin', 'ghasleti'], gu=['ઘાસતેલ'], gu_latn=['ghaslet', 'ghastel'], mr=['रॉकेल'], mr_latn=['rockel', 'rokel'], ta=['மண்ணெண்ணெய்'], ta_latn=['mannennai'], kn=['ಸೀಮೆಎಣ್ಣೆ'], kn_latn=['seemeyenne'], ml=['മണ്ണെണ്ണ'], ml_latn=['mannenna'], te_latn=['kirosin'], bn=['কেরোসিন'], bn_latn=['kerosin'], **{'or': ['କିରାସିନି']}),
      ['kerosene', 'SKO', 'PDS', 'ration'], methods=['calc.per_volume'], formula='litres * issue_price', gst='own_rate', rate=5, hsn='27101910',
      notes='5% under PDS; non-PDS kerosene 18% — verify.', conf='verify', roles=['role.dealer', 'role.retailer']),
    c('bulk_hsd_basic', 'Bulk HSD / industrial fuel basic price', 'base_value', 'Basic price per KL (ex excise and VAT) on OMC direct-consumer invoices.',
      A(['basic price', 'base price', 'product value', 'ex-depot price']), ['basic price', 'per KL', 'ex-depot'], methods=['calc.per_volume'], formula='kl_15 * basic_price_per_KL',
      gst='non_gst', hsn='27101930', notes='For LDO/FO the same structure carries GST 18% instead of excise+VAT (verify).', conf='common_practice', roles=['role.manufacturer', 'role.institutional_supplier']),
    c('doorstep_delivery_fee', 'Doorstep fuel delivery fee', 'charge', 'Per-litre or per-trip fee charged by mobile dispenser / doorstep diesel delivery operators.',
      A(['delivery charges', 'doorstep delivery', 'bowser charges', 'DDD']), ['doorstep', 'delivery fee', 'bowser'], methods=['calc.per_volume', 'calc.per_trip'], formula='litres * fee_per_litre | trips * fee',
      gst='own_rate', rate=18, hsn='9967', notes='Separate service billed on GST invoice by many operators; risk that it is part of composite supply of non-GST diesel — verify.', conf='verify', roles=['role.service_provider', 'role.dealer']),
    c('barrel_jerrycan_filling', 'Barrel / container filling (loose sale)', 'informational', 'Sale of diesel in barrels/jerrycans to farmers, gensets, construction sites; restricted for petrol in many districts and requires approved containers.',
      A(['barrel', 'can', 'jerrycan', 'loose'], hi_latn=['drum', 'gallon', 'can', 'dabba']), ['barrel', 'jerrycan', 'drum'], methods=['calc.per_volume'], formula='litres * RSP',
      gst='non_gst', taxable=False, notes='District administration/PESO restrictions on loose petrol; verify local orders.', conf='verify', roles=RET),
]
assert len({x['id'] for x in ch}) == len(ch)

uses_universal = ['chg.base_price', 'chg.mrp', 'chg.trade_discount', 'chg.cash_discount', 'chg.quantity_discount', 'chg.scheme_discount', 'chg.loyalty_redemption',
                  'chg.free_goods', 'chg.freight_outward', 'chg.delivery_charge', 'chg.late_payment_interest', 'chg.bank_charges', 'chg.card_surcharge', 'chg.round_off',
                  'chg.advance_adjusted', 'chg.previous_balance', 'chg.credit_note_adjusted', 'chg.deposit_refundable', 'chg.empty_return_credit', 'chg.shortage_deduction',
                  'chg.weighment', 'chg.testing_inspection', 'chg.cgst', 'chg.sgst', 'chg.utgst', 'chg.igst', 'chg.compensation_cess_legacy', 'chg.tds_income_tax', 'chg.gst_tds',
                  'chg.tax_inclusive_adjustment', 'chg.convenience_fee', 'chg.installation']

computation_order = [
    {'step': 1, 'name': 'RSP build-up (OMC, per litre — informational)', 'formula': 'RSP = round((base_price + freight + excise + dealer_commission) * (1 + vat_pct) + fixed_vat_per_litre + state_cess, 2), or VAT per litre if "whichever higher" formula gives more', 'output': 'rate_per_litre'},
    {'step': 2, 'name': 'Pump sale (MS/HSD/CNG)', 'formula': 'amount = round(volume * rate, 2); preset amount → volume = round(amount / rate, 2)', 'output': 'fuel_value'},
    {'step': 3, 'name': 'GST goods on same counter', 'formula': 'taxable = qty * rate (or MRP / 1.18); CGST = SGST = taxable * 9% (intra) | IGST 18%', 'output': 'lube_invoice_total'},
    {'step': 4, 'name': 'Receipt total', 'formula': 'fuel_value (no GST) + lube_invoice_total; round to rupee only if not DU-printed', 'output': 'receipt_total'},
    {'step': 5, 'name': 'Credit statement (period)', 'formula': 'Σ slip values (vehicle-wise) − volume discount + Σ GST invoices (lubes) + driver cash advances + previous balance − payments − credit notes + overdue interest', 'output': 'net_due'},
    {'step': 6, 'name': 'Domestic LPG refill', 'formula': 'taxable = RSP / 1.05; CGST = SGST = round(taxable * 0.025, 2); − cash & carry rebate if collected', 'output': 'refill_total'},
    {'step': 7, 'name': 'New LPG connection', 'formula': 'refill + Σ(18% items: DGCC, installation, hose, stove) + deposits (cylinder, regulator; outside GST)', 'output': 'connection_total'},
    {'step': 8, 'name': 'PNG bill', 'formula': 'SCM = curr − prev; gas_value = SCM * rate (VAT incl./added); + 18% charges (meter, EMI, reconnection) with GST; + arrears + late payment charge', 'output': 'png_bill_total'},
    {'step': 9, 'name': 'Bulk HSD invoice', 'formula': 'kl15 = kl_ambient * VCF; value = kl15 * basic; + excise = kl15 * excise_per_KL; VAT = (value + excise) * vat_pct; cess per state', 'output': 'bulk_invoice_total'},
    {'step': 10, 'name': 'TDS/withholding check', 'formula': 'buyer with turnover > ₹10 cr: TDS 0.1% on purchases above ₹50 L in FY (it_1961 194Q; it_2025 393(1) Table — purchase of goods, verify sl. no.)', 'output': 'tds_note'},
]

documents = [
    {'doc': 'doc.pos_receipt', 'when': 'DU/automation printed slip for every walk-in fuel sale (MS/HSD/CNG/auto LPG)', 'mandatory': False},
    {'doc': 'doc.cash_memo', 'when': 'Fuel sale memo (VAT law retail invoice) on request; LPG refill cash memo for every delivery', 'mandatory': True},
    {'doc': 'doc.tax_invoice', 'when': 'Lubricants, commercial LPG, LPG accessories, PNG connection/meter charges, delivery fees — every GST supply', 'mandatory': True},
    {'doc': 'doc.invoice_cum_bill_of_supply', 'when': 'Some pumps issue one document with a non-GST fuel section and a GST lube section to unregistered buyers (practice — verify)', 'mandatory': False},
    {'doc': 'doc.statement_of_account', 'when': 'Fortnightly/monthly transporter or fleet credit statement', 'mandatory': False},
    {'doc': 'doc.ledger_khata', 'when': 'Small outlets: udhaar register / khata for farmers and local customers', 'mandatory': False},
    {'doc': 'doc.utility_bill', 'when': 'PNG domestic/commercial bills from CGD', 'mandatory': True},
    {'doc': 'doc.receipt_voucher', 'when': 'Deposits at new LPG/PNG connection; advance from bulk/credit customer', 'mandatory': False},
    {'doc': 'doc.refund_voucher', 'when': 'Termination voucher refund of LPG deposits; PNG deposit refund', 'mandatory': False},
    {'doc': 'doc.credit_note', 'when': 'Lube scheme credit notes; rate difference; tank-lorry shortage claims', 'mandatory': False},
    {'doc': 'doc.debit_note', 'when': 'Overdue interest, cheque bounce charges to credit customers', 'mandatory': False},
    {'doc': 'doc.delivery_challan', 'when': 'Bulk diesel/LPG tanker movement, cylinder transfer between godowns', 'mandatory': False},
    {'doc': 'doc.loading_slip', 'when': 'Tank lorry loading at OMC terminal (quantity at ambient and 15°C, density, seal numbers)', 'mandatory': False},
    {'doc': 'doc.test_certificate', 'when': 'Product quality/density certificate from depot with each tank lorry', 'mandatory': False},
    {'doc': 'doc.weighbridge_slip', 'when': 'Bulk LPG and LPG cylinder gross/tare checks', 'mandatory': False},
    {'doc': 'doc.e_way_bill', 'when': 'Not required for MS, HSD, ATF, natural gas, crude, domestic LPG and PDS kerosene (Rule 138(14)); required for lubes, commercial LPG and other taxable goods above threshold', 'mandatory': False},
    {'doc': 'doc.e_invoice_irn', 'when': 'B2B GST invoices (lubes, commercial LPG) when AATO > ₹5 cr — AATO includes non-GST fuel turnover (verify)', 'mandatory': False},
    {'doc': 'doc.tds_certificate', 'when': 'Buyers deducting 194Q / contractors 194C (Form 16A or 2025-Act equivalent)', 'mandatory': False},
    {'doc': 'doc.pod', 'when': 'Signed delivery for bulk diesel / doorstep delivery', 'mandatory': False},
]

taxes = [
    {'tax': 'tax.excise.central_petroleum', 'when': 'MS, HSD, ATF, crude, natural gas — levied at refinery/depot clearance, embedded in price', 'notes': 'BED + SAED + RIC + AIDC; per-litre specific rates (verify current).'},
    {'tax': 'tax.vat.state_petroleum', 'when': 'MS, HSD, ATF, CNG, PNG, crude — state VAT/sales tax, mostly at first point of sale by OMC', 'notes': 'Ad valorem, specific, or whichever-higher; plus state cesses.'},
    {'tax': 'tax.gst.cgst', 'when': 'Intra-state GST goods/services: lubes 18%, domestic LPG 5%, commercial LPG 18%, PDS kerosene 5%, PNG ancillary charges 18%', 'notes': ''},
    {'tax': 'tax.gst.sgst', 'when': 'With CGST, intra-state', 'notes': ''},
    {'tax': 'tax.gst.utgst', 'when': 'Intra-UT supplies (Chandigarh, Ladakh, Lakshadweep, A&N, DNH&DD)', 'notes': ''},
    {'tax': 'tax.gst.igst', 'when': 'Inter-state lubes/LPG; LPG/LNG imports (customs IGST)', 'notes': ''},
    {'tax': 'tax.gst.tds_sec51', 'when': 'Govt/PSU buyer of taxable supplies (lubes, LPG) above ₹2.5 L contract value — not on non-GST fuel', 'notes': ''},
    {'tax': 'tax.gst.rcm', 'when': 'Dealer/OMC paying GTA freight for tank lorries under 5% RCM option; renting of motor vehicles from non-body-corporate to body corporate', 'notes': ''},
    {'tax': 'tax.it.tds', 'when': '194Q (it_2025: 393(1) Table — purchase of goods, verify sl. no.) 0.1% by buyer with turnover > ₹10 cr on purchases > ₹50 L; 194C/393 contractor on transport/delivery; 194I/393 rent on cylinders/tanks/land for RO (2% plant, 10% land)', 'notes': '194H on dealer margin generally not applied — verify.'},
    {'tax': 'tax.it.tcs', 'when': 'No TCS on fuel sales (206C(1) list does not include petroleum; 206C(1H) omitted from 1 Apr 2025). it_2025 section 394 — confirm no fuel entry.', 'notes': 'verify'},
    {'tax': 'tax.customs.bcd', 'when': 'Imported LPG, LNG, crude, lubricant base oils', 'notes': 'Rates notified — verify.'},
    {'tax': 'tax.customs.igst_import', 'when': 'Imported LPG (5%/18% by use), lube base oils 18%', 'notes': 'LNG import IGST position — verify.'},
    {'tax': 'tax.gst.compensation_cess', 'when': 'Not applicable — compensation cess abolished for all goods from 1 Feb 2026; fuels never carried it (coal did)', 'notes': ''},
]

compliance = [
    {'id': 'comp.petroleum_fuel_gas.peso_licence', 'name': 'PESO licence for petroleum storage at retail outlet', 'applies_when': 'Every RO/bulk storage of Class A/B petroleum above exempted limits', 'detail': 'Licence under the Petroleum Rules, 2002 (Form XIV for retail outlets — verify form number) issued by Petroleum and Explosives Safety Organisation; renewal; tank calibration charts.', 'confidence': 'verify'},
    {'id': 'comp.petroleum_fuel_gas.gas_cylinder_licence', 'name': 'LPG godown licence (Gas Cylinders Rules, 2016)', 'applies_when': 'LPG distributor godowns storing filled cylinders above exempt limit', 'detail': 'PESO licence; godown capacity; fire safety.', 'confidence': 'statutory'},
    {'id': 'comp.petroleum_fuel_gas.legal_metrology', 'name': 'Legal Metrology verification of dispensers and measures', 'applies_when': 'All DUs/MPDs, CNG dispensers, 5 L measure, weighing scales at LPG godowns', 'detail': 'Periodic stamping; customer can demand 5-litre measure check and cylinder weighment; tolerance limits per Legal Metrology (General) Rules, 2011 (verify values).', 'confidence': 'statutory'},
    {'id': 'comp.petroleum_fuel_gas.quality_display', 'name': 'Quality and quantity display (density, filter paper test, RSP)', 'applies_when': 'Every RO', 'detail': 'Display daily RSP and density; filter paper test for petrol on demand; Motor Spirit and HSD (Prevention of Malpractices) Order, 2005; OMC Marketing Discipline Guidelines.', 'confidence': 'statutory'},
    {'id': 'comp.petroleum_fuel_gas.lpg_control_order', 'name': 'LPG (Regulation of Supply and Distribution) Order', 'applies_when': 'Domestic LPG distribution', 'detail': 'Domestic LPG only to registered consumers; no use of domestic cylinders for commercial/auto purpose; KYC/Aadhaar for subsidy; refill caps per year (verify).', 'confidence': 'statutory'},
    {'id': 'comp.petroleum_fuel_gas.pngrb_authorisation', 'name': 'PNGRB authorisation for city gas distribution', 'applies_when': 'CGD entities selling CNG/PNG in a geographical area', 'detail': 'Authorisation, network tariff and compression charge regulations; consumer service obligations.', 'confidence': 'statutory'},
    {'id': 'comp.petroleum_fuel_gas.vat_registration', 'name': 'State VAT registration and returns for non-GST fuel', 'applies_when': 'Every dealer/OMC selling MS/HSD/ATF/natural gas', 'detail': 'State VAT TIN; monthly/quarterly VAT returns; first-point tax-paid declarations where applicable.', 'confidence': 'statutory'},
    {'id': 'comp.petroleum_fuel_gas.gst_registration_aggregate', 'name': 'GST registration — aggregate turnover includes non-GST fuel', 'applies_when': 'Dealer making any taxable supply (lubes, LPG accessories, services)', 'detail': 'Aggregate turnover (sec 2(6)) includes non-taxable supplies, so almost every pump selling even small quantities of lubes crosses the threshold.', 'confidence': 'statutory'},
    {'id': 'comp.petroleum_fuel_gas.itc_reversal', 'name': 'Common ITC reversal for non-GST supplies', 'applies_when': 'Dealers/OMCs/CGD entities with both GST and non-GST outward supplies', 'detail': 'Non-taxable supplies are exempt supplies (sec 2(47)); common input/input-service credit reversed under Rule 42/43 (e.g., GST on rent, repairs, dispensers, canopy).', 'confidence': 'statutory'},
    {'id': 'comp.petroleum_fuel_gas.eway_exemption', 'name': 'E-way bill exemption for non-GST fuels and domestic LPG', 'applies_when': 'Movement of MS, HSD, ATF, natural gas, crude, domestic LPG, PDS kerosene', 'detail': 'Annexure to Rule 138(14) CGST Rules; state VAT transit documents may still apply.', 'confidence': 'statutory'},
    {'id': 'comp.petroleum_fuel_gas.vapour_recovery', 'name': 'Vapour recovery and environmental norms', 'applies_when': 'ROs above specified throughput in notified cities', 'detail': 'CPCB/SPCB directions on vapour recovery systems; consent to operate; BS-VI fuel only.', 'confidence': 'verify'},
    {'id': 'comp.petroleum_fuel_gas.kerosene_control', 'name': 'Kerosene (Restriction on Use and Fixation of Ceiling Price) Order', 'applies_when': 'PDS kerosene dealers/hawkers', 'detail': 'PDS allocation, issue price, ration card; many states kerosene-free.', 'confidence': 'verify'},
]

scale_variations = {
    'scale.nano': 'Village and highway-edge informal sellers: loose petrol in bottles in remote hill/NE areas and diesel in cans to tractor owners (unlicensed resale is illegal under the Malpractices Order — flag as risk), PDS kerosene hawkers, gas stove/LPG repair mechanics. Bill = handwritten parchi or nothing; udhaar in a notebook; price per bottle/litre with a premium over RSP. A one-DU Kisan Seva Kendra prints DU slips but keeps farmer credit in a khata.',
    'scale.micro': 'Single DODO/CODO outlet in a small town (50–150 KL/month): DU slips, manual credit register for 10–40 local transporters/tractor owners, monthly handwritten or Tally statement, lubes from OMC on GST invoices, VAT return by consultant. Rural LPG distributor (RGGLV) with OMC SDMS software cash memos and 2–3 delivery tempos.',
    'scale.small': 'Urban RO with full automation (ATG + DU integration), fleet-card and card/UPI terminals, 50–200 credit customers billed fortnightly/monthly from dealer software or Tally; urban LPG distributor with IVRS/app booking, 5,000–20,000 consumers, commercial cylinder B2B invoices with GSTIN; lube distributor billing garages with schemes.',
    'scale.medium': 'Multi-outlet dealer groups and highway mega-outlets (fuel + store + dhaba + service bay); CNG DODO stations; bulk diesel resellers and doorstep delivery operators with app-based orders; e-invoicing on B2B lube/LPG invoices because AATO (incl. fuel) > ₹5 cr; separate VAT and GST ledgers and Rule 42 reversal.',
    'scale.large': 'Regional CGD entities and private fuel retailers/franchise networks; industrial lube marketers; parallel LPG marketers; SAP/ERP billing, monthly PNG bill runs, industrial gas sale agreements with take-or-pay.',
    'scale.enterprise_listed': 'OMCs (IOCL, BPCL, HPCL), GAIL, listed CGD companies (IGL, MGL, Gujarat Gas) and private refiners: depot invoices to dealers with KL@15, density, excise and VAT columns; direct-consumer bulk invoices; ATF invoices with into-plane charges; e-invoice for GST lines; fleet-card and loyalty platforms; daily price push to ROs.',
}

role_variations = {
    'role.manufacturer': 'Refiner/OMC or CGD entity: invoices dealers and bulk consumers (excise + VAT columns), notifies RSP, funds loyalty/fleet programmes.',
    'role.dealer': 'Retail outlet dealer: buys at OMC billing price, sells at RSP, keeps dealer commission; issues DU slips, credit statements, GST invoices for lubes.',
    'role.franchisee': 'Private brand outlet operator (Nayara/Jio-bp/Shell): similar to dealer; brand programme invoices and franchise fees from brand owner.',
    'role.distributor': 'LPG distributor (domestic + commercial, cash memos, SV/TV deposits) or lube distributor (MRP-based, schemes, garages).',
    'role.super_stockist': 'Lube super-stockist/area distributor supplying sub-distributors and retailers on schemes.',
    'role.retailer': 'Garage/auto-parts shop or kirana selling lube packs at MRP; CNG/auto-LPG stations; PDS kerosene ration shop.',
    'role.institutional_supplier': 'Supplies bulk HSD/LDO/FO to railways, defence, hospitals, telecom towers, construction projects on contract rates.',
    'role.service_provider': 'Doorstep fuel delivery, into-plane operator, CNG compression/transport service, tank-truck operator.',
    'role.transporter': 'Tank truck contractor carrying fuel/LPG for OMCs on per-KL-km rates (GTA/RCM considerations).',
    'role.rental_provider': 'Rents cylinders, bulk tanks, dispensers to customers.',
    'role.importer': 'LPG/LNG importers and base-oil importers paying customs duties.',
    'role.commission_agent': 'COCO outlets run by OMC-engaged service providers on fixed fee/commission (operating agreements).',
}

state_variations = [
    {'state': 'state.DL', 'detail': 'VAT on petrol ≈ 19.40%, diesel ≈ 16.75%; CNG/PNG supplied by IGL. Benchmark city for PPAC price build-up.', 'terms': ['petrol pump'], 'confidence': 'verify'},
    {'state': 'state.MH', 'detail': 'Petrol VAT ≈ 25% + ₹5.12/L in Mumbai/Thane/Navi Mumbai (lower % + fixed elsewhere); diesel ≈ 21% + fixed ₹/L. MGL (Mumbai) and others for CNG/PNG; VAT on natural gas low (≈3% — verify).', 'terms': ['rockel', 'pamp'], 'confidence': 'verify'},
    {'state': 'state.GJ', 'detail': 'Petrol VAT ≈ 13.7% + 4% cess; diesel ≈ 14.9% + 4% cess. VAT on CNG/PNG reduced to ≈5% (2022 — verify). Gujarat Gas, Adani Total Gas, Sabarmati Gas.', 'terms': ['ghaslet', 'dijal'], 'confidence': 'verify'},
    {'state': 'state.RJ', 'detail': 'Among higher VAT states: petrol ≈ 29%+, diesel ≈ 17–19% plus road development cess ₹/L (verify current). Border-belt price differential drives cross-state fuelling with Gujarat/Haryana/MP.', 'terms': [], 'confidence': 'verify'},
    {'state': 'state.KA', 'detail': 'Sales tax petrol ≈ 29.84%, diesel ≈ 21.17% (revised 2024–25 — verify). Bengaluru "petrol bunk".', 'terms': ['petrol bunk', 'seemeyenne'], 'confidence': 'verify'},
    {'state': 'state.TN', 'detail': 'Petrol ≈ 13% + ₹11.52/L, diesel ≈ 11% + ₹9.62/L (verify). "Bunk" usage; PDS kerosene still issued in limited quantities (verify).', 'terms': ['bunk', 'mannennai'], 'confidence': 'verify'},
    {'state': 'state.KL', 'detail': 'Petrol ≈ 30.08% + ₹1/L additional, diesel ≈ 22.76% + ₹1/L; plus ₹2/L social security cess from April 2023 (verify).', 'terms': ['mannenna', 'petrol pump'], 'confidence': 'verify'},
    {'state': 'state.AP', 'detail': 'Petrol ≈ 31% + ₹4/L VAT + ₹1/L road development cess; diesel ≈ 22.25% + ₹4/L + ₹1/L (verify). Among highest pump prices.', 'terms': ['petrol bunk', 'kirosin'], 'confidence': 'verify'},
    {'state': 'state.TS', 'detail': 'VAT petrol ≈ 35.2%, diesel ≈ 27% (verify).', 'terms': ['petrol bunk'], 'confidence': 'verify'},
    {'state': 'state.UP', 'detail': 'Petrol ≈ 19.36% or ₹14.85/L whichever higher; diesel ≈ 17.08% or ₹10.41/L whichever higher (verify). Large network of KSK rural outlets.', 'terms': ['mitti ka tel', 'parchi'], 'confidence': 'verify'},
    {'state': 'state.MP', 'detail': 'Petrol ≈ 29% + ₹2.5/L + 1% cess; diesel ≈ 19% + ₹1.5/L + 1% cess (verify). High prices push border fuelling.', 'terms': [], 'confidence': 'verify'},
    {'state': 'state.HR', 'detail': 'Petrol ≈ 18.2% or ₹14.50/L whichever higher; diesel ≈ 16% or ₹11.86/L (verify).', 'terms': [], 'confidence': 'verify'},
    {'state': 'state.PB', 'detail': 'VAT % plus per-litre cess (infrastructure development/urban transport — verify); VAT revised upward in 2023–24 (verify).', 'terms': ['tel'], 'confidence': 'verify'},
    {'state': 'state.CH', 'detail': 'UT with low VAT; cheaper than Punjab/Haryana; UTGST for lubes/LPG.', 'terms': [], 'confidence': 'verify'},
    {'state': 'state.BR', 'detail': 'Petrol ≈ 23.58% or ₹16.65/L whichever higher; diesel ≈ 16.37% or ₹12.33/L (verify).', 'terms': ['mitti tel'], 'confidence': 'verify'},
    {'state': 'state.JH', 'detail': 'Petrol 22% or ₹17/L whichever higher; diesel 22% or ₹12.50/L (verify).', 'terms': [], 'confidence': 'verify'},
    {'state': 'state.WB', 'detail': 'Petrol 25% or ₹13.12/L whichever higher; diesel 17% or ₹7.70/L whichever higher, plus ₹1/L cess (verify).', 'terms': ['kerosin tel'], 'confidence': 'verify'},
    {'state': 'state.OD', 'detail': 'VAT petrol ≈ 28%, diesel ≈ 24% (verify).', 'terms': ['kirasini'], 'confidence': 'verify'},
    {'state': 'state.CG', 'detail': 'Petrol ≈ 24% + ₹2/L, diesel ≈ 23% + ₹1/L (verify).', 'terms': [], 'confidence': 'verify'},
    {'state': 'state.GA', 'detail': 'Low VAT relative to Maharashtra/Karnataka; cross-border fuelling (verify rates).', 'terms': [], 'confidence': 'verify'},
    {'state': 'state.UK', 'detail': 'VAT petrol ≈ 16.97%, diesel ≈ 17.15% (verify).', 'terms': [], 'confidence': 'verify'},
    {'state': 'state.HP', 'detail': 'VAT petrol ≈ 17.5%, diesel ≈ 13.9% plus per-litre components (verify).', 'terms': [], 'confidence': 'verify'},
    {'state': 'state.JK', 'detail': 'VAT/sales tax petrol ≈ 24%, diesel ≈ 16% plus employment cess per litre (verify). Winter supply buffer stocks.', 'terms': [], 'confidence': 'verify'},
    {'state': 'state.LA', 'detail': 'UT; long supply lines (Srinagar–Leh/Manali–Leh), seasonal; UTGST on lubes/LPG.', 'terms': [], 'confidence': 'verify'},
    {'state': 'state.AS', 'detail': 'VAT petrol ≈ 32.66% or ₹22.63/L-type formulas (verify); refinery state (Digboi, Numaligarh, Guwahati, Bongaigaon).', 'terms': [], 'confidence': 'verify'},
    {'state': 'state.ML', 'detail': 'Low VAT state in NE; cross-border fuelling from Assam (verify).', 'terms': [], 'confidence': 'verify'},
    {'state': 'state.NL', 'detail': 'VAT plus road maintenance cess per litre (verify).', 'terms': [], 'confidence': 'verify'},
    {'state': 'state.MN', 'detail': 'Supply disruptions; loose fuel in bottles at roadside common during blockades (informal).', 'terms': [], 'confidence': 'regional_practice'},
    {'state': 'state.MZ', 'detail': 'Low VAT; loose fuel sale in remote areas; special category GST threshold.', 'terms': [], 'confidence': 'verify'},
    {'state': 'state.TR', 'detail': 'Rail/road supply via Assam; VAT per state notification (verify).', 'terms': [], 'confidence': 'verify'},
    {'state': 'state.AR', 'detail': 'Lowest VAT among NE states for petrol (verify); remote outlets with high freight equalisation issues.', 'terms': [], 'confidence': 'verify'},
    {'state': 'state.SK', 'detail': 'VAT per state; small market; special category threshold.', 'terms': [], 'confidence': 'verify'},
    {'state': 'state.AN', 'detail': 'Very low VAT (≈1%) — lowest pump prices in India; supply by sea (verify).', 'terms': [], 'confidence': 'verify'},
    {'state': 'state.PY', 'detail': 'Lower VAT than Tamil Nadu; Karaikal/Mahe/Yanam enclaves have different neighbouring-state dynamics (verify).', 'terms': ['bunk'], 'confidence': 'verify'},
    {'state': 'state.DH', 'detail': 'UT (DNH & DD): low VAT; Silvassa/Daman fuelling by Gujarat transporters (verify).', 'terms': [], 'confidence': 'verify'},
    {'state': 'state.LD', 'detail': 'Islands; fuel supplied by ship; limited ROs; UTGST.', 'terms': [], 'confidence': 'verify'},
]

regional_terms = [
    {'term': 'petrol bunk', 'lang': 'en', 'means': 'vert.petroleum_fuel_gas.retail_outlet_ms_hsd'},
    {'term': 'dijal', 'lang': 'hi_latn', 'means': P + 'fuel_value'},
    {'term': 'tel', 'lang': 'hi_latn', 'means': P + 'fuel_value'},
    {'term': 'parchi', 'lang': 'hi_latn', 'means': P + 'credit_slip_amount'},
    {'term': 'udhaar', 'lang': 'hi_latn', 'means': P + 'credit_slip_amount'},
    {'term': 'mobil', 'lang': 'hi_latn', 'means': P + 'lubricant_sale'},
    {'term': 'mitti ka tel', 'lang': 'hi_latn', 'means': P + 'pds_kerosene_value'},
    {'term': 'ghaslet', 'lang': 'gu_latn', 'means': P + 'pds_kerosene_value'},
    {'term': 'rockel', 'lang': 'mr_latn', 'means': P + 'pds_kerosene_value'},
    {'term': 'mannennai', 'lang': 'ta_latn', 'means': P + 'pds_kerosene_value'},
    {'term': 'seemeyenne', 'lang': 'kn_latn', 'means': P + 'pds_kerosene_value'},
    {'term': 'mannenna', 'lang': 'ml_latn', 'means': P + 'pds_kerosene_value'},
    {'term': 'tanki', 'lang': 'hi_latn', 'means': P + 'lpg_domestic_refill'},
    {'term': 'taki', 'lang': 'mr_latn', 'means': P + 'lpg_domestic_refill'},
    {'term': 'baatlo', 'lang': 'gu_latn', 'means': P + 'lpg_domestic_refill'},
    {'term': 'jamanat', 'lang': 'hi_latn', 'means': P + 'cylinder_security_deposit'},
    {'term': 'chulha', 'lang': 'hi_latn', 'means': P + 'hot_plate_sale'},
    {'term': 'tanki full', 'lang': 'hi_latn', 'means': F + 'preset_mode'},
    {'term': 'nakad diya', 'lang': 'hi_latn', 'means': P + 'driver_cash_advance'},
    {'term': 'bhav', 'lang': 'hi_latn', 'means': F + 'rate_per_litre'},
    {'term': 'neeli tanki', 'lang': 'hi_latn', 'means': P + 'lpg_commercial_refill'},
]

detection_signals = {
    'strong': ['nozzle', 'DU no', 'density @15', 'HSD', 'MS', 'rate/ltr + volume + amount', 'RO code', 'totalizer', 'fleet card / XTRAPOWER / SmartFleet / DriveTrack', '14.2 kg', '19 kg commercial', 'cash memo + consumer no + refill', 'SV / DGCC / regulator deposit', 'SCM + previous/current reading', 'MMBTU / GCV', 'ATF / into-plane', 'CNG kg'],
    'medium': ['15W-40 / 20W-50 lube grades', 'KL at 15°C', 'VCF', 'tank lorry', 'subsidy / DBTL', 'Indane / Bharatgas / HP Gas', 'IGL / MGL / Gujarat Gas', 'incl. of all taxes on fuel'],
    'weak': ['ltr', 'litre', 'oil', 'gas', 'drum'],
    'hsn_prefixes': ['2709', '2710', '2711', '2713', '2715', '3403', '3811', '3819', '3820', '3826'],
    'units': ['unit.litre', 'unit.kilolitre', 'unit.kilogram', 'unit.metric_ton', 'unit.scm', 'unit.mmbtu', 'unit.piece', 'unit.drum', 'unit.can', 'unit.bottle'],
    'negative': ['edible oil', 'mustard oil', 'coconut oil', 'refined oil', 'ghee', 'per kg granules', 'transformer oil service', 'oil change at authorised service centre job card', 'gas welding', 'industrial gases (oxygen, nitrogen, CO2)'],
}

validation_rules = [
    {'id': 'rule.petroleum_fuel_gas.fuel_amount', 'check': 'amount = round(volume × rate, 2) ± max(0.01, rate × 0.005) (preset-amount tolerance)', 'severity': 'error'},
    {'id': 'rule.petroleum_fuel_gas.no_gst_on_fuel', 'check': 'MS/HSD/ATF/CNG/PNG/crude line must have no CGST/SGST/IGST; GST on such a line = misclassification', 'severity': 'error'},
    {'id': 'rule.petroleum_fuel_gas.lpg_rate_by_use', 'check': 'Domestic/NDEC LPG at 5%; commercial/industrial/auto LPG at 18%; 19 kg cylinder billed at 5% = error', 'severity': 'error'},
    {'id': 'rule.petroleum_fuel_gas.lube_rate', 'check': 'Lubricant/grease/coolant lines HSN 2710/3403/3820 at 18%', 'severity': 'warn'},
    {'id': 'rule.petroleum_fuel_gas.density_band', 'check': 'density_15c within MS 720–775, HSD 815–860 kg/m³', 'severity': 'warn'},
    {'id': 'rule.petroleum_fuel_gas.rsp_match', 'check': 'rate_per_litre within ±0.5% of published RSP for city/date; >2% deviation on non-premium grade = warn', 'severity': 'warn'},
    {'id': 'rule.petroleum_fuel_gas.lpg_back_calc', 'check': 'domestic refill: taxable × 1.05 = RSP (±0.02); CGST = SGST (±0.01)', 'severity': 'error'},
    {'id': 'rule.petroleum_fuel_gas.lpg_net_weight', 'check': 'net_weight = gross − tare; 14.2 kg cylinder net within ±150 g (verify Legal Metrology tolerance)', 'severity': 'warn'},
    {'id': 'rule.petroleum_fuel_gas.deposit_not_taxed', 'check': 'cylinder/regulator/PNG security deposits carry no GST and are outside taxable value', 'severity': 'error'},
    {'id': 'rule.petroleum_fuel_gas.png_reading', 'check': 'consumption_scm = meter_curr − meter_prev (≥0; meter rollover handled); amount = SCM × rate (±0.5)', 'severity': 'error'},
    {'id': 'rule.petroleum_fuel_gas.mmbtu_conversion', 'check': 'energy_mmbtu = SCM × GCV(kcal/SCM) / 252,000 (±0.1%)', 'severity': 'warn'},
    {'id': 'rule.petroleum_fuel_gas.vcf', 'check': 'qty_kl_15c = qty_kl_ambient × VCF (±0.001 KL); VCF in 0.97–1.01', 'severity': 'warn'},
    {'id': 'rule.petroleum_fuel_gas.statement_tie', 'check': 'Σ slips per vehicle = statement fuel total (±₹1); net due = previous + fuel + lubes + cash advances − discount − payments − CNs', 'severity': 'error'},
    {'id': 'rule.petroleum_fuel_gas.totalizer', 'check': 'closing − opening − pump test (5 L per test) = sales litres for the nozzle/shift (±0.5%)', 'severity': 'warn'},
    {'id': 'rule.petroleum_fuel_gas.domestic_cap', 'check': 'domestic refills per consumer per year above the cap (subsidised/non-subsidised caps — verify) flagged', 'severity': 'info'},
    {'id': 'rule.petroleum_fuel_gas.cash_limit', 'check': 'cash receipt ≥ ₹2 L from one person in a day/transaction/event (it_1961 269ST; 2025-Act equivalent — verify) flagged', 'severity': 'warn'},
    {'id': 'rule.petroleum_fuel_gas.separate_series', 'check': 'GST tax invoices for lubes/LPG have their own FY-unique ≤16-char series; VAT fuel memos separate', 'severity': 'info'},
    {'id': 'rule.petroleum_fuel_gas.bulk_vat', 'check': 'VAT = (basic + excise [+ commission]) × vat_pct (±₹1 per KL) per state formula', 'severity': 'warn'},
]

# ---------------------------------------------------------------- examples
examples = []

# 1 nano: rural KSK pump, Bihar
examples.append(example(
    'Rural Kisan Seva Kendra pump: diesel preset ₹2,000 + 1 L engine oil, part udhaar', 'scale.nano', 'state.BR',
    {'seller': 'Kisan Seva Kendra (single DU), Dist. Samastipur', 'ro_code': 'KSK 0xxx', 'document_regime': 'DU slip for fuel + handwritten GST memo for lube', 'customer': 'tractor owner (unregistered)', 'vehicle_no': 'BR33x tractor', 'payment': '₹1,000 cash, ₹1,354 udhaar in khata'},
    [{'desc': 'HSD (diesel), nozzle 1, preset ₹2,000', 'product': 'HSD', 'rate_per_litre': 92.25, 'volume_litres': 21.68, 'amount': 2000.00, 'gst_pct': 0, 'note': '21.68 × 92.25 = 1,999.98; preset amount prints 2,000.00 (within tolerance)'},
     {'desc': 'Engine oil 20W-40, 1 L (MRP ₹354 incl. GST)', 'hsn': '2710', 'qty': 1, 'mrp': 354.00, 'taxable_value': 300.00, 'gst_pct': 18, 'cgst': 27.00, 'sgst': 27.00, 'amount': 354.00}],
    {'fuel_non_gst': 2000.00, 'lube_taxable': 300.00, 'cgst': 27.00, 'sgst': 27.00, 'lube_total': 354.00, 'receipt_total': 2354.00, 'cash_received': 1000.00, 'udhaar_to_khata': 1354.00},
    'Fuel carries no GST (VAT embedded in RSP). Lube is a GST supply even on a tiny bill; the dealer is GST-registered because aggregate turnover includes fuel. Price illustrative.'))

# 2 transporter monthly statement, Maharashtra
fuel_l = 4850.40
rate = 90.50
fuel_amt = r2(fuel_l * rate)
disc = r2(fuel_l * 0.40)
lube_lines, lube_tot = invoice([
    {'desc': 'Engine oil 15W-40 CI-4, 7.5 L bucket', 'hsn': '2710', 'qty': 2, 'unit': 'bucket', 'rate': 2150.00, 'gst_pct': 18},
    {'desc': 'MP3 grease 1 kg', 'hsn': '3403', 'qty': 4, 'unit': 'kg', 'rate': 210.00, 'gst_pct': 18}], round_off=False)
cash_adv = 5000.00
prev = 212450.00
paid = 300000.00
pre = r2(fuel_amt - disc + lube_tot['invoice_total'] + cash_adv + prev - paid)
final = float(int(pre + 0.5))
examples.append(example(
    'Transporter monthly credit statement with lubes and driver cash advance (Nashik)', 'scale.small', 'state.MH',
    {'seller': 'DODO retail outlet, Nashik–Mumbai highway', 'customer': 'Shree Logistics (GSTIN 27xxxxx)', 'billing_period': '1–30 Nov 2026', 'document_regime': 'Statement of account (fuel, non-GST) + GST tax invoice no. LUB/26-27/0412 for lubes'},
    [{'desc': 'HSD — MH12AB1234, 6 slips', 'volume_litres': 1820.50, 'rate_per_litre': rate, 'amount': r2(1820.50 * rate)},
     {'desc': 'HSD — MH15CD5678, 5 slips', 'volume_litres': 1640.25, 'rate_per_litre': rate, 'amount': r2(1640.25 * rate)},
     {'desc': 'HSD — MH15EF9012, 4 slips', 'volume_litres': 1389.65, 'rate_per_litre': rate, 'amount': r2(1389.65 * rate)},
     {'desc': 'Volume discount ₹0.40/L on 4,850.40 L', 'amount': -disc},
     {'desc': 'Lube GST invoice LUB/26-27/0412', 'detail': lube_lines, 'amount': lube_tot['invoice_total']},
     {'desc': 'Cash advance to driver (slip 7781, MH15CD5678)', 'amount': cash_adv},
     {'desc': 'Previous balance b/f', 'amount': prev},
     {'desc': 'Payment received (NEFT 05-Nov)', 'amount': -paid}],
    {'fuel_litres': fuel_l, 'fuel_value_non_gst': fuel_amt, 'volume_discount': -disc, 'lube_invoice': lube_tot, 'cash_advance': cash_adv,
     'previous_balance': prev, 'payments': -paid, 'pre_round': pre, 'round_off': r2(final - pre), 'net_due': final},
    'Single RSP assumed for the month (illustrative). GST only on the lube invoice (taxable 5,140; CGST 462.60; SGST 462.60). Fuel discount has no GST effect. Overdue interest, if any, goes on a debit note.'))

# 3 LPG domestic refill + new connection, Karnataka
l3, t3 = invoice([
    {'desc': 'Domestic LPG refill 14.2 kg (RSP ₹855.50 incl. 5%)', 'hsn': '271119', 'qty': 1, 'amount': 814.76, 'rate': 814.76, 'gst_pct': 5},
    {'desc': 'DGCC blue book (₹59 incl. GST)', 'qty': 1, 'rate': 50.00, 'gst_pct': 18},
    {'desc': 'Installation & safety demonstration (₹118 incl.)', 'hsn': '9987', 'qty': 1, 'rate': 100.00, 'gst_pct': 18},
    {'desc': 'Suraksha hose 1.5 m (MRP ₹190 incl.)', 'hsn': '4009', 'qty': 1, 'rate': 161.02, 'gst_pct': 18}],
    extra_nontax=[{'desc': 'Cylinder security deposit (SV) — 14.2 kg', 'amount': 2200.00}, {'desc': 'Pressure regulator deposit', 'amount': 250.00}])
examples.append(example(
    'New domestic LPG connection with first refill (Bengaluru distributor)', 'scale.small', 'state.KA',
    {'seller': 'Bharatgas distributor, Bengaluru (GSTIN 29xxxxx)', 'lpg_consumer_no': 'new — SV no. issued', 'customer': 'household (B2C)', 'document_regime': 'Cash memo + SV; GST tax invoice for 18% items'},
    l3, t3,
    'Deposits outside GST (refundable). 5% refill: 814.76 × 2.5% = 20.37 each; 18% items 311.02 × 9% = 27.99 each. All charge values are illustrative — verify current OMC deposit and charge schedule. Subsidy (if eligible) credited to bank later, not netted.'))

# 4 commercial LPG B2B Delhi
l4, t4 = invoice([{'desc': 'Commercial LPG 19 kg refill (RSP ₹1,762.00 incl. 18%)', 'hsn': '271119', 'qty': 6, 'unit': 'cylinder', 'rate': 1493.22, 'gst_pct': 18}],
                 extra_nontax=[{'desc': 'Security deposit for 2 additional 19 kg cylinders (illustrative ₹2,600 each — verify)', 'amount': 5200.00}])
examples.append(example(
    'Commercial LPG to a restaurant, B2B tax invoice (Delhi)', 'scale.small', 'state.DL',
    {'seller': 'Indane distributor, South Delhi (GSTIN 07xxxxx)', 'customer': 'restaurant (GSTIN 07xxxxx)', 'invoice_no': 'CL/26-27/1189', 'document_regime': 'GST tax invoice'},
    l4, t4,
    'Taxable per cylinder = 1,762 / 1.18 = 1,493.22. Restaurant at 5% without ITC cannot use this ITC; a hotel restaurant on 18% with ITC can. Commercial RSP revised on the 1st of each month.'))

# 5 bulk HSD Gujarat
kl = 12.0
basic = 56000.00
excise = 17800.00
v_basic = r2(kl * basic)
v_exc = r2(kl * excise)
assess = r2(v_basic + v_exc)
vat = r2(assess * 0.149)
cess = r2(assess * 0.04)
tot5 = r2(assess + vat + cess)
dl, dt = invoice([{'desc': 'Doorstep delivery / bowser service', 'hsn': '9967', 'qty': 12000, 'unit': 'litre', 'rate': 1.50, 'gst_pct': 18}])
examples.append(example(
    'Bulk HSD to a factory (OMC direct consumer) + separate delivery service invoice (Vadodara)', 'scale.enterprise_listed', 'state.GJ',
    {'seller': 'OMC terminal, Vadodara', 'customer': 'Chemical plant (GSTIN 24xxxxx)', 'tank_lorry_no': 'GJ06xx', 'qty_kl_ambient': 12.042, 'vcf': 0.99651, 'density_15c': 832.4, 'document_regime': 'VAT invoice (fuel) + GST tax invoice (delivery)'},
    [{'desc': 'HSD basic price', 'qty_kl_15c': kl, 'rate_per_kl': basic, 'amount': v_basic},
     {'desc': 'Central excise (illustrative ₹17,800/KL — verify)', 'qty_kl_15c': kl, 'rate_per_kl': excise, 'amount': v_exc},
     {'desc': 'Gujarat VAT 14.9% on (basic + excise)', 'amount': vat},
     {'desc': 'Gujarat cess 4% (basis verify)', 'amount': cess},
     {'desc': 'Delivery service invoice (separate)', 'detail': dl, 'totals': dt}],
    {'assessable_value': assess, 'vat': vat, 'cess': cess, 'fuel_invoice_total': tot5, 'delivery_invoice_total': dt['invoice_total'],
     'tds_194Q_note': 'Buyer (turnover > ₹10 cr) deducts 0.1% on cumulative purchases from this seller above ₹50 L in the FY (it_1961 194Q; it_2025 393(1) Table — verify sl. no.); no TCS.'},
    '12.042 KL ambient × VCF 0.99651 ≈ 12.000 KL @15°C. Fuel invoice has no GST; no e-way bill needed for HSD. Prices, VAT basis and cess illustrative — verify.'))

# 6 PNG domestic Mumbai
prev_r, curr_r = 1245.300, 1268.800
scm = r2(curr_r - prev_r)
gas_amt = r2(scm * 48.00)
vat_inside = r2(gas_amt - gas_amt / 1.03)
emi_l, emi_t = invoice([{'desc': 'Connection charge EMI (instalment 6 of 10)', 'hsn': '9969', 'qty': 1, 'rate': 100.00, 'gst_pct': 18}], round_off=False)
pre6 = r2(gas_amt + emi_t['invoice_total'])
examples.append(example(
    'Domestic PNG bimonthly bill (Mumbai CGD)', 'scale.enterprise_listed', 'state.MH',
    {'seller': 'CGD company, Mumbai', 'png_bp_no': '5000xxxxxx', 'bill_cycle': '14 Oct – 13 Dec 2026', 'document_regime': 'Utility bill (gas: VAT-inclusive, non-GST) + GST section'},
    [{'desc': 'Gas consumption', 'meter_prev': prev_r, 'meter_curr': curr_r, 'consumption_scm': scm, 'rate_per_scm': 48.00, 'amount': gas_amt, 'note': f'VAT 3% inclusive ≈ ₹{vat_inside} (rate verify)'},
     {'desc': 'Connection EMI', 'detail': emi_l, 'totals': emi_t}],
    {'gas_value_non_gst': gas_amt, 'gst_section_total': emi_t['invoice_total'], 'pre_round': pre6, 'round_off': r2(float(int(pre6 + 0.5)) - pre6), 'bill_total': float(int(pre6 + 0.5)), 'late_payment_charge_if_after_due_date': 'per tariff (verify)'},
    'Tariff illustrative. Gas value outside GST; only the EMI/service component carries 18% GST.'))

# 7 CNG auto-rickshaw Delhi (nano customer, small station)
cng_kg = 4.62
cng_rate = 76.09
examples.append(example(
    'CNG fill for an auto-rickshaw (Delhi)', 'scale.medium', 'state.DL',
    {'seller': 'CNG station (CGD-owned)', 'document_regime': 'Dispenser slip', 'payment_mode': 'UPI'},
    [{'desc': 'CNG', 'cng_kg': cng_kg, 'rate_per_kg': cng_rate, 'amount': r2(cng_kg * cng_rate), 'gst_pct': 0}],
    {'amount': r2(cng_kg * cng_rate), 'gst': 0},
    'Natural gas outside GST; VAT included in price (rate verify). Rate illustrative.'))

edge_cases = [
    'Pump receipt shows lube and fuel on one slip with a single "GST" figure computed on the whole total — wrong: GST applies only to the lube portion.',
    'Preset-by-amount sale: volume × rate differs from amount by up to half a paisa-litre; do not flag as arithmetic error within tolerance.',
    'Same outlet sells E20 petrol and premium petrol on different nozzles — both are motor spirit, outside GST, different RSPs.',
    'Transporter statement includes cash advances to drivers; expense classifiers must split cash from fuel (cash is not a supply; watch 269ST/40A(3)).',
    'Fleet-card sale: dealer slip and OMC fleet-card statement both exist for the same fill — de-duplicate on transaction ID.',
    'Domestic 14.2 kg cylinder used in a restaurant/dhaba billed at 5% — illegal diversion; a commercial establishment\'s purchase ledger showing domestic refills is a red flag.',
    'LPG subsidy credited to bank is not a discount on the cash memo; GST stays on full RSP.',
    'LPG deposits (SV) are not income/taxable; forfeited deposit on lost cylinder becomes taxable consideration.',
    'Commercial LPG bought by a 5% no-ITC restaurant: ITC not claimable even though invoice shows 18% GST.',
    'Aggregate turnover for GST registration, composition eligibility and e-invoice (AATO) includes non-GST fuel turnover — a pump with ₹30 cr fuel sales and ₹20 L lubes must e-invoice B2B lube sales (verify AATO interpretation).',
    'Common ITC (rent, canopy repair, dispensers, security services) must be partly reversed because fuel sales are exempt supplies for Rule 42/43.',
    'Bulk HSD moving without e-way bill is legal (non-GST good) but state VAT transit/declaration documents may still be checked.',
    'Bulk/industrial HSD price can exceed retail RSP; industries buying from retail pumps in cans to save cost face PESO/district restrictions.',
    'Kerosene: PDS (5%) vs non-PDS (18%) — same HSN 2710 19 10; many states have stopped PDS kerosene altogether.',
    'PNG domestic tariffs are often quoted VAT-inclusive; industrial contracts quote ex-VAT in ₹/MMBTU — do not mix bases when comparing.',
    'Take-or-pay / minimum offtake charges under gas contracts: GST applicability disputed; capture separately from gas value.',
    'ATF invoices: into-plane and throughput charges are GST lines inside an otherwise non-GST invoice; airlines claim ITC only on those lines.',
    'Tank-lorry shortage and temperature correction create small credit/debit notes outside GST for MS/HSD but inside GST for lubes/LDO.',
    'Credit card surcharge on fuel (levied by acquiring bank/network, often ~1% + GST, reversed by fuel-surcharge-waiver cards) appears on the cardholder\'s bank statement, not on the pump bill — verify current practice.',
    'Handwritten udhaar parchi at rural pumps often records only litres; value is computed at month-end at the rate on the date of drawal — rate changes mid-month need date-wise pricing.',
]

related_verticals = ['vert.road_transport_gta', 'vert.automobile_dealership_service', 'vert.agri_inputs', 'vert.utilities_electricity_water_telecom', 'vert.equipment_rental_hire',
                     'vert.air_freight_cargo', 'vert.chemicals_plastics_packaging', 'vert.food_beverage_restaurants', 'vert.government_supply_b2g', 'vert.kirana_general_retail']

sources = [
    'Section 9(2) CGST Act — deferred levy on petroleum crude, HSD, motor spirit, natural gas, ATF',
    'CBIC GST rate notifications (GST 2.0, effective 22 Sep 2025) — LPG domestic/NDEC 5%, other LPG 18%, PDS kerosene 5%, lubricants 18%',
    'Annexure to Rule 138(14) CGST Rules — e-way bill exemptions (non-GST fuels, domestic LPG, PDS kerosene)',
    'PPAC (Petroleum Planning & Analysis Cell) price build-up of petrol/diesel and state VAT table',
    'OMC websites (IOCL, BPCL, HPCL) — RSP, LPG refill price, deposits, connection charges, delivery charge slabs',
    'MoPNG / PMUY guidelines — targeted LPG subsidy and refill caps',
    'LPG (Regulation of Supply and Distribution) Order, 2000; Motor Spirit and HSD (Prevention of Malpractices) Order, 2005',
    'Petroleum Rules, 2002; Gas Cylinders Rules, 2016 (PESO)',
    'Legal Metrology (General) Rules, 2011 — dispenser tolerance, 5 L measure, LPG weight tolerance',
    'PNGRB regulations — CGD authorisation, tariffs',
    'State VAT Acts and notifications for petroleum products (each state)',
    'Income-tax Act 2025 sections 393/394 tables — mapping of 194Q, 194C, 194I and confirmation of no fuel TCS',
    'OMC Marketing Discipline Guidelines (dealer obligations, free amenities)',
]

data = {
    'id': 'vert.petroleum_fuel_gas',
    'name': 'Petroleum, fuel and gas (pumps, lubricants, LPG, CNG/PNG, bulk fuels, ATF, kerosene)',
    'sector': 'mixed',
    'summary': 'Billing for petrol pumps, fleet/transporter credit, lubricants, LPG distribution (domestic 5%, commercial 18%), auto LPG, CNG stations, piped natural gas, bulk diesel and industrial fuels, ATF and PDS kerosene. The defining feature is the split regime: petrol, diesel, ATF, natural gas (CNG/PNG/LNG) and crude are outside GST (central excise + state VAT embedded in price), while lubricants, LPG, kerosene, LDO/FO and all ancillary services are GST supplies — often on the same counter, receipt or statement.',
    'subsegments': subsegments,
    'typical_roles': ['role.manufacturer', 'role.dealer', 'role.franchisee', 'role.distributor', 'role.super_stockist', 'role.retailer', 'role.institutional_supplier', 'role.service_provider', 'role.transporter', 'role.importer', 'role.rental_provider', 'role.commission_agent'],
    'typical_channels': ['chan.walk_in_counter', 'chan.b2c_retail', 'chan.b2b_credit', 'chan.b2b_cash', 'chan.door_to_door', 'chan.tele_order', 'chan.institutional', 'chan.dealer_network', 'chan.b2g_tender', 'chan.subscription', 'chan.d2c_website'],
    'hsn_sac': hsn,
    'billing_models': ['bm.volume_based', 'bm.weight_based', 'bm.metered_usage', 'bm.tariff_slab', 'bm.mrp_based', 'bm.per_piece', 'bm.running_account', 'bm.contract_rate', 'bm.commission', 'bm.prepaid_recharge'],
    'header_fields': header_fields,
    'line_item_fields': line_item_fields,
    'charge_elements': ch,
    'uses_universal_charges': uses_universal,
    'computation_order': computation_order,
    'documents': documents,
    'taxes': taxes,
    'compliance': compliance,
    'scale_variations': scale_variations,
    'role_variations': role_variations,
    'state_variations': state_variations,
    'regional_terms': regional_terms,
    'detection_signals': detection_signals,
    'validation_rules': validation_rules,
    'example_invoices': examples,
    'edge_cases': edge_cases,
    'related_verticals': related_verticals,
    'sources_to_verify': sources,
}

if __name__ == '__main__':
    write_vertical(V, data)
