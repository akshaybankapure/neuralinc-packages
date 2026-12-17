"""Check one or more module files against SCHEMA.md and the registry.

    python3 tools/check_module.py modules/verticals/jewellery_bullion.json [more files...]

Reports: JSON parse errors, duplicate IDs, references to unknown IDs, charge elements
missing required keys, vertical files missing required sections. Exit 1 on errors.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PREFIXES = ("scale", "footprint", "const", "gstreg", "role", "chan", "cust", "doc", "unit", "fld",
            "chg", "tax", "vert", "state", "bm", "calc", "kind", "comp", "rule", "arch", "term")
REF_RE = re.compile(r"^(%s)\.[A-Za-z0-9_]+(\.[A-Za-z0-9_]+)*$" % "|".join(PREFIXES))
VERTICAL_REQUIRED = ["id", "name", "sector", "summary", "subsegments", "typical_roles", "hsn_sac",
                     "billing_models", "line_item_fields", "charge_elements", "computation_order",
                     "documents", "taxes", "compliance", "scale_variations", "state_variations",
                     "detection_signals", "validation_rules", "example_invoices", "edge_cases"]


def registry_ids():
    reg = json.loads((ROOT / "modules" / "_registry.json").read_text(encoding="utf-8"))
    ids = set()
    for key, val in reg.items():
        if isinstance(val, dict):
            ids.update(val.keys())
    return ids


def walk(node, path, defined, refs, charges):
    if isinstance(node, dict):
        if isinstance(node.get("id"), str):
            defined.append((node["id"], path))
            if node["id"].startswith("chg.") and "kind" in node:
                charges.append((node, path))
        for k, v in node.items():
            walk(v, f"{path}.{k}", defined, refs, charges)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            walk(v, f"{path}[{i}]", defined, refs, charges)
    elif isinstance(node, str) and REF_RE.match(node):
        refs.append((node, path))


def check(path, known_ids):
    errors, warns = [], []
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        return [f"JSON parse error: {e}"], []
    defined, refs, charges = [], [], []
    walk(data, "$", defined, refs, charges)
    seen = {}
    for i, p in defined:
        if i in seen and not i.startswith(("fld.", "doc.", "unit.", "tax.", "state.", "vert.")):
            warns.append(f"duplicate id {i} at {p} (first at {seen[i]})")
        seen.setdefault(i, p)
    local = set(seen)
    vert_ids = {i for i in local if i.startswith("vert.")} | {i for i in known_ids if i.startswith("vert.")}
    nested_ok = {v.split(".", 1)[1] for v in vert_ids}
    for r, p in refs:
        if r in known_ids or r in local:
            continue
        parts = r.split(".")
        if len(parts) >= 3 and parts[1] in nested_ok:
            # nested vertical id defined in another file is fine only if this file defines that vertical
            if f"vert.{parts[1]}" in local:
                warns.append(f"reference to undefined nested id {r} at {p}")
            continue
        errors.append(f"unknown id {r} at {p}")
    for node, p in charges:
        for key in ("name", "kind"):
            if key not in node:
                errors.append(f"{node['id']} missing {key}")
        if not node.get("aliases", {}).get("en"):
            warns.append(f"{node['id']} has no aliases.en")
        if not node.get("detect", {}).get("keywords"):
            warns.append(f"{node['id']} has no detect.keywords")
        if not node.get("calc", {}).get("methods"):
            warns.append(f"{node['id']} has no calc.methods")
        tt = node.get("tax_treatment", {})
        if "in_taxable_value" not in tt or "gst" not in tt:
            warns.append(f"{node['id']} tax_treatment incomplete")
    if isinstance(data, dict) and str(data.get("id", "")).startswith("vert."):
        for key in VERTICAL_REQUIRED:
            if key not in data or data[key] in ([], {}, ""):
                errors.append(f"vertical missing/empty section: {key}")
        n_chg = len(data.get("charge_elements", []))
        n_fld = len(data.get("line_item_fields", []))
        n_ex = len(data.get("example_invoices", []))
        print(f"   charges={n_chg} line_fields={n_fld} examples={n_ex} states={len(data.get('state_variations', []))}")
    return errors, warns


def main():
    known = registry_ids()
    bad = False
    for f in sys.argv[1:]:
        print(f"== {f}")
        errors, warns = check(f, known)
        for e in errors:
            print("  ERROR", e)
        for w in warns[:40]:
            print("  warn ", w)
        if len(warns) > 40:
            print(f"  … {len(warns) - 40} more warnings")
        if errors:
            bad = True
        else:
            print("  OK")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
