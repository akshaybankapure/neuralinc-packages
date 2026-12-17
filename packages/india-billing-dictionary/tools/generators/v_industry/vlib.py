"""Compact builders for vertical modules (billing enrichment dictionary).

Usage in a generator:
    import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[3] / "tools/generators/v_industry"))
    from vlib import *
    V = 'chemicals_plastics_packaging'
    c = Ch(V)              # charge builder bound to vertical
    f = Fl(V)              # field builder bound to vertical
    ...
    write_vertical(V, data)   # writes modules/verticals/<V>.json and runs check_module
"""
import json
import subprocess
from pathlib import Path

ROOT = Path(str(__import__("pathlib").Path(__file__).resolve().parents[3]))


def A(en, **langs):
    """Aliases: A(['making','MC'], hi=['घड़ाई'], hi_latn=['ghadai'])"""
    d = {'en': list(en)}
    for k, v in langs.items():
        d[k] = list(v) if isinstance(v, (list, tuple)) else [v]
    return d


class Ch:
    def __init__(self, vert):
        self.v = vert

    def __call__(self, key, name, kind, desc, aliases, kw, rx=None, methods=('calc.flat',), formula='',
                 basis=None, rng=None, gst='follows_principal', rate=None, hsn=None, itc=None,
                 notes='', conf='common_practice', taxable=True, roles=None, scales=None, states='all',
                 ledger=None, side=None, printed=None, edges=None, co=None, neg=None, rounding='paise',
                 global_id=False):
        cid = key if global_id else f'chg.{self.v}.{key}'
        if not isinstance(aliases, dict):
            aliases = {'en': list(aliases)}
        det = {'keywords': list(kw)}
        if rx:
            det['regex'] = list(rx)
        if co:
            det['co_occurs_with'] = list(co)
        if neg:
            det['negative_keywords'] = list(neg)
        calc = {'methods': list(methods), 'formula': formula}
        if basis:
            calc['basis'] = basis
        if rng:
            calc['typical_range'] = rng
        calc['rounding'] = rounding
        tt = {'in_taxable_value': taxable, 'gst': gst}
        if rate is not None:
            tt['rate_pct'] = rate
        if hsn:
            tt['hsn_sac'] = hsn
        if itc:
            tt['itc'] = itc
        if notes:
            tt['notes'] = notes
        tt['confidence'] = conf
        out = {'id': cid, 'name': name, 'kind': kind, 'description': desc, 'aliases': aliases,
               'detect': det, 'calc': calc, 'tax_treatment': tt}
        ap = {'states': states}
        if roles:
            ap['roles'] = list(roles)
        if scales:
            ap['scales'] = list(scales)
        out['applies_to'] = ap
        if ledger:
            out['accounting'] = {'ledger_group': ledger, 'side': side or ('dr' if kind in ('discount', 'deduction') else 'cr')}
        if printed:
            out['printed_as'] = list(printed)
        if edges:
            out['edge_cases'] = list(edges)
        return out


class Fl:
    def __init__(self, vert):
        self.v = vert

    def __call__(self, key, name, type_, unit=None, enum=None, required=False, aliases=None,
                 validation=None, examples=None, notes=None):
        d = {'id': f'fld.{self.v}.{key}', 'name': name, 'type': type_}
        if unit:
            d['unit'] = unit
        if enum:
            d['enum'] = list(enum)
        d['required'] = required
        if aliases:
            d['aliases'] = aliases if isinstance(aliases, dict) else {'en': list(aliases)}
        if validation:
            d['validation'] = validation
        if examples:
            d['examples'] = list(examples)
        if notes:
            d['notes'] = notes
        return d


def r2(x):
    return round(x + 1e-9, 2)


