import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[4] / "tools/generators/gen/ow"))
from ow_lib import *
from ow_charges import CH
from ow_fields import HEADER, LINE
V = 'optical_watches_accessories'
c = lambda k: f'chg.{V}.{k}'
f = lambda k: f'fld.{V}.{k}'
r2 = lambda x: round(x + 1e-9, 2)

def incl_line(desc, hsn, qty, unit, mrp, disc_pct, rate, extra=None):
    gross = qty * mrp
    disc = r2(gross * disc_pct / 100)
    incl = r2(gross - disc)
    taxable = r2(incl / (1 + rate / 100))
    tax = r2(incl - taxable)
    d = {'description': desc, 'hsn': hsn, 'qty': qty, 'unit': unit, 'mrp_or_rate_incl': mrp, 'gross': r2(gross), 'discount': disc,
         'line_total_incl_gst': incl, 'gst_rate_pct': rate, 'taxable_value': taxable, 'gst_amount': tax}
    if extra: d.update(extra)
    return d

def excl_line(desc, hsn, qty, unit, rate_per, disc_pct, rate, extra=None):
    gross = r2(qty * rate_per)
    disc = r2(gross * disc_pct / 100)
    taxable = r2(gross - disc)
    d = {'description': desc, 'hsn': hsn, 'qty': qty, 'unit': unit, 'rate': rate_per, 'gross': gross, 'discount': disc, 'taxable_value': taxable,
         'gst_rate_pct': rate, 'gst_amount': r2(taxable * rate / 100)}
    if extra: d.update(extra)
    return d

def split(tax):
    a = r2(tax / 2); return a, r2(tax - a)

# ---------- Example 1: nano watch repair kiosk, Hyderabad ----------
ex1_lines = [
 {'description': 'Cell dala (SR626SW / 377) + time set', 'qty': 1, 'unit': 'unit.piece', 'amount': 150},
 {'description': 'Patta — leather 18 mm (brown)', 'qty': 1, 'unit': 'unit.piece', 'amount': 180},
 {'description': 'Sheesha (mineral glass 30 mm) badla', 'qty': 1, 'unit': 'unit.piece', 'amount': 120},
]
ex1_gross = sum(l['amount'] for l in ex1_lines)
ex1 = {'title': 'Watch repair kiosk kacha slip — Moazzam Jahi Market area, Hyderabad', 'scale': 'scale.nano', 'state': 'state.TS', 'document': 'doc.estimate_kacha_bill',
 'header': {'shop': 'Ghadi saaz kiosk (unregistered, turnover ≈ ₹6 L/yr)', 'gstin': None, 'token_no': 'T-56', 'date_in': '2026-12-12', 'ready_by': '2026-12-12 6 pm', 'customer': 'Imran bhai', 'mobile': '98xxxxxx21', 'remarks': 'Titan Karishma, ruka hua, sheesha toota'},
 'lines': ex1_lines,
 'totals': {'gross': ex1_gross, 'less_kam_kiya': 20, 'net_cash': ex1_gross - 20, 'gst': 0, 'paid_mode': 'cash / UPI QR'},
 'notes': 'No GST: below ₹20 L service/₹40 L goods threshold (TS is not a special-category state). Handwritten slip in Urdu/Hindi/English mix ("cell", "patta", "sheesha"); no HSN; carbon copy kept as job token; 1-month verbal guarantee on cell. Parse amounts from right column; "kam kiya"/"less" = discount.'}

# ---------- Example 2: small optician Pune, MRP-inclusive progressive specs ----------
L2 = [
 incl_line('Frame — metal half-rim (supra) 52-18-140, C2 gunmetal', '9003', 1, 'unit.piece', 2800, 10, 5),
 incl_line('Progressive lens 1.60 freeform, HMC — pair (FH 18 mm)', '9001', 1, 'unit.pair', 7500, 10, 5),
 incl_line('Blue-cut add-on (pair)', '9001', 1, 'unit.pair', 1000, 10, 5),
 incl_line('Fitting / glazing', '9001', 1, 'unit.pair', 0, 0, 5),
 {'description': 'Computerised eye test (in-house optometrist)', 'hsn': '9993', 'qty': 1, 'unit': 'unit.unit_generic', 'line_total_incl_gst': 0, 'gst_rate_pct': 0, 'taxable_value': 0, 'gst_amount': 0, 'note': 'Free with spectacles'},
]
t2_incl = r2(sum(l['line_total_incl_gst'] for l in L2)); t2_tax = r2(sum(l['taxable_value'] for l in L2)); g2 = r2(t2_incl - t2_tax); cg2, sg2 = split(g2)
ex2 = {'title': 'Progressive spectacles, single-outlet optician — Pune (MRP-inclusive, 10% off)', 'scale': 'scale.small', 'state': 'state.MH', 'document': 'doc.tax_invoice',
 'header': {'seller_gstin': '27AAxxxxxx1Z5', 'invoice_no': 'PO/25-26/1184', 'invoice_date': '2026-12-14', 'order_no': 'ENV-3312', 'order_date': '2026-12-09', 'customer': 'Mrs. S. Kulkarni', 'mobile': '98xxxxxx07', 'place_of_supply': 'state.MH',
            'rx': {'RE': 'SPH +1.25 CYL -0.50 AX 90 ADD +2.00', 'LE': 'SPH +1.00 CYL -0.75 AX 85 ADD +2.00', 'PD': '31.5/31'}, 'software': 'Marg/Busy-type billing with optical Rx module'},
 'lines': L2,
 'totals': {'total_incl_gst': t2_incl, 'taxable_value': t2_tax, 'cgst_2_5': cg2, 'sgst_2_5': sg2, 'total_gst': g2, 'round_off': 0.0, 'invoice_total': t2_incl, 'advance_received_on_order': 3000, 'balance_collected_on_delivery': r2(t2_incl - 3000)},
 'notes': 'Composite supply of spectacles — every component (frame, lens, add-on, fitting) at 5% (GST 2.0; verify rates). Tax is back-calculated from the discounted MRP-inclusive amount per line. No GST was charged on the ₹3,000 advance (goods — Notification 66/2017-CT). Eye test shown at ₹0 (exempt status of optometry — verify).'}

# ---------- Example 3: luxury watch boutique, Delhi — TCS ----------
L3 = [incl_line('Swiss automatic chronograph, 41 mm, steel, ref. XXXX.1234, serial K8xxxx21; 24-month international warranty', '9102', 1, 'unit.piece', 1475000, 0, 18)]
g3 = L3[0]['gst_amount']; cg3, sg3 = split(g3); tcs3 = r2(L3[0]['line_total_incl_gst'] * 0.01)
ex3 = {'title': 'Luxury Swiss watch, multi-brand boutique — South Delhi (luxury-goods TCS)', 'scale': 'scale.enterprise_listed', 'state': 'state.DL', 'document': 'doc.tax_invoice',
 'header': {'seller': 'Listed luxury-watch retail chain (SAP/Oracle POS)', 'seller_gstin': '07AAxxxxxx1Z2', 'invoice_no': 'DLSK2627000917', 'invoice_date': '2026-12-15', 'customer': 'Mr. R. Malhotra', 'customer_pan': 'ABCPM1234K', 'place_of_supply': 'state.DL', 'payment': 'RTGS ₹14,89,750 (no cash — 269ST)'},
 'lines': L3,
 'totals': {'taxable_value': L3[0]['taxable_value'], 'cgst_9': cg3, 'sgst_9': sg3, 'invoice_value_incl_gst': L3[0]['line_total_incl_gst'], 'tcs_1pct_luxury_goods': tcs3, 'amount_receivable': r2(L3[0]['line_total_incl_gst'] + tcs3)},
 'notes': 'Wrist watch is a notified luxury good; sale value > ₹10 lakh → TCS 1% (it_1961 206C(1F); it_2025 sec 394 table — verify sl. no.). TCS base taken on total invoice value including GST here — practice varies, verify. TCS not part of GST taxable value. PAN mandatory (sale > ₹2 lakh). B2C so no IRN even though AATO > ₹5 cr. Serial number and warranty card captured.'}

