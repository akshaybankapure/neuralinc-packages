import json, subprocess
from pathlib import Path
ROOT = Path(str(__import__("pathlib").Path(__file__).resolve().parents[4]))


def C(v, key, name, kind, desc, aliases, kw, methods, formula, gst, rate=None, hsn=None,
      in_tv=True, itc=None, notes='', conf='common_practice', regex=None, basis=None, rng=None,
      co=None, neg=None, roles=None, scales=None, states='all', printed=None, edge=None,
      ledger=None, side=None, rounding='paise'):
    assert 'en' in aliases and aliases['en']
    assert kind in ('base_value', 'charge', 'discount', 'deduction', 'tax', 'tax_withholding', 'reimbursement',
                    'adjustment', 'advance', 'payment', 'deposit', 'informational'), kind
    assert gst in ('follows_principal', 'own_rate', 'exempt', 'nil', 'non_gst', 'outside_scope', 'rcm', 'not_applicable'), gst
    d = {'id': f'chg.{v}.{key}', 'name': name, 'kind': kind, 'description': desc, 'aliases': aliases,
         'detect': {'keywords': kw}}
    if regex: d['detect']['regex'] = regex
    if co: d['detect']['co_occurs_with'] = co
    if neg: d['detect']['negative_keywords'] = neg
    calc = {'methods': methods}
    if basis: calc['basis'] = basis
    calc['formula'] = formula
    if rng: calc['typical_range'] = rng
    calc['rounding'] = rounding
    d['calc'] = calc
    tt = {'in_taxable_value': in_tv, 'gst': gst}
    if rate is not None: tt['rate_pct'] = rate
    if hsn: tt['hsn_sac'] = hsn
    if itc: tt['itc'] = itc
    if notes: tt['notes'] = notes
    tt['confidence'] = conf
    d['tax_treatment'] = tt
    ap = {}
    if roles: ap['roles'] = roles
    if scales: ap['scales'] = scales
    ap['states'] = states
    d['applies_to'] = ap
    if ledger: d['accounting'] = {'ledger_group': ledger, 'side': side or 'cr'}
    if printed: d['printed_as'] = printed
    if edge: d['edge_cases'] = edge if isinstance(edge, list) else [edge]
    return d


def F(v, key, name, typ, unit=None, enum=None, req=False, aliases=None, validation=None, examples=None, notes=None):
    d = {'id': f'fld.{v}.{key}', 'name': name, 'type': typ}
    if unit: d['unit'] = unit
    if enum: d['enum'] = enum
    d['required'] = req
    d['aliases'] = aliases or {'en': [name.lower()]}
    if validation: d['validation'] = validation
    if examples: d['examples'] = examples
    if notes: d['notes'] = notes
    return d


def H(code, desc, rate, notes='', conf='statutory'):
    return {'code': code, 'description': desc, 'gst_rate_pct': rate, 'notes': notes, 'confidence': conf}


ALL_SCALES = ['scale.nano', 'scale.micro', 'scale.small', 'scale.medium', 'scale.large', 'scale.enterprise_listed']


def write(data, name):
    p = ROOT / 'modules' / 'verticals' / f'{name}.json'
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    r = subprocess.run(['python3', 'tools/check_module.py', str(p.relative_to(ROOT))], cwd=ROOT, capture_output=True, text=True)
    print(r.stdout, r.stderr)
    return r.returncode
