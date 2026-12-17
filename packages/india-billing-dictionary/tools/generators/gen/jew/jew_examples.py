from decimal import Decimal as D, ROUND_HALF_UP

def r2(x):
    return float(D(str(x)).quantize(D('0.01'), rounding=ROUND_HALF_UP))

def r3(x):
    return float(D(str(x)).quantize(D('0.001'), rounding=ROUND_HALF_UP))

def rr(x, to=1):
    return float((D(str(x)) / D(to)).quantize(D('1'), rounding=ROUND_HALF_UP) * D(to))

V = 'jewellery_bullion'
EX = []

# ---- 1. Mumbai small showroom: 22K necklace + old gold exchange ----
rate22, rate24 = 12100.0, 13200.0
gross, stone = 38.450, 2.150
net = r3(gross - stone)
metal = r2(net * rate22)
mc = r2(metal * 0.12)
stone_ct = r2(stone / 0.2)
stone_val = r2(stone_ct * 800)
hm = 45.0
taxable = r2(metal + mc + stone_val + hm)
cg = r2(taxable * 0.015); sg = cg
inv = r2(taxable + cg + sg)
og_gross, og_less = 20.000, 0.400
og_net = r3(og_gross - og_less)
og_fine = r3(og_net * 0.840)
og_val = r2(og_fine * rate24 * 0.98)
bal = r2(inv - og_val)
payable = rr(bal)
EX.append({
    'title': '22K kundan-stone necklace with old-gold exchange, Zaveri Bazaar / Mumbai showroom (tax invoice + URD voucher)',
    'scale': 'scale.small', 'state': 'state.MH', 'role': 'role.retailer',
    'header': {'document_kind': 'tax_invoice', 'invoice_no': 'ZB/25-26/04187', 'date': '2026-12-14', 'gstin_seller': '27AAAFZ1234K1Z5', 'place_of_supply': '27-Maharashtra',
               'rate_board': '24K 1,32,000/10g | 22K 1,21,000/10g (illustrative)', 'customer_pan': 'ABCPD1234E', 'bis_registration_no': 'HM/C-5190xxxx', 'old_gold_voucher_no': 'URD/0912'},
    'lines': [
        {'item': '22K Necklace (stone)', 'hsn': '7113', 'purity': '22K/916', 'huid': 'K7M2Q9', 'pieces': 1, 'gross_wt_g': gross, 'stone_wt_g': stone, 'net_wt_g': net,
         'rate_per_10g': 121000, 'metal_value': metal, 'making': {'basis': '12% of metal value', 'amount': mc},
         'stone': {'ct': stone_ct, 'rate_per_ct': 800, 'amount': stone_val}, 'hallmark': hm, 'taxable_value': taxable}],
    'totals': {'taxable_value': taxable, 'cgst_1_5': cg, 'sgst_1_5': sg, 'invoice_value': inv,
               'less_old_gold': {'gross_g': og_gross, 'less_g': og_less, 'net_g': og_net, 'tested_purity_pct': 84.0, 'fine_g': og_fine,
                                 'rate_24k_per_g': rate24, 'melting_deduction_pct': 2, 'value': og_val},
               'balance': bal, 'round_off': r2(payable - bal), 'amount_paid_card': payable, 'cash_received': 0},
    'notes': 'GST on full invoice value before old-gold deduction (old gold = consideration in kind). Invoice > Rs 2 L: PAN captured. Separate URD purchase voucher for old gold (no GST, no RCM). Stone 2.150 g = 10.75 ct. Printed via jewellery ERP (e.g. Tally add-on / Jwelly / Gati-style software) with tag no.'
})