# ---------- Example 4: Bhagirath Palace optical wholesaler → optician in UP ----------
L4 = [
 excl_line('TR90 full-rim frames, assorted colours (10 dozen)', '9003', 120, 'unit.piece', 320, 5, 5),
 excl_line('Stock lens 1.56 HMC single vision (−6 to +4, cyl to −2) — pairs', '9001', 150, 'unit.pair', 110, 5, 5),
 excl_line('Polarised sunglasses UV400, wayfarer', '9004', 24, 'unit.piece', 450, 5, 18),
 excl_line('Contact lens solution 360 ml (batch L2611, exp 10/2028)', '3307', 24, 'unit.bottle', 230, 5, 18),
]
tv4 = r2(sum(l['taxable_value'] for l in L4)); ig4 = r2(sum(l['gst_amount'] for l in L4)); tot4 = r2(tv4 + ig4); ro4 = r2(round(tot4) - tot4)
ex4 = {'title': 'Optical wholesale, Bhagirath Palace (Delhi) → optician in Kanpur (inter-state, mixed rates)', 'scale': 'scale.micro', 'state': 'state.DL', 'document': 'doc.tax_invoice',
 'header': {'seller_gstin': '07ABxxxxxx1Z9', 'buyer_gstin': '09AKxxxxxx1Z3', 'invoice_no': 'BP/2627/0688', 'invoice_date': '2026-12-11', 'place_of_supply': 'state.UP', 'transport': 'Road transporter, freight to pay', 'e_way_bill': 'required (value > ₹50,000 inter-state)', 'terms': '15 days; 18% p.a. interest after due date; subject to Delhi jurisdiction'},
 'lines': L4,
 'totals': {'taxable_value': tv4, 'igst_5_on': r2(L4[0]['taxable_value'] + L4[1]['taxable_value']), 'igst_5': r2(L4[0]['gst_amount'] + L4[1]['gst_amount']), 'igst_18_on': r2(L4[2]['taxable_value'] + L4[3]['taxable_value']), 'igst_18': r2(L4[2]['gst_amount'] + L4[3]['gst_amount']), 'total_igst': ig4, 'round_off': ro4, 'invoice_total': r2(tot4 + ro4)},
 'notes': 'Trade discount 5% printed per line reduces taxable value. 4-digit HSN (AATO ≤ ₹5 cr), no IRN. Sunglasses at 18% vs corrective frames/lenses at 5% on the same invoice; solution HSN/rate per brand invoice (verify). Frames quoted per dozen but billed in pieces.'}

# ---------- Example 5: Morbi wall-clock manufacturer → distributor, MP ----------
L5 = [
 excl_line('Wall clock 12" sweep-second, model WC-407 (30 pcs/carton × 10 cartons)', '9105', 300, 'unit.piece', 240, 0, 18),
 excl_line('Table alarm clock, model TA-22 (50 pcs/carton × 2)', '9105', 100, 'unit.piece', 185, 0, 18),
 excl_line('Freight outward Morbi–Indore (charged on invoice)', '9105', 1, 'unit.trip', 2500, 0, 18),
]
tv5 = r2(sum(l['taxable_value'] for l in L5)); ig5 = r2(sum(l['gst_amount'] for l in L5))
ex5 = {'title': 'Wall & table clocks, manufacturer Morbi (Gujarat) → distributor Indore (MP)', 'scale': 'scale.medium', 'state': 'state.GJ', 'document': 'doc.tax_invoice',
 'header': {'seller_gstin': '24AAxxxxxx1Z1', 'buyer_gstin': '23ABxxxxxx1Z6', 'invoice_no': 'MCI/26-27/04512', 'invoice_date': '2026-12-10', 'place_of_supply': 'state.MP', 'irn': 'required (AATO > ₹5 cr) — IRN + signed QR printed', 'e_way_bill': 'Part A auto from IRN; Part B vehicle GJ-36-xx-xxxx', 'terms': '2% cash discount if paid within 7 days (by credit note); 30 days credit'},
 'lines': L5,
 'totals': {'taxable_value': tv5, 'igst_18': ig5, 'invoice_total': r2(tv5 + ig5)},
 'notes': 'Freight charged by the supplier on the invoice is part of the value (sec 15) and taxed at the goods rate. 6-digit HSN needed only if AATO > ₹5 cr — here 6 digits (910511/910521) should be printed (verify sub-headings). Cash discount offered after supply is not deducted on the invoice.'}

# ---------- Example 6: Jaipur imitation jewellery wholesaler → Mumbai retailer ----------
L6 = [
 excl_line('Kundan necklace set with earrings (imitation, brass base, gold-tone)', '7117', 60, 'unit.set', 850, 0, 3),
 excl_line('Oxidised jhumka (20 dozen)', '7117', 240, 'unit.piece', 60, 0, 3),
 excl_line('Packing & forwarding', '7117', 1, 'unit.unit_generic', 300, 0, 3),
]
tv6 = r2(sum(l['taxable_value'] for l in L6)); ig6 = r2(sum(l['gst_amount'] for l in L6)); tot6 = r2(tv6 + ig6); ro6 = r2(round(tot6) - tot6)
ex6 = {'title': 'Imitation (kundan/oxidised) jewellery wholesale — Jaipur → Bhuleshwar, Mumbai', 'scale': 'scale.small', 'state': 'state.RJ', 'document': 'doc.tax_invoice',
 'header': {'seller_gstin': '08AAxxxxxx1Z4', 'buyer_gstin': '27ACxxxxxx1Z8', 'invoice_no': 'JKA/0931', 'invoice_date': '2026-12-08', 'place_of_supply': 'state.MH', 'dispatch': 'courier, 3 boxes'},
 'lines': L6,
 'totals': {'taxable_value': tv6, 'igst_3': ig6, 'round_off': ro6, 'invoice_total': r2(tot6 + ro6)},
 'notes': 'Imitation jewellery 7117 at 3% (verify). Packing charged by supplier follows the goods rate. E-way bill: the Rule 138(14) annexure exempts chapter 71 jewellery — whether 7117 imitation is covered is debated; many dealers generate EWB anyway (verify). Invoice must not describe items as gold.'}

# ---------- Example 7: composition optician, Patna — bill of supply ----------
ex7 = {'title': 'Composition-scheme optician, Patna — complete spectacles (bill of supply)', 'scale': 'scale.micro', 'state': 'state.BR', 'document': 'doc.bill_of_supply',
 'header': {'seller_gstin': '10AAxxxxxx1Z0', 'legend': 'composition taxable person, not eligible to collect tax on supplies', 'bill_no': 'BS/183', 'date': '2026-12-13', 'customer': 'Ramesh Kumar', 'rx': 'RE −1.75 / LE −2.00 (purana chashma se)'},
 'lines': [
  {'description': 'Complete chashma: metal frame + 1.56 HMC SV lens (fitting free)', 'qty': 1, 'unit': 'unit.piece', 'amount': 1200},
  {'description': 'Cover + kapda', 'qty': 1, 'unit': 'unit.piece', 'amount': 0},
  {'description': 'Computer se number check', 'qty': 1, 'unit': 'unit.unit_generic', 'amount': 0}],
 'totals': {'total': 1200, 'gst_charged': 0, 'composition_tax_borne_by_dealer': 12.0, 'advance': 500, 'balance': 700},
 'notes': 'Composition dealer (trader 1% of turnover, paid from own pocket via CMP-08) issues a bill of supply without tax; cannot sell inter-state (so no online sales outside BR). Lab purchase bills from Patna/Kolkata labs carry 5% GST with no ITC for the dealer.'}

EXAMPLES = [ex1, ex2, ex3, ex4, ex5, ex6, ex7]

