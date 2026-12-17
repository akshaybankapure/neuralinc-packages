import json, subprocess, sys
from pathlib import Path

PROJ = Path(str(__import__("pathlib").Path(__file__).resolve().parents[4]))
ALL_SCALES = ["scale.nano", "scale.micro", "scale.small", "scale.medium", "scale.large", "scale.enterprise_listed"]


def ch(vert, key, name, kind, desc, aliases, kw, methods, formula, gst, in_tv=True, *,
       regex=None, co=None, neg=None, basis=None, rng=None, rounding="paise",
       rate=None, hsn=None, itc=None, tnotes=None, conf="common_practice",
       roles=None, scales=None, states="all", ledger=None, side=None, printed=None, edge=None):
    if isinstance(aliases, list):
        aliases = {"en": aliases}
    assert aliases.get("en"), key
    det = {"keywords": kw}
    if regex: det["regex"] = regex
    if co: det["co_occurs_with"] = co
    if neg: det["negative_keywords"] = neg
    calc = {"methods": methods, "formula": formula}
    if basis: calc["basis"] = basis
    if rng: calc["typical_range"] = rng
    if rounding: calc["rounding"] = rounding
    tt = {"in_taxable_value": in_tv, "gst": gst}
    if rate is not None: tt["rate_pct"] = rate
    if hsn: tt["hsn_sac"] = hsn
    if itc: tt["itc"] = itc
    if tnotes: tt["notes"] = tnotes
    tt["confidence"] = conf
    o = {"id": f"chg.{vert}.{key}", "name": name, "kind": kind, "description": desc,
         "aliases": aliases, "detect": det, "calc": calc, "tax_treatment": tt}
    ap = {}
    if roles: ap["roles"] = roles
    ap["scales"] = scales or ALL_SCALES
    ap["states"] = states
    o["applies_to"] = ap
    if ledger or side:
        o["accounting"] = {"ledger_group": ledger or "", "side": side or ""}
    if printed: o["printed_as"] = printed
    if edge: o["edge_cases"] = edge if isinstance(edge, list) else [edge]
    return o


def fd(vert, key, name, type_, aliases=None, *, unit=None, enum=None, required=False,
       validation=None, examples=None):
    o = {"id": f"fld.{vert}.{key}", "name": name, "type": type_}
    if unit: o["unit"] = unit
    if enum: o["enum"] = enum
    o["required"] = required
    if aliases:
        o["aliases"] = aliases if isinstance(aliases, dict) else {"en": aliases}
    if validation: o["validation"] = validation
    if examples: o["examples"] = examples
    return o


def r2(x):
    return round(x + (1e-9 if x >= 0 else -1e-9), 2)


def write(obj):
    name = obj["id"].split(".", 1)[1]
    out = PROJ / "modules" / "verticals" / f"{name}.json"
    ids = [c["id"] for c in obj.get("charge_elements", [])] + \
          [f["id"] for f in obj.get("header_fields", []) + obj.get("line_item_fields", [])]
    dups = {i for i in ids if ids.count(i) > 1}
    if dups:
        print("DUPLICATE IDS:", dups)
    out.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("wrote", out, out.stat().st_size, "bytes")
    r = subprocess.run([sys.executable, str(PROJ / "tools" / "check_module.py"), str(out)],
                       capture_output=True, text=True, cwd=PROJ)
    print(r.stdout[-6000:], r.stderr[-2000:])