# ---- 2. Nano kacha: village sonar, Rajasthan, silver payal + nose pin, old silver ----
s_rate_g = 160.0
payal_net = 112.500
payal_val = r2(payal_net * s_rate_g)
payal_lab = r2(payal_net * 15)
nath_net = 1.200
nath_val = r2(nath_net * rate22)
nath_mc = 500.0
old_s_net = 85.000
old_s_fine = r3(old_s_net * 0.70)
old_s_val = r2(old_s_fine * s_rate_g)
tot = r2(payal_val + payal_lab + nath_val + nath_mc - old_s_val)
tot_r = rr(tot, 10)
EX.append({
    'title': 'Kacha parchi of a village sonar, Nagaur district (Rajasthan): silver payal + gold nath, old silver adjusted',
    'scale': 'scale.nano', 'state': 'state.RJ', 'role': 'role.retailer',
    'header': {'document_kind': 'estimate', 'gstin_seller': None, 'printed': 'handwritten on "Shri Ganeshaya Namah" parchi pad', 'rate_board': 'Chandi 1,60,000/kg; Sona 22K 1,21,000/10g (spoken)'},
    'lines': [
        {'item': 'Chandi payal (jodi) x 2 nag', 'net_wt_g': payal_net, 'rate': '160/g', 'value': payal_val, 'majduri': {'basis': 'Rs 15/g', 'amount': payal_lab}},
        {'item': 'Sone ki nath (22K, < 2 g, no HUID)', 'net_wt_g': nath_net, 'rate': '12,100/g', 'value': nath_val, 'ghadai': {'basis': 'flat', 'amount': nath_mc}},
        {'item': 'Less: purani chandi (old silver)', 'net_wt_g': old_s_net, 'tunch_pct': 70, 'fine_g': old_s_fine, 'rate': '160/g fine', 'value': -old_s_val}],
    'totals': {'total': tot, 'rounded_to_10': tot_r, 'cash_received': tot_r, 'gst': 'none (unregistered, turnover < Rs 40 L)'},
    'notes': 'No GSTIN, no HSN, no tax; weights written to 0.1 g on a pocket/electronic scale; total rounded to nearest Rs 10; paid cash (< Rs 2 L). Gold article < 2 g is exempt from mandatory hallmarking. Registered dealers issuing such parchis instead of tax invoices is non-compliance.'
})

# ---- 3. Karigar job work, Coimbatore TN ----
issued_g, issued_purity = 1000.000, 0.995
issued_fine = r3(issued_g * issued_purity)
out_net = 1075.000
out_fine = r3(out_net * 0.916)
allowed = r3(out_fine * 0.01)
fine_bal = r3(issued_fine - out_fine - allowed)
labour = r2(out_net * 180)
jcg = r2(labour * 0.025); jsg = jcg
jtot = r2(labour + jcg + jsg)
tds = r2(labour * 0.01)
EX.append({
    'title': 'Karigar job work: 995 bar converted to 22K machine-cum-hand chains, Coimbatore (TN) - labour invoice + metal account',
    'scale': 'scale.micro', 'state': 'state.TN', 'role': 'role.job_worker',
    'header': {'document_kind': 'tax_invoice', 'job_work_challan_ref': 'JWC/118 (principal, metal issue)', 'principal_gstin': '33AAxxxxxxx1Z2', 'place_of_supply': '33-Tamil Nadu'},
    'lines': [
        {'item': 'Metal issued (995 bar)', 'gross_g': issued_g, 'purity': 995, 'fine_g': issued_fine},
        {'item': '22K chains returned (12 pcs)', 'net_g': out_net, 'purity': 916, 'fine_g': out_fine},
        {'item': 'Allowed wastage 1% of output fine', 'fine_g': allowed},
        {'item': 'Labour on 1,075.000 g @ Rs 180/g', 'sac': '9988', 'taxable_value': labour}],
    'totals': {'taxable_value': labour, 'cgst_2_5': jcg, 'sgst_2_5': jsg, 'invoice_value': jtot,
               'fine_balance_due_to_principal_g': fine_bal, 'tds_194C_by_principal_1pct': tds, 'net_payable_by_principal': r2(jtot - tds)},
    'notes': f'Fine balance = 995.000 - {out_fine} - {allowed} = {fine_bal} g owed back by karigar (carried in metal ledger). Job work ch 71 = 5%. Principal deducts TDS 1% (individual karigar) under 194C (1961) / sec 393 table (2025 Act, verify sl. no.) on labour excl. GST. Principal reports in ITC-04.'
})