SUBSEGMENTS = [
 {'id': f'vert.{V}.optical_retail', 'name': 'Optician / spectacle showroom', 'notes': 'Single-counter opticians to national chains. Sells frames, Rx lenses, sunglasses, contact lenses; eye test in-house.',
  'billing_specifics': ['Order card/envelope at booking with Rx (SPH/CYL/AXIS/ADD per eye, PD, FH), frame details and advance; tax invoice/cash memo at delivery.', 'Retail prices MRP-inclusive; tax back-calculated per line; frame + lens + add-ons + fitting = composite supply of spectacles at 5% (GST 2.0, verify).', 'Eye test often printed "FREE".', 'Advance for goods attracts no GST; balance collected at delivery.', 'Lens supplied by outside Rx lab; lab invoice per job no. is the main purchase document.']},
 {'id': f'vert.{V}.rx_lab', 'name': 'Prescription (Rx) lens lab / glazing lab', 'notes': 'Independent or brand labs (surfacing, coating, edging) serving opticians; city labs in Delhi, Mumbai, Kolkata, Chennai, Hyderabad, Bengaluru.',
  'billing_specifics': ['Per-pair billing against optician job number with Rx; monthly statement + consolidated tax invoice common.', 'Supplying own lenses = goods 9001 at 5%; processing optician-owned blanks = job work (rate verify).', 'Extra-power/prism/high-index slabs; breakage/remake credits via credit note.']},
 {'id': f'vert.{V}.optical_wholesale', 'name': 'Optical wholesale & distribution', 'notes': 'Frame/lens/sunglass/CL distributors and importers — Bhagirath Palace & Kashmere Gate (Delhi), Lohar Chawl (Mumbai), Bentinck Street (Kolkata), Chennai, Hyderabad.',
  'billing_specifics': ['Dealer price ex-GST = MRP less trade margin; frames per dozen/piece, lenses per pair or box, CL per box.', 'Mixed-rate invoices (5% Rx optical vs 18% sunglasses/solutions).', 'Credit 15–60 days, box schemes (10+1), approval stock for brand frames.', 'E-way bill above ₹50,000; imports via bill of entry (BCD + IGST).']},
 {'id': f'vert.{V}.contact_lens', 'name': 'Contact lenses & care solutions', 'notes': 'Brand distributors, opticians, online sellers. Medical-device regulated.',
  'billing_specifics': ['Per box (30/90 daily, 6 monthly) with BC/DIA/power, batch and expiry on invoice.', 'Rx required for sale (practice/regulation).', 'Trial lenses free; fitting fee sometimes separate.']},
 {'id': f'vert.{V}.eye_clinic_optometry', 'name': 'Eye clinic / optometry practice with optical counter', 'notes': 'Ophthalmologist clinics and hospitals with in-house optical shops.',
  'billing_specifics': ['Consultation (exempt healthcare) billed separately from optical sale (taxable 5%/18%).', 'Same patient ID on both; separate GST and non-GST series.']},
 {'id': f'vert.{V}.sunglasses_eyewear_fashion', 'name': 'Sunglasses & fashion eyewear', 'notes': 'Brand stores, malls, airport retail, street stalls (non-branded "cooling glass").',
  'billing_specifics': ['18% on plano sunglasses (verify); 5% when Rx-powered.', 'Luxury sunglasses > ₹10 lakh per sale → TCS 1% (rare).', 'Street stalls cash, no bill.']},
 {'id': f'vert.{V}.watch_retail', 'name': 'Watch retail (authorised dealer / multi-brand / brand store)', 'notes': 'From town watch shops to brand stores and mall chains.',
  'billing_specifics': ['MRP-inclusive at 18%; serial number and warranty card stamped with date.', 'Festive exchange offers (old watch) — GST on full price.', 'Brand-funded schemes and price protection via credit notes from distributor.']},
 {'id': f'vert.{V}.luxury_watch_boutique', 'name': 'Luxury watch boutique', 'notes': 'Swiss/luxury brand boutiques and multi-brand luxury retailers in metros.',
  'billing_specifics': ['High-value single-line invoices; PAN mandatory; no cash ≥ ₹2 lakh.', 'Income-tax TCS 1% when sale value > ₹10 lakh (notified luxury goods).', 'International warranty card; certified pre-owned sales may use margin scheme (rule 32(5)) — verify.']},
 {'id': f'vert.{V}.watch_repair_service', 'name': 'Watch repair & service (kiosk to brand service centre)', 'notes': 'Ghadi saaz kiosks, multi-brand repairers, authorised service centres.',
  'billing_specifics': ['Token/job card at intake with condition notes; estimate approval; bill at delivery.', 'Kiosks: cash, kacha slip, no GST (below threshold).', 'Service centres: service invoice at 18% (SAC 9987), parts included; warranty jobs ₹0 to customer and billed to brand.']},
 {'id': f'vert.{V}.clocks', 'name': 'Wall / table clocks manufacturing & trade', 'notes': 'Morbi (Gujarat) cluster dominates wall clocks; distributors by carton.',
  'billing_specifics': ['Per piece with cartons; freight often charged on invoice; IRN for larger units.', 'Dealer schemes per carton; MRP printed per Legal Metrology.']},
 {'id': f'vert.{V}.fashion_jewellery_accessories', 'name': 'Imitation jewellery & fashion accessories', 'notes': 'Kundan/oxidised/AD/one-gram-gold jewellery (Jaipur, Mumbai Bhuleshwar, Hyderabad, Machilipatnam/Rajahmundry one-gram gold, Kolkata), bangles (Firozabad glass, Hyderabad lac), hair accessories, belts, wallets.',
  'billing_specifics': ['Imitation jewellery 3% (7117, verify); glass/lac bangles nil (verify); other accessories by HSN.', 'Wholesale per dozen/gross/set; retail per piece MRP or fixed price.', 'Must not use hallmark/fineness terms.']},
 {'id': f'vert.{V}.online_d2c_eyewear', 'name': 'Online / D2C eyewear & watch brands', 'notes': 'Omni-channel eyewear brands, marketplace sellers of watches/sunglasses/CL.',
  'billing_specifics': ['Invoice from fulfilment-state GSTIN; place of supply = delivery state.', 'Marketplace collects GST TCS 0.5% (sec 52) and IT TDS 0.1% (194O → 393) on seller payouts.', 'Home eye test visit fee adjustable against order; protection plans 18%.']},
]

HSN = [
 H('9001 30', 'Contact lenses', 5, 'GST 2.0 reduced 12% → 5% (verify).', 'verify'),
 H('9001 40/50', 'Spectacle lenses of glass / other materials', 5, 'GST 2.0 reduced 12% → 5% (verify).', 'verify'),
 H('9003', 'Frames and mountings for spectacles/goggles, and parts', 5, 'GST 2.0 reduced 12% → 5% (verify).', 'verify'),
 H('9004 90', 'Spectacles, goggles — corrective / for correcting vision', 5, 'GST 2.0 5% (verify). Other protective goggles may be 18%.', 'verify'),
 H('9004 10', 'Sunglasses', 18, 'Not covered by GST 2.0 reduction (verify). Notified luxury good for TCS > ₹10 lakh.', 'verify'),
 H('9101', 'Wrist/pocket watches with case of precious metal', 18, 'Gold/platinum-case watches stay ch. 91 (not 3%).', 'verify'),
 H('9102', 'Wrist/pocket watches, other (steel, plastic cases; incl. some smart watches by brand choice)', 18, '', 'verify'),
 H('9103 / 9105', 'Clocks with watch movements; other clocks (wall, table, alarm)', 18, '', 'verify'),
 H('9111 / 9112 / 9114', 'Watch cases, clock cases, other clock/watch parts', 18, '', 'verify'),
 H('9113', 'Watch straps, bands and bracelets and parts', 18, '', 'verify'),
 H('8506', 'Primary cells (watch coin cells SR/CR)', 18, '', 'statutory'),
 H('8517 62', 'Smartwatches / wearables with communication function', 18, 'Classification disputes 8517 vs 9102.', 'verify'),
 H('7117', 'Imitation jewellery', 3, 'Verify continued 3% entry post GST 2.0.', 'verify'),
 H('7018', 'Glass bangles (other than of precious metals)', 0, 'Nil (verify continued).', 'verify'),
 H('9615', 'Combs, hair slides, hair pins, curling pins and the like', 5, 'Reported reduced to 5% in GST 2.0 — verify.', 'verify'),
 H('4202', 'Handbags, wallets, spectacle cases', 18, 'Several 4202 sub-entries; rate depends on material/entry — verify. Luxury handbags/purses notified for TCS.', 'verify'),
 H('4203', 'Articles of apparel and clothing accessories of leather (belts)', 18, 'Verify (some leather goods moved to 5%).', 'verify'),
 H('3307 90', 'Contact lens solutions (as commonly invoiced)', 18, 'Brand-dependent classification (3307 / 3004 / 3824) — verify.', 'verify'),
 H('9987 (998714/998719)', 'Maintenance and repair services — watches, clocks, spectacles', 18, '', 'statutory'),
 H('9988', 'Job work (Rx lab processing on optician-owned blanks)', 18, 'Residual job-work rate post GST 2.0 — verify.', 'verify'),
 H('9993', 'Human health services (eye test by clinical establishment/authorised practitioner)', 0, 'Exempt; optician counter eye tests may not qualify — verify.', 'verify'),
]

