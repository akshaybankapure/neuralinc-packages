import math
def r2(x): return float(f"{x + (1e-9 if x >= 0 else -1e-9):.2f}")

def b2c_inclusive(lines, intra=True):
    out, tot = [], {'gross_mrp': 0, 'discount': 0, 'taxable': 0, 'cgst': 0, 'sgst': 0, 'igst': 0, 'nil_value': 0}
    slab = {}
    for (name, hsn, mrp, qty, d, r) in lines:
        gross = r2(mrp * qty); disc = r2(gross * d / 100); net = r2(gross - disc)
        taxable = r2(net / (1 + r / 100)); half = r2(taxable * r / 200)
        cg = sg = half if intra else 0; ig = 0 if intra else r2(taxable * r / 100)
        lt = r2(taxable + cg + sg + ig)
        out.append({'item': name, 'hsn': hsn, 'mrp': mrp, 'qty': qty, 'disc_pct': d, 'net_incl': net, 'gst_rate': r,
                    'taxable_value': taxable, 'cgst': cg, 'sgst': sg, 'igst': ig, 'line_total': lt})
        tot['gross_mrp'] += gross; tot['discount'] += disc; tot['taxable'] += taxable; tot['cgst'] += cg; tot['sgst'] += sg; tot['igst'] += ig
        if r == 0: tot['nil_value'] += taxable
        s = slab.setdefault(str(r), {'taxable': 0, 'tax': 0}); s['taxable'] = r2(s['taxable'] + taxable); s['tax'] = r2(s['tax'] + cg + sg + ig)
    tot = {k: r2(v) for k, v in tot.items()}
    pre = r2(tot['taxable'] + tot['cgst'] + tot['sgst'] + tot['igst'])
    tot['total_before_round_off'] = pre; tot['round_off'] = r2(round(pre) - pre); tot['grand_total'] = round(pre)
    tot['tax_summary_by_rate'] = slab
    return out, tot

def b2b(lines, intra=True, cd_pct=0, freight=0, freight_rate=None):
    """lines: (name, hsn, mrp, qty, free, rate, sch_pct, disc_pct, r)"""
    out, tot = [], {'gross': 0, 'scheme': 0, 'discount': 0, 'cash_discount': 0, 'taxable': 0, 'cgst': 0, 'sgst': 0, 'igst': 0}
    slab = {}
    for (name, hsn, mrp, qty, free, rate, sp, dp, r) in lines:
        gross = r2(rate * qty); sch = r2(gross * sp / 100); dis = r2((gross - sch) * dp / 100)
        cd = r2((gross - sch - dis) * cd_pct / 100); taxable = r2(gross - sch - dis - cd)
        if intra:
            cg = sg = r2(taxable * r / 200); ig = 0
        else:
            cg = sg = 0; ig = r2(taxable * r / 100)
        lt = r2(taxable + cg + sg + ig)
        out.append({'item': name, 'hsn': hsn, 'mrp': mrp, 'qty': qty, 'free_qty': free, 'rate': rate, 'gross': gross, 'scheme_pct': sp, 'scheme_amt': sch,
                    'disc_pct': dp, 'disc_amt': dis, 'cd_pct': cd_pct, 'cd_amt': cd, 'taxable_value': taxable, 'gst_rate': r, 'cgst': cg, 'sgst': sg, 'igst': ig, 'line_total': lt})
        for k, v in (('gross', gross), ('scheme', sch), ('discount', dis), ('cash_discount', cd), ('taxable', taxable), ('cgst', cg), ('sgst', sg), ('igst', ig)):
            tot[k] += v
        s = slab.setdefault(str(r), {'taxable': 0, 'tax': 0}); s['taxable'] = r2(s['taxable'] + taxable); s['tax'] = r2(s['tax'] + cg + sg + ig)
    if freight:
        fr = freight_rate
        tot['freight'] = freight
        ft = r2(freight * fr / 100)
        if intra: tot['cgst'] += ft / 2; tot['sgst'] += ft / 2
        else: tot['igst'] += ft
        tot['taxable'] += freight
        s = slab.setdefault(str(fr), {'taxable': 0, 'tax': 0}); s['taxable'] = r2(s['taxable'] + freight); s['tax'] = r2(s['tax'] + ft)
    tot = {k: r2(v) for k, v in tot.items()}
    pre = r2(tot['taxable'] + tot['cgst'] + tot['sgst'] + tot['igst'])
    tot['total_before_round_off'] = pre; tot['round_off'] = r2(round(pre) - pre); tot['grand_total'] = round(pre)
    tot['tax_summary_by_rate'] = slab
    return out, tot

