import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[4] / "tools/generators/gen/tex"))
from tex_lib import *
from decimal import Decimal as D, ROUND_HALF_UP
from tex_part1 import HSN, HEADER, LINE, V
from tex_part2 import CHARGES

def r2(x): return float(D(str(x)).quantize(D('0.01'), ROUND_HALF_UP))
def r0(x): return float(D(str(x)).quantize(D('1'), ROUND_HALF_UP))

# ---------------- example 1: Surat finished fabric trader -> Kolkata (IGST) ----------------
takas = [108.5, 110.0, 106.0, 112.5, 109.0, 104.0]
m1 = round(sum(takas), 2); a1 = r2(m1 * 72.50); a2 = r2(120 * 315)
sub = r2(a1 + a2); kas = r2(sub * 0.03); afterk = r2(sub - kas); pack = 300.0
tv = r2(afterk + pack); igst = r2(tv * 0.05); tot = r2(tv + igst); ro = r2(r0(tot) - tot)
EX1 = {
 'title': 'Surat finished-fabric wholesaler to Kolkata Burrabazar trader (taka-wise, kasar, dhara, IGST 5%)',
 'scale': 'scale.small', 'state': 'state.GJ',
 'header': {'seller': 'Shop 2045, Millennium Textile Market, Ring Road, Surat (GSTIN 24XXXXX1234X1Z5)', 'buyer': 'Burrabazar, Kolkata (GSTIN 19XXXXX5678X1Z2)', 'invoice_no': 'MT/25-26/1187', 'invoice_date': '2026-11-14', 'place_of_supply': '19-West Bengal', 'broker': 'Haste: Shree Ambika Agency (dalali 1% payable by seller, not on bill)', 'dhara_days': 60, 'due_date': '2027-01-13', 'interest_after_due': '24% p.a.', 'transport': 'Surat-Kolkata road transport', 'lr_no': 'SK/88213', 'bales': 2, 'eway_bill': 'required (inter-state, > Rs 50,000)', 'jurisdiction': 'Subject to Surat jurisdiction', 'terms': 'No claim after cutting; complaints within 7 days; GR only with prior approval'},
 'lines': [
   {'quality': '60 GSM Georgette Digital Print 44"', 'hsn': '5407', 'taka_no': 'T-101 to T-106', 'meter_list': takas, 'total_metres': m1, 'rate_per_m': 72.50, 'amount': a1, 'gst_pct': 5},
   {'quality': 'Chiffon saree 6.3 m with blouse piece, catalogue "Mehfil" D.1001-1008', 'hsn': '5407', 'pieces': 120, 'rate_per_pc': 315.00, 'amount': a2, 'gst_pct': 5, 'note': 'Unstitched saree = fabric, 5% irrespective of price'},
 ],
 'totals': {'subtotal': sub, 'less_kasar_3pct': kas, 'after_kasar': afterk, 'bale_packing_2_x_150': pack, 'taxable_value': tv, 'igst_5pct': igst, 'total_before_round_off': tot, 'round_off': ro, 'invoice_total': r0(tot)},
 'notes': 'Kasar is printed on the bill (known at time of supply) so it reduces taxable value. Packing follows principal at 5%. Dalali 1% (Rs ' + str(r2(tv*0.01)) + ') goes on the broker\'s own 18% invoice to the seller. Interest after 60 days via debit note with 5% GST.'
}

# ---------------- example 2: Tiruppur hosiery manufacturer -> Bengaluru distributor ----------------
v1 = r2(50 * 960); b1 = r2(40 * 1140); s2 = r2(v1 + b1); td = r2(s2 * 0.05); tv2 = r2(s2 - td)
pp_v = r2(960 * 0.95 / 12); pp_b = r2(1140 * 0.95 / 12); ig2 = r2(tv2 * 0.05); tot2 = r2(tv2 + ig2)
EX2 = {
 'title': 'Tiruppur knit innerwear manufacturer to Bengaluru distributor (per dozen, size sets, IGST 5%, e-invoice)',
 'scale': 'scale.medium', 'state': 'state.TN',
 'header': {'seller': 'Knitwear manufacturer, Tiruppur (AATO > Rs 5 cr, e-invoice)', 'buyer': 'Distributor, Chickpet, Bengaluru (GSTIN 29...)', 'invoice_no': 'TPR/2526/04412', 'invoice_date': '2026-10-03', 'place_of_supply': '29-Karnataka', 'irn': 'present with QR', 'eway_bill': 'required', 'freight': 'to pay', 'credit_days': 45, 'hsn_digits': 6},
 'lines': [
   {'item': 'Men RN vest 100% cotton, sizes 75/80/85/90 cm ratio 1-2-2-1 (6 pcs/set)', 'hsn': '610910', 'dozens': 50, 'pieces': 600, 'sets': 100, 'rate_per_dozen': 960.00, 'amount': v1, 'per_piece_after_discount': pp_v, 'gst_pct': 5},
   {'item': 'Men brief, sizes 80/85/90/95 ratio 1-1-1-1', 'hsn': '610711', 'dozens': 40, 'pieces': 480, 'rate_per_dozen': 1140.00, 'amount': b1, 'per_piece_after_discount': pp_b, 'gst_pct': 5},
 ],
 'totals': {'subtotal': s2, 'trade_discount_5pct': td, 'taxable_value': tv2, 'igst_5pct': ig2, 'invoice_total': tot2, 'round_off': 0.0},
 'notes': 'Per-piece value (rate/12 after discount) far below Rs 2,500 → 5%. If the distributor\'s turnover > Rs 10 cr and yearly purchases from this seller > Rs 50 L, distributor deducts TDS 0.1% (194Q / 393) at payment. Seller is a micro/small manufacturer: 45-day payment rule applies to the buyer.'
}

# ---------------- example 3: Delhi retail showroom POS (B2C, tax-inclusive, 5/18 split) ----------------
def incl_line(name, hsn, mrp, disc_pct, apparel=True):
    sp = r2(mrp * (1 - disc_pct / 100))
    if not apparel:
        rate = 5
    else:
        rate = 5 if sp / 1.05 <= 2500 else 18
    taxable = r2(sp / (1 + rate / 100)); gst = r2(sp - taxable)
    return {'item': name, 'hsn': hsn, 'qty': 1, 'mrp': mrp, 'discount_pct': disc_pct, 'selling_price_incl_gst': sp, 'gst_pct': rate, 'taxable_value': taxable, 'cgst': r2(gst / 2), 'sgst': r2(gst - r2(gst / 2))}
L3 = [incl_line('Men blazer poly-viscose', '620333', 4999, 50), incl_line('Women cotton kurta', '620442', 1899, 30),
      incl_line('Banarasi silk saree (unstitched)', '500720', 6500, 0, apparel=False), incl_line('Men wool overcoat', '620111', 7999, 20)]
t3_tax5 = r2(sum(l['taxable_value'] for l in L3 if l['gst_pct'] == 5)); t3_tax18 = r2(sum(l['taxable_value'] for l in L3 if l['gst_pct'] == 18))
t3_c = r2(sum(l['cgst'] for l in L3)); t3_s = r2(sum(l['sgst'] for l in L3)); t3_tot = r2(sum(l['selling_price_incl_gst'] for l in L3))
EX3 = {
 'title': 'Delhi (Karol Bagh) multi-brand apparel showroom POS bill - MRP less discount, per-piece slab test',
 'scale': 'scale.small', 'state': 'state.DL',
 'header': {'doc': 'tax invoice (B2C) printed from POS (Tally/Busy/retail POS)', 'invoice_no': 'KB/26/009871', 'invoice_date': '2026-10-20', 'customer': 'walk-in (name/mobile optional)', 'payment': 'UPI'},
 'lines': L3,
 'totals': {'taxable_value_5pct': t3_tax5, 'taxable_value_18pct': t3_tax18, 'cgst_total': t3_c, 'sgst_total': t3_s, 'invoice_total': t3_tot, 'round_off': r2(r0(t3_tot) - t3_tot), 'payable': r0(t3_tot)},
 'notes': 'Blazer MRP 4,999 at 50% off = 2,499.50 incl. → taxable at 5% = 2,380.48 <= 2,500 → 5% (would be 18% without discount). Saree is fabric → 5% despite price. Overcoat taxable > 2,500 → 18%. Free alteration offered = part of supply.'
}