COMPUTATION = [
 {'step': 1, 'name': 'Line gross', 'formula': 'qty * unit_price  (retail: unit_price = MRP incl. GST; wholesale: dealer price ex-GST)', 'output': 'line_gross'},
 {'step': 2, 'name': 'Lens add-ons', 'formula': 'lens_line += coating + blue_cut + photochromic + high_index + design_premium + tint + polarised + high_power_surcharge', 'output': 'lens_line_gross'},
 {'step': 3, 'name': 'Line discount', 'formula': 'line_net = line_gross - line_gross*disc_pct/100 - flat_disc', 'output': 'line_net'},
 {'step': 4, 'name': 'Bill-level discount / coupon allocation', 'formula': 'alloc_i = bill_disc * line_net_i / Σ line_net  (needed for mixed-rate bills)', 'output': 'line_net_after_alloc'},
 {'step': 5, 'name': 'Rate determination', 'formula': 'Rx spectacles composite (frame+lens+fitting) → 5%; plano sunglasses → 18%; watches/clocks/straps/repair → 18%; imitation jewellery → 3%; glass/lac bangles → 0%; mixed gift set → max(rates)', 'output': 'gst_rate'},
 {'step': 6, 'name': 'Taxable value', 'formula': 'exclusive: taxable = line_net (+ freight/packing apportioned)  |  MRP-inclusive: taxable = round(line_net / (1 + rate/100), 2)', 'output': 'taxable_value'},
 {'step': 7, 'name': 'GST', 'formula': 'intra: cgst = sgst = taxable*rate/200; inter: igst = taxable*rate/100; inclusive: gst = line_net - taxable', 'output': 'gst_amount'},
 {'step': 8, 'name': 'Invoice total', 'formula': 'Σ taxable + Σ gst', 'output': 'invoice_value'},
 {'step': 9, 'name': 'Luxury-goods TCS', 'formula': 'if item ∈ notified luxury goods (watch, sunglasses, handbag …) and sale_value > 10,00,000: tcs = sale_value * 1%  (base incl./excl. GST — verify)', 'output': 'tcs'},
 {'step': 10, 'name': 'Round off', 'formula': 'round_off = round(invoice_value + tcs) - (invoice_value + tcs)', 'output': 'grand_total'},
 {'step': 11, 'name': 'Less advance / exchange / benefit', 'formula': 'balance = grand_total - advance - exchange_value - corporate_benefit  (exchange does not reduce taxable value)', 'output': 'balance_due'},
]

DOCUMENTS = [
 {'doc': 'doc.prescription', 'when': 'Rx from in-store optometrist or doctor; copy stapled to order card', 'mandatory': False},
 {'doc': 'doc.job_card', 'when': 'spectacle order envelope / watch repair intake token', 'mandatory': False},
 {'doc': 'doc.receipt_voucher', 'when': 'advance received (GST on advance only for services)', 'mandatory': True},
 {'doc': 'doc.tax_invoice', 'when': 'every taxable sale by regular registered dealer (B2C ≥ ₹200 or on request)', 'mandatory': True},
 {'doc': 'doc.bill_of_supply', 'when': 'composition dealer or exempt-only supply (e.g. eye test by clinic)', 'mandatory': True},
 {'doc': 'doc.cash_memo', 'when': 'small B2C sales below ₹200 — consolidated daily invoice allowed', 'mandatory': False},
 {'doc': 'doc.pos_receipt', 'when': 'chains/malls POS slip that is itself the tax invoice', 'mandatory': False},
 {'doc': 'doc.estimate_kacha_bill', 'when': 'unregistered kiosks/opticians; also estimates before repair', 'mandatory': False},
 {'doc': 'doc.service_invoice', 'when': 'watch/spectacle repair, service centre jobs', 'mandatory': True},
 {'doc': 'doc.warranty_card', 'when': 'watch, frame, lens (coating) warranty — dealer stamp & date', 'mandatory': False},
 {'doc': 'doc.delivery_challan', 'when': 'stock on approval to dealers, lab job dispatch, branch transfer within state', 'mandatory': False},
 {'doc': 'doc.job_work_challan', 'when': 'optician sends own blanks/frames to lab for processing', 'mandatory': False},
 {'doc': 'doc.approval_memo', 'when': 'watches/frames sent on approval (sec 31(7) six-month limit)', 'mandatory': False},
 {'doc': 'doc.credit_note', 'when': 'returns, remake credits, post-sale schemes, price protection', 'mandatory': False},
 {'doc': 'doc.debit_note', 'when': 'upward price revision / short-billing', 'mandatory': False},
 {'doc': 'doc.e_way_bill', 'when': 'consignment > ₹50,000 inter-state (state limits intra-state)', 'mandatory': True},
 {'doc': 'doc.e_invoice_irn', 'when': 'B2B/export invoices when AATO > ₹5 cr', 'mandatory': True},
 {'doc': 'doc.bill_of_entry', 'when': 'imports of frames, lenses, watches, sunglasses, CL', 'mandatory': True},
 {'doc': 'doc.tcs_certificate', 'when': 'luxury-goods TCS collected (Form 27D or 2025-Act equivalent — verify)', 'mandatory': True},
 {'doc': 'doc.marketplace_settlement', 'when': 'online sales — reconcile GST TCS/IT TDS and commissions', 'mandatory': False},
 {'doc': 'doc.courier_docket', 'when': 'lab-to-optician and D2C deliveries', 'mandatory': False},
 {'doc': 'doc.lorry_receipt', 'when': 'clock cartons / bulk optical dispatch by road', 'mandatory': False},
 {'doc': 'doc.purchase_order', 'when': 'chains to distributors/labs', 'mandatory': False},
]

TAXES = [
 {'tax': 'tax.gst.cgst', 'when': 'intra-state', 'notes': '2.5% Rx optical, 9% watches/sunglasses/services, 1.5% imitation jewellery'},
 {'tax': 'tax.gst.sgst', 'when': 'intra-state (states)', 'notes': ''},
 {'tax': 'tax.gst.utgst', 'when': 'intra-UT without legislature (CH, DH, LD, LA, AN)', 'notes': 'DL and PY use SGST'},
 {'tax': 'tax.gst.igst', 'when': 'inter-state, imports, SEZ, online to other states', 'notes': ''},
 {'tax': 'tax.gst.tcs_sec52', 'when': 'marketplace sales', 'notes': '0.5% collected by e-commerce operator (from 10 Jul 2024)'},
 {'tax': 'tax.gst.tds_sec51', 'when': 'supplies to govt/PSU hospitals (spectacles schemes) > ₹2.5 L contract', 'notes': '2%'},
 {'tax': 'tax.it.tcs', 'when': 'notified luxury goods (watches, sunglasses, handbags …) sale value > ₹10 lakh', 'notes': 'it_1961: 206C(1F); it_2025: 394 (verify sl. no.); 1%'},
 {'tax': 'tax.it.tds', 'when': 'payments by chains to labs/contractors, optometrist consultants, franchise commissions, large purchases', 'notes': 'it_1961 194C / 194J / 194H / 194Q → it_2025 393 tables (verify sl. nos.); marketplace payouts 194O → 393'},
 {'tax': 'tax.customs.bcd', 'when': 'imports of watches, frames, lenses, sunglasses, CL', 'notes': 'Rates vary by heading and were revised in recent Budgets — verify current BCD'},
 {'tax': 'tax.customs.sws', 'when': 'imports', 'notes': '10% of BCD unless exempted (verify)'},
 {'tax': 'tax.customs.aidc', 'when': 'imports where notified', 'notes': 'verify'},
 {'tax': 'tax.customs.igst_import', 'when': 'imports', 'notes': 'Same as domestic rate'},
 {'tax': 'tax.state.professional_tax', 'when': 'employer/proprietor in states levying PT', 'notes': 'not on invoice'},
 {'tax': 'tax.local.trade_licence', 'when': 'municipal shop licence', 'notes': 'not on invoice'},
]