def ptr(mrp, r, margin): return r2(mrp / (1 + r / 100) * (1 - margin / 100))

def examples():
    EX = []
    # 1 nano kacha
    lines = [
        {'item': 'Kajal (stick-free, tin) MRP 60', 'qty': 2, 'mrp': 60, 'rate_charged': 55, 'amount': 110},
        {'item': 'Nail polish MRP 45', 'qty': 3, 'mrp': 45, 'rate_charged': 40, 'amount': 120},
        {'item': 'Fairness/skin cream 50 g MRP 99', 'qty': 1, 'mrp': 99, 'rate_charged': 95, 'amount': 95},
        {'item': 'Shampoo sachets (lad/strip of 16 x Rs 2)', 'qty': 1, 'unit': 'strip', 'mrp': 32, 'rate_charged': 30, 'amount': 30},
        {'item': 'Bindi patta (tikli) MRP 20', 'qty': 2, 'mrp': 20, 'rate_charged': 20, 'amount': 40},
        {'item': 'Coconut hair oil 100 ml MRP 62', 'qty': 1, 'mrp': 62, 'rate_charged': 60, 'amount': 60},
        {'item': 'Mehendi cone', 'qty': 4, 'mrp': 15, 'rate_charged': 12.5, 'amount': 50, 'note': '"4 cone 50"'},
    ]
    EX.append({'title': 'Kacha parchi — village/small-town cosmetic & bangle (manihari) shop, Gorakhpur', 'scale': 'scale.nano', 'state': 'state.UP',
        'header': {'bill_kind': 'kacha_estimate', 'shop': 'Maa Durga Cosmetic & Choodi Bhandar (unregistered, turnover ~Rs 12 L)', 'gstin': None, 'bill_no': '47 (carbon-copy book)', 'date': '2026-11-02',
                   'customer': 'name not written', 'language': 'Hindi, handwritten', 'price_basis': 'mrp_inclusive'},
        'lines': lines,
        'totals': {'sum': 505, 'kasar_round_down': -5, 'amount_received_cash': 500, 'gst': 0},
        'notes': 'Unregistered shop below Rs 40 L threshold: no GST charged, no HSN, no tax line. Prices are at or below MRP; kajal (non-pencil) and bindi are nil-rated anyway. Stock bought in cash from Sahebganj wholesale market on kacha parchis; parchi shows "kul 505 — 500 liye". Parser: detect kacha by absence of GSTIN/tax, words like "kul", "liye", "baki".'})
    # 2 small retail Pune
    L, T = b2c_inclusive([
        ('Anti-dandruff shampoo 340 ml', '3305', 399, 1, 10, 5),
        ('Toilet soap 4 x 125 g value pack', '3401', 240, 1, 10, 5),
        ('Toothpaste 150 g', '3306', 125, 2, 0, 5),
        ('Matte lipstick 4.2 g (shade 102)', '3304', 649, 1, 10, 18),
        ('Eau de parfum 100 ml', '3303', 1299, 1, 15, 18),
        ('Deodorant body spray 150 ml', '3307', 260, 1, 10, 18),
        ('Kumkum 10 g', '3304', 30, 1, 0, 0),
    ])
    EX.append({'title': 'POS tax invoice — cosmetic & gift store, Pune (MRP-inclusive, mixed 0/5/18%)', 'scale': 'scale.small', 'state': 'state.MH',
        'header': {'bill_kind': 'tax_invoice', 'seller': 'Shringar Cosmetics (proprietorship, regular GSTIN 27xxxxx)', 'invoice_no': 'SC/26-27/04187', 'date': '2026-10-18',
                   'customer': 'Walk-in (B2C), mobile 98XXXXXX21', 'software': 'Marg/Vyapar-style POS', 'place_of_supply': 'state.MH', 'price_basis': 'mrp_inclusive'},
        'lines': L, 'totals': T,
        'notes': 'Taxable = (MRP x qty - discount)/(1+rate). Shampoo, soap, toothpaste at 5%% after GST 2.0; lipstick, perfume, deodorant 18%%; kumkum nil. Bill prints "You saved Rs %s". HSN 4-digit (AATO < Rs 5 cr).' % T['discount']})
    # 3 distributor Ahmedabad -> retailer
    sh = ptr(199, 5, 20); ho = ptr(210, 5, 18); fc = ptr(299, 18, 25); tc = ptr(245, 5, 20); lp = ptr(149, 5, 15)
    L, T = b2b([
        ('Shampoo 180 ml (12+1 scheme)', '330510', 199, 24, 2, sh, 0, 0, 5),
        ('Coconut hair oil 300 ml (TPR 3%)', '330590', 210, 36, 0, ho, 3, 0, 5),
        ('Moisturising face cream 50 g', '330499', 299, 12, 0, fc, 0, 2, 18),
        ('Talcum powder 300 g', '330491', 245, 12, 0, tc, 0, 0, 5),
        ('Glycerine soap 75 g x 3', '340111', 149, 24, 0, lp, 0, 0, 5),
    ], intra=True, cd_pct=1)
    EX.append({'title': 'Distributor tax invoice to cosmetic retailer, Ahmedabad (PTR, free goods, TPR, CD)', 'scale': 'scale.medium', 'state': 'state.GJ',
        'header': {'bill_kind': 'tax_invoice', 'seller': 'Shreeji Distributors (regular, Busy/Tally + company DMS)', 'invoice_no': 'SD/2627/11952', 'date': '2026-11-12',
                   'buyer': 'Krishna Cosmetics, Maninagar (GSTIN 24xxxxx)', 'beat_route': 'Thu - Maninagar', 'salesman': 'DSR-07', 'credit_days': 14, 'price_basis': 'tax_exclusive',
                   'place_of_supply': 'state.GJ'},
        'lines': L, 'totals': T,
        'notes': 'PTR = MRP/(1+GST) x (1 - retailer margin): shampoo %.2f (20%%), hair oil %.2f (18%%), face cream %.2f (25%%), talc %.2f (20%%), soap %.2f (15%%). 2 free shampoos at zero value (12+1). CD 1%% on invoice reduces taxable value. Value < Rs 50,000 so no e-way bill. Distributor claims the 2 free units and 3%% TPR from the company via claim credit note.' % (sh, ho, fc, tc, lp)})
    # 4 manufacturer HP -> super stockist PB, IGST, IRN
    def pss(m, r): return r2(m / (1 + r / 100) * 0.80 * 0.92 * 0.96)
    L, T = b2b([
        ('Toilet soap 4 x 100 g (24 packs/case)', '340111', 180, 2400, 0, pss(180, 5), 0, 1.5, 5),
        ('Shampoo 650 ml (12/case)', '330510', 599, 480, 0, pss(599, 5), 0, 1.5, 5),
        ('Toothpaste 200 g (48/case)', '330610', 140, 1440, 0, pss(140, 5), 0, 1.5, 5),
        ('Body lotion 400 ml (24/case)', '330499', 425, 360, 0, pss(425, 18), 0, 1.5, 18),
        ('Deodorant 150 ml (48/case)', '330720', 299, 600, 0, pss(299, 18), 0, 1.5, 18),
    ], intra=False)
    EX.append({'title': 'Manufacturer e-invoice, Baddi (HP) to super stockist, Ludhiana (IGST, e-way bill)', 'scale': 'scale.large', 'state': 'state.HP',
        'header': {'bill_kind': 'tax_invoice', 'seller': 'XYZ Consumer Care Ltd, Baddi plant (SAP S/4HANA)', 'invoice_no': 'BD2627000781', 'date': '2026-12-03',
                   'buyer': 'Super stockist, Ludhiana (GSTIN 03xxxxx)', 'place_of_supply': 'state.PB', 'irn_ack': 'IRN generated (64-char hash), Ack No 1126xxxxxxxxx, signed QR printed',
                   'e_way_bill': 'EWB generated, ~150 km, valid 1 day', 'transport': 'Truck PB-10-xx-xxxx, LR attached', 'terms': 'FOR destination; 21 days credit', 'price_basis': 'tax_exclusive'},
        'lines': L, 'totals': T,
        'notes': 'Price to super stockist = MRP/(1+GST) x 0.80 (retailer 20%) x 0.92 (distributor 8%) x 0.96 (SS 4%); 1.5% special on-invoice discount. 6-digit HSN (AATO > Rs 5 cr). Inter-state: IGST only. Buyer with turnover > Rs 10 cr deducts TDS 0.1% u/s 194Q (it_2025 section 393(1) table — verify sl. no.) on purchases above Rs 50 L in the year; no TCS (206C(1H) omitted). Legacy: Baddi units enjoyed area-based excise exemption pre-GST; a GST budgetary-support refund scheme ran for remaining eligibility (verify if any unit still eligible in FY 2026-27).'})
    # 5 salon professional distributor Hyderabad
    rp = r2(750 / 1.05 * 0.70)
    L, T = b2b([
        ('Professional shampoo 1000 ml back-bar (professional use only)', '330510', None, 6, 0, 950.00, 0, 10, 5),
        ('Permanent hair colour tube 60 g', '330590', None, 40, 4, 310.00, 0, 10, 18),
        ('Cream developer 6% 1000 ml', '330590', None, 6, 0, 420.00, 0, 10, 18),
        ('Keratin smoothening kit (salon)', '330590', None, 2, 0, 2800.00, 0, 10, 18),
        ('Retail shampoo 250 ml (MRP 750) for salon shelf', '330510', 750, 12, 0, rp, 0, 0, 5),
    ], intra=True)
    EX.append({'title': 'Professional-channel distributor to salon, Hyderabad (back-bar packs without MRP + retail packs)', 'scale': 'scale.small', 'state': 'state.TS',
        'header': {'bill_kind': 'tax_invoice', 'seller': 'Salon Pro Distributors, Begum Bazar (regular, Tally)', 'invoice_no': 'SPD/26-27/1408', 'date': '2026-09-29',
                   'buyer': 'Glow Unisex Salon, Kukatpally (GSTIN 36xxxxx; pays 5% on services without ITC)', 'channel_class': 'salon_professional', 'credit_days': 30, 'price_basis': 'tax_exclusive', 'place_of_supply': 'state.TS'},
        'lines': L, 'totals': T,
        'notes': 'Back-bar packs carry "for professional use only — not for retail sale" and no MRP; 10%% professional discount. Hair colour 4+40 = 10%% free (4 free tubes, zero value). Retail packs at 30%% off MRP ex-GST (rate %.2f). Hair colour and developer assumed 18%% (only hair oil/shampoo moved to 5%% — verify). The salon cannot take ITC (5%% no-ITC service rate), so GST on this bill is its cost.' % rp})
    # 6 composition ayurvedic store Kozhikode
    items = [('Ayurvedic hair oil (kesh taila) 200 ml', 240, 2), ('Kumkumadi tailam 10 ml', 450, 1), ('Herbal face wash 100 ml', 175, 1), ('Coconut oil 500 ml', 210, 1), ('Ayurvedic tooth powder 100 g', 60, 2)]
    ls = []; s = 0
    for n, m, q in items:
        g = m * q; d = r2(g * 0.05); net = r2(g - d); s += net
        ls.append({'item': n, 'mrp': m, 'qty': q, 'disc_pct': 5, 'amount': net})
    s = r2(s)
    EX.append({'title': 'Bill of supply — composition ayurvedic & cosmetic store, Kozhikode', 'scale': 'scale.micro', 'state': 'state.KL',
        'header': {'bill_kind': 'bill_of_supply', 'seller': 'Sree Vaidya Ayurveda Stores (composition, GSTIN 32xxxxx)', 'bill_no': 'BS/0961', 'date': '2026-08-21', 'customer': 'Walk-in',
                   'legend': 'composition taxable person, not eligible to collect tax on supplies', 'language': 'Malayalam + English, Vyapar app'},
        'lines': ls,
        'totals': {'sum': s, 'round_off': r2(round(s) - s), 'grand_total': round(s), 'tax_on_bill': 0, 'composition_tax_borne_by_shop_on_this_sale': r2(round(s) * 0.01), 'composition_tax_note': '1% of turnover (0.5% CGST + 0.5% SGST) paid by the shop via CMP-08, not collected'},
        'notes': 'Composition dealer: no tax shown, no ITC. Mix of ayurvedic medicaments (drug-licensed taila, 3004) and cosmetics (face wash 3304/3401) — classification matters only to the supplier, not on this bill. Coconut oil in small packs: classification dispute (1513 edible vs 3305 hair oil) now rate-neutral at 5% after GST 2.0 (verify).'})
    return EX