def invoice(lines, intra=True, extra_taxable=None, extra_nontax=None, tcs_pct=None, tds_note=None,
            round_off=True, ut=False):
    """Compute an example invoice.

    lines: list of dicts with desc, qty, rate, gst_pct and optional hsn, unit, disc_pct, disc_amt, amount
           (if 'amount' is given it is used instead of qty*rate).
    extra_taxable: list of dicts {desc, amount, gst_pct, hsn?} - invoice-level taxable charges (freight, P&F)
    extra_nontax: list of dicts {desc, amount} - non-taxable additions/deductions (deposit, pure agent, advance -ve)
    Returns (lines_out, totals)
    """
    out = []
    by_rate = {}
    for ln in lines:
        l = dict(ln)
        gross = l.get('amount')
        if gross is None:
            gross = r2(l['qty'] * l['rate'])
        l['amount'] = gross
        disc = 0.0
        if 'disc_pct' in l:
            disc = r2(gross * l['disc_pct'] / 100)
        if 'disc_amt' in l:
            disc = r2(disc + l['disc_amt'])
        if disc:
            l['discount'] = disc
        tv = r2(gross - disc)
        l['taxable_value'] = tv
        g = l.get('gst_pct', 0)
        by_rate[g] = r2(by_rate.get(g, 0) + tv)
        out.append(l)
    for e in (extra_taxable or []):
        g = e.get('gst_pct', 0)
        by_rate[g] = r2(by_rate.get(g, 0) + e['amount'])
    taxable_total = r2(sum(by_rate.values()))
    tot = {'taxable_value_by_rate': {f'{k}%': v for k, v in sorted(by_rate.items())},
           'total_taxable_value': taxable_total}
    if extra_taxable:
        tot['invoice_level_taxable_charges'] = extra_taxable
    tax_total = 0.0
    if intra:
        c = s = 0.0
        for g, v in by_rate.items():
            half = r2(v * g / 200)
            c += half
            s += half
        c, s = r2(c), r2(s)
        tot['cgst'] = c
        tot['utgst' if ut else 'sgst'] = s
        tax_total = r2(c + s)
    else:
        i = r2(sum(r2(v * g / 100) for g, v in by_rate.items()))
        tot['igst'] = i
        tax_total = i
    tot['total_gst'] = tax_total
    gross_total = r2(taxable_total + tax_total)
    tot['value_incl_gst'] = gross_total
    if tcs_pct:
        tcs = r2(gross_total * tcs_pct / 100)
        tot['tcs_income_tax'] = tcs
        gross_total = r2(gross_total + tcs)
    nt = 0.0
    if extra_nontax:
        tot['non_taxable_items'] = extra_nontax
        nt = r2(sum(e['amount'] for e in extra_nontax))
    pre = r2(gross_total + nt)
    if round_off:
        import math
        final = float(math.floor(pre + 0.5))
        tot['round_off'] = r2(final - pre)
        tot['invoice_total'] = final
    else:
        tot['invoice_total'] = pre
    if tds_note:
        tot['tds_note'] = tds_note
    return out, tot


def example(title, scale, state, header, lines, totals, notes=''):
    return {'title': title, 'scale': scale, 'state': state, 'header': header, 'lines': lines,
            'totals': totals, 'notes': notes}


def write_vertical(name, data):
    path = ROOT / 'modules' / 'verticals' / f'{name}.json'
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    res = subprocess.run(['python3', 'tools/check_module.py', str(path.relative_to(ROOT))], cwd=ROOT,
                         capture_output=True, text=True)
    print(res.stdout, res.stderr)
    ids = [c['id'] for c in data.get('charge_elements', [])]
    dup = {i for i in ids if ids.count(i) > 1}
    if dup:
        print('DUPLICATE CHARGE IDS', dup)
    print('header_fields', len(data.get('header_fields', [])), 'line_fields', len(data.get('line_item_fields', [])),
          'charges', len(ids), 'examples', len(data.get('example_invoices', [])),
          'edge_cases', len(data.get('edge_cases', [])), 'bytes', path.stat().st_size)
    return res.returncode