COMPLIANCE = [
 {'id': f'comp.{V}.medical_device_licence', 'name': 'Medical Devices Rules 2017 — contact lenses, lens solutions, ophthalmic lenses', 'applies_when': 'manufacture/import/sale of contact lenses and solutions; spectacle lenses', 'detail': 'Contact lenses and care solutions are regulated medical devices (import licence/registration by CDSCO; manufacturing licence by State/CDSCO). Wholesale/retail sale registration requirements for Class A/B devices introduced in phases — verify class and whether optical retailers need a sale registration.', 'confidence': 'verify'},
 {'id': f'comp.{V}.optometrist_registration', 'name': 'Optometry practice — allied health registration', 'applies_when': 'store offers eye testing', 'detail': 'Optometry is an allied health profession under the National Commission for Allied and Healthcare Professions Act 2021; state councils/registers being set up. Affects whether eye-test fees qualify as exempt healthcare. Verify.', 'confidence': 'verify'},
 {'id': f'comp.{V}.legal_metrology_mrp', 'name': 'Legal Metrology (Packaged Commodities) Rules 2011 — MRP & declarations', 'applies_when': 'pre-packed watches, sunglasses, frames, CL, solutions, clocks, imitation jewellery packs', 'detail': 'MRP incl. all taxes, manufacturer/importer name & address, country of origin, net quantity, month/year of manufacture/import, consumer-care details. Selling above MRP is an offence; grey imports without importer label are non-compliant.', 'confidence': 'statutory'},
 {'id': f'comp.{V}.luxury_tcs', 'name': 'Income-tax TCS on notified luxury goods', 'applies_when': 'sale value of a wrist watch, sunglasses, handbag/purse, shoes etc. > ₹10 lakh (from 22 Apr 2025)', 'detail': 'Collect 1% TCS, deposit and file TCS return; issue certificate. it_1961 206C(1F); it_2025 sec 394 table — verify sl. no. and base.', 'confidence': 'verify'},
 {'id': f'comp.{V}.pan_cash_limits', 'name': 'PAN quoting and cash receipt limit', 'applies_when': 'sale > ₹2 lakh; any cash receipt ≥ ₹2 lakh', 'detail': 'Obtain PAN (rule 114B under 1961 Act; 2025-Act rules — verify). Cash receipt ≥ ₹2 lakh from one person per day/transaction/event prohibited (269ST in 1961 Act; corresponding 2025-Act section — verify); penalty equal to amount.', 'confidence': 'statutory'},
 {'id': f'comp.{V}.warranty_consumer_protection', 'name': 'Warranty & consumer protection', 'applies_when': 'all B2C sales', 'detail': 'Warranty card terms, refund/return policy display; Consumer Protection Act 2019 and E-commerce Rules 2020 for online sellers (seller details, country of origin, return policy).', 'confidence': 'statutory'},
 {'id': f'comp.{V}.battery_ewaste_epr', 'name': 'Battery Waste Management Rules 2022 / E-Waste Rules 2022 — EPR', 'applies_when': 'producers/importers of watches with cells, smartwatches, clocks with batteries', 'detail': 'EPR registration and targets for producers/importers; retailers act as collection points where required. Verify applicability to coin cells/wearables.', 'confidence': 'verify'},
 {'id': f'comp.{V}.no_hallmark_claims', 'name': 'No precious-metal claims on imitation jewellery', 'applies_when': 'imitation / one-gram-gold / plated jewellery', 'detail': 'Do not use BIS hallmark, HUID or fineness marks (916, 750) on non-precious items; describe as imitation/plated. Gold-plated watch cases also cannot be sold as gold.', 'confidence': 'common_practice'},
 {'id': f'comp.{V}.e_way_bill', 'name': 'E-way bill', 'applies_when': 'consignment value > ₹50,000 (inter-state; intra-state per state)', 'detail': 'Required for optical, watch and clock consignments; chapter 71 jewellery is exempt under Rule 138(14) annexure — applicability to 7117 imitation jewellery debated (verify).', 'confidence': 'verify'},
 {'id': f'comp.{V}.e_invoice', 'name': 'E-invoice (IRN)', 'applies_when': 'AATO > ₹5 cr, B2B/export', 'detail': 'IRN + QR on B2B invoices (distributors, labs, clock manufacturers). B2C retail not covered (dynamic QR for > ₹500 cr AATO).', 'confidence': 'statutory'},
 {'id': f'comp.{V}.composition_limits', 'name': 'Composition scheme limits', 'applies_when': 'small opticians/watch shops with turnover ≤ ₹1.5 cr', 'detail': '1% for traders, bill of supply with legend, no inter-state outward supply, no online marketplace sales outside state (verify relaxations), repair services allowed up to 10% of turnover or ₹5 L.', 'confidence': 'statutory'},
 {'id': f'comp.{V}.shop_establishment', 'name': 'Shops & Establishments registration / trade licence', 'applies_when': 'every physical store', 'detail': 'State S&E Act registration; municipal trade licence; display of licence. Not printed on invoice usually.', 'confidence': 'statutory'},
]

SCALE = {
 'scale.nano': 'Roadside "ghadi saaz" kiosks and one-table opticians in towns/bazaars: handwritten token or kacha slip ("cell 150, patta 180"), cash/UPI, no GSTIN, no HSN, rates by habit; optician keeps a register of Rx and frame no. with advance/balance; lenses ordered by phone/WhatsApp from city lab and paid weekly. No warranty card except brand cards for watches.',
 'scale.micro': 'Single shop with computer refraction: Vyapar/Marg/Busy/Tally billing, often composition (1%, bill of supply) or regular with 4-digit HSN; prints Rx on invoice; MRP-inclusive prices with "Less 10%"; eye test "free"; repairs on the same bill or untracked; purchases from Bhagirath Palace/Lohar Chawl-type wholesalers and local labs.',
 'scale.small': '2–5 outlets or a strong town brand: regular GST, optical POS (Rx module, envelope tracking, SMS on ready), separate repair/service series; authorised watch dealer with brand warranty portal; e-way bills for branch transfers; chooses own frames house brand.',
 'scale.medium': 'Regional optical chain (10–100 stores) with in-house lab, or Morbi clock manufacturer/regional watch distributor: ERP (Tally Prime with add-ons, Marg ERP, Gofrugal, SAP B1), IRN on B2B, 6-digit HSN, central purchasing, franchise billing, TDS on lab/contractor payments.',
 'scale.large': 'National chains & brand distributors (eyewear chains, watch chains, importers): SAP/Oracle/MS Dynamics + POS, loyalty and protection plans, omnichannel orders (home try-on, home eye test), marketplace reconciliation (GST TCS/IT TDS), automated luxury TCS, credit-note driven brand schemes.',
 'scale.enterprise_listed': 'Listed watch/eyewear/luxury retailers and manufacturers: SAP S/4HANA, centralised e-invoicing, e-way bill APIs, GSTR-1/2B reconciliations, luxury TCS with PAN validation, IFRS/Ind-AS revenue recognition for warranties and loyalty (deferred revenue), segment reporting; invoices show store code, cashier, serial nos. and warranty IDs.',
}

ROLE = {
 'role.manufacturer': 'Frame/lens/clock/watch makers (e.g. Morbi clocks, domestic watch assemblers, lens casting/Rx labs) bill distributors ex-works per piece/carton at 5% (optical) or 18% (watch/clock); freight and packing added and taxed at goods rate; IRN when > ₹5 cr.',
 'role.importer': 'Imports frames/lenses (China, Korea, Thailand), watches (Switzerland, Japan, HK), CL (US/EU): bill of entry with BCD + SWS + IGST; resells with MRP sticker (Legal Metrology importer details).',
 'role.distributor': 'Brand distributor sells to opticians/watch dealers at MRP less margin, ex-GST; schemes (10+1, target credit notes), approval stock, price protection; mixed-rate invoices.',
 'role.wholesaler': 'Market wholesalers (Bhagirath Palace, Lohar Chawl, Bentinck St) sell unbranded/house-brand frames per dozen, stock lenses per pair, sunglasses per piece; cash/credit 15 days; many still mix kacha + pakka billing.',
 'role.retailer': 'Optician/watch shop sells MRP-inclusive; spectacles as composite 5%; watches 18%; advance at order; repair services 18% separately; may be composition.',
 'role.job_worker': 'Rx lab processing optician-owned blanks/frames under job-work challan: bills processing charge only (SAC 9988, rate verify); returns goods within 1 year (sec 143).',
 'role.repairer': 'Watch repairer/service centre bills service 18% with parts included; warranty jobs billed to brand; kiosks below threshold bill nothing.',
 'role.franchisee': 'Franchise optical/watch store bills customers in its own GSTIN; pays royalty/brand fee (18%, TDS 194J/194H → 393) to franchisor; stock bought from franchisor at transfer price.',
 'role.ecommerce_seller': 'Marketplace seller of sunglasses/watches/CL: invoices per order from fulfilment GSTIN, marketplace deducts 0.5% GST TCS and 0.1% IT TDS; composition sellers barred from inter-state online sales.',
 'role.d2c_brand': 'Omnichannel eyewear brand: own site + stores; home eye test fees; free first frame/memberships billed 18%; lens from central lab; invoice from store or warehouse state.',
 'role.brand_owner': 'Watch/eyewear brand owner: sets MRP, funds dealer schemes via credit notes, bears warranty repairs (ASC invoices brand).',
}

