import json, subprocess, sys
from pathlib import Path
ROOT = Path(str(__import__("pathlib").Path(__file__).resolve().parents[3]))

def r2(x):
    return float(f"{x + (1e-9 if x >= 0 else -1e-9):.2f}")

def A(en, **kw):
    d = {"en": en}
    d.update(kw)
    return d

class V:
    def __init__(self, name):
        self.v = name
    def chg(self, s): return f"chg.{self.v}.{s}"
    def fld(self, s): return f"fld.{self.v}.{s}"
    def comp(self, s): return f"comp.{self.v}.{s}"
    def rule(self, s): return f"rule.{self.v}.{s}"
    def sub(self, s): return f"vert.{self.v}.{s}"

    def C(self, sid, name, kind, desc, aliases, kw, methods, formula, gst, intv, rate=None, sac=None,
          itc=None, notes=None, conf="statutory", regex=None, co=None, neg=None, basis=None, rng=None,
          roles=None, scales=None, ledger=None, side=None, printed=None, edge=None, rounding="paise"):
        al = aliases if isinstance(aliases, dict) else {"en": aliases}
        det = {"keywords": kw}
        if regex: det["regex"] = regex
        if co: det["co_occurs_with"] = co
        if neg: det["negative_keywords"] = neg
        calc = {"methods": methods, "formula": formula, "rounding": rounding}
        if basis: calc["basis"] = basis
        if rng: calc["typical_range"] = rng
        tt = {"in_taxable_value": intv, "gst": gst}
        if rate is not None: tt["rate_pct"] = rate
        if sac: tt["hsn_sac"] = sac
        if itc: tt["itc"] = itc
        if notes: tt["notes"] = notes
        tt["confidence"] = conf
        d = {"id": self.chg(sid), "name": name, "kind": f"{kind}", "description": desc, "aliases": al,
             "detect": det, "calc": calc, "tax_treatment": tt,
             "applies_to": {"roles": roles or ["role.service_provider"], "scales": scales or "all", "states": "all"}}
        if ledger: d["accounting"] = {"ledger_group": ledger, "side": side or "cr"}
        if printed: d["printed_as"] = printed
        if edge: d["edge_cases"] = edge if isinstance(edge, list) else [edge]
        return d

    def F(self, sid, name, typ, req=False, aliases=None, validation=None, examples=None, unit=None, enum=None):
        d = {"id": self.fld(sid), "name": name, "type": typ}
        if unit: d["unit"] = unit
        if enum: d["enum"] = enum
        d["required"] = req
        if aliases: d["aliases"] = aliases if isinstance(aliases, dict) else {"en": aliases}
        if validation: d["validation"] = validation
        if examples: d["examples"] = examples
        return d

def example(title, scale, state, header, lines, mode="intra", tds=None, notes="", roundoff=True, extra=None):
    """lines: dict(desc, sac, qty, unit, rate, gst (pct or None for outside value), [amount])
    mode: intra | inter | none | export_lut | rcm_intra | rcm_inter"""
    out_lines = []
    groups = {}
    outside = 0.0
    for ln in lines:
        l = dict(ln)
        if "amount" not in l:
            l["amount"] = r2(l["qty"] * l["rate"])
        g = l.get("gst")
        if g is None:
            outside += l["amount"]
        else:
            groups[g] = r2(groups.get(g, 0) + l["amount"])
        out_lines.append(l)
    taxable = r2(sum(groups.values()))
    totals = {"taxable_value": taxable}
    tax = 0.0
    tax_rows = []
    for g, tv in sorted(groups.items()):
        if g == 0: continue
        if mode in ("intra", "rcm_intra"):
            c = r2(tv * g / 200)
            tax_rows.append({"rate_pct": g, "taxable": tv, "cgst": c, "sgst": c})
            t = 2 * c
        elif mode in ("inter", "rcm_inter"):
            c = r2(tv * g / 100)
            tax_rows.append({"rate_pct": g, "taxable": tv, "igst": c})
            t = c
        else:
            t = 0
        if mode.startswith("rcm"):
            pass
        else:
            tax += t
        if mode.startswith("rcm"):
            totals.setdefault("rcm_tax_payable_by_recipient", 0)
            totals["rcm_tax_payable_by_recipient"] = r2(totals["rcm_tax_payable_by_recipient"] + t)
    if tax_rows and not mode.startswith("rcm"):
        totals["gst_breakup"] = tax_rows
    elif tax_rows:
        totals["rcm_breakup_memo"] = tax_rows
    totals["total_tax"] = r2(tax)
    if outside:
        totals["outside_taxable_value"] = r2(outside)
    gross = r2(taxable + tax + outside)
    totals["gross_total"] = gross
    if roundoff:
        rounded = float(round(gross))
        totals["round_off"] = r2(rounded - gross)
        totals["invoice_total"] = rounded
    else:
        totals["invoice_total"] = gross
    if tds:
        rate, sec, base_kind = tds
        base = taxable if base_kind == "taxable" else r2(taxable + outside)
        amt = float(round(base * rate / 100))
        totals["tds_memo"] = {"section": sec, "rate_pct": rate, "on": base, "amount": amt}
        totals["net_receivable"] = r2(totals["invoice_total"] - amt)
    if extra:
        totals.update(extra)
    return {"title": title, "scale": scale, "state": state, "header": header, "lines": out_lines,
            "totals": totals, "notes": notes, "tax_mode": mode}

def write(name, data):
    p = ROOT / "modules" / "verticals" / f"{name}.json"
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    r = subprocess.run([sys.executable, str(ROOT / "tools" / "check_module.py"), str(p)], capture_output=True, text=True)
    print(r.stdout, r.stderr)