# ---------------- example 4: nano village tailor kacha parchi ----------------
L4 = [{'item': 'Blouse silai (customer cloth) with astar', 'qty': 2, 'rate': 350, 'amount': 700}, {'item': 'Fall-pico', 'qty': 2, 'rate': 60, 'amount': 120},
      {'item': 'Salwar suit silai', 'qty': 1, 'rate': 550, 'amount': 550}, {'item': 'Lining cloth (astar) 1.5 m', 'qty': 1.5, 'rate': 80, 'amount': 120}]
t4 = sum(l['amount'] for l in L4)
EX4 = {
 'title': 'Village/kasba ladies tailor, handwritten parchi (unregistered, no GST)',
 'scale': 'scale.nano', 'state': 'state.UP',
 'header': {'doc': 'kacha parchi / naap slip from a carbon book', 'printed_as': '"Sharma Ladies Tailor" rubber stamp, slip no. 412, naap book page 37', 'customer': 'name + mobile', 'order_date': '2026-11-02', 'delivery_date': '2026-11-09 (Saturday shaam)', 'gstin': 'none'},
 'lines': L4,
 'totals': {'total': t4, 'advance_received': 500, 'balance_due_on_delivery': t4 - 500},
 'notes': 'No GSTIN, no HSN, no tax. Measurements written on same slip. Detect as doc.estimate_kacha_bill; do not compute GST. Turnover well below Rs 20 L services threshold.'
}

# ---------------- example 5: Surat processing house job work (intra-state) ----------------
grey = 5000.0; fin = 4620.0; shr = r2((grey - fin) / grey * 100)
p1 = r2(grey * 14.50); fold = r2(fin * 0.40); scr = r2(6 * 1200); tv5 = r2(p1 + fold + scr); c5 = r2(tv5 * 0.025); tot5 = r2(tv5 + 2 * c5)
EX5 = {
 'title': 'Surat (Pandesara/Sachin) dyeing-printing mill job work bill to finished-fabric trader',
 'scale': 'scale.medium', 'state': 'state.GJ',
 'header': {'seller': 'Processing house, Pandesara GIDC, Surat', 'buyer': 'Finished-fabric trader, Ring Road, Surat (principal)', 'invoice_no': 'PDP/JW/2526/3381', 'invoice_date': '2026-09-29', 'job_work_challan_ref': 'principal challan JW-219 dt 2026-09-12 (50 takas grey)', 'place_of_supply': '24-Gujarat', 'credit_days': 30},
 'lines': [
   {'process': 'Rotary printing 4 colours on 60 GSM georgette (rate on grey metres)', 'sac': '9988', 'grey_metres': grey, 'finished_metres': fin, 'shrinkage_pct': shr, 'rate_per_m': 14.50, 'amount': p1, 'gst_pct': 5},
   {'process': 'Folding & packing', 'sac': '9988', 'finished_metres': fin, 'rate_per_m': 0.40, 'amount': fold, 'gst_pct': 5},
   {'process': 'Rotary screens new design (6 nos)', 'sac': '9988', 'qty': 6, 'rate': 1200, 'amount': scr, 'gst_pct': 5},
 ],
 'totals': {'taxable_value': tv5, 'cgst_2_5': c5, 'sgst_2_5': c5, 'total_before_round_off': tot5, 'round_off': r2(r0(tot5) - tot5), 'invoice_total': r0(tot5)},
 'notes': 'Principal deducts TDS 194C (2% if processor is a company/firm; it_2025 sec 393) on Rs ' + str(tv5) + '. Shrinkage 7.6% within agreed 8%; no claim. Principal reports goods sent/received in ITC-04.'
}

# ---------------- example 6: Coimbatore spinning mill -> Bhiwandi weaver, yarn per kg ----------------
bags = 120; kgbag = 45.36; kg = r2(bags * kgbag); y = r2(kg * 285); ig6 = r2(y * 0.05); tot6 = r2(y + ig6)
EX6 = {
 'title': 'Coimbatore spinning mill to Bhiwandi powerloom weaver - cotton yarn per kg, IGST, e-invoice',
 'scale': 'scale.large', 'state': 'state.TN',
 'header': {'seller': 'Spinning mill, Coimbatore (listed group company)', 'buyer': 'Powerloom unit, Bhiwandi (GSTIN 27...)', 'invoice_no': 'CBE/YN/26/18820', 'invoice_date': '2026-12-01', 'place_of_supply': '27-Maharashtra', 'irn': 'yes', 'eway_bill': 'yes', 'freight': 'FOR destination (included in rate)', 'agent': 'yarn agent, Bhiwandi (0.5% commission billed separately to mill)'},
 'lines': [{'item': '40s Ne combed cotton hosiery/weaving yarn, 24 cones x 1.89 kg per bag', 'hsn': '520524', 'bags': bags, 'cones': bags * 24, 'net_weight_kg': kg, 'rate_per_kg': 285.00, 'amount': y, 'gst_pct': 5}],
 'totals': {'taxable_value': y, 'igst_5pct': ig6, 'total_before_round_off': tot6, 'round_off': r2(r0(tot6) - tot6), 'invoice_total': r0(tot6)},
 'notes': 'Net weight = bags × 45.36 kg (100 lb standard bag). Buyer may deduct 194Q TDS 0.1% on purchases above Rs 50 L in the year. Weaver\'s output (grey fabric 5%) - no inverted duty after GST 2.0.'
}

