"""Compact constructors for billing-enrichment vertical files."""
import json, subprocess, sys
from pathlib import Path

ROOT = Path(str(__import__("pathlib").Path(__file__).resolve().parents[3]))

def _al(en, **langs):
    d = {"en": list(en)}
    for k, v in langs.items():
        if v:
            d[k] = list(v)
    return d

class V:
    def __init__(self, name):
        self.name = name
        self.charges = []
        self.hfields = []
        self.lfields = []
        self.rules = []
        self.comps = []

    # ---- ids
    def c(self, s): return f"chg.{self.name}.{s}"
    def f(self, s): return f"fld.{self.name}.{s}"

    # ---- charge element
    def ch(self, sid, name, kind, desc, en, kw, methods, formula, gst="follows_principal", inval=True,
           al=None, rx=None, co=None, neg=None, basis=None, rng=None, rounding="paise", rate=None,
           sac=None, itc=None, tnotes=None, conf="common_practice", roles=None, scales=None,
           states="all", ledger=None, side=None, printed=None, edges=None):
        al = al or {}
        d = {"id": self.c(sid), "name": name, "kind": kind, "description": desc,
             "aliases": _al(en, **al),
             "detect": {"keywords": kw}}
        if rx: d["detect"]["regex"] = rx
        if co: d["detect"]["co_occurs_with"] = co
        if neg: d["detect"]["negative_keywords"] = neg
        calc = {"methods": methods}
        if basis: calc["basis"] = basis
        calc["formula"] = formula
        if rng: calc["typical_range"] = rng
        calc["rounding"] = rounding
        d["calc"] = calc
        tt = {"in_taxable_value": inval, "gst": gst}
        if rate is not None: tt["rate_pct"] = rate
        if sac: tt["hsn_sac"] = sac
        if itc: tt["itc"] = itc
        if tnotes: tt["notes"] = tnotes
        tt["confidence"] = conf
        d["tax_treatment"] = tt
        d["applies_to"] = {"roles": roles or [], "scales": scales or ["scale.nano", "scale.micro", "scale.small", "scale.medium", "scale.large", "scale.enterprise_listed"], "states": states}
        if ledger: d["accounting"] = {"ledger_group": ledger, "side": side or "cr"}
        if printed: d["printed_as"] = printed
        if edges: d["edge_cases"] = edges
        self.charges.append(d)
        return d

    # ---- field
    def _fld(self, sid, name, typ, unit=None, enum=None, req=False, en=None, al=None, val=None, ex=None):
        d = {"id": self.f(sid), "name": name, "type": typ}
        if unit: d["unit"] = unit
        if enum: d["enum"] = enum
        d["required"] = req
        d["aliases"] = _al(en or [], **(al or {}))
        if val: d["validation"] = val
        if ex: d["examples"] = ex
        return d

    def hf(self, *a, **k):
        d = self._fld(*a, **k); self.hfields.append(d); return d

    def lf(self, *a, **k):
        d = self._fld(*a, **k); self.lfields.append(d); return d

    def rule(self, sid, check, severity="error", formula=None):
        d = {"id": f"rule.{self.name}.{sid}", "check": check, "severity": severity}
        if formula: d["formula"] = formula
        self.rules.append(d); return d

    def comp(self, sid, name, applies_when, detail, conf="statutory"):
        d = {"id": f"comp.{self.name}.{sid}", "name": name, "applies_when": applies_when, "detail": detail, "confidence": conf}
        self.comps.append(d); return d

def steps(*rows):
    return [{"step": i + 1, "name": r[0], "formula": r[1], "output": r[2], **({"notes": r[3]} if len(r) > 3 else {})} for i, r in enumerate(rows)]

def sv(state, detail, terms=None, conf="regional_practice"):
    d = {"state": state, "detail": detail}
    if terms: d["terms"] = terms
    d["confidence"] = conf
    return d

def rt(term, lang, means, note=None):
    d = {"term": term, "lang": lang, "means": means}
    if note: d["note"] = note
    return d

def write(vert, data):
    out = ROOT / "modules" / "verticals" / f"{vert}.json"
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    r = subprocess.run([sys.executable, str(ROOT / "tools" / "check_module.py"), str(out)], capture_output=True, text=True, cwd=ROOT)
    print(r.stdout, r.stderr)
    # extra stats
    print("header_fields", len(data.get("header_fields", [])), "line_fields", len(data.get("line_item_fields", [])),
          "charges", len(data.get("charge_elements", [])), "examples", len(data.get("example_invoices", [])),
          "edge", len(data.get("edge_cases", [])), "bytes", out.stat().st_size)
    verify = []
    def walk(n, p, owner=""):
        if isinstance(n, dict):
            owner = str(n.get("id") or n.get("code") or n.get("state") or n.get("tax") or owner)
            if n.get("confidence") == "verify":
                verify.append(owner[:80] + " :: " + str(n.get("notes") or n.get("detail") or n.get("applies_when") or "")[:110])
            for k, v in n.items(): walk(v, p + "." + k, owner)
        elif isinstance(n, list):
            for i, v in enumerate(n): walk(v, p + f"[{i}]", owner)
    walk(data, "$")
    print("verify-marked:", len(verify))
    return verify

ALL_SCALES = ["scale.nano", "scale.micro", "scale.small", "scale.medium", "scale.large", "scale.enterprise_listed"]