# ---- 4. Bullion dealer Ahmedabad -> Jaipur jeweller (IGST) ----
ibja = 13250.0
bar_val = r2(1000.000 * ibja)
prem = 2000.0
coin_val = r2(100.000 * ibja)
coin_prem = r2(10 * 350)
logi = 6000.0
btax = r2(bar_val + prem + coin_val + coin_prem + logi)
igst = r2(btax * 0.03)
btot = r2(btax + igst)
q_tds = r2(btax * 0.001)
EX.append({
    'title': 'Bullion dealer, Manek Chowk Ahmedabad (GJ) to jeweller in Jaipur (RJ): 1 kg 999 bar + 10 x 10 g coins, IGST, e-invoice',
    'scale': 'scale.large', 'state': 'state.GJ', 'role': 'role.wholesaler',
    'header': {'document_kind': 'tax_invoice', 'irn': 'yes (AATO > Rs 5 cr)', 'e_way_bill': 'not required (chapter 71, rule 138(14) annexure)', 'rate_source': 'IBJA AM 999 = 13,250/g (illustrative)',
               'place_of_supply': '08-Rajasthan', 'payment': 'RTGS'},
    'lines': [
        {'item': 'Gold bar 1 kg 999 (bar no. xxxx, refiner assay cert)', 'hsn': '7108', 'fine_g': 1000.000, 'rate_per_g': ibja, 'value': bar_val},
        {'item': 'Premium over IBJA Rs 2,000/kg', 'hsn': '7108', 'value': prem},
        {'item': 'Gold coins 10 g 999 x 10', 'hsn': '7118', 'fine_g': 100.000, 'rate_per_g': ibja, 'value': coin_val},
        {'item': 'Coin minting/packing premium Rs 350 x 10', 'hsn': '7118', 'value': coin_prem},
        {'item': 'Insured secure logistics', 'hsn': '7108', 'value': logi}],
    'totals': {'taxable_value': btax, 'igst_3': igst, 'invoice_value': btot, 'buyer_tds_194Q_0_1pct_if_threshold_crossed': q_tds},
    'notes': 'Buyer (turnover > Rs 10 cr, purchases from seller > Rs 50 L in FY) deducts 0.1% TDS under 194Q (1961) / sec 393 (2025 Act, verify). No 206C(1H) TCS (omitted from 1 Apr 2025). Cash prohibited (269ST).'
})

# ---- 5. Kerala large chain: bangles with scheme redemption ----
k_net = 64.000
k_metal = r2(k_net * rate22)
k_va = r2(k_metal * 0.08)
k_hm = 45.0 * 4
k_bonus = 10000.0
k_tax = r2(k_metal + k_va + k_hm - k_bonus)
k_cg = r2(k_tax * 0.015); k_sg = k_cg
k_inv = r2(k_tax + k_cg + k_sg)
k_inv_r = rr(k_inv)
k_sch = 110000.0
EX.append({
    'title': '22K bangles (4 x 2 pavan) with 11+1 gold savings scheme redemption, Thrissur (Kerala) chain showroom',
    'scale': 'scale.large', 'state': 'state.KL', 'role': 'role.retailer',
    'header': {'document_kind': 'tax_invoice', 'rate_board': '22K Rs 12,100/g = Rs 96,800/pavan (8 g) (illustrative)', 'scheme_account_no': 'GSS-TCR-55120', 'customer_pan': 'AKZPM5678L', 'irn': 'B2C - not required'},
    'lines': [
        {'item': '22K Bangles 4 nos (2 pavan each)', 'hsn': '7113', 'pieces': 4, 'gross_wt_g': k_net, 'net_wt_g': k_net, 'huid': ['P3X8K1', 'P3X8K2', 'P3X8K3', 'P3X8K4'],
         'metal_value': k_metal, 'va': {'pct': 8, 'amount': k_va}, 'hallmark': k_hm},
        {'item': 'Less: scheme bonus (12th instalment by jeweller)', 'amount': -k_bonus}],
    'totals': {'taxable_value': k_tax, 'cgst_1_5': k_cg, 'sgst_1_5': k_sg, 'invoice_value': k_inv, 'round_off': r2(k_inv_r - k_inv), 'invoice_rounded': k_inv_r,
               'less_scheme_instalments_11x10000': k_sch, 'balance_paid_upi_neft': r2(k_inv_r - k_sch)},
    'notes': 'Kerala bills show rate per gram and per pavan; VA (wastage+making) single %. Scheme bonus treated as on-invoice discount (verify). Scheme instalments were receipt-vouchered advances (no GST at receipt for goods - verify). Intra-state gold e-way bill in Kerala applies to movement > Rs 10 L (verify) - not triggered here.'
})