data = {
 'id': 'vert.textiles_apparel',
 'name': 'Textiles, yarn, fabric, processing and apparel',
 'sector': 'mixed',
 'summary': 'Whole textile chain: fibre (raw cotton, PSF/VSF) → yarn (count/denier, per kg) → grey fabric (taka/than, per metre; powerloom/handloom) → processing job work (dyeing, printing, embroidery, per metre/per 1,000 stitches, shrinkage) → finished fabric, sarees, dress material (per piece/metre) → readymade garments and hosiery (size sets, per dozen, MRP) → retail, tailoring and uniforms. Wholesale billing is dominated by market conventions: taka meter lists, kasar/bataav discounts, dhara credit days with 18-24% interest, dalali brokers, goods return and rate difference credit notes, "subject to Surat jurisdiction" clauses. GST 2.0 (22 Sep 2025): fibre/yarn/fabric 5%, apparel and made-ups 5% up to Rs 2,500 per piece transaction value else 18%, textile job work 5%.',
 'subsegments': [
  {'id': 'vert.textiles_apparel.fibre_cotton', 'name': 'Raw cotton, ginning, fibre trading (PSF/VSF)', 'notes': 'Ginning/pressing detail in vert.agro_processing.', 'billing_specifics': ['Raw cotton per candy (355.6 kg) or quintal; bales of ~170 kg', 'RCM on raw cotton from agriculturist', 'Brokerage 0.5-1% by cotton brokers', 'Fibre per kg, ex-plant, freight extra']},
  {'id': 'vert.textiles_apparel.yarn_spinning', 'name': 'Spinning mills and yarn traders', 'notes': 'Coimbatore, Tiruppur, Rajapalayam, Ludhiana, Bhilwara, Silvassa/Surat (POY/DTY), Panipat (recycled).', 'billing_specifics': ['Per kg on net weight after cone + bag tare', 'Count (Ne) / denier / filament printed in description', 'Bags 45.36 kg or 50 kg; cones 1.5-2.5 kg', 'Agent commission separate', 'Hank yarn per bundle for handloom', 'E-invoice for large mills; 6-digit HSN']},
  {'id': 'vert.textiles_apparel.grey_weaving', 'name': 'Powerloom / grey fabric weavers and grey traders', 'notes': 'Surat, Bhiwandi, Malegaon, Ichalkaranji, Erode, Panipat, Burhanpur, Siricilla.', 'billing_specifics': ['Per metre on taka meter list; taka ~100-120 m', 'Job weaving per pick per metre on principal yarn', 'Grey "kora" fabric traded via dalals with dhara 30-90 days', 'Width (panna), reed/pick in quality name']},
  {'id': 'vert.textiles_apparel.handloom', 'name': 'Handloom and handicraft textiles', 'notes': 'Banarasi, Kanchipuram, Pochampally, Sambalpuri, Chanderi, Maheshwari, Paithani, Tant, Muga, Pashmina, Kullu.', 'billing_specifics': ['Per saree/shawl with silk mark / handloom mark reference', 'Cooperative societies and state emporia bills', 'Weaver often unregistered; master weaver / gaddidar invoices', 'Khadi via KVIC outlets exempt (verify)']},
  {'id': 'vert.textiles_apparel.processing_job_work', 'name': 'Processing houses (dyeing, printing, finishing)', 'notes': 'Surat Pandesara/Sachin/Palsana, Ahmedabad Narol, Pali, Balotra, Jetpur, Tiruppur, Ichalkaranji, Bhilwara.', 'billing_specifics': ['Per metre on grey or finished metres', 'Shrinkage reconciliation', 'Screen/design charges', 'Folding & packing per metre', 'Job work challan reference, ITC-04 by principal', 'TDS 194C']},
  {'id': 'vert.textiles_apparel.embroidery_embellishment', 'name': 'Embroidery, hand-work, stone/hot-fix', 'notes': 'Surat (Sachin, Varachha), Delhi, Lucknow chikan, Kolkata zari, Bareilly zari-zardozi, Kashmir.', 'billing_specifics': ['Per 1,000 stitches × pieces', 'Per piece hand-work', 'Unregistered karigars on kacha slips']},
  {'id': 'vert.textiles_apparel.finished_fabric_saree_trade', 'name': 'Finished fabric, saree and dress-material wholesale', 'notes': 'Surat Ring Road, Mumbai Mangaldas/Kalbadevi, Kolkata Burrabazar, Delhi Chandni Chowk, Bengaluru Chickpet, Ahmedabad.', 'billing_specifics': ['Catalogue sets (e.g. 8 designs × 1 pc)', 'Per piece sarees/sets, per metre fabric', 'Kasar/bataav, dhara, interest, dalali, GR', 'Subject to <city> jurisdiction']},
  {'id': 'vert.textiles_apparel.readymade_garments', 'name': 'Readymade garment manufacturers and wholesalers', 'notes': 'Delhi Gandhi Nagar, Tank Road, Mumbai Ulhasnagar, Kolkata Metiabruz/Harisava, Indore, Jaipur, Ahmedabad, Bengaluru, Ludhiana.', 'billing_specifics': ['Size sets and ratios', 'MRP printed on tags; rate vs MRP margin', 'Per piece slab test 5% vs 18%', 'Oversize premium']},
  {'id': 'vert.textiles_apparel.hosiery_knitwear', 'name': 'Hosiery, innerwear and knitwear', 'notes': 'Tiruppur, Ludhiana, Kolkata, Delhi.', 'billing_specifics': ['Per dozen rate; per-piece for threshold', 'Size ratio boxes', 'CMT/knitting job work chains', 'Export: RoDTEP/RoSCTL (verify)']},
  {'id': 'vert.textiles_apparel.home_textiles_madeups', 'name': 'Home textiles and made-ups', 'notes': 'Panipat, Karur, Solapur, Erode, Kannur. Curtains/fitting with furnishing in vert.furniture_home_furnishing.', 'billing_specifics': ['Per piece/per set (bedsheet + 2 pillow covers)', 'Per kg (towels at mills)', 'Ch 63 per-piece slab (verify)']},
  {'id': 'vert.textiles_apparel.tailoring_boutique', 'name': 'Tailors, boutiques, alteration shops', 'notes': 'Every town.', 'billing_specifics': ['Per item stitching rate card', 'Advance at order, balance at delivery', 'Naap (measurement) slip doubles as bill', 'Mostly unregistered']},
  {'id': 'vert.textiles_apparel.uniforms_institutional', 'name': 'School / corporate / govt uniform suppliers', 'notes': 'Tender and school-tied supply.', 'billing_specifics': ['Per set (shirt+trouser/skirt+tie)', 'Logo embroidery per piece', 'GeM / tender terms, GST TDS 2% by govt', 'Size-wise quantity schedules']},
  {'id': 'vert.textiles_apparel.apparel_retail', 'name': 'Apparel retail (single shop to national chains)', 'notes': 'POS tax-inclusive billing.', 'billing_specifics': ['MRP less discount; back-calculate taxable', 'Per-piece slab per line', 'Exchange vouchers / credit notes', 'Loyalty points']},
 ],
 'typical_roles': ['role.manufacturer', 'role.job_worker', 'role.principal', 'role.wholesaler', 'role.trader_stockist', 'role.distributor', 'role.retailer', 'role.broker', 'role.commission_agent', 'role.brand_owner', 'role.exporter', 'role.ecommerce_seller', 'role.institutional_supplier', 'role.service_provider', 'role.cooperative_society'],
 'typical_channels': ['chan.b2b_credit', 'chan.b2b_cash', 'chan.walk_in_counter', 'chan.b2c_retail', 'chan.general_trade', 'chan.modern_trade', 'chan.marketplace', 'chan.social_commerce', 'chan.export', 'chan.approval_sale', 'chan.consignment', 'chan.b2g_tender', 'chan.gem_portal', 'chan.exhibition_fair', 'chan.institutional', 'chan.d2c_website'],
 'hsn_sac': HSN,
 'billing_models': ['bm.length_based', 'bm.weight_based', 'bm.per_piece', 'bm.mrp_based', 'bm.job_work_conversion', 'bm.commission', 'bm.approval_sale', 'bm.consignment_sale', 'bm.running_account', 'bm.contract_rate'],
 'header_fields': HEADER,
 'line_item_fields': LINE,
 'charge_elements': CHARGES,
 'uses_universal_charges': ['chg.trade_discount', 'chg.cash_discount', 'chg.quantity_discount', 'chg.scheme_discount', 'chg.festive_offer_discount', 'chg.free_goods', 'chg.rate_difference', 'chg.freight_outward', 'chg.freight_inward', 'chg.packing_forwarding', 'chg.packing_material', 'chg.insurance_transit', 'chg.hamali_labour', 'chg.loading', 'chg.late_payment_interest', 'chg.brokerage_commission', 'chg.round_off', 'chg.advance_adjusted', 'chg.previous_balance', 'chg.credit_note_adjusted', 'chg.damage_deduction', 'chg.shortage_deduction', 'chg.quality_deduction', 'chg.sample_free', 'chg.carry_bag', 'chg.gift_wrapping', 'chg.loyalty_redemption', 'chg.coupon_discount', 'chg.dharmada_charity', 'chg.cgst', 'chg.sgst', 'chg.igst', 'chg.tds_income_tax', 'chg.gst_tds', 'chg.gst_tcs', 'chg.platform_fee', 'chg.cod_fee', 'chg.tax_inclusive_adjustment'],
 'computation_order': [
  {'step': 1, 'name': 'Quantity', 'formula': 'metres = sum(taka_metres) | net_kg = gross_kg − tare | pieces = dozens×12 or sets×sum(ratio)', 'output': 'billable_qty'},
  {'step': 2, 'name': 'Line gross', 'formula': 'billable_qty × rate', 'output': 'line_gross'},
  {'step': 3, 'name': 'Line discounts', 'formula': 'line_gross − line trade/scheme/markdown discount', 'output': 'line_net'},
  {'step': 4, 'name': 'Invoice-level on-bill discounts (kasar / bataav / special)', 'formula': 'subtotal × pct; allocate pro-rata to lines', 'output': 'line_after_invoice_discount'},
  {'step': 5, 'name': 'Incidental charges (packing, folding, booking, screens)', 'formula': 'add; allocate pro-rata by value across rate groups', 'output': 'line_taxable'},
  {'step': 6, 'name': 'Apparel slab test', 'formula': 'per_piece = line_taxable / pieces (for tax-inclusive retail: try sp/1.05); <= 2500 → 5% else 18% (ch 61/62/63 only)', 'output': 'gst_rate_per_line'},
  {'step': 7, 'name': 'GST', 'formula': 'intra: CGST = SGST = taxable × rate/2; inter / SEZ: IGST = taxable × rate (paise rounding)', 'output': 'tax_amounts'},
  {'step': 8, 'name': 'Round off', 'formula': 'invoice_total = round(taxable + tax) to rupee', 'output': 'invoice_total'},
  {'step': 9, 'name': 'Due date and interest', 'formula': 'due = date + dhara_days; interest = overdue × rate_pa × days/365 → debit note with GST', 'output': 'interest_debit_note'},
  {'step': 10, 'name': 'Post-supply adjustments', 'formula': 'GR / RD / claims / dhara discount via credit notes (sec 34 / 15(3)(b)); dalali on broker invoice; TDS 194Q/194C at payment', 'output': 'net_receivable'},
 ],
 'documents': [
  {'doc': 'doc.tax_invoice', 'when': 'every taxable sale or job work bill by a registered person', 'mandatory': True},
  {'doc': 'doc.bill_of_supply', 'when': 'composition dealer (1%) or exempt khadi supply', 'mandatory': True},
  {'doc': 'doc.estimate_kacha_bill', 'when': 'unregistered tailors/karigars, cash wholesale "estimate", parallel kacha bills', 'mandatory': False},
  {'doc': 'doc.cash_memo', 'when': 'small retail shops', 'mandatory': False},
  {'doc': 'doc.pos_receipt', 'when': 'chain retail', 'mandatory': False},
  {'doc': 'doc.delivery_challan', 'when': 'goods on approval, to processor before invoice, sale-or-return', 'mandatory': True},
  {'doc': 'doc.job_work_challan', 'when': 'principal sends grey/yarn/cut panels to processor/karigar (sec 143)', 'mandatory': True},
  {'doc': 'doc.approval_memo', 'when': 'sarees/bridal wear on approval (jangad)', 'mandatory': False},
  {'doc': 'doc.e_way_bill', 'when': 'consignment > Rs 50,000 inter-state (state limits intra-state); inter-state job-work movement and handicraft goods by unregistered irrespective of value (verify)', 'mandatory': True},
  {'doc': 'doc.e_invoice_irn', 'when': 'AATO > Rs 5 cr for B2B', 'mandatory': True},
  {'doc': 'doc.lorry_receipt', 'when': 'bales booked through transport', 'mandatory': False},
  {'doc': 'doc.packing_list', 'when': 'bale-wise taka/meter or size-wise piece list', 'mandatory': False},
  {'doc': 'doc.credit_note', 'when': 'goods return, rate difference, claims, kasar/dhara discount after supply', 'mandatory': False},
  {'doc': 'doc.debit_note', 'when': 'interest after dhara, upward rate revision', 'mandatory': False},
  {'doc': 'doc.self_invoice_rcm', 'when': 'raw cotton / silk yarn bought under RCM', 'mandatory': True},
  {'doc': 'doc.purchase_order', 'when': 'brands/distributors/uniform tenders', 'mandatory': False},
  {'doc': 'doc.statement_of_account', 'when': 'monthly party ledger in wholesale', 'mandatory': False},
  {'doc': 'doc.ledger_khata', 'when': 'bahi-khata running account with dhara', 'mandatory': False},
  {'doc': 'doc.hundi', 'when': 'traditional credit/financing in Marwari/Gujarati cloth trade (declining)', 'mandatory': False},
  {'doc': 'doc.receipt_voucher', 'when': 'advance/bayana against orders', 'mandatory': False},
  {'doc': 'doc.export_invoice', 'when': 'garment/home-textile exports', 'mandatory': True},
  {'doc': 'doc.shipping_bill', 'when': 'exports', 'mandatory': True},
  {'doc': 'doc.marketplace_settlement', 'when': 'online apparel sellers', 'mandatory': False},
  {'doc': 'doc.test_certificate', 'when': 'yarn/fabric test reports, uniform tender specs', 'mandatory': False},
  {'doc': 'doc.gem_contract', 'when': 'govt uniform/blanket purchases on GeM', 'mandatory': False},
 ],
 'taxes': [
  {'tax': 'tax.gst.cgst', 'when': 'intra-state', 'notes': '2.5% or 9%'},
  {'tax': 'tax.gst.sgst', 'when': 'intra-state', 'notes': '2.5% or 9%'},
  {'tax': 'tax.gst.utgst', 'when': 'intra-UT without legislature', 'notes': ''},
  {'tax': 'tax.gst.igst', 'when': 'inter-state, SEZ, export with payment', 'notes': '5% or 18%'},
  {'tax': 'tax.gst.rcm', 'when': 'raw cotton from agriculturist, notified silk yarn, GTA under RCM, unregistered commercial landlord', 'notes': 'verify silk yarn entry'},
  {'tax': 'tax.gst.tcs_sec52', 'when': 'marketplace sales', 'notes': '0.5%'},
  {'tax': 'tax.gst.tds_sec51', 'when': 'govt uniform/blanket contracts > Rs 2.5 L', 'notes': '2%'},
  {'tax': 'tax.it.tds', 'when': '194Q purchases, 194C job work, 194H dalali, 194O marketplace', 'notes': 'it_1961: 194Q/194C/194H/194O; it_2025: section 393 table rows (verify sl. nos.)'},
  {'tax': 'tax.customs.bcd', 'when': 'imported fabric/yarn/garments', 'notes': 'Rates vary; anti-dumping on some MMF yarns/fibres (verify)'},
  {'tax': 'tax.customs.anti_dumping', 'when': 'notified MMF inputs/fabrics from specific countries', 'notes': 'verify'},
  {'tax': 'tax.customs.igst_import', 'when': 'imports', 'notes': '5%/18%'},
  {'tax': 'tax.state.professional_tax', 'when': 'employers in PT states (payroll, not invoice)', 'notes': ''},
 ],
 'compliance': [
  {'id': 'comp.textiles_apparel.slab_2500', 'name': 'Apparel / made-ups Rs 2,500 per-piece slab', 'applies_when': 'any supply of ch 61/62/63 goods', 'detail': 'Sale value per piece <= Rs 2,500 → 5%, else 18%; value after on-invoice discount, before GST, including incidental charges.', 'confidence': 'statutory'},
  {'id': 'comp.textiles_apparel.legacy_slab', 'name': 'No 12% / 28% after 22 Sep 2025', 'applies_when': 'documents dated on/after 22 Sep 2025', 'detail': 'Old 12% for MMF yarn/ apparel > Rs 1,000 and 18% on MMF fibre ended; flag legacy rates.', 'confidence': 'verify'},
  {'id': 'comp.textiles_apparel.job_work_143', 'name': 'Job work procedure (sec 143) and ITC-04', 'applies_when': 'principal sends goods to job worker without tax', 'detail': 'Challan; inputs back in 1 year, capital goods/moulds in 3 years, else deemed supply; ITC-04 half-yearly (AATO > Rs 5 cr) / annually (others) - verify frequency.', 'confidence': 'verify'},
  {'id': 'comp.textiles_apparel.msme_45_day', 'name': 'MSME 45-day payment and 43B(h)', 'applies_when': 'supplier is a micro/small manufacturer or service provider (weaver, processor, garment maker) with Udyam', 'detail': 'Pay within agreed period max 45 days (15 days if no agreement); else interest at 3× RBI bank rate and buyer cannot deduct the expense until paid (43B(h) of 1961 Act; corresponding provision of 2025 Act - verify). Trader-only Udyam registrations are for priority lending and not covered by delayed-payment protection.', 'confidence': 'statutory'},
  {'id': 'comp.textiles_apparel.eway_bill', 'name': 'E-way bill', 'applies_when': 'inter-state > Rs 50,000; intra-state per state limit; job-work inter-state any value', 'detail': 'Textiles are not exempt (unlike chapter 71). Validity 1 day per 200 km.', 'confidence': 'statutory'},
  {'id': 'comp.textiles_apparel.e_invoice', 'name': 'E-invoice', 'applies_when': 'AATO > Rs 5 cr', 'detail': 'B2B invoices, credit/debit notes need IRN; 30-day reporting for AATO >= Rs 10 cr.', 'confidence': 'statutory'},
  {'id': 'comp.textiles_apparel.rcm_cotton_silk', 'name': 'RCM on raw cotton and silk yarn', 'applies_when': 'purchase from agriculturist / notified suppliers', 'detail': 'Buyer self-invoices and pays GST; check current RCM goods list.', 'confidence': 'verify'},
  {'id': 'comp.textiles_apparel.legal_metrology', 'name': 'Legal Metrology (Packaged Commodities) declarations', 'applies_when': 'pre-packed garments/made-ups for retail', 'detail': 'MRP (incl. taxes), net quantity/number, size, month-year of manufacture/import, manufacturer/packer address, consumer care. Some exemptions for loose/unpacked textiles (verify).', 'confidence': 'verify'},
  {'id': 'comp.textiles_apparel.fibre_labelling', 'name': 'Fibre content / care labelling and QCOs', 'applies_when': 'certain MMF fibres/yarns (polyester, viscose) and technical textiles', 'detail': 'BIS Quality Control Orders on PSF/PFY/VSF and some technical textiles; several were deferred or withdrawn - verify current status.', 'confidence': 'verify'},
  {'id': 'comp.textiles_apparel.hank_yarn', 'name': 'Hank yarn obligation', 'applies_when': 'spinning mills', 'detail': 'Pack a notified percentage of yarn in hank form for handloom sector (verify %).', 'confidence': 'verify'},
  {'id': 'comp.textiles_apparel.marks_gi', 'name': 'Silk Mark / Handloom Mark / India Handloom brand / GI', 'applies_when': 'silk and handloom products marketed as such', 'detail': 'Voluntary quality labels; GI-tagged sarees (Kanchipuram, Banarasi, Pochampally, Chanderi, Paithani, Sambalpuri, Muga) - misuse is an offence under GI Act.', 'confidence': 'common_practice'},
  {'id': 'comp.textiles_apparel.cash_pan', 'name': 'Cash limit and PAN', 'applies_when': 'cash receipts / high-value sales', 'detail': 'No cash receipt >= Rs 2 L from one person per day/transaction/event (269ST of 1961 Act; equivalent in 2025 Act - verify section); PAN quote for sale > Rs 2 L.', 'confidence': 'statutory'},
  {'id': 'comp.textiles_apparel.export_incentives', 'name': 'Export incentives (RoSCTL / RoDTEP / drawback)', 'applies_when': 'apparel and made-ups exporters', 'detail': 'Rebate rates and scheme validity change; claim via shipping bill (verify current scheme period).', 'confidence': 'verify'},
 ],
 'scale_variations': {
  'scale.nano': 'Tailor, karigar, handloom weaver, hawker (pheriwala), small saree shop in a kasba: carbon-book parchi or no bill; naap slip doubles as bill with advance and balance; rates per item from memory; no GSTIN/HSN; khata for regular customers; UPI QR. Karigars for Surat/Lucknow traders receive work on a kacha challan and get paid weekly per piece/stitches.',
  'scale.micro': 'One-shop wholesaler or retailer, small embroidery unit (2-6 machines), 10-20 loom weaver: Vyapar/Busy/Marg/Tally on one PC or mobile, often composition (1%, bill of supply) for retail; wholesalers regular scheme with 4-digit HSN; meter list typed; dhara and interest terms printed in footer; dalali tracked in a register; kacha estimate for cash buyers still common.',
  'scale.small': 'Surat/Delhi/Kolkata trader with 2-10 staff: Tally/Busy with textile add-ons (taka-wise stock, catalogue, broker-wise outstanding, dhara due reports, GR register); e-way bills via portal; prints jurisdiction, interest, "no claim after cutting"; retail showroom uses POS with barcode and MRP.',
  'scale.medium': 'Processing house, garment exporter, hosiery manufacturer: ERP (Tally + TDL, Logic ERP, Busy enterprise, textile ERPs) with lot/shade/roll tracking; e-invoice IRN; 6-digit HSN; job-work challans and ITC-04; TDS 194Q/194C automation; size-ratio packing lists; export documentation.',
  'scale.large': 'Integrated mills, denim/shirting manufacturers, large retail chains: SAP/Oracle/MS Dynamics; EDI with brands/marketplaces; customer-wise price lists and scheme engines; credit notes systemised; multi-GSTIN branch transfers; e-invoice API.',
  'scale.enterprise_listed': 'Listed textile and apparel companies and national chains: SAP S/4 with GST/e-invoice/e-way integration, POS (thousands of stores) tax-inclusive with per-piece slab logic in POS, loyalty and gift cards, related-party disclosures, export incentive accounting, segment reporting; printed invoices omit trade slang entirely.'
 },
 'role_variations': {
  'role.manufacturer': 'Mill/weaver/garment factory bills ex-factory per kg/metre/dozen, 6-digit HSN, e-invoice; schemes and freight terms; garment maker prints MRP on tags but bills distributor at MRP less margin (rate per piece/dozen).',
  'role.job_worker': 'Processor/embroiderer/CMT unit bills only job charges (SAC 9988, 5%) on quantities from the principal\'s challan; returns goods on challan; fabric value never on its invoice.',
  'role.principal': 'Finished-fabric trader or brand sends grey/cut panels on job-work challan, receives job worker bill, deducts TDS 194C, files ITC-04, then sells finished goods on own invoice.',
  'role.wholesaler': 'Market trader bills taka-wise or per piece with catalogue/design, kasar/bataav, dhara and interest terms, through a dalal; GR and RD credit notes routine.',
  'role.distributor': 'Brand distributor bills retailers at MRP less retailer margin (typically 25-40%), with schemes; per-piece slab test on distributor price (lower than MRP) - the rate may differ from the retailer\'s rate for the same item.',
  'role.retailer': 'POS tax-inclusive MRP less markdown; per-line 5/18 decided on post-discount taxable; exchange vouchers; alterations.',
  'role.broker': 'Dalal raises brokerage bill (18%) to seller/buyer monthly; tracks deals in a sauda book; not a party to the goods invoice.',
  'role.commission_agent': 'Yarn/cotton aadatiya: commission invoice; if selling in own name, bills goods itself.',
  'role.brand_owner': 'Supplies via distributors/marketplaces; MRP labelling; consignment/SOR with large retail (outright vs SOR invoices).',
  'role.exporter': 'Export invoice in FC under LUT (zero-rated) or with IGST refund; packing lists by size/colour; RoDTEP/RoSCTL.',
  'role.ecommerce_seller': 'Marketplace invoice in seller name; settlement report net of commission, GST TCS 0.5%, TDS 194O 0.1%; high return rates → credit notes.',
  'role.institutional_supplier': 'Uniform/blanket supplier to schools, govt: per set pricing, logo charges, GeM; GST TDS 2% by govt buyers.',
  'retail_plus_wholesale_combo': 'Same shop issues B2B tax invoices (per metre/per set with kasar, GSTIN of buyer) and B2C POS bills (MRP less discount); one GSTIN, two numbering series; composition not possible if any inter-state B2B sale.'
 },
 'state_variations': [
  {'state': 'state.GJ', 'detail': 'Surat: synthetic fabric/saree capital - Ring Road markets (hundreds of textile markets), taka meter lists, kasar/bataav, dhara 30-90 days, dalali 1-2% (some markets insist on broker), "Subject to Surat jurisdiction"; processing in Pandesara/Sachin/Palsana; embroidery in Varachha/Katargam; POY/DTY at Silvassa/Surat belt. Ahmedabad: cotton/denim, Maskati Market, Narol processing. Jetpur: printing (cotton sarees, chunari). Rajkot/Jamnagar: bandhani.', 'terms': ['taka', 'kasar', 'bataav', 'dhara', 'dalali', 'haste', 'gaansdi', 'tako', 'GR'], 'confidence': 'regional_practice'},
  {'state': 'state.MH', 'detail': 'Mumbai Mangaldas Market / Swadeshi Market / Kalbadevi (fabric wholesale), Ulhasnagar (jeans, readymade), Bhiwandi and Malegaon powerlooms (job weaving per pick, grey cloth), Ichalkaranji (cotton grey "Manchester of Maharashtra"), Solapur (chaddar/terry towels, uniforms), Yeola Paithani, Nagpur. Taga/taka and "pick" rates; dalals; interest after dhara.', 'terms': ['taga', 'pik', 'dalali', 'vinai', 'chaddar'], 'confidence': 'regional_practice'},
  {'state': 'state.TN', 'detail': 'Tiruppur knitwear (per dozen, export, long job-work chain: knitting → dyeing → compacting → printing → stitching per piece), Coimbatore spinning (yarn per kg, cotton per candy), Erode (handloom/powerloom market, weekly Gani market), Karur (home textiles made-ups export), Salem, Kanchipuram silk (per saree, zari weight, Silk Mark, cooperatives), Madurai Sungudi, Kumbakonam. Tamil bill words: vilai, kooli, thaiyal, nool.', 'terms': ['dazan', 'kooli', 'nool', 'pudavai', 'thaiyal kooli', 'saayam'], 'confidence': 'regional_practice'},
  {'state': 'state.KA', 'detail': 'Bengaluru Chickpet (silk saree and fabric wholesale), garment export clusters (Bengaluru, Mysuru) on CMT, Mysore silk (state undertaking), Ilkal and Molakalmuru sarees, Doddaballapur powerloom, Belagavi/Gadag handloom.', 'terms': ['seere', 'holige', 'kooli'], 'confidence': 'regional_practice'},
  {'state': 'state.DL', 'detail': 'Gandhi Nagar (largest readymade wholesale; per piece, sets, cash/credit via commission agents), Chandni Chowk / Katra (sarees, lehengas, fabrics), Tank Road Karol Bagh (jeans), Shanti Mohalla. Kacha + pakka billing mix reported; GR common.', 'terms': ['set', 'katra', 'GR', 'maal vapsi', 'kat-piece'], 'confidence': 'regional_practice'},
  {'state': 'state.UP', 'detail': 'Varanasi Banarasi silk via gaddidars (master traders) buying from handloom/powerloom weavers; Lucknow chikankari (per piece hand-work, karigar networks); Bareilly zari-zardozi; Bhadohi-Mirzapur carpets (per sq ft/sq m, knots per inch; see also furnishing); Noida garment exports; Kanpur hosiery/tents; Mau and Tanda powerlooms.', 'terms': ['gaddidar', 'chikankari', 'zardozi', 'karigar', 'bunkar'], 'confidence': 'regional_practice'},
  {'state': 'state.WB', 'detail': 'Kolkata Burrabazar (Marwari gaddis; sarees, fabrics, hosiery; dhara and interest culture; hundi historically), Metiabruz/Garden Reach garment tailoring hub (ostagar master tailors, per piece), Harisava haat, Shantipur/Fulia/Dhaniakhali tant sarees, Murshidabad silk, Baluchari (Bishnupur).', 'terms': ['gaddi', 'ostagar', 'tant', 'shari', 'dhara', 'mahajan'], 'confidence': 'regional_practice'},
  {'state': 'state.RJ', 'detail': 'Bhilwara (PV suiting "Textile city", per metre), Pali/Balotra/Jasol (processing, discharge printing), Jaipur Sanganer/Bagru block printing (per metre, per piece), Jaipur razai (quilts per piece/kg), Jodhpur bandhej; Marwari trade terms (dharo, kasar, bataav).', 'terms': ['dharo', 'kasar', 'bataav', 'chhapai', 'bandhej'], 'confidence': 'regional_practice'},
  {'state': 'state.PB', 'detail': 'Ludhiana hosiery and woollen knitwear (per dozen/per piece, winter season dating), yarn/acrylic spinning, Amritsar shawls/woollens; aadhat terms.', 'terms': ['aadhat', 'darjan', 'bunai'], 'confidence': 'regional_practice'},
  {'state': 'state.HR', 'detail': 'Panipat handloom home furnishings, blankets and recycled (shoddy) yarn per kg; Gurugram/Manesar/Faridabad garment exports (CMT per piece).', 'terms': ['shoddy', 'kambal', 'durrie'], 'confidence': 'regional_practice'},
  {'state': 'state.MP', 'detail': 'Indore (Siyaganj/Rajwada cloth markets, readymade), Burhanpur powerloom grey, Chanderi and Maheshwari handloom sarees (GI).', 'terms': ['chanderi', 'maheshwari'], 'confidence': 'regional_practice'},
  {'state': 'state.TS', 'detail': 'Pochampally ikat (GI), Gadwal, Narayanpet sarees; Siricilla powerloom (state saree/uniform orders); Hyderabad Begum Bazaar/General Bazaar wholesale.', 'terms': ['ikat', 'cheera', 'kooli'], 'confidence': 'regional_practice'},
  {'state': 'state.AP', 'detail': 'Dharmavaram silk, Venkatagiri, Mangalagiri, Uppada jamdani, Chirala handloom; cooperative (APCO) billing.', 'terms': ['cheera', 'pattu'], 'confidence': 'regional_practice'},
  {'state': 'state.KL', 'detail': 'Balaramapuram kasavu, Kannur handloom (export), Chendamangalam; large multi-floor textile showrooms (sarees, wedding wear) with POS; Kerala flood cess on goods ended in 2021 (legacy only).', 'terms': ['kasavu', 'mundu', 'thayyal'], 'confidence': 'regional_practice'},
  {'state': 'state.OD', 'detail': 'Sambalpuri and Bomkai ikat handloom; state cooperative (Boyanika) billing.', 'terms': ['sambalpuri', 'bandha'], 'confidence': 'regional_practice'},
  {'state': 'state.AS', 'detail': 'Sualkuchi silk (Muga, Pat, Eri), gamosa, mekhela chador per set/piece; handloom cooperatives.', 'terms': ['muga', 'mekhela chador', 'gamosa'], 'confidence': 'regional_practice'},
  {'state': 'state.BR', 'detail': 'Bhagalpur tussar silk (per metre/per saree), weaver clusters with master-weaver billing.', 'terms': ['tussar', 'bunkar'], 'confidence': 'regional_practice'},
  {'state': 'state.JH', 'detail': 'Tussar cocoon/yarn and fabric clusters; cooperative procurement.', 'terms': ['tussar'], 'confidence': 'regional_practice'},
  {'state': 'state.CG', 'detail': 'Champa kosa silk sarees and fabrics.', 'terms': ['kosa'], 'confidence': 'regional_practice'},
  {'state': 'state.JK', 'detail': 'Pashmina (GI) and Kani shawls per piece with authenticity certificates; sozni embroidery per piece; handmade.', 'terms': ['pashmina', 'kani', 'sozni'], 'confidence': 'regional_practice'},
  {'state': 'state.HP', 'detail': 'Kullu and Kinnauri shawls (GI) per piece; cooperative societies.', 'terms': ['kullu shawl', 'pattu'], 'confidence': 'regional_practice'},
  {'state': 'state.MN', 'detail': 'Handloom (phanek, innaphi) via women weaver cooperatives; Ima Keithel market. Lower GST registration threshold (special category: Rs 20 L goods / Rs 10 L services).', 'terms': ['phanek'], 'confidence': 'regional_practice'},
  {'state': 'state.NL', 'detail': 'Naga shawls, handloom; special-category thresholds.', 'terms': ['naga shawl'], 'confidence': 'regional_practice'},
  {'state': 'state.TR', 'detail': 'Handloom (risa) clusters; special-category thresholds.', 'terms': ['risa'], 'confidence': 'regional_practice'},
  {'state': 'state.MZ', 'detail': 'Puan handloom; special-category thresholds.', 'terms': ['puan'], 'confidence': 'regional_practice'},
  {'state': 'state.UK', 'detail': 'Woollens and handloom (Pithoragarh, Munsiyari); special-category goods threshold Rs 40 L opted (verify).', 'terms': [], 'confidence': 'verify'},
  {'state': 'state.CH', 'detail': 'Sector 22 / Shastri market retail apparel; UT (UTGST).', 'terms': [], 'confidence': 'regional_practice'},
 ],
 'regional_terms': [
  {'term': 'taka', 'lang': 'gu_latn', 'means': 'fld.textiles_apparel.taka_no'}, {'term': 'than / thaan', 'lang': 'hi_latn', 'means': 'fld.textiles_apparel.taka_no'},
  {'term': 'taga', 'lang': 'mr_latn', 'means': 'fld.textiles_apparel.taka_no'}, {'term': 'gaanth / gathri', 'lang': 'hi_latn', 'means': 'fld.textiles_apparel.bale_count'},
  {'term': 'gaansdi', 'lang': 'gu_latn', 'means': 'fld.textiles_apparel.bale_count'}, {'term': 'dhara / dharo', 'lang': 'hi_latn', 'means': 'fld.textiles_apparel.dhara_days'},
  {'term': 'kasar', 'lang': 'gu_latn', 'means': 'chg.textiles_apparel.kasar'}, {'term': 'bataav / vatav', 'lang': 'gu_latn', 'means': 'chg.textiles_apparel.bataav'},
  {'term': 'dalali', 'lang': 'hi_latn', 'means': 'chg.textiles_apparel.dalali'}, {'term': 'haste', 'lang': 'gu_latn', 'means': 'fld.textiles_apparel.broker_name'},
  {'term': 'aadat / arhat', 'lang': 'hi_latn', 'means': 'chg.textiles_apparel.agent_commission'}, {'term': 'byaj / vyaj', 'lang': 'hi_latn', 'means': 'chg.textiles_apparel.dhara_interest'},
  {'term': 'maal vapsi', 'lang': 'hi_latn', 'means': 'chg.textiles_apparel.goods_return'}, {'term': 'bhav fark', 'lang': 'hi_latn', 'means': 'chg.textiles_apparel.rate_difference'},
  {'term': 'rokda', 'lang': 'hi_latn', 'means': 'chg.textiles_apparel.dhara_discount'}, {'term': 'chindi / katpiece', 'lang': 'hi_latn', 'means': 'chg.textiles_apparel.seconds_discount'},
  {'term': 'dhabba', 'lang': 'hi_latn', 'means': 'chg.textiles_apparel.fault_claim'}, {'term': 'panna', 'lang': 'hi_latn', 'means': 'fld.textiles_apparel.width'},
  {'term': 'kora kapda', 'lang': 'hi_latn', 'means': 'fld.textiles_apparel.grey_metres'}, {'term': 'rangai', 'lang': 'hi_latn', 'means': 'chg.textiles_apparel.dyeing_charge'},
  {'term': 'chhapai', 'lang': 'hi_latn', 'means': 'chg.textiles_apparel.printing_charge'}, {'term': 'kadhai', 'lang': 'hi_latn', 'means': 'chg.textiles_apparel.embroidery_charge'},
  {'term': 'bharatkam', 'lang': 'gu_latn', 'means': 'chg.textiles_apparel.embroidery_charge'}, {'term': 'silai', 'lang': 'hi_latn', 'means': 'chg.textiles_apparel.tailoring_charge'},
  {'term': 'thaiyal kooli', 'lang': 'ta_latn', 'means': 'chg.textiles_apparel.cmt_charge'}, {'term': 'neyyal kooli', 'lang': 'ta_latn', 'means': 'chg.textiles_apparel.weaving_charge'},
  {'term': 'pik', 'lang': 'mr_latn', 'means': 'fld.textiles_apparel.picks_per_inch'}, {'term': 'nool', 'lang': 'ta_latn', 'means': 'chg.textiles_apparel.yarn_value'},
  {'term': 'sut / soot', 'lang': 'hi_latn', 'means': 'chg.textiles_apparel.yarn_value'}, {'term': 'rui / kapas', 'lang': 'hi_latn', 'means': 'chg.textiles_apparel.fibre_value'},
  {'term': 'darjan / dazan', 'lang': 'hi_latn', 'means': 'fld.textiles_apparel.dozens'}, {'term': 'astar', 'lang': 'hi_latn', 'means': 'chg.textiles_apparel.lining_extra'},
  {'term': 'tanka', 'lang': 'hi_latn', 'means': 'fld.textiles_apparel.stitch_count'}, {'term': 'naap', 'lang': 'hi_latn', 'means': 'fld.textiles_apparel.size'},
  {'term': 'tah', 'lang': 'hi_latn', 'means': 'chg.textiles_apparel.folding_charge'}, {'term': 'baardana', 'lang': 'hi_latn', 'means': 'chg.textiles_apparel.cone_tare'},
  {'term': 'ostagar', 'lang': 'bn_latn', 'means': 'role.job_worker'}, {'term': 'gaddidar', 'lang': 'hi_latn', 'means': 'role.wholesaler'},
  {'term': 'pudavai / cheera / seere / shari', 'lang': 'ta_latn', 'means': 'chg.textiles_apparel.saree_value'}, {'term': 'istri', 'lang': 'hi_latn', 'means': 'chg.textiles_apparel.pressing_charge'},
  {'term': 'rafoo', 'lang': 'hi_latn', 'means': 'chg.textiles_apparel.mending_charge'}, {'term': 'sikudan / ghat', 'lang': 'hi_latn', 'means': 'chg.textiles_apparel.shrinkage_allowance'},
 ],
 'detection_signals': {
  'strong': ['taka', 'meter list', 'mtrs', 'rate/mtr', 'dhara', 'kasar', 'bataav', 'dalali', 'haste', 'GSM', 'denier', 'Ne count', 'DTY/FDY/POY', 'per dozen', 'size ratio', 'grey mtr', 'finished mtr', 'shrinkage', 'per 1000 stitches', 'saree with blouse', 'subject to Surat jurisdiction', 'HSN 50-63'],
  'medium': ['panna', 'width 44"/58"', 'catalogue', 'design no', 'shade', 'MRP + size', 'silai', 'fall pico', 'job work challan + process', 'bales', 'cones', 'goods return', 'rate difference'],
  'weak': ['pcs', 'set', 'kg', 'interest 24% p.a.', 'transport/LR'],
  'hsn_prefixes': ['50', '51', '52', '53', '54', '55', '56', '57', '58', '59', '60', '61', '62', '63', '9988'],
  'units': ['unit.metre', 'unit.taka', 'unit.than', 'unit.yard', 'unit.gaj', 'unit.kilogram', 'unit.piece', 'unit.dozen', 'unit.set', 'unit.bale', 'unit.roll', 'unit.bundle', 'unit.candy', 'unit.thousand', 'unit.pair'],
  'negative': ['HUID', 'gross wt + stone wt', 'making charges per gram', 'per bag cement', 'per sq ft installation', 'batch no + expiry (pharma)', 'IMEI', 'per running ft'],
 },
 'validation_rules': [
  {'id': 'rule.textiles_apparel.taka_sum', 'check': 'total_metres = sum(taka_metres) (±0.05 m)', 'severity': 'error'},
  {'id': 'rule.textiles_apparel.line_amount', 'check': 'amount = qty × rate (±0.50) where qty is metres/net kg/pieces/dozens/sets per rate_unit', 'severity': 'error'},
  {'id': 'rule.textiles_apparel.apparel_slab', 'check': 'for HSN 61/62/63: per_piece_value = line_taxable / pieces; <= 2500 ⇒ gst_rate 5; > 2500 ⇒ 18', 'severity': 'error'},
  {'id': 'rule.textiles_apparel.inclusive_slab', 'check': 'tax-inclusive retail: if price/1.05 <= 2500 then 5%, else 18% — the Rs 2,625.01–2,950 band defaults to 18% by policy; flag a 5% rate in that band', 'severity': 'warn'},
  {'id': 'rule.textiles_apparel.fabric_rate', 'check': 'HSN 50-60 (fibre/yarn/fabric incl. unstitched sarees) and 9988 textile job work ⇒ 5%; 18% on these ⇒ flag', 'severity': 'warn'},
  {'id': 'rule.textiles_apparel.legacy_slab', 'check': 'invoice_date >= 2025-09-22 and gst_rate in (12, 28) ⇒ legacy slab error', 'severity': 'error'},
  {'id': 'rule.textiles_apparel.dozen', 'check': 'pieces = dozens × 12', 'severity': 'error'},
  {'id': 'rule.textiles_apparel.size_set', 'check': 'pieces = sets × sum(size_ratio)', 'severity': 'warn'},
  {'id': 'rule.textiles_apparel.yarn_net', 'check': 'net_weight = gross_weight − tare_weight (±0.1 kg); net/bag ≈ 45.36 or 50 kg (±1%)', 'severity': 'warn'},
  {'id': 'rule.textiles_apparel.shrinkage', 'check': 'shrinkage_pct = (grey − finished)/grey × 100 (±0.1); 0-15% else flag', 'severity': 'warn'},
  {'id': 'rule.textiles_apparel.gsm_weight', 'check': 'kg ≈ metres × width_in × 0.0254 × GSM/1000 (±5%)', 'severity': 'info'},
  {'id': 'rule.textiles_apparel.embroidery', 'check': 'amount = pieces × stitch_count_k × rate_per_1000 (±1.00)', 'severity': 'error'},
  {'id': 'rule.textiles_apparel.weaving_pick', 'check': 'amount = metres × picks_per_inch × rate_per_pick (±1.00)', 'severity': 'error'},
  {'id': 'rule.textiles_apparel.kasar_range', 'check': 'kasar/bataav pct 0-6% typical; > 10% flag', 'severity': 'warn'},
  {'id': 'rule.textiles_apparel.due_date', 'check': 'due_date = invoice_date + dhara_days', 'severity': 'warn'},
  {'id': 'rule.textiles_apparel.interest', 'check': 'interest = overdue × rate_pa/100 × days/365 (±1.00) and debit note carries GST at goods rate', 'severity': 'warn'},
  {'id': 'rule.textiles_apparel.msme_days', 'check': 'supplier Udyam micro/small manufacturer or service provider and dhara_days > 45 ⇒ flag 43B(h) risk', 'severity': 'warn'},
  {'id': 'rule.textiles_apparel.tax_type', 'check': 'place_of_supply state ≠ seller state ⇒ IGST only; same ⇒ CGST = SGST', 'severity': 'error'},
  {'id': 'rule.textiles_apparel.eway', 'check': 'inter-state consignment value > 50,000 or inter-state job-work ⇒ e-way bill number expected', 'severity': 'warn'},
  {'id': 'rule.textiles_apparel.composition', 'check': 'bill of supply / composition legend ⇒ no GST charged and no inter-state supply', 'severity': 'error'},
  {'id': 'rule.textiles_apparel.hsn_digits', 'check': 'e-invoice present ⇒ 6-digit HSN expected (AATO > 5 cr)', 'severity': 'info'},
  {'id': 'rule.textiles_apparel.dalali_not_discount', 'check': '"less dalali" on a goods invoice must not reduce taxable value', 'severity': 'warn'},
 ],
 'example_invoices': [EX1, EX2, EX3, EX4, EX5, EX6],
 'edge_cases': [
  'Unstitched sarees, dress-material sets (unstitched top+bottom+dupatta fabric) and suit lengths are fabric (5%) regardless of price; the same design stitched into a lehenga/kurta set is ch 62 and needs the Rs 2,500 per-piece test.',
  'Per-piece value is after on-invoice discount and includes incidental charges (packing, freight billed by seller); a Rs 2,450 garment with Rs 80/pc freight crosses into 18%.',
  'Tax-inclusive MRP dead band: selling price Rs 2,625.01–2,950 gives taxable > 2,500 at 5% but ≤ 2,500 at 18% (circular). Policy (decided 2026-12-16): default to 18%. Re-check if CBIC issues a clarification.',
  'Buy-2-get-1 / combos: divide total consideration over all pieces supplied; free piece is not a separate free supply.',
  'Post-supply credit notes (season-end, rate difference) do not change the slab originally applied; GST reduction only if sec 15(3)(b)/34 conditions met.',
  'Suit sets sold at one price per set: whether the set or each component is the "piece" is disputed - capture both set price and pieces per set (verify).',
  'Goods return after 30 Nov of next FY: GST credit note not allowed; the returning registered buyer issues its own tax invoice instead.',
  '"GR" is ambiguous: goods return note vs goods receipt/bilty number (GR no.) on transport documents.',
  '"Less dalali" printed on a bill is the seller\'s broker cost, not a buyer discount - must not reduce taxable value.',
  'Dhara interest debit notes carry GST at the goods rate (sec 15(2)(d)); most small traders collect interest without GST - flag for review, not as invoice error.',
  'Job-worker processing loss: processor bills on grey metres, principal stock moves on finished metres; reconcile via shrinkage; job-work waste (chindi) sold by the job worker if registered, else by principal.',
  'Inputs not returned by job worker within 1 year = deemed supply by principal on the day sent out.',
  'Trader-only Udyam registration does not give MSMED sec 15 protection; 43B(h) disallowance applies only for micro/small manufacturers/service providers (weavers, processors, garment makers) - Surat traders re-negotiated dhara to <= 45 days in 2024 because of this.',
  'Kacha + pakka dual billing in wholesale markets (estimate without GSTIN alongside a partial tax invoice); estimate numbering and "rough"/"estimate" text are tell-tale signs.',
  'Composition retailer cannot sell inter-state, issues bill of supply; a showroom with online inter-state sales cannot be composition (except notified ECO supplies - verify).',
  'Handicraft goods (handloom sarees, hand-embroidered items) moved inter-state by unregistered/casual artisans need an e-way bill irrespective of value (verify).',
  'Raw cotton bought from farmers: ginner pays GST under RCM; kapas weighed per quintal in mandi - mandi fee and ginning detail are in vert.agro_processing / vert.agri_mandi_apmc.',
  'Uniform supplier providing fabric + stitching = supply of garments (apparel slab); if school supplies fabric and tailor only stitches = tailoring/job work 5%.',
  'Blended items (e.g. saree with stitched blouse) - principal supply classification; a stitched blouse sold separately is apparel.',
  'Luxury designer garments > Rs 10 lakh are not on the luxury-goods TCS list (which covers handbags, shoes, sportswear, watches etc. - verify) - do not apply 1% TCS to ordinary apparel.',
 ],
 'related_verticals': ['vert.agro_processing', 'vert.agri_mandi_apmc', 'vert.manufacturing_job_work', 'vert.footwear_leather', 'vert.furniture_home_furnishing', 'vert.ecommerce_marketplace_seller', 'vert.import_export_trade', 'vert.road_transport_gta', 'vert.government_supply_b2g', 'vert.chemicals_plastics_packaging', 'vert.printing_publishing'],
 'sources_to_verify': [
  'CBIC GST 2.0 rate notifications (Notifications 09-17/2025-CTR, effective 22 Sep 2025) - chapters 50-63 and SAC 9988 entries',
  'Apparel/made-ups Rs 2,500 per-piece threshold wording and ch 63 coverage',
  'MMF fibre/yarn and sewing thread rates after GST 2.0',
  'Tailoring services and textile job-work rate entries and ITC conditions under GST 2.0',
  'RCM goods notification (raw cotton, silk yarn entries)',
  'Rule 138 CGST Rules (e-way bill) - job work and handicraft provisos; state intra-state limits',
  'Income-tax Act, 2025 section 393 table serial numbers for 194Q/194C/194H/194O equivalents',
  'MSMED Act sec 15/16 and Income-tax Act 2025 equivalent of 43B(h); Udyam trader clarification (OM 2 Jul 2021)',
  'Hank Yarn Packing Notification (current %)',
  'BIS QCOs on PSF/PFY/VSF and technical textiles - current status',
  'RoSCTL / RoDTEP schedule validity for apparel and made-ups',
  'Legal Metrology (Packaged Commodities) Rules applicability to garments',
  'CBDT notification of luxury goods for TCS > Rs 10 lakh (22 Apr 2025)',
 ],
}

if __name__ == '__main__':
    sys.exit(write(data, 'textiles_apparel'))