STATES = [
 {'state': 'state.DL', 'detail': 'Bhagirath Palace (Chandni Chowk) and Kashmere Gate are North India\'s optical wholesale hub — frames per dozen, stock lenses, labs supplying UP, HR, PB, RJ, UK opticians. Gaffar Market (Karol Bagh) and Chandni Chowk for watches, straps, parts and grey/imported items (watch for missing importer MRP labels). Luxury boutiques in South Delhi malls (TCS cases).', 'terms': ['chashma', 'sheesha', 'ghadi', 'patta', 'cell'], 'confidence': 'regional_practice'},
 {'state': 'state.MH', 'detail': 'Mumbai: Lohar Chawl and nearby Princess Street/Abdul Rehman Street areas for optical wholesale and watches; Bhuleshwar/Mangaldas lane area for imitation jewellery; Pune optical retail with in-house testing; Marathi terms chashma, bhinge (lens), ghadyal.', 'terms': ['chashma', 'ghadyal', 'bentex', 'imitation dagine'], 'confidence': 'verify'},
 {'state': 'state.WB', 'detail': 'Kolkata: Bentinck Street and Burrabazar for watches, clocks, parts and optical wholesale serving East & North-East; Bengali chosma (spectacles), ghori (watch), rodchosma (sunglasses). Kolkata labs supply Bihar, Odisha, Assam opticians.', 'terms': ['chosma', 'ghori', 'rodchosma', 'kach'], 'confidence': 'regional_practice'},
 {'state': 'state.TN', 'detail': 'Chennai: Ritchie Street (electronics/watches/accessories) and Parrys/George Town for optical and watch trade; Coimbatore and Madurai optical chains; Hosur hosts large watch/eyewear manufacturing; Tamil kannadi (spectacles), kadikaram (watch), "cooling glass" for sunglasses; one-gram-gold/"covering" jewellery widely sold.', 'terms': ['kannadi', 'kadikaram', 'cooling glass', 'covering nagai'], 'confidence': 'regional_practice'},
 {'state': 'state.TS', 'detail': 'Hyderabad: Moazzam Jahi Market and Abids/Jagdish Market for watches and repair; Laad Bazaar (Charminar) for lac bangles and imitation jewellery; Urdu/Dakhni ghadi saaz kiosks with kacha slips.', 'terms': ['ghadi saaz', 'gajulu', 'chudi', 'cell'], 'confidence': 'regional_practice'},
 {'state': 'state.AP', 'detail': 'Machilipatnam/Rajahmundry/Vijayawada belt known for one-gram-gold (gold covering) jewellery manufacturing and wholesale (7117 at 3%, verify); Telugu kalladdalu (spectacles), gadiyaram (watch).', 'terms': ['one gram gold', 'gold covering', 'kalladdalu', 'gadiyaram'], 'confidence': 'verify'},
 {'state': 'state.GJ', 'detail': 'Morbi (Rajkot district) is India\'s wall-clock cluster — clocks billed per piece/carton to distributors nationwide; Rajkot also has imitation/silver jewellery trade. Gujarati ghadiyal (clock/watch), kach (lens).', 'terms': ['ghadiyal', 'divaal ghadiyal', 'kach', 'chashma'], 'confidence': 'regional_practice'},
 {'state': 'state.KA', 'detail': 'Bengaluru: legacy of HMT watches; HQ of major watch/eyewear company; Avenue Road/Chickpet for accessories and wholesale; Kannada kannadaka (spectacles), gadiyara (watch).', 'terms': ['kannadaka', 'kai gadiyara', 'vaachu'], 'confidence': 'regional_practice'},
 {'state': 'state.KL', 'detail': 'Dense network of regional optical chains and eye hospitals; Malayalam kannada (spectacles), vaachu (watch), "cooling glass"; high Gulf-return watch purchase and service demand; "covering"/fancy jewellery shops common.', 'terms': ['kannada', 'vaachu', 'cooling glass', 'fancy'], 'confidence': 'regional_practice'},
 {'state': 'state.UP', 'detail': 'Firozabad glass-bangle cluster (nil-rated glass bangles, verify); Lucknow Aminabad and Kanpur optical/watch retail sourcing from Delhi; Meerut/Agra opticians buy from Bhagirath Palace (inter-state IGST + e-way bill).', 'terms': ['kanch ki chudi', 'chashma', 'ghadi'], 'confidence': 'regional_practice'},
 {'state': 'state.RJ', 'detail': 'Jaipur: kundan/polki imitation and oxidised jewellery manufacture & wholesale; Maniharon ka Rasta for lac bangles; Johari Bazaar trade spill-over. Billing per set/dozen at 3%.', 'terms': ['lakh ki chudi', 'kundan set', 'gilet'], 'confidence': 'regional_practice'},
 {'state': 'state.BR', 'detail': 'Patna and district towns: many composition-scheme opticians and unregistered watch repairers; lenses sourced from Patna/Kolkata labs; Hindi/Bhojpuri "chasma", "ghari".', 'terms': ['chasma', 'ghari', 'number'], 'confidence': 'regional_practice'},
 {'state': 'state.PB', 'detail': 'Ludhiana/Amritsar retail sourcing from Delhi; Punjabi aynak/chashma, gharhi; NRI-season watch sales.', 'terms': ['aynak', 'gharhi'], 'confidence': 'regional_practice'},
 {'state': 'state.MP', 'detail': 'Indore (Rajwada/Sarafa side markets) and Bhopal as distribution points for clocks from Morbi and optical from Delhi/Mumbai.', 'terms': ['chashma', 'ghadi'], 'confidence': 'regional_practice'},
 {'state': 'state.OD', 'detail': 'Bhubaneswar/Cuttack opticians source from Kolkata; Odia chasma, ghadi; silver filigree (Cuttack tarakasi) sits in jewellery vertical, not here.', 'terms': ['chasma', 'ghadi'], 'confidence': 'regional_practice'},
 {'state': 'state.AS', 'detail': 'Guwahati (Fancy Bazaar) wholesale of watches/optical sourced from Kolkata; North-East retailers buy inter-state with e-way bills.', 'terms': ['chosma', 'ghori'], 'confidence': 'regional_practice'},
 {'state': 'state.JK', 'detail': 'Srinagar/Jammu sourcing from Delhi; winter-season sales; Kashmiri terms not standardised on bills (English/Urdu).', 'terms': ['ainak', 'ghadi'], 'confidence': 'verify'},
 {'state': 'state.GA', 'detail': 'Tourist-driven sunglasses/watches retail (Calangute, Panaji); Konkani "chashmo"; foreign-tourist card payments.', 'terms': ['chashmo'], 'confidence': 'verify'},
 {'state': 'state.CH', 'detail': 'Chandigarh (UT without legislature): intra-UT sales use CGST + UTGST, not SGST.', 'terms': [], 'confidence': 'statutory'},
]

