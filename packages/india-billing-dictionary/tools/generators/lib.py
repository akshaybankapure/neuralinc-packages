"""Compact helpers for writing vertical JSON files per SCHEMA.md."""
import json
import subprocess
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(str(__import__("pathlib").Path(__file__).resolve().parents[2]))

LEDGER = {
    "base_value": ("Sales / Revenue from operations", "cr"),
    "charge": ("Sales / Other operating income", "cr"),
    "discount": ("Discount allowed", "dr"),
    "deduction": ("Deductions / Receivable adjustment", "dr"),
    "tax": ("Duties & Taxes (output)", "cr"),
    "tax_withholding": ("Duties & Taxes / TDS receivable", "dr"),
    "reimbursement": ("Reimbursement recoverable (pure agent)", "cr"),
    "adjustment": ("Adjustment / Round off", "cr"),
    "advance": ("Advance from customers (liability)", "dr"),
    "payment": ("Cash / Bank / Receivable", "dr"),
    "deposit": ("Deposits received (liability)", "cr"),
    "informational": ("Memo (no ledger)", "cr"),
}


def r2(x):
    return float(Decimal(str(x)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def r0(x):
    return float(Decimal(str(x)).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


class V:
    def __init__(self, name):
        self.v = name
        self.charges = []
        self.fields = []
        self.hfields = []

    def x(self, ref):
        """Expand short refs: f:name -> fld.<v>.name, c:name -> chg.<v>.name."""
        if isinstance(ref, str):
            if ref.startswith("f:"):
                return f"fld.{self.v}.{ref[2:]}"
            if ref.startswith("c:"):
                return f"chg.{self.v}.{ref[2:]}"
            if ref.startswith("r:"):
                return f"rule.{self.v}.{ref[2:]}"
            if ref.startswith("k:"):
                return f"comp.{self.v}.{ref[2:]}"
        return ref

    def chg(self, key, name, kind, desc, en, kw, methods, formula, gst, rate=None, inv=True,
            sac=None, itc=None, notes=None, conf="common_practice", regex=None, al=None,
            basis=None, rng=None, neg=None, co=None, roles=None, scales=None, ledger=None,
            printed=None, edge=None, rounding="paise"):
        d = {"id": f"chg.{self.v}.{key}", "name": name, "kind": kind, "description": desc}
        aliases = {"en": en}
        if al:
            aliases.update(al)
        d["aliases"] = aliases
        det = {"keywords": kw}
        if regex:
            det["regex"] = regex
        if co:
            det["co_occurs_with"] = [self.x(c) for c in co]
        if neg:
            det["negative_keywords"] = neg
        d["detect"] = det
        calc = {"methods": ["calc." + m for m in methods]}
        if basis:
            calc["basis"] = self.x(basis)
        calc["formula"] = formula
        if rng:
            calc["typical_range"] = rng
        calc["rounding"] = rounding
        d["calc"] = calc
        tt = {"in_taxable_value": inv, "gst": gst}
        if rate is not None:
            tt["rate_pct"] = rate
        if sac:
            tt["hsn_sac"] = sac
        if itc:
            tt["itc"] = itc
        if notes:
            tt["notes"] = notes
        tt["confidence"] = conf
        d["tax_treatment"] = tt
        if roles or scales:
            d["applies_to"] = {"roles": roles or [], "scales": scales or [], "states": "all"}
        lg = ledger or LEDGER.get(kind)
        if lg:
            d["accounting"] = {"ledger_group": lg[0], "side": lg[1]}
        if printed:
            d["printed_as"] = printed
        if edge:
            d["edge_cases"] = edge if isinstance(edge, list) else [edge]
        self.charges.append(d)
        return d

    def fld(self, key, name, typ, en, req=False, unit=None, enum=None, val=None, ex=None, al=None,
            header=False):
        d = {"id": f"fld.{self.v}.{key}", "name": name, "type": typ}
        if unit:
            d["unit"] = unit
        if enum:
            d["enum"] = enum
        d["required"] = req
        aliases = {"en": en}
        if al:
            aliases.update(al)
        d["aliases"] = aliases
        if val:
            d["validation"] = val
        if ex:
            d["examples"] = ex
        (self.hfields if header else self.fields).append(d)
        return d

    def hf(self, *a, **k):
        k["header"] = True
        return self.fld(*a, **k)

    def expand(self, node):
        if isinstance(node, dict):
            return {k: self.expand(v) for k, v in node.items()}
        if isinstance(node, list):
            return [self.expand(v) for v in node]
        return self.x(node)

    def write(self, data):
        data = self.expand(data)
        out = {}
        order = ["id", "name", "sector", "summary", "subsegments", "typical_roles", "typical_channels",
                 "hsn_sac", "billing_models", "header_fields", "line_item_fields", "charge_elements",
                 "uses_universal_charges", "computation_order", "documents", "taxes", "compliance",
                 "scale_variations", "role_variations", "state_variations", "regional_terms",
                 "detection_signals", "validation_rules", "example_invoices", "edge_cases",
                 "related_verticals", "sources_to_verify"]
        data["header_fields"] = self.hfields
        data["line_item_fields"] = self.fields
        data["charge_elements"] = self.charges
        for k in order:
            if k in data:
                out[k] = data[k]
        for k in data:
            if k not in out:
                out[k] = data[k]
        path = ROOT / "modules" / "verticals" / f"{self.v}.json"
        path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        res = subprocess.run(["python3", "tools/check_module.py", str(path.relative_to(ROOT))],
                             cwd=ROOT, capture_output=True, text=True)
        print(res.stdout, res.stderr)
        print("header_fields", len(self.hfields))


def gst_split(taxable, rate, inter=False):
    tax = r2(taxable * rate / 100)
    if inter:
        return {"igst": tax}
    c = r2(tax / 2)
    return {"cgst": c, "sgst": r2(tax - c)}


def back_calc(incl, rate):
    taxable = r2(incl * 100 / (100 + rate))
    return taxable, r2(incl - taxable)
