V = 'furniture_home_furnishing'


def r2(x):
    return float(f"{x + (1e-9 if x >= 0 else -1e-9):.2f}")


def tax_lines(lines, mode, alloc=None):
    """lines: dicts with qty, rate, disc_pct (optional), gst. alloc: list of (name, amount) charges allocated pro-rata to lines.
    Returns lines (with taxable) and totals."""
    for ln in lines:
        gross = r2(ln['qty'] * ln['rate'])
        ln['amount'] = gross
        d = r2(gross * ln.get('disc_pct', 0) / 100)
        if d:
            ln['discount'] = d
        ln['taxable'] = r2(gross - d)
    base = sum(l['taxable'] for l in lines)
    if alloc:
        for name, amt in alloc:
            run = 0.0
            for i, ln in enumerate(lines):
                share = r2(amt - run) if i == len(lines) - 1 else r2(amt * ln['taxable'] / base)
                run = r2(run + share)
                ln.setdefault('allocated', {})[name] = share
        for ln in lines:
            ln['taxable'] = r2(ln['taxable'] + sum(ln.get('allocated', {}).values()))
    buckets = {}
    for ln in lines:
        buckets.setdefault(ln['gst'], 0.0)
        buckets[ln['gst']] = r2(buckets[ln['gst']] + ln['taxable'])
    tot = {'taxable_by_rate': {f"{k}%": v for k, v in buckets.items()}}
    tax = 0.0
    for rate, val in buckets.items():
        if mode == 'intra':
            half = r2(val * rate / 200)
            tot[f'cgst_{rate}'] = half
            tot[f'sgst_{rate}'] = half
            tax = r2(tax + 2 * half)
        elif mode == 'inter':
            t = r2(val * rate / 100)
            tot[f'igst_{rate}'] = t
            tax = r2(tax + t)
    taxable = r2(sum(buckets.values()))
    tot['total_taxable'] = taxable
    tot['total_tax'] = tax
    gross = r2(taxable + tax)
    tot['gross_total'] = gross
    rounded = float(round(gross))
    tot['round_off'] = r2(rounded - gross)
    tot['invoice_total'] = rounded
    return lines, tot