REG_TERMS = [
 {'term': 'chashma', 'lang': 'hi_latn', 'means': c('complete_spectacles_bundle')},
 {'term': 'ainak', 'lang': 'ur_latn', 'means': c('complete_spectacles_bundle')},
 {'term': 'number ka chashma', 'lang': 'hi_latn', 'means': c('complete_spectacles_bundle')},
 {'term': 'dhoop ka chashma', 'lang': 'hi_latn', 'means': c('sunglass_price')},
 {'term': 'kala chashma', 'lang': 'hi_latn', 'means': c('sunglass_price')},
 {'term': 'cooling glass', 'lang': 'ta_latn', 'means': c('sunglass_price')},
 {'term': 'rodchosma', 'lang': 'bn_latn', 'means': c('sunglass_price')},
 {'term': 'sheesha', 'lang': 'hi_latn', 'means': c('lens_price')},
 {'term': 'kach', 'lang': 'gu_latn', 'means': c('lens_price')},
 {'term': 'bhinge', 'lang': 'mr_latn', 'means': c('lens_price')},
 {'term': 'patla sheesha', 'lang': 'hi_latn', 'means': c('high_index_upgrade')},
 {'term': 'do number wala', 'lang': 'hi_latn', 'means': c('lens_design_premium')},
 {'term': 'kriptok', 'lang': 'hi_latn', 'means': c('lens_design_premium')},
 {'term': 'photo grey', 'lang': 'hi_latn', 'means': c('photochromic')},
 {'term': 'glare wala', 'lang': 'hi_latn', 'means': c('arc_coating')},
 {'term': 'computer wala lens', 'lang': 'hi_latn', 'means': c('blue_cut')},
 {'term': 'number check', 'lang': 'hi_latn', 'means': c('eye_test_fee')},
 {'term': 'dandi', 'lang': 'hi_latn', 'means': c('frame_repair')},
 {'term': 'kannadi', 'lang': 'ta_latn', 'means': c('complete_spectacles_bundle')},
 {'term': 'kannada', 'lang': 'ml_latn', 'means': c('complete_spectacles_bundle')},
 {'term': 'kalladdalu', 'lang': 'te_latn', 'means': c('complete_spectacles_bundle')},
 {'term': 'kannadaka', 'lang': 'kn_latn', 'means': c('complete_spectacles_bundle')},
 {'term': 'chosma', 'lang': 'bn_latn', 'means': c('complete_spectacles_bundle')},
 {'term': 'ghadi', 'lang': 'hi_latn', 'means': c('watch_price')},
 {'term': 'ghori', 'lang': 'bn_latn', 'means': c('watch_price')},
 {'term': 'kadikaram', 'lang': 'ta_latn', 'means': c('watch_price')},
 {'term': 'gadiyaram', 'lang': 'te_latn', 'means': c('watch_price')},
 {'term': 'vaachu', 'lang': 'ml_latn', 'means': c('watch_price')},
 {'term': 'ghadyal', 'lang': 'mr_latn', 'means': c('watch_price')},
 {'term': 'divaal ghadiyal', 'lang': 'gu_latn', 'means': c('clock_price')},
 {'term': 'deewar ghadi', 'lang': 'hi_latn', 'means': c('clock_price')},
 {'term': 'cell dalna', 'lang': 'hi_latn', 'means': c('battery_replacement')},
 {'term': 'patta', 'lang': 'hi_latn', 'means': c('strap_replacement')},
 {'term': 'chabi', 'lang': 'hi_latn', 'means': c('watch_parts')},
 {'term': 'machine', 'lang': 'hi_latn', 'means': c('watch_parts')},
 {'term': 'tel dalna', 'lang': 'hi_latn', 'means': c('watch_service')},
 {'term': 'ghadi saaz', 'lang': 'ur_latn', 'means': c('watch_service')},
 {'term': 'kam kiya', 'lang': 'hi_latn', 'means': c('mrp_discount')},
 {'term': 'jama', 'lang': 'hi_latn', 'means': c('order_advance')},
 {'term': 'upad', 'lang': 'gu_latn', 'means': c('order_advance')},
 {'term': 'one gram gold', 'lang': 'te_latn', 'means': c('imitation_jewellery_price')},
 {'term': 'covering nagai', 'lang': 'ta_latn', 'means': c('imitation_jewellery_price')},
 {'term': 'nakli jewellery', 'lang': 'hi_latn', 'means': c('imitation_jewellery_price')},
 {'term': 'bentex', 'lang': 'mr_latn', 'means': c('imitation_jewellery_price')},
 {'term': 'kanch ki chudi', 'lang': 'hi_latn', 'means': c('bangles_glass_lac')},
 {'term': 'gajulu', 'lang': 'te_latn', 'means': c('bangles_glass_lac')},
 {'term': 'valayal', 'lang': 'ta_latn', 'means': c('bangles_glass_lac')},
 {'term': 'batua', 'lang': 'hi_latn', 'means': c('fashion_accessory_price')},
]

DETECT = {
 'strong': ['SPH', 'CYL', 'AXIS', 'ADD', 'PD', 'RE/LE', 'OD/OS', 'progressive', 'bifocal', 'kryptok', 'blue cut', 'ARC', 'HMC', 'photochromic', '1.56', '1.67', 'frame + lens', 'fitting', 'eye test',
            'B.C.', 'DIA', 'contact lens', 'watch', 'serial no', 'movement', 'strap', 'cell / battery SR626', 'wall clock', 'imitation jewellery', 'one gram gold', 'chashma', 'ghadi'],
 'medium': ['frame size 52-18-140', 'UV400', 'polarised', 'warranty card', 'service/overhaul', 'crystal', 'crown', 'MRP incl. of all taxes', 'TR90', 'acetate', 'kundan set', 'oxidised', 'bangles'],
 'weak': ['pair', 'piece', 'model no', 'colour C1', 'case', 'cover'],
 'hsn_prefixes': ['9001', '9003', '9004', '9101', '9102', '9103', '9105', '9111', '9113', '9114', '7117', '7018', '9615', '8506', '9987'],
 'units': ['unit.pair', 'unit.piece', 'unit.box', 'unit.bottle', 'unit.dozen', 'unit.set', 'unit.carton', 'unit.millimetre'],
 'negative': ['camera lens', 'CCTV lens', 'photo frame', 'door frame', 'watchman', 'security watch', 'gold 916 HUID (→ jewellery_bullion)', 'net wt / gross wt by gram (→ jewellery_bullion)', 'mobile phone IMEI (→ consumer electronics unless smartwatch)', 'hospital OPD/IPD (→ healthcare)'],
}

RULES = [
 {'id': f'rule.{V}.axis_requires_cyl', 'check': 'If CYL ≠ 0 then AXIS ∈ [1,180] integer; if CYL = 0 or blank then AXIS blank', 'severity': 'error'},
 {'id': f'rule.{V}.power_steps', 'check': 'SPH, CYL, ADD are multiples of 0.25 D (0.125 allowed only for premium/CL); |SPH| ≤ 20, |CYL| ≤ 6', 'severity': 'warn'},
 {'id': f'rule.{V}.add_range', 'check': 'ADD ∈ [+0.75, +3.50]; ADD present ⇒ lens_design ∈ {bifocal, progressive, office}; progressive ⇒ fitting_height present', 'severity': 'warn'},
 {'id': f'rule.{V}.pd_range', 'check': 'Binocular PD 50–75 mm adult (40–60 child); mono PD sum = binocular PD ± 1 mm', 'severity': 'warn'},
 {'id': f'rule.{V}.mrp_inclusive_backcalc', 'check': 'MRP-inclusive line: |taxable × (1 + r) − line_total| ≤ ₹0.05 per line and ≤ ₹1 per invoice', 'severity': 'error'},
 {'id': f'rule.{V}.price_le_mrp', 'check': 'Selling price per unit (incl. GST) ≤ MRP printed on the item', 'severity': 'error'},
 {'id': f'rule.{V}.hsn_rate_consistency', 'check': '9001/9003/9004 90 corrective → 5%; 9004 10 sunglasses → 18%; 91xx → 18%; 7117 → 3%; 7018 glass bangles → 0%; 9987 repair → 18% (warn on mismatch; rates verify)', 'severity': 'warn'},
 {'id': f'rule.{V}.composite_spectacles_single_rate', 'check': 'Frame, lens, coatings, fitting on the same spectacles order should carry the same rate (5%); fitting at 18% alongside lenses supplied is a red flag', 'severity': 'warn'},
 {'id': f'rule.{V}.zero_power_sunglasses', 'check': 'Item at 5% under 9004 with no Rx (rx_source = none_plano) and tint/polarised ⇒ likely sunglasses at 18%', 'severity': 'warn'},
 {'id': f'rule.{V}.luxury_tcs_trigger', 'check': 'item_category ∈ {watch, sunglasses, fashion_accessory: handbag} and sale value > ₹10,00,000 ⇒ TCS 1% line present and PAN present', 'severity': 'error'},
 {'id': f'rule.{V}.pan_above_2l', 'check': 'Invoice total > ₹2,00,000 ⇒ customer_pan present (or Form 60)', 'severity': 'warn'},
 {'id': f'rule.{V}.cash_269st', 'check': 'Cash received ≥ ₹2,00,000 against one invoice/customer per day ⇒ flag', 'severity': 'error'},
 {'id': f'rule.{V}.cl_expiry_batch', 'check': 'Contact lens / solution lines carry batch_no and expiry_date > invoice_date (warn if < 180 days)', 'severity': 'warn'},
 {'id': f'rule.{V}.watch_serial', 'check': 'Branded watch lines carry serial no.; same serial must not appear on two sale invoices', 'severity': 'warn'},
 {'id': f'rule.{V}.advance_balance', 'check': 'balance_due = invoice_total − advance_received (± ₹1); advance ≤ invoice_total', 'severity': 'error'},
 {'id': f'rule.{V}.gst_split', 'check': 'Intra-state: CGST = SGST/UTGST (± ₹0.01); inter-state: IGST only; place of supply = delivery state', 'severity': 'error'},
 {'id': f'rule.{V}.composition_no_tax', 'check': 'Bill of supply with composition legend ⇒ no GST amounts; no inter-state place of supply', 'severity': 'error'},
 {'id': f'rule.{V}.mixed_gift_set_rate', 'check': 'Single-price gift set containing items of different rates ⇒ highest rate applied', 'severity': 'warn'},
 {'id': f'rule.{V}.eway_threshold', 'check': 'Inter-state consignment > ₹50,000 of optical/watch/clock goods ⇒ e-way bill number present', 'severity': 'warn'},
 {'id': f'rule.{V}.exchange_not_discount', 'check': 'Taxable value computed before deducting old watch/specs exchange value', 'severity': 'warn'},
]

