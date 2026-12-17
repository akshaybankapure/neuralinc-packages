"""Writes modules/_registry.json: the list of every shared ID modules may reference.

Edit the lists here, then run:  python3 tools/make_registry.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def block(lines):
    out = {}
    for line in lines.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        key, _, label = line.partition("|")
        out[key.strip()] = label.strip()
    return out

R = {}

R["kinds"] = block("""
kind.base_value|Price of the goods/service itself
kind.charge|Additional charge added to value
kind.discount|Reduction offered by seller
kind.deduction|Reduction claimed by buyer / quality / shortage cut
kind.tax|Tax levied on the supply
kind.tax_withholding|TDS/TCS — withheld or collected, not part of value
kind.reimbursement|Pure-agent / at-actuals recovery
kind.adjustment|Round-off, rate difference, previous balance, set-off
kind.advance|Advance received/adjusted
kind.payment|Payment received / mode
kind.deposit|Refundable deposit
kind.informational|Printed for information, no money effect
""")

R["calc_methods"] = block("""
calc.flat|Fixed amount
calc.per_unit|Rate x quantity in the line's unit
calc.per_piece|Rate x pieces
calc.per_weight|Rate x weight (g/kg/qtl/MT)
calc.per_volume|Rate x volume (L/KL/cft/cum)
calc.per_area|Rate x area (sqft/sqm)
calc.per_length|Rate x length (m/ft/running ft)
calc.per_time|Rate x time (hour/day/shift/month)
calc.per_distance|Rate x km
calc.per_trip|Rate per trip/vehicle
calc.per_container|Rate per container/TEU
calc.chargeable_weight|Max(actual, volumetric) weight x rate
calc.percent_of_base|% of goods/service value
calc.percent_of_line|% of the line amount
calc.percent_of_subtotal|% of invoice subtotal
calc.percent_of_metal_value|% of metal value (jewellery)
calc.percent_of_freight|% of freight (fuel surcharge, FOV)
calc.slab|Rate depends on slab the whole quantity falls in
calc.tiered|Each tier charged at its own rate (electricity)
calc.minimum_charge|Max(computed, minimum)
calc.back_calculated_from_mrp|Value = MRP / (1 + rate) less margins
calc.metered|Reading difference x tariff
calc.actuals|At actual cost incurred
calc.formula|Vertical-specific formula given in formula field
calc.manual|Entered by hand, no rule
""")

R["billing_models"] = block("""
bm.per_piece|Priced per piece/unit
bm.weight_based|Priced by weight
bm.volume_based|Priced by volume
bm.area_based|Priced by area
bm.length_based|Priced by length
bm.time_based|Priced by time (hourly/daily/monthly hire)
bm.metered_usage|Meter reading x tariff
bm.subscription|Recurring plan
bm.milestone|Billed on milestones
bm.running_account|RA bills against measured work
bm.cost_plus|Cost plus markup
bm.commission|% commission on value (arhat, brokerage)
bm.margin_scheme|GST on margin (used goods, second-hand)
bm.auction|Auction-discovered price
bm.contract_rate|Rate contract / annual price agreement
bm.mrp_based|Priced back from MRP with trade margins
bm.package|Bundled package price
bm.per_trip|Per trip / per vehicle
bm.per_km|Per kilometre
bm.tariff_slab|Regulated slab tariff
bm.chargeable_weight|Freight on chargeable weight
bm.percentage_of_value|Fee as % of value (insurance, FOV)
bm.retainer|Fixed periodic retainer
bm.per_head|Per person / per cover
bm.per_room_night|Per room per night
bm.job_work_conversion|Conversion charge on principal's material
bm.lease_rental|Rent / lease
bm.consignment_sale|Sale on behalf of consignor
bm.approval_sale|Goods on approval, billed on acceptance
bm.barter_exchange|Exchange of goods (old gold, buyback)
bm.emi_instalment|Instalment billing
bm.prepaid_recharge|Prepaid balance / recharge
bm.free_of_cost|Supply without consideration
""")

R["scales"] = block("""
scale.nano|Informal / unregistered or composition; one person or family; usually < ₹40 L turnover; kacha bills, khata
scale.micro|Udyam micro: investment ≤ ₹2.5 cr, turnover ≤ ₹10 cr
scale.small|Udyam small: investment ≤ ₹25 cr, turnover ≤ ₹100 cr
scale.medium|Udyam medium: investment ≤ ₹125 cr, turnover ≤ ₹500 cr
scale.large|Turnover > ₹500 cr, unlisted or group company
scale.enterprise_listed|Listed company / MNC subsidiary with SAP/Oracle-grade billing
scale.government|Government department / PSU / local body
""")

R["footprints"] = block("""
footprint.single_counter|One counter / thela / home-based
footprint.single_shop|One shop or office
footprint.multi_outlet_city|Several outlets in one city
footprint.regional_multi_city|Several cities in one state/region
footprint.multi_state|Registrations in several states
footprint.national|Pan-India
footprint.multinational|India + overseas entities
footprint.online_only|No physical store
""")

R["constitutions"] = block("""
const.individual|Individual (unregistered business / professional)
const.proprietorship|Sole proprietorship
const.huf|Hindu Undivided Family
const.partnership|Partnership firm
const.llp|Limited Liability Partnership
const.opc|One Person Company
const.private_ltd|Private limited company
const.public_ltd_unlisted|Public limited, unlisted
const.public_ltd_listed|Public limited, listed
const.section8|Section 8 (not-for-profit) company
const.trust|Trust
const.society|Registered society
const.cooperative|Co-operative society
const.aop_boi|Association of persons / body of individuals
const.govt_dept|Government department
const.psu|Public sector undertaking
const.local_authority|Local authority / municipal body
const.foreign_company|Foreign company / branch / liaison office
""")

R["gst_registration_types"] = block("""
gstreg.regular|Regular (normal) taxpayer
gstreg.composition_goods|Composition — manufacturer/trader (1%)
gstreg.composition_restaurant|Composition — restaurant (5%)
gstreg.composition_services|Composition — services 10(2A) (6%)
gstreg.unregistered|Unregistered (below threshold or exempt-only)
gstreg.casual|Casual taxable person (exhibitions, fairs)
gstreg.nrtp|Non-resident taxable person
gstreg.isd|Input Service Distributor
gstreg.tds_deductor|GST TDS deductor (sec 51)
gstreg.tcs_eco|E-commerce operator collecting TCS (sec 52)
gstreg.oidar|OIDAR service provider from outside India
gstreg.uin|UIN holder (embassy, UN body)
gstreg.sez_unit|SEZ unit
gstreg.sez_developer|SEZ developer
gstreg.temporary_id|Temporary ID (one-time RCM / enforcement)
""")

R["roles"] = block("""
role.manufacturer|Manufacturer / producer
role.contract_manufacturer|Manufactures for a brand owner (loan licence / third-party)
role.job_worker|Processes principal's goods for conversion charges
role.principal|Sends goods for job work
role.brand_owner|Owns brand, outsources production
role.importer|Imports goods/services
role.exporter|Exports (manufacturer exporter)
role.merchant_exporter|Buys and exports
role.c_and_f_agent|Carrying & forwarding agent (company's depot)
role.super_stockist|Super stockist (above distributors)
role.distributor|Distributor / stockist
role.sub_distributor|Sub-distributor / sub-stockist
role.wholesaler|Wholesaler / trader (bulk, open market)
role.dealer|Authorised dealer (brand)
role.sub_dealer|Sub-dealer / retailer of dealer
role.retailer|Retailer / shopkeeper
role.franchisee|Franchisee
role.franchisor|Franchisor
role.commission_agent|Commission agent / arhatiya / kachha arhtiya
role.broker|Broker / dalal (does not take title)
role.consignment_agent|Sells consignor's goods on consignment
role.trader_stockist|Positional trader holding stock
role.service_provider|Service provider
role.contractor|Contractor (works / supply)
role.sub_contractor|Sub-contractor
role.ecommerce_seller|Sells through marketplace
role.ecommerce_operator|Runs marketplace / platform (ECO)
role.aggregator|Aggregator (cabs, food, services)
role.transporter|Transporter / GTA / fleet owner
role.freight_forwarder|Freight forwarder / NVOCC / consolidator
role.customs_broker|Customs broker / CHA
role.pure_agent|Incurs expenses on behalf of client (Rule 33)
role.repairer|Repair / service centre
role.rental_provider|Rents equipment / vehicles / goods
role.landlord|Rents immovable property
role.institutional_supplier|Supplies institutions (hospitals, hotels, canteens)
role.govt_supplier|Supplies government (tender / GeM)
role.d2c_brand|Direct-to-consumer brand
role.cooperative_society|Co-operative buying/selling for members
role.farmer_producer|Farmer / FPO selling own produce
role.auctioneer|Conducts auctions
""")

R["channels"] = block("""
chan.walk_in_counter|Walk-in counter sale
chan.b2b_credit|B2B on credit (udhaar, dhara)
chan.b2b_cash|B2B cash-and-carry
chan.b2c_retail|B2C retail
chan.b2g_tender|Government tender
chan.gem_portal|Government e-Marketplace (GeM)
chan.marketplace|Online marketplace
chan.quick_commerce|Quick-commerce dark store
chan.d2c_website|Own website / app
chan.social_commerce|WhatsApp / Instagram / social selling
chan.van_sales|Van sales / route sales
chan.door_to_door|Door-to-door / pheriwala
chan.tele_order|Phone / WhatsApp order
chan.export|Export
chan.import|Import
chan.consignment|Consignment / stock transfer to agent
chan.approval_sale|Goods on approval (jangad)
chan.auction|Auction / mandi bidding
chan.institutional|Institutional / bulk buyers
chan.modern_trade|Modern trade (supermarket chains)
chan.general_trade|General trade (kirana network)
chan.horeca|Hotels, restaurants, caterers
chan.csd_canteen|Canteen Stores Department / CPC
chan.dealer_network|Dealer network
chan.subscription|Subscription / standing order
chan.exhibition_fair|Exhibition / fair / mela
chan.branch_transfer|Branch / stock transfer (distinct persons)
""")

R["customer_types"] = block("""
cust.b2b_registered|Registered business (GSTIN)
cust.b2b_unregistered|Unregistered business
cust.b2c_consumer|Consumer
cust.composition_dealer|Composition dealer (cannot take ITC)
cust.sez|SEZ unit/developer (zero-rated)
cust.export_overseas|Overseas buyer (export)
cust.deemed_export|Deemed export (EOU, advance authorisation)
cust.govt|Government / PSU (GST TDS may apply)
cust.uin_embassy|Embassy / UN (UIN, refund)
cust.ecommerce_operator|E-commerce operator
cust.related_party|Related party (valuation rules)
cust.distinct_person|Own branch in another state (distinct person)
cust.agriculturist|Agriculturist / farmer
cust.tourist_foreign|Foreign tourist (refund scheme)
""")

R["documents"] = block("""
doc.tax_invoice|Tax invoice (Rule 46)
doc.bill_of_supply|Bill of supply (exempt / composition, Rule 49)
doc.invoice_cum_bill_of_supply|Invoice-cum-bill of supply (taxable + exempt to unregistered)
doc.export_invoice|Export invoice (with/without payment of IGST, LUT)
doc.sez_invoice|Supply to SEZ invoice
doc.proforma_invoice|Proforma invoice
doc.quotation|Quotation / estimate offer
doc.estimate_kacha_bill|Kacha bill / rough estimate / chitthi
doc.cash_memo|Cash memo
doc.pos_receipt|POS / thermal receipt
doc.purchase_order|Purchase order
doc.sales_order|Sales order / order confirmation
doc.work_order|Work order
doc.delivery_challan|Delivery challan (Rule 55)
doc.job_work_challan|Job work challan (sec 143)
doc.approval_memo|Approval memo / jangad
doc.goods_receipt_note|Goods receipt note / inward
doc.e_way_bill|E-way bill (EWB-01)
doc.e_invoice_irn|E-invoice IRN + signed QR
doc.lorry_receipt|Lorry receipt / GR / bilty
doc.consignment_note|Consignment note (GTA)
doc.airway_bill_master|Master airway bill (MAWB)
doc.airway_bill_house|House airway bill (HAWB)
doc.bill_of_lading_master|Master bill of lading (MBL)
doc.bill_of_lading_house|House bill of lading (HBL)
doc.sea_waybill|Sea waybill
doc.railway_receipt|Railway receipt (RR)
doc.courier_docket|Courier docket / AWB (domestic express)
doc.packing_list|Packing list
doc.commercial_invoice|Commercial invoice (export/import)
doc.certificate_of_origin|Certificate of origin
doc.shipping_bill|Shipping bill (export customs)
doc.bill_of_entry|Bill of entry (import customs)
doc.delivery_order|Delivery order (shipping line/airline)
doc.credit_note|Credit note (sec 34)
doc.debit_note|Debit note (sec 34)
doc.receipt_voucher|Receipt voucher (advance)
doc.refund_voucher|Refund voucher
doc.payment_voucher|Payment voucher (RCM)
doc.self_invoice_rcm|Self-invoice for RCM from unregistered
doc.isd_invoice|ISD invoice
doc.weighbridge_slip|Weighbridge / kanta slip
doc.gate_pass|Gate pass
doc.hallmark_certificate|Hallmark / HUID record
doc.grading_certificate|Gem / diamond grading certificate
doc.mandi_sale_bill|Mandi sale bill (J-form / 6R / agreement of sale)
doc.mandi_purchase_form|Mandi purchase form (I-form / form 9R)
doc.sauda_patrak|Sauda patrak / contract note
doc.running_account_bill|Running account (RA) bill
doc.measurement_book|Measurement book / sheet
doc.rent_invoice|Rent invoice
doc.utility_bill|Utility bill (electricity, water, gas, telecom)
doc.hotel_folio|Hotel folio
doc.restaurant_bill|Restaurant bill / KOT
doc.freight_bill|Freight bill (transporter)
doc.statement_of_account|Statement of account / ledger extract
doc.ledger_khata|Khata / bahi entry
doc.hundi|Hundi / credit instrument
doc.warranty_card|Warranty card
doc.job_card|Job card / repair order
doc.service_invoice|Service invoice
doc.insurance_claim_invoice|Insurance claim / surveyor-approved invoice
doc.transit_pass|Transit pass (forest / mineral / excise)
doc.royalty_pass|Mining royalty pass / e-TP
doc.purchase_bill_urd|Purchase bill from unregistered person (old gold, farmer)
doc.stock_transfer_challan|Stock transfer challan (same GSTIN)
doc.branch_transfer_invoice|Branch transfer invoice (distinct persons)
doc.ticket_itinerary|Ticket / itinerary
doc.marketplace_settlement|Marketplace settlement / payout report
doc.tds_certificate|TDS certificate (Form 16A / new form)
doc.tcs_certificate|TCS certificate (Form 27D / new form)
doc.dispatch_advice|Dispatch advice / ASN
doc.test_certificate|Mill test certificate / COA / inspection certificate
doc.letter_of_credit|Letter of credit
doc.ebrc|Electronic bank realisation certificate
doc.prescription|Prescription (pharmacy)
doc.form_21_vehicle|Sale certificate Form 21 (vehicle)
doc.insurance_policy|Insurance policy / cover note
doc.excise_permit|Excise permit / pass (liquor)
doc.gem_contract|GeM contract / supply order
doc.cash_receipt|Money receipt / payment receipt
doc.loading_slip|Loading / dispatch slip
doc.pod|Proof of delivery
doc.cargo_arrival_notice|Cargo arrival notice
doc.cargo_manifest|Import / export general manifest (IGM / EGM)
doc.consolidated_e_way_bill|Consolidated e-way bill (EWB-02)
doc.firc|Foreign inward remittance certificate (FIRC / FIRA)
doc.kot|Kitchen order ticket (KOT / BOT)
doc.lut|Letter of undertaking (LUT) — Form GST RFD-11
doc.mate_receipt|Mate's receipt
doc.phytosanitary_certificate|Phytosanitary / health / quality certificate (export-import)
doc.trip_sheet|Trip sheet / log sheet
""")

R["units"] = block("""
unit.piece|Piece / number (NOS, PCS)
unit.pair|Pair (PRS)
unit.set|Set (SET)
unit.dozen|Dozen (DOZ)
unit.gross|Gross = 144 (GRS)
unit.great_gross|Great gross = 1728 (GGK)
unit.box|Box (BOX)
unit.carton|Carton (CTN)
unit.case|Case / peti
unit.pack|Pack / packet (PAC)
unit.bag|Bag (BAG) — cement 50 kg, sugar 50/100 kg
unit.katta|Katta / bori / gunny sack
unit.bale|Bale (BAL) — cotton 170 kg lint
unit.bundle|Bundle (BDL)
unit.bunch|Bunch (BUN)
unit.coil|Coil
unit.roll|Roll (ROL)
unit.sheet|Sheet
unit.ream|Ream (500 sheets)
unit.drum|Drum (DRM)
unit.can|Can (CAN)
unit.tin_dabba|Tin / dabba / kanastar (15 kg / 15 L)
unit.bottle|Bottle (BTL)
unit.tube|Tube (TUB)
unit.tablet|Tablets (TBS)
unit.strip|Strip (pharma)
unit.vial|Vial / ampoule
unit.milligram|Milligram
unit.gram|Gram (GMS)
unit.kilogram|Kilogram (KGS)
unit.quintal|Quintal = 100 kg (QTL)
unit.metric_ton|Metric tonne = 1000 kg (MTS)
unit.ton_long|Tonne (TON)
unit.tola|Tola = 11.6638 g (bullion 'tola' bar 11.66 g)
unit.masha|Masha = 0.972 g (12 masha = 1 tola)
unit.ratti|Ratti = 0.1215 g (8 ratti = 1 masha; gem 'ratti' ~0.91 ct)
unit.carat|Carat = 0.2 g (gems)
unit.cent_diamond|Cent = 0.01 ct
unit.karat|Karat (purity, 24 = pure)
unit.fineness|Fineness per mille (916, 750)
unit.maund|Maund / man = 40 seer ≈ 37.32 kg (varies regionally: 20 kg in some mandis)
unit.seer|Seer ≈ 0.933 kg
unit.pao|Pao / paav = ¼ seer ≈ 250 g in shops
unit.chhatak|Chhatak = 1/16 seer ≈ 58 g
unit.candy|Candy (cotton) = 355.6 kg
unit.millilitre|Millilitre (MLT)
unit.litre|Litre (LTR)
unit.kilolitre|Kilolitre (KLR)
unit.cubic_cm|Cubic centimetre (CCM)
unit.cubic_metre|Cubic metre (CBM)
unit.cubic_foot|Cubic foot (cft)
unit.brass|Brass = 100 cft (sand, aggregate, Maharashtra/Karnataka)
unit.hoppus_cft|Hoppus cubic foot (round timber)
unit.millimetre|Millimetre
unit.centimetre|Centimetre (CMS)
unit.metre|Metre (MTR)
unit.kilometre|Kilometre (KME)
unit.inch|Inch
unit.foot|Foot
unit.running_foot|Running foot (rft)
unit.running_metre|Running metre (rmt)
unit.yard|Yard (YDS)
unit.gaj|Gaj (yard / sq yard colloquially)
unit.than|Than (cloth piece, 20–40 m)
unit.taka|Taka (Surat grey fabric roll ~100–120 m)
unit.sq_foot|Square foot (SQF)
unit.sq_metre|Square metre (SQM)
unit.sq_yard|Square yard (SQY)
unit.acre|Acre
unit.hectare|Hectare
unit.bigha|Bigha (varies by state)
unit.biswa|Biswa (1/20 bigha)
unit.guntha|Guntha = 1089 sqft (MH, KA, GJ)
unit.cent_land|Cent = 435.6 sqft (South India)
unit.ground|Ground = 2400 sqft (Chennai)
unit.kanal|Kanal (Punjab, HP, J&K) = 5445 sqft
unit.marla|Marla = 272.25 sqft
unit.hour|Hour
unit.shift|Shift (8/12 h)
unit.day|Day
unit.week|Week
unit.month|Month
unit.year|Year
unit.trip|Trip
unit.truckload|Truck load (by tonnage class)
unit.container_20|20 ft container
unit.container_40|40 ft container / 40 HC
unit.teu|TEU
unit.pallet|Pallet
unit.kwh|Kilowatt-hour (unit of electricity)
unit.kw|Kilowatt
unit.kva|kVA
unit.scm|Standard cubic metre (gas)
unit.mmbtu|MMBtu
unit.room_night|Room night
unit.cover|Cover / plate / head
unit.person|Person / pax
unit.thousand|Thousand (bricks per 1000) (THD)
unit.lakh|Lakh = 100,000
unit.unit_generic|Unit (UNT)
unit.others|Others (OTH)
unit.ten_gross|Ten gross (1440)
unit.buckle|Buckles
unit.billion_units|Billion of units
unit.panseri|Panseri (5 seer)
unit.barrel|Barrel (oil, 42 US gal)
unit.us_gallon|US gallon
unit.gross_yard|Gross yards
unit.decimal_land|Decimal / dismil (land)
unit.ankanam|Ankanam
unit.killa|Killa (acre, Punjab/Haryana)
unit.biswansi|Biswansi (1/20 biswa)
unit.katha|Katha / kattha
unit.chatak_land|Chatak / chhatak (land, Bengal)
unit.dhur|Dhur (Bihar)
unit.lessa|Lessa (Assam)
unit.minute|Minute
unit.mwh|Megawatt-hour
unit.kvah|Kilovolt-ampere-hour
""")

R["universal_charges"] = block("""
chg.base_price|Base price / rate x qty
chg.mrp|MRP (informational, inclusive of taxes)
chg.trade_discount|Trade discount (on invoice)
chg.cash_discount|Cash discount (CD) for prompt payment
chg.quantity_discount|Quantity / volume discount
chg.scheme_discount|Scheme discount (trade promotion)
chg.special_discount|Special / additional discount
chg.festive_offer_discount|Festive / seasonal offer
chg.coupon_discount|Coupon / promo code
chg.loyalty_redemption|Loyalty points redeemed
chg.free_goods|Free goods / bonus qty (scheme)
chg.rate_difference|Rate difference (price drop protection / RD claim)
chg.turnover_discount|Turnover / year-end rebate
chg.freight_outward|Freight / cartage charged to buyer
chg.freight_inward|Freight on purchases
chg.packing_forwarding|Packing & forwarding (P&F)
chg.packing_material|Packing material / bardana / crate
chg.insurance_transit|Transit insurance
chg.loading|Loading charges (chadhai)
chg.unloading|Unloading charges (utrai)
chg.hamali_labour|Hamali / palledari / labour
chg.handling|Handling charges
chg.delivery_charge|Delivery / door delivery charge
chg.installation|Installation charges
chg.commissioning|Commissioning / testing at site
chg.service_charge|Service charge (restaurant / facility)
chg.convenience_fee|Convenience fee (online payment / booking)
chg.platform_fee|Platform fee
chg.cod_fee|Cash-on-delivery fee
chg.surcharge|Surcharge (generic)
chg.fuel_surcharge|Fuel surcharge
chg.toll|Toll / FASTag recovery
chg.late_payment_interest|Interest on delayed payment (byaj)
chg.bank_charges|Bank charges / cheque return charges
chg.card_surcharge|Card / MDR surcharge
chg.round_off|Round off
chg.advance_adjusted|Advance adjusted
chg.previous_balance|Previous balance / opening due (baaki)
chg.credit_note_adjusted|Credit note adjusted
chg.reimbursement_pure_agent|Reimbursement as pure agent (at actuals)
chg.deposit_refundable|Refundable deposit (crate, cylinder, drum, security)
chg.empty_return_credit|Credit for returned empties / bags / crates
chg.exchange_buyback|Exchange / buyback value
chg.extended_warranty|Extended warranty
chg.amc|Annual maintenance contract
chg.sample_free|Free sample (no consideration)
chg.damage_deduction|Damage / breakage deduction
chg.shortage_deduction|Shortage deduction
chg.quality_deduction|Quality / moisture / impurity deduction
chg.demurrage|Demurrage
chg.detention|Detention / halting
chg.documentation_fee|Documentation fee
chg.tips_gratuity|Tips / gratuity (voluntary)
chg.gift_wrapping|Gift wrapping
chg.carry_bag|Carry bag
chg.stamp_duty|Stamp duty recovery
chg.registration_fee|Registration fee
chg.brokerage_commission|Brokerage / commission / dalali
chg.weighment|Weighment / kanta / tulai charges
chg.testing_inspection|Testing / inspection / lab charges
chg.certification_fee|Certification fee
chg.retention_money|Retention money withheld
chg.security_deposit_deduction|Security deposit deducted from bill
chg.liquidated_damages|Liquidated damages / penalty
chg.emi_processing_fee|EMI / finance processing fee
chg.dharmada_charity|Dharmada / gaushala / charity deduction
chg.cgst|CGST
chg.sgst|SGST
chg.utgst|UTGST
chg.igst|IGST
chg.compensation_cess_legacy|GST compensation cess (abolished 1 Feb 2026; historic bills)
chg.tcs_income_tax|TCS collected (income-tax)
chg.tds_income_tax|TDS deducted by buyer (memo)
chg.gst_tds|GST TDS 2% (sec 51) memo
chg.gst_tcs|GST TCS by ECO (sec 52)
chg.tax_inclusive_adjustment|Back-calculation for tax-inclusive price
chg.payment_received|Payment received / amount paid
chg.sales_return_adjusted|Sales return / goods returned adjusted
chg.voucher_redemption|Gift voucher / prepaid instrument redemption
chg.cancellation_fee|Cancellation / no-show charges
chg.price_escalation|Price escalation / price variation
chg.savings_display|'You saved' / MRP savings line
chg.octroi_lbt_legacy|Octroi / LBT / entry tax (pre-GST historic)
chg.pre_gst_tax_legacy|VAT / CST / excise / service tax (pre-GST historic)
chg.kerala_flood_cess_legacy|Kerala flood cess (historic, 2019–2021)
""")

R["taxes"] = block("""
tax.gst.cgst|Central GST
tax.gst.sgst|State GST
tax.gst.utgst|Union territory GST
tax.gst.igst|Integrated GST
tax.gst.compensation_cess|Compensation cess (abolished 1 Feb 2026)
tax.gst.rcm|GST under reverse charge
tax.gst.tds_sec51|GST TDS (sec 51)
tax.gst.tcs_sec52|GST TCS by e-commerce operator (sec 52)
tax.it.tds|Income-tax TDS (194-series / sec 393)
tax.it.tcs|Income-tax TCS (206C / sec 394)
tax.customs.bcd|Basic customs duty
tax.customs.sws|Social welfare surcharge (10% of BCD)
tax.customs.aidc|Agriculture infrastructure & development cess
tax.customs.igst_import|IGST on imports
tax.customs.anti_dumping|Anti-dumping duty
tax.customs.safeguard|Safeguard duty
tax.customs.cvd|Countervailing duty
tax.customs.export_duty|Export duty
tax.excise.central_petroleum|Central excise on petroleum
tax.excise.central_tobacco|Central excise on tobacco (from 1 Feb 2026)
tax.excise.state_liquor|State excise on liquor
tax.vat.state_petroleum|State VAT / sales tax on petroleum
tax.vat.state_liquor|State VAT on liquor
tax.cess.health_security_pan_masala|Health Security se National Security Cess (pan masala)
tax.cess.bocw|Building & other construction workers cess (1%)
tax.state.electricity_duty|Electricity duty
tax.state.stamp_duty|Stamp duty
tax.state.registration_fee|Property registration fee
tax.state.mandi_fee|APMC market fee / mandi shulk
tax.state.rural_development_fee|Rural development fee / cess (e.g. Punjab)
tax.state.road_tax|Motor vehicle road tax
tax.state.professional_tax|Professional tax
tax.state.entertainment_local|Local entertainment tax (panchayat / municipal)
tax.state.green_tax|Green tax / environment cess
tax.state.tourism_levy|Tourism / pilgrim / eco fee
tax.state.water_cess|Water cess / tax
tax.local.property_tax|Property tax
tax.local.trade_licence|Trade licence fee
tax.mining.royalty|Mining royalty
tax.mining.dmf|District mineral foundation contribution
tax.mining.nmet|National mineral exploration trust contribution
tax.forest.transit_fee|Forest transit pass fee
tax.foreign.vat|Foreign VAT / GST / sales tax
""")

R["verticals"] = block("""
vert.jewellery_bullion|Jewellery, bullion, gems
vert.textiles_apparel|Textiles, yarn, fabric, garments, sarees
vert.footwear_leather|Footwear and leather goods
vert.furniture_home_furnishing|Furniture, mattresses, home furnishing
vert.stationery_books_toys_gifts|Stationery, books, toys, gifts
vert.cosmetics_personal_care|Cosmetics and personal care
vert.optical_watches_accessories|Optical, watches, fashion accessories
vert.fmcg_distribution|FMCG distribution (super stockist → retailer)
vert.kirana_general_retail|Kirana and general retail / supermarkets
vert.consumer_electronics_mobile|Consumer electronics, appliances, mobiles
vert.ecommerce_marketplace_seller|E-commerce marketplace sellers
vert.pharma_medical_distribution|Pharma, medical devices, ayurveda distribution & retail
vert.healthcare_hospitals_diagnostics|Hospitals, clinics, diagnostics
vert.cement_building_materials|Cement, sand, aggregate, bricks, blocks, RMC
vert.steel_metals_scrap|Steel, non-ferrous metals, scrap
vert.hardware_paints_sanitary_tiles_plywood|Hardware, paints, sanitaryware, tiles, plywood, electricals
vert.construction_contracting_real_estate|Construction, works contracts, real estate
vert.mining_coal_minerals|Mining, coal, minerals
vert.timber_forest_produce|Timber and forest produce
vert.solar_renewable_energy|Solar and renewable energy
vert.chemicals_plastics_packaging|Chemicals, plastics, polymers, packaging
vert.manufacturing_job_work|Manufacturing and job work
vert.industrial_machinery_spares|Industrial machinery, tools, spares
vert.equipment_rental_hire|Equipment / vehicle rental and hire
vert.printing_publishing|Printing, packaging print, publishing
vert.automobile_dealership_service|Automobile dealership, workshop, spares, tyres, used vehicles
vert.petroleum_fuel_gas|Petrol pumps, lubricants, LPG, CNG, PNG
vert.road_transport_gta|Road transport / GTA / fleet
vert.courier_express_parcel|Courier, express, parcel
vert.air_freight_cargo|Air freight and cargo
vert.ocean_shipping_freight_forwarding|Ocean shipping, freight forwarding, customs broking
vert.rail_freight_multimodal|Rail freight and multimodal
vert.warehousing_cold_storage_3pl|Warehousing, cold storage, 3PL
vert.packers_movers|Packers and movers
vert.import_export_trade|Import / export trade (overlay)
vert.agri_mandi_apmc|Agri mandi / APMC trade (grains, F&V, flowers)
vert.agri_inputs|Fertilisers, seeds, pesticides, farm machinery
vert.agro_processing|Rice, flour, dal, oil mills, ginning, sugar
vert.dairy_poultry_fisheries_meat|Dairy, poultry, fisheries, meat
vert.food_beverage_restaurants|Restaurants, cloud kitchens, catering, bakery, sweets
vert.hotels_hospitality|Hotels, homestays, banquets
vert.liquor_alcobev|Liquor / alcoholic beverages
vert.tobacco_pan_masala|Tobacco, bidi, pan masala
vert.professional_services|CA, legal, consultancy, architects, engineers
vert.it_software_saas|IT, software, SaaS, digital services
vert.manpower_security_facility|Manpower, security, facility management
vert.rent_leasing_property|Rent, leasing, property, RWA maintenance
vert.education_training|Schools, coaching, training
vert.advertising_media_events|Advertising, media, events
vert.salon_wellness_fitness|Salons, spas, gyms, wellness
vert.repair_maintenance_amc|Repair, maintenance, AMC
vert.financial_services_nbfc|NBFC, gold loan, chit funds, insurance/stock broking
vert.utilities_electricity_water_telecom|Electricity, water, gas, telecom, DTH
vert.travel_tourism_ticketing|Travel agents, tour operators, ticketing
vert.government_supply_b2g|Government supply and contracts (overlay)
""")

R["states"] = block("""
state.JK|Jammu and Kashmir (UT) — GST 01
state.HP|Himachal Pradesh — GST 02
state.PB|Punjab — GST 03
state.CH|Chandigarh (UT) — GST 04
state.UK|Uttarakhand — GST 05
state.HR|Haryana — GST 06
state.DL|Delhi (NCT) — GST 07
state.RJ|Rajasthan — GST 08
state.UP|Uttar Pradesh — GST 09
state.BR|Bihar — GST 10
state.SK|Sikkim — GST 11
state.AR|Arunachal Pradesh — GST 12
state.NL|Nagaland — GST 13
state.MN|Manipur — GST 14
state.MZ|Mizoram — GST 15
state.TR|Tripura — GST 16
state.ML|Meghalaya — GST 17
state.AS|Assam — GST 18
state.WB|West Bengal — GST 19
state.JH|Jharkhand — GST 20
state.OD|Odisha — GST 21
state.CG|Chhattisgarh — GST 22
state.MP|Madhya Pradesh — GST 23
state.GJ|Gujarat — GST 24
state.DH|Dadra and Nagar Haveli and Daman and Diu (UT) — GST 26 (25 legacy Daman & Diu)
state.MH|Maharashtra — GST 27
state.KA|Karnataka — GST 29
state.GA|Goa — GST 30
state.LD|Lakshadweep (UT) — GST 31
state.KL|Kerala — GST 32
state.TN|Tamil Nadu — GST 33
state.PY|Puducherry (UT) — GST 34
state.AN|Andaman and Nicobar Islands (UT) — GST 35
state.TS|Telangana — GST 36
state.AP|Andhra Pradesh — GST 37
state.LA|Ladakh (UT) — GST 38
state.OT|Other Territory — GST 97
state.FX|Foreign / outside India — GST 96
""")

R["languages"] = block("""
en|English
hi|Hindi
gu|Gujarati
mr|Marathi
pa|Punjabi
bn|Bengali
ta|Tamil
te|Telugu
kn|Kannada
ml|Malayalam
or|Odia
as|Assamese
ur|Urdu
mwr|Marwari
sd|Sindhi
kok|Konkani
""")

out = {
    "module": "registry",
    "version": "1.0.0",
    "as_of": "2026-12-16",
    "note": "Every shared ID. Modules may reference only these IDs or IDs they define. Vertical-specific IDs nest under the vertical (chg.<vertical>.<name>).",
    **R,
}
path = ROOT / "modules" / "_registry.json"
path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(path, sum(len(v) for v in R.values()), "ids")