def build():
    ex = []
    # 1 nano kacha carpenter bill, Lucknow
    l1 = [
        {'desc': 'Wardrobe 7 ft x 8 ft labour (customer ply & sunmica)', 'calc': '7 x 8 = 56 sq ft x 180', 'qty': 56, 'uom': 'unit.sq_foot', 'rate': 180},
        {'desc': 'Loft 7 ft x 2 ft labour', 'calc': '14 sq ft x 120', 'qty': 14, 'uom': 'unit.sq_foot', 'rate': 120},
        {'desc': 'Double bed with box (theka labour)', 'qty': 1, 'uom': 'unit.piece', 'rate': 6500},
        {'desc': 'Helper dihadi 2 din', 'qty': 2, 'uom': 'unit.day', 'rate': 700},
    ]
    for l in l1:
        l['amount'] = l['qty'] * l['rate']
    tot1 = sum(l['amount'] for l in l1)
    ex.append({
        'title': 'Kacha parchi of a labour-only carpenter (badhai), Lucknow',
        'scale': 'scale.nano', 'state': 'state.UP',
        'header': {'doc': 'doc.estimate_kacha_bill', 'issuer': 'Ramesh Vishwakarma, furniture mistri (unregistered, mobile no. only)', 'customer': 'Mrs. Srivastava, Gomti Nagar', 'gstin': None,
                   'material_supplied_by': 'customer', 'written_in': 'Hindi on a parchi pad, partly Hinglish'},
        'lines': l1,
        'totals': {'kul_majduri': tot1, 'less_advance_bayana': 5000, 'balance': tot1 - 5000, 'settled_after_bargain': 14500, 'kam_kiya_discount': tot1 - 5000 - 14500, 'gst': 0, 'payment': 'cash / UPI to personal account'},
        'notes': 'Printed as "Hisab: almari 56 sq fit x 180 = 10080, taand 14 x 120 = 1680, palang box theka 6500, helper 2 din 1400, kul 19660, bayana 5000 mila, baki 14660 -> 14500 final". Service below Rs 20 L threshold => no GST; no HSN/SAC; customer bought ply/sunmica/Fevicol/kabze herself on a Kanpur-road hardware shop bill.'
    })
    # 2 Kirti Nagar showroom, Delhi B2C
    l2 = [
        {'desc': 'Sheesham 3+1+1 sofa set, velvet upholstery', 'hsn': '9401', 'qty': 1, 'uom': 'unit.set', 'rate': 58000, 'disc_pct': 5, 'gst': 18},
        {'desc': 'Centre table sheesham with glass top', 'hsn': '9403', 'qty': 1, 'uom': 'unit.piece', 'rate': 12500, 'disc_pct': 5, 'gst': 18},
        {'desc': 'Delivery & carrying to 3rd floor (no lift)', 'hsn': '9401', 'qty': 1, 'uom': 'unit.unit_generic', 'rate': 2100, 'gst': 18, 'note': 'composite with furniture => principal rate'},
    ]
    l2, t2 = tax_lines(l2, 'intra')
    t2['less_booking_advance'] = 20000
    t2['balance_on_delivery'] = r2(t2['invoice_total'] - 20000)
    ex.append({
        'title': 'Kirti Nagar furniture showroom, B2C tax invoice (Delhi)', 'scale': 'scale.small', 'state': 'state.DL',
        'header': {'doc': 'doc.tax_invoice', 'software': 'Busy / Tally', 'invoice_no': 'KN/25-26/1187', 'place_of_supply': '07-Delhi', 'customer_type': 'cust.b2c_consumer', 'floor_and_lift': '3rd floor, no lift'},
        'lines': l2, 'totals': t2,
        'notes': 'Discount 5% shown on invoice before supply => reduces value. Advance on goods: no GST at receipt (verify). Below Delhi intra-state e-way bill limit (see 06_states). Cushions given free (part of single supply).'
    })
    # 3 Bengaluru modular kitchen + wardrobes works contract
    l3 = [
        {'desc': 'Kitchen base units, 18 mm BWP ply, laminate', 'qty': 14, 'uom': 'unit.running_foot', 'rate': 2200, 'disc_pct': 10, 'gst': 18},
        {'desc': 'Kitchen wall units', 'qty': 10, 'uom': 'unit.running_foot', 'rate': 1800, 'disc_pct': 10, 'gst': 18},
        {'desc': 'Kitchen loft units', 'qty': 10, 'uom': 'unit.running_foot', 'rate': 900, 'disc_pct': 10, 'gst': 18},
        {'desc': 'Tall unit (pantry) with pull-out', 'qty': 1, 'uom': 'unit.piece', 'rate': 32000, 'disc_pct': 10, 'gst': 18},
        {'desc': 'Acrylic shutter upgrade', 'qty': 48, 'uom': 'unit.sq_foot', 'rate': 350, 'disc_pct': 10, 'gst': 18},
        {'desc': 'Quartz countertop (2 ft depth)', 'qty': 14, 'uom': 'unit.running_foot', 'rate': 1250, 'gst': 18},
        {'desc': 'Tandem drawers (Hettich)', 'qty': 3, 'uom': 'unit.piece', 'rate': 6500, 'gst': 18},
        {'desc': 'Corner carousel', 'qty': 1, 'uom': 'unit.piece', 'rate': 14000, 'gst': 18},
        {'desc': 'Wardrobes 2 nos 8 ft x 7 ft (front area 112 sq ft), HDHMR + laminate', 'qty': 112, 'uom': 'unit.sq_foot', 'rate': 1450, 'disc_pct': 10, 'gst': 18},
        {'desc': 'Installation, transport, site cleaning', 'qty': 1, 'uom': 'unit.unit_generic', 'rate': 0, 'gst': 18},
    ]
    l3, t3 = tax_lines(l3, 'intra')
    adv = 50000.0
    t3['advance_received_incl_gst_booking'] = adv
    t3['advance_received_incl_gst_production_stage'] = 150000.0
    t3['balance_payable'] = r2(t3['invoice_total'] - adv - 150000)
    ex.append({
        'title': 'Modular kitchen + wardrobes, works contract invoice (Bengaluru interior firm)', 'scale': 'scale.medium', 'state': 'state.KA',
        'header': {'doc': 'doc.tax_invoice', 'sac': '9954 (works contract, verify 6-digit)', 'software': 'Zoho Books / ERPNext', 'place_of_supply': '29-Karnataka (site)', 'e_invoice': 'not required (AATO < 5 cr) — check', 'payment_terms': '10% booking, 50% production, 40% before installation'},
        'lines': l3, 'totals': t3,
        'notes': 'Built-in kitchen and wardrobes fixed to walls with supplier material => works contract at 18%; GST on advances already paid via receipt vouchers / stage invoices — final invoice shows full value and adjusts tax already discharged (avoid double tax). Customer cannot take ITC (17(5)(d)) even if business.'
    })
    # 4 office furniture MH -> TS B2B inter-state
    l4 = [
        {'desc': 'Ergonomic mesh chair, height adjustable', 'hsn': '940130', 'qty': 120, 'uom': 'unit.piece', 'rate': 8400, 'disc_pct': 12, 'gst': 18},
        {'desc': 'Linear workstation 1200x600, metal frame', 'hsn': '940310', 'qty': 60, 'uom': 'unit.piece', 'rate': 18500, 'disc_pct': 12, 'gst': 18},
        {'desc': 'Mobile pedestal 3-drawer', 'hsn': '940310', 'qty': 60, 'uom': 'unit.piece', 'rate': 6200, 'disc_pct': 12, 'gst': 18},
        {'desc': 'Installation & cable management (composite with goods)', 'hsn': '940310', 'qty': 1, 'uom': 'unit.unit_generic', 'rate': 60000, 'gst': 18},
        {'desc': 'Freight Pune to Hyderabad (2 x 32 ft containers)', 'hsn': '940310', 'qty': 1, 'uom': 'unit.unit_generic', 'rate': 35000, 'gst': 18},
    ]
    l4, t4 = tax_lines(l4, 'inter')
    tds = r2(t4['total_taxable'] * 0.001)
    t4['tds_194q_by_buyer_0_1pct'] = tds
    t4['net_receivable_after_tds'] = r2(t4['invoice_total'] - tds)
    ex.append({
        'title': 'Office furniture manufacturer to corporate, inter-state, e-invoice (Pune to Hyderabad)', 'scale': 'scale.large', 'state': 'state.MH',
        'header': {'doc': 'doc.tax_invoice', 'irn': 'e-invoice IRN + QR (AATO > 5 cr)', 'eway_bill': 'Part A by supplier, Part B 2 vehicles', 'software': 'SAP Business One / Oracle', 'po_ref': 'PO/FAC/2026/4471',
                   'place_of_supply': '36-Telangana', 'customer_type': 'cust.b2b_registered', 'hsn_digits': 6},
        'lines': l4, 'totals': t4,
        'notes': 'Trade discount 12% on invoice. Freight and installation included in value (sec 15). Buyer (turnover > 10 cr, purchases > 50 L) deducts TDS 194Q (it_1961) / section 393 purchase of goods (it_2025, verify sl. no.) at 0.1% on value excluding GST — shown here assuming the 50 L threshold already crossed. Payment within 45 days if supplier is MSE (Udyam).'
    })
    # 5 Panipat home textiles wholesaler -> Kochi retailer
    l5 = [
        {'desc': 'Double bedsheet with 2 pillow covers, cotton 144 TC (set)', 'hsn': '6302', 'qty': 200, 'uom': 'unit.set', 'rate': 850, 'gst': 5},
        {'desc': 'Mink blanket double ply (per piece value > 2,500)', 'hsn': '6301', 'qty': 40, 'uom': 'unit.piece', 'rate': 2750, 'gst': 18},
        {'desc': 'Cushion covers 16x16 in', 'hsn': '6304', 'qty': 500, 'uom': 'unit.piece', 'rate': 120, 'gst': 5},
        {'desc': 'Handloom cotton dhurrie 4x6 ft (24 sq ft @ 95)', 'hsn': '5702', 'qty': 30, 'uom': 'unit.piece', 'rate': 2280, 'gst': 5},
    ]
    l5, t5 = tax_lines(l5, 'inter', alloc=[('freight', 6500.0)])
    t5['cash_discount_note'] = '2% CD if paid within 7 days — given later by credit note; reduces value only if agreed upfront and ITC reversed by buyer (sec 15(3)(b))'
    ex.append({
        'title': 'Panipat home-furnishing wholesaler to Kochi retailer, multi-rate made-ups (inter-state)', 'scale': 'scale.small', 'state': 'state.HR',
        'header': {'doc': 'doc.tax_invoice', 'software': 'Marg / Tally', 'place_of_supply': '32-Kerala', 'eway_bill': 'required (> Rs 50,000 inter-state)', 'transport': 'LR via Panipat-Kochi road transporter, to-pay freight recovered on invoice'},
        'lines': l5, 'totals': t5,
        'notes': 'Freight Rs 6,500 charged on invoice is allocated pro-rata to lines (forms part of value of each supply). Blanket at 2,750 per piece crosses the 2,500 per-piece threshold => 18% (verify that threshold covers made-ups); allocated freight could push a line near 2,500 over — per-piece test should use transaction value per piece (practice varies, verify).'
    })
    # 6 Chennai curtain shop
    l6 = [
        {'desc': 'Made-up curtains: 8 panels American pleat (fabric 24 m @ 450 + lining 24 m @ 120 + stitching 8 x 250), value per panel 1,960', 'hsn': '6303', 'qty': 8, 'uom': 'unit.piece', 'rate': 1960, 'gst': 5},
        {'desc': 'Aluminium curtain track with runners', 'hsn': '7610', 'qty': 16, 'uom': 'unit.running_foot', 'rate': 180, 'gst': 18},
        {'desc': 'Track fitting (drilling, brackets)', 'hsn': '7610', 'qty': 1, 'uom': 'unit.unit_generic', 'rate': 1200, 'gst': 18},
    ]
    l6, t6 = tax_lines(l6, 'intra')
    ex.append({
        'title': 'Curtain and furnishing shop, T. Nagar Chennai (micro, regular GST)', 'scale': 'scale.micro', 'state': 'state.TN',
        'header': {'doc': 'doc.tax_invoice', 'software': 'Vyapar', 'place_of_supply': '33-Tamil Nadu', 'hsn_digits': 4},
        'lines': l6, 'totals': t6,
        'notes': 'Curtains billed as finished made-ups: fabric, lining and stitching merged into per-panel value (1,960 <= 2,500 => 5%). Track and fitting are separately priced => separate supply at 18%. If the shop billed fabric 5% + stitching separately on customer fabric, stitching = tailoring service (verify rate).'
    })
    # 7 Bhadohi carpet export under LUT
    fx = 88.0
    sq = 8 * 10
    usd = [{'desc': 'Hand-knotted wool carpet 8x10 ft, 9/40 quality', 'hsn': '5701', 'qty': 12, 'uom': 'unit.piece', 'rate_usd': sq * 14.0},
           {'desc': 'Hand-woven flat-weave dhurrie 5x8 ft', 'hsn': '5702', 'qty': 60, 'uom': 'unit.piece', 'rate_usd': 40 * 3.25}]
    for l in usd:
        l['amount_usd'] = r2(l['qty'] * l['rate_usd'])
        l['amount_inr'] = r2(l['amount_usd'] * fx)
    fob = r2(sum(l['amount_usd'] for l in usd))
    ex.append({
        'title': 'Bhadohi carpet exporter, export invoice under LUT (zero-rated)', 'scale': 'scale.medium', 'state': 'state.UP',
        'header': {'doc': 'doc.export_invoice', 'terms': 'FOB Nhava Sheva', 'lut': 'LUT ARN quoted; "Supply meant for export under LUT without payment of IGST"', 'currency': 'USD', 'exchange_rate': f'{fx} (illustrative; use CBIC notified customs rate for shipping bill)', 'rcmc': 'CEPC member'},
        'lines': usd,
        'totals': {'fob_usd': fob, 'fob_inr': r2(fob * fx), 'igst': 0, 'docs': ['doc.packing_list', 'doc.certificate_of_origin', 'doc.shipping_bill', 'doc.ebrc']},
        'notes': 'Carpet rate per sq ft x size: 80 sq ft x USD 14 = USD 1,120 per carpet. Packing list gives bale-wise sizes and weights; buyers often want GoodWeave/child-labour-free labels. Zero-rated: refund of accumulated ITC or export under LUT.'
    })
    return ex
