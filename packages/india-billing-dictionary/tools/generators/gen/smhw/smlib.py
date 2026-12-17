"""Private copy of the parent's helper lib (shared lib.py was overwritten by another agent)."""
import json, subprocess, sys
from pathlib import Path

PROJ = Path(str(__import__("pathlib").Path(__file__).resolve().parents[4]))
OUT = PROJ / "modules" / "verticals"


def A(en, **langs):
    d = {"en": list(en)}
    for k, v in langs.items():
        d[k] = list(v)
    return d


def chg(v, sid, name, kind, desc, aliases, kw, methods, formula, gst, in_tv, *,
        rx=None, co=None, neg=None, basis=None, rng=None, rounding=None,
        rate=None, hsn=None, itc=None, tnotes=None, conf="common_practice",
        roles=None, scales=None, states="all", ledger=None, side=None,
        printed=None, edge=None):
    c = {"id": f"chg.{v}.{sid}", "name": name, "kind": kind, "description": desc,
         "aliases": aliases, "detect": {"keywords": kw}}
    if rx: c["detect"]["regex"] = rx
    if co: c["detect"]["co_occurs_with"] = co
    if neg: c["detect"]["negative_keywords"] = neg
    c["calc"] = {"methods": methods}
    if basis: c["calc"]["basis"] = basis
    c["calc"]["formula"] = formula
    if rng: c["calc"]["typical_range"] = rng
    if rounding: c["calc"]["rounding"] = rounding
    t = {"in_taxable_value": in_tv, "gst": gst}
    if rate is not None: t["rate_pct"] = rate
    if hsn: t["hsn_sac"] = hsn
    if itc: t["itc"] = itc
    if tnotes: t["notes"] = tnotes
    t["confidence"] = conf
    c["tax_treatment"] = t
    ap = {}
    if roles: ap["roles"] = roles
    if scales: ap["scales"] = scales
    ap["states"] = states
    c["applies_to"] = ap
    if ledger: c["accounting"] = {"ledger_group": ledger, "side": side or "cr"}
    if printed: c["printed_as"] = printed
    if edge: c["edge_cases"] = edge
    return c


def fld(v, sid, name, typ, *, unit=None, enum=None, req=False, aliases=None,
        validation=None, examples=None, notes=None):
    f = {"id": f"fld.{v}.{sid}", "name": name, "type": typ}
    if unit: f["unit"] = unit
    if enum: f["enum"] = enum
    f["required"] = req
    f["aliases"] = aliases or {"en": [name.lower()]}
    if validation: f["validation"] = validation
    if examples: f["examples"] = examples
    if notes: f["notes"] = notes
    return f


def hsn(code, desc, rate, notes="", conf="statutory"):
    return {"code": code, "description": desc, "gst_rate_pct": rate, "notes": notes, "confidence": conf}


def sub(v, sid, name, notes, specifics):
    return {"id": f"vert.{v}.{sid}", "name": name, "notes": notes, "billing_specifics": specifics}


def step(n, name, formula, output):
    return {"step": n, "name": name, "formula": formula, "output": output}


def doc(d, when, mandatory=True):
    return {"doc": d, "when": when, "mandatory": mandatory}


def tax(t, when, notes=""):
    return {"tax": t, "when": when, "notes": notes}


def comp(v, sid, name, applies, detail, conf="statutory"):
    return {"id": f"comp.{v}.{sid}", "name": name, "applies_when": applies, "detail": detail, "confidence": conf}


def stv(state, detail, terms=None, conf="regional_practice"):
    return {"state": state, "detail": detail, "terms": terms or [], "confidence": conf}


def term(t, lang, means):
    return {"term": t, "lang": lang, "means": means}


def rule(v, sid, check, sev="error", tol=None):
    r = {"id": f"rule.{v}.{sid}", "check": check, "severity": sev}
    if tol: r["tolerance"] = tol
    return r


def gst_split(taxable, rate, inter=False):
    if inter:
        return {"igst": round(taxable * rate / 100 + 1e-9, 2)}
    h = round(taxable * rate / 200 + 1e-9, 2)
    return {"cgst": h, "sgst": h}


def write(data, name):
    path = OUT / f"{name}.json"
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    r = subprocess.run([sys.executable, str(PROJ / "tools" / "check_module.py"), str(path)],
                       capture_output=True, text=True, cwd=PROJ)
    print(r.stdout, r.stderr)
    return r.returncode