# ---- 6. Delhi listed chain: 18K diamond ring ----
d_rate18 = 9900.0
d_gross, d_ct = 4.250, 0.52
d_net = r3(d_gross - d_ct * 0.2)
d_metal = r2(d_net * d_rate18)
d_mc = r2(d_net * 950)
d_dia = r2(d_ct * 65000)
d_disc = r2(d_dia * 0.20)
d_cert = 1500.0
d_tax = r2(d_metal + d_mc + d_dia - d_disc + d_cert + 45)
d_cg = r2(d_tax * 0.015); d_sg = d_cg
d_inv = r2(d_tax + d_cg + d_sg)
d_inv_r = rr(d_inv)
EX.append({
    'title': '18K diamond ring with IGI certificate and 20% off diamond value, listed national chain, Delhi (POS, SAP-type ERP)',
    'scale': 'scale.enterprise_listed', 'state': 'state.DL', 'role': 'role.retailer',
    'header': {'document_kind': 'tax_invoice', 'invoice_no': 'DL07POS2612140031', 'place_of_supply': '07-Delhi', 'loyalty_id': 'printed', 'buyback_policy': 'Gold 100% exchange / 2% buyback deduction; diamond 80% exchange (illustrative)'},
    'lines': [
        {'item': '18K Diamond Ring', 'hsn': '7113', 'purity': '18K/750', 'huid': 'D4R7T2', 'gross_wt_g': d_gross, 'diamond': {'pcs': 18, 'ct': d_ct, 'colour_clarity': 'GH-VS', 'rate_per_ct': 65000, 'value': d_dia, 'discount_20pct': -d_disc},
         'net_wt_g': d_net, 'rate_per_10g': 99000, 'metal_value': d_metal, 'making': {'basis': 'Rs 950/g', 'amount': d_mc}, 'certification_IGI': d_cert, 'hallmark': 45.0, 'size': 'Ring 13'}],
    'totals': {'taxable_value': d_tax, 'cgst_1_5': d_cg, 'sgst_1_5': d_sg, 'invoice_value': d_inv, 'round_off': r2(d_inv_r - d_inv), 'amount_paid_card': d_inv_r},
    'notes': 'Diamond 0.52 ct deducted as 0.104 g. Enterprise POS prints price breakup (gold, making, diamond, certificate) per CCPA/consumer norms, HUID, BIS logo, buyback terms. Below Rs 2 L, PAN not mandatory.'
})

# ---- 7. Agra silver payal wholesale by touch (UP intra-state) ----
p_net = 5000.000
p_touch = 0.75
p_fine = r3(p_net * p_touch)
p_val = r2(p_fine * s_rate_g)
p_cg = r2(p_val * 0.015)
p_inv = r2(p_val + 2 * p_cg)
EX.append({
    'title': 'Silver payal wholesale by touch, Agra manufacturer to Lucknow retailer (UP intra-state), labour taken in fine',
    'scale': 'scale.small', 'state': 'state.UP', 'role': 'role.manufacturer',
    'header': {'document_kind': 'tax_invoice', 'place_of_supply': '09-Uttar Pradesh', 'software': 'Busy / Marg with weight columns', 'payment': 'NEFT; fine settled partly in old silver (fine balance)'},
    'lines': [
        {'item': 'Chandi payal assorted (actual purity ~70%)', 'hsn': '7113', 'net_wt_g': p_net, 'billing_touch_pct': 75, 'fine_g': p_fine, 'rate_per_kg_fine': 160000, 'value': p_val}],
    'totals': {'taxable_value': p_val, 'cgst_1_5': p_cg, 'sgst_1_5': p_cg, 'invoice_value': p_inv},
    'notes': 'Labour is embedded as 5 touch points above actual purity (70 -> 75). Many wholesalers settle the 3,750 g fine in metal (retailer gives fine silver) and invoice only labour value; then GST must still be on the supply of ornaments at transaction value - flag invoices with only "labour" from a seller who supplied ornaments.'
})

# ---- 8. Hyderabad URD purchase of old gold ----
u_gross, u_less = 15.500, 0.300
u_net = r3(u_gross - u_less)
u_fine = r3(u_net * 0.910)
u_buy = 13000.0
u_gross_val = r2(u_fine * u_buy)
u_ded = r2(u_gross_val * 0.03)
u_pay = r2(u_gross_val - u_ded)
EX.append({
    'title': 'Old-gold purchase (URD purchase bill) from a walk-in seller, Hyderabad (TS)',
    'scale': 'scale.medium', 'state': 'state.TS', 'role': 'role.retailer',
    'header': {'document_kind': 'urd_purchase_bill', 'seller': 'unregistered individual (name, address, PAN/ID captured)', 'payment': 'NEFT (cash > Rs 10,000/day disallowed u/s 40A(3))'},
    'lines': [
        {'item': 'Old 22K chain + earrings', 'gross_g': u_gross, 'stone_dirt_less_g': u_less, 'net_g': u_net, 'tested_purity_pct': 91.0, 'fine_g': u_fine,
         'buy_rate_24k_per_g': u_buy, 'gross_value': u_gross_val, 'deduction_3pct': -u_ded}],
    'totals': {'amount_payable': u_pay, 'gst': 'nil - no tax, no RCM'},
    'notes': 'Seller declaration of ownership; XRF reading printed. If the seller were registered (another jeweller) a tax invoice with 3% GST from the seller would be required instead.'
})