EDGE = [
 'Zero-power blue-cut "computer glasses" sold without prescription: corrective 5% vs other spectacles/sunglasses 18% — classification uncertain; verify.',
 'Power sunglasses (Rx lenses with tint/polarisation) are corrective (5%) though they look like sunglasses (18%).',
 'Frame sold alone at 5% (9003) vs frame + lenses composite also 5% — but a separately billed "fitting" on customer-owned goods is a service at 18%.',
 'Eye test charged by an optician\'s retail counter may not be exempt healthcare; same test in an eye hospital is exempt. Many shops print "Free" to avoid the question.',
 'Warranty remake/replacement lenses or watch parts given free: no supply to customer; ASC bills the brand; no ITC reversal needed for warranty replacements (verify Circular 195/07/2023).',
 'Watch with 18K gold case is HSN 9101 at 18%, not jewellery at 3%; gold-plated watch must not be described as gold.',
 'Smartwatch classification 8517 vs 9102 — both 18% today, but affects HSN validation and EPR.',
 'Luxury TCS: split invoices to stay below ₹10 lakh are a red flag; TCS base (incl./excl. GST) and whether threshold is per item or per sale — verify.',
 'Exchange offers: GST on full price; brand-funded "₹X off on exchange" may be printed as discount — check scheme terms.',
 'Grey-market/imported watches without importer MRP label or with tampered serials (Gaffar Market type) — Legal Metrology non-compliance; warranty void.',
 'Advance for spectacles (goods) — no GST at receipt; advance for watch overhaul (service) — GST at receipt; mixed order needs split.',
 'Gift set (watch + wallet + sunglasses) at one price = mixed supply → 18% for all; if wallet were 5% and watch 18%, still 18%.',
 'Imitation jewellery vs real: "one gram gold" items contain negligible gold — 7117 at 3%; describing them as "gold" or using 916 marks invites action; e-way bill exemption for chapter 71 may or may not cover 7117 (verify).',
 'Glass/lac bangles nil-rated but bangle boxes, embellished/metal bangles may be 7117 (3%) or other rates.',
 'Contact lens solution HSN varies by brand (3307/3004/3824) — copy the supplier\'s HSN and rate.',
 'Composition optician cannot sell on marketplaces to other states and cannot charge GST; lab purchases at 5% become cost.',
 'Online eyewear: invoice may be raised by the store fulfilling home delivery in another state → IGST to customer\'s state.',
 'Kids\' frames under government school eye-screening schemes (B2G) — GST TDS 2% if contract > ₹2.5 lakh.',
 'Consignment/approval watches not returned within 6 months become deemed supply — invoice required (sec 31(7)).',
]

data = {
 'id': f'vert.{V}', 'name': 'Optical, watches and fashion accessories', 'sector': 'mixed',
 'summary': 'Spectacles (frames + Rx lenses + coatings + fitting), contact lenses & solutions, sunglasses, eye testing; watches, smartwatches, clocks and their repair/service; imitation jewellery, bangles and fashion accessories. Billing ranges from a ghadi-saaz kiosk\'s kacha slip and a town optician\'s order envelope (Rx + advance) to national chains with SAP/POS, luxury boutiques collecting 1% TCS on watches > ₹10 lakh, Morbi clock manufacturers issuing IRN invoices and Bhagirath Palace wholesalers billing frames per dozen. Key tax splits after GST 2.0: corrective optical goods 5%, sunglasses/watches/clocks/repairs 18%, imitation jewellery 3%, glass/lac bangles nil (all rates to verify).',
 'subsegments': SUBSEGMENTS,
 'typical_roles': ['role.manufacturer', 'role.importer', 'role.distributor', 'role.wholesaler', 'role.dealer', 'role.retailer', 'role.franchisee', 'role.job_worker', 'role.repairer', 'role.brand_owner', 'role.ecommerce_seller', 'role.d2c_brand'],
 'typical_channels': ['chan.walk_in_counter', 'chan.b2c_retail', 'chan.b2b_credit', 'chan.b2b_cash', 'chan.dealer_network', 'chan.marketplace', 'chan.d2c_website', 'chan.approval_sale', 'chan.consignment', 'chan.modern_trade', 'chan.institutional', 'chan.b2g_tender', 'chan.door_to_door', 'chan.exhibition_fair', 'chan.import'],
 'hsn_sac': HSN,
 'billing_models': ['bm.per_piece', 'bm.mrp_based', 'bm.package', 'bm.job_work_conversion', 'bm.time_based', 'bm.approval_sale', 'bm.consignment_sale', 'bm.barter_exchange', 'bm.emi_instalment', 'bm.margin_scheme', 'bm.subscription'],
 'header_fields': HEADER,
 'line_item_fields': LINE,
 'charge_elements': CH,
 'uses_universal_charges': ['chg.mrp', 'chg.base_price', 'chg.trade_discount', 'chg.cash_discount', 'chg.quantity_discount', 'chg.scheme_discount', 'chg.special_discount', 'chg.festive_offer_discount', 'chg.coupon_discount', 'chg.loyalty_redemption', 'chg.free_goods', 'chg.rate_difference', 'chg.turnover_discount',
                            'chg.freight_outward', 'chg.packing_forwarding', 'chg.insurance_transit', 'chg.delivery_charge', 'chg.cod_fee', 'chg.card_surcharge', 'chg.platform_fee', 'chg.gift_wrapping', 'chg.carry_bag', 'chg.extended_warranty', 'chg.exchange_buyback', 'chg.emi_processing_fee', 'chg.sample_free',
                            'chg.advance_adjusted', 'chg.previous_balance', 'chg.credit_note_adjusted', 'chg.late_payment_interest', 'chg.round_off', 'chg.tax_inclusive_adjustment', 'chg.cgst', 'chg.sgst', 'chg.utgst', 'chg.igst', 'chg.tcs_income_tax', 'chg.tds_income_tax', 'chg.gst_tcs', 'chg.gst_tds'],
 'computation_order': COMPUTATION,
 'documents': DOCUMENTS,
 'taxes': TAXES,
 'compliance': COMPLIANCE,
 'scale_variations': SCALE,
 'role_variations': ROLE,
 'state_variations': STATES,
 'regional_terms': REG_TERMS,
 'detection_signals': DETECT,
 'validation_rules': RULES,
 'example_invoices': EXAMPLES,
 'edge_cases': EDGE,
 'related_verticals': ['vert.jewellery_bullion', 'vert.consumer_electronics_mobile', 'vert.healthcare_hospitals_diagnostics', 'vert.pharma_medical_distribution', 'vert.repair_maintenance_amc', 'vert.ecommerce_marketplace_seller', 'vert.import_export_trade', 'vert.footwear_leather', 'vert.textiles_apparel', 'vert.cosmetics_personal_care', 'vert.stationery_books_toys_gifts'],
 'sources_to_verify': [
  'CBIC rate notifications effective 22 Sep 2025 (GST 2.0) — entries for 9001, 9003, 9004, 91xx, 7117, 7018, 9615, 4202/4203',
  'CBDT notification (Apr 2025) specifying luxury goods > ₹10 lakh for TCS under 206C(1F); Income-tax Act 2025 sec 394 table',
  'CBIC Circular 76/50/2018-GST (TCS not in taxable value) and Circular 195/07/2023-GST (warranty replacements)',
  'CGST Rule 138(14) annexure — e-way bill exemption scope for chapter 71 (7117)',
  'Medical Devices Rules 2017 and CDSCO classification lists for contact lenses, solutions and spectacle lenses',
  'National Commission for Allied and Healthcare Professions Act 2021 — optometry; exemption entry for healthcare services (Notification 12/2017-CTR as amended)',
  'Legal Metrology (Packaged Commodities) Rules 2011 as amended',
  'Customs Tariff (current Finance Act) — BCD on watches, frames, lenses, sunglasses',
 ],
}

if __name__ == '__main__':
    sys.exit(write(data, V))
