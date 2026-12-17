"""Compact builders for vertical JSON files. Import from generator scripts in this dir."""
import json, subprocess, sys
from pathlib import Path

PROJ = Path(str(__import__("pathlib").Path(__file__).resolve().parents[3]))


def A(en, **langs):
    """aliases: A(['mc','making'], hi=['घड़ाई'], hi_latn=['ghadai'])"""
    d = {"en": list(en)}
    for k, v in langs.items():
        d[k] = list(v)
    return d


def chg(id, name, kind, desc, aliases, kw, *, regex=None, co=None, neg=None,
        methods=("calc.flat",), basis=None, formula="", rng=None, rounding="paise",
        inval=True, gst="follows_principal", rate=None, hsn=None, itc=None,
        tnotes="", conf="common_practice", roles=None, scales=None, states="all",
        ledger=None, side=None, printed=None, edges=None):
    det = {"keywords": list(kw)}
    if regex: det["regex"] = list(regex)
    if co: det["co_occurs_with"] = list(co)
    if neg: det["negative_keywords"] = list(neg)
    calc = {"methods": list(methods)}
    if basis: calc["basis"] = basis
    if formula: calc["formula"] = formula
    if rng: calc["typical_range"] = rng
    if rounding: calc["rounding"] = rounding
    tt = {"in_taxable_value": inval, "gst": gst}
    if rate is not None: tt["rate_pct"] = rate
    if hsn: tt["hsn_sac"] = hsn
    if itc: tt["itc"] = itc
    if tnotes: tt["notes"] = tnotes
    tt["confidence"] = conf
    o = {"id": id, "name": name, "kind": kind, "description": desc, "aliases": aliases,
         "detect": det, "calc": calc, "tax_treatment": tt}
    ap = {}
    if roles: ap["roles"] = list(roles)
    if scales: ap["scales"] = list(scales)
    ap["states"] = states
    o["applies_to"] = ap
    if ledger: o["accounting"] = {"ledger_group": ledger, "side": side or ("dr" if kind in ("discount", "deduction") else "cr")}
    if printed: o["printed_as"] = list(printed)
    if edges: o["edge_cases"] = list(edges)
    return o


def fld(id, name, type, *, req=False, aliases=None, unit=None, enum=None, val=None, ex=None):
    o = {"id": id, "name": name, "type": type, "required": req}
    if unit: o["unit"] = unit
    if enum: o["enum"] = list(enum)
    if aliases: o["aliases"] = aliases
    if val: o["validation"] = val
    if ex: o["examples"] = list(ex)
    return o


def hsn(code, desc, rate, notes="", conf="statutory"):
    return {"code": code, "description": desc, "gst_rate_pct": rate, "notes": notes, "confidence": conf}


def step(n, name, formula, output):
    return {"step": n, "name": name, "formula": formula, "output": output}


def doc(d, when, mandatory=True):
    return {"doc": d, "when": when, "mandatory": mandatory}


def tax(t, when, notes=""):
    return {"tax": t, "when": when, "notes": notes}


def comp(id, name, when, detail, conf="statutory"):
    return {"id": id, "name": name, "applies_when": when, "detail": detail, "confidence": conf}


def sv(state, detail, terms=(), conf="regional_practice"):
    return {"state": state, "detail": detail, "terms": list(terms), "confidence": conf}


def rt(term, lang, means):
    return {"term": term, "lang": lang, "means": means}


def rule(id, check, severity="error"):
    return {"id": id, "check": check, "severity": severity}


def write(name, data):
    out = PROJ / "modules" / "verticals" / f"{name}.json"
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    r = subprocess.run([sys.executable, str(PROJ / "tools" / "check_module.py"), str(out)],
                       capture_output=True, text=True)
    print(r.stdout, r.stderr)
    return r.returncode
