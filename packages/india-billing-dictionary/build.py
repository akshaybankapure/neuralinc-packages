"""Validate every module and merge them into one dictionary.

    python3 build.py            # validate + write generated/
    python3 build.py --check    # validate only

Outputs (generated/):
  billing_enrichment_dictionary.json   all modules merged, keyed by module name
  alias_index.json                     normalised alias/keyword -> [ids]  (for fast matching)
  id_index.json                        id -> {module, path, name}
  stats.json                           counts per module/vertical
"""
import json
import re
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MOD = ROOT / "modules"
DIST = ROOT / "generated"
PREFIXES = ("scale", "footprint", "const", "gstreg", "role", "chan", "cust", "doc", "unit", "fld",
            "chg", "tax", "vert", "state", "bm", "calc", "kind", "comp", "rule", "arch", "term", "combo")
REF_RE = re.compile(r"^(%s)\.[A-Za-z0-9_]+(\.[A-Za-z0-9_]+)*$" % "|".join(PREFIXES))


def load_modules():
    files = sorted(MOD.glob("*.json")) + sorted((MOD / "verticals").glob("*.json"))
    mods, errors = {}, []
    for f in files:
        try:
            mods[f] = json.loads(f.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            errors.append(f"{f.relative_to(ROOT)}: JSON error {e}")
    return mods, errors


def walk(node, path, fn):
    if isinstance(node, dict):
        fn(node, path)
        for k, v in node.items():
            walk(v, f"{path}.{k}", fn)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            walk(v, f"{path}[{i}]", fn)
    else:
        fn(node, path)


def norm(text):
    text = unicodedata.normalize("NFKC", str(text)).lower().strip()
    return re.sub(r"[\s\.\-_/]+", " ", text).strip()


def main():
    check_only = "--check" in sys.argv
    mods, errors = load_modules()
    warns = []
    registry = mods.get(MOD / "_registry.json", {})

    defined = {}            # id -> (file, path, name)
    for key, val in registry.items():
        if isinstance(val, dict):
            for i, label in val.items():
                defined.setdefault(i, ("_registry.json", key, label))

    refs = []
    for f, data in mods.items():
        rel = str(f.relative_to(MOD))

        def collect(node, path, rel=rel):
            if isinstance(node, dict) and isinstance(node.get("id"), str):
                i = node["id"]
                if i in defined and defined[i][0] != "_registry.json" and defined[i][0] != rel and not i.startswith(("fld.", "doc.", "unit.", "state.", "vert.", "tax.")):
                    warns.append(f"id {i} defined in both {defined[i][0]} and {rel}")
                if i not in defined or defined[i][0] == "_registry.json":
                    defined[i] = (rel, path, node.get("name") or node.get("text"))
            elif isinstance(node, str) and REF_RE.match(node):
                refs.append((node, rel, path))
        walk(data, "$", collect)

    vertical_files = {f for f in mods if f.parent.name == "verticals"}
    expected = {k for k in registry.get("verticals", {})}
    present = {mods[f].get("id") for f in vertical_files}
    for missing in sorted(expected - present):
        errors.append(f"vertical file missing for {missing}")
    for f in sorted(vertical_files):
        vid = mods[f].get("id")
        if vid and f.stem != vid.split(".", 1)[1]:
            errors.append(f"{f.name}: file name does not match id {vid}")

    unknown = defaultdict(list)
    for r, rel, path in refs:
        if r in defined:
            continue
        unknown[r].append(f"{rel}:{path}")
    for r, where in sorted(unknown.items()):
        parts = r.split(".")
        msg = f"unresolved reference {r} ({len(where)}×, e.g. {where[0]})"
        # references to nested vertical ids, fields and lexicon terms are soft (warn); everything else hard
        if parts[0] in ("fld", "term", "comp", "rule", "combo") or (len(parts) >= 3 and f"vert.{parts[1]}" in defined):
            warns.append(msg)
        else:
            errors.append(msg)

    stats = {"modules": {}, "verticals": {}, "ids_defined": len(defined), "references": len(refs)}
    for f, data in mods.items():
        rel = str(f.relative_to(MOD))
        stats["modules"][rel] = f.stat().st_size
        if f in vertical_files:
            stats["verticals"][data.get("id")] = {
                "charges": len(data.get("charge_elements", [])),
                "line_fields": len(data.get("line_item_fields", [])),
                "header_fields": len(data.get("header_fields", [])),
                "examples": len(data.get("example_invoices", [])),
                "state_variations": len(data.get("state_variations", [])),
                "subsegments": len(data.get("subsegments", [])),
            }

    print(f"modules: {len(mods)}  ids: {len(defined)}  refs: {len(refs)}")
    print(f"verticals present: {len(present & expected)}/{len(expected)}")
    for w in warns[:60]:
        print("warn ", w)
    if len(warns) > 60:
        print(f"… {len(warns) - 60} more warnings")
    for e in errors:
        print("ERROR", e)
    if check_only:
        sys.exit(1 if errors else 0)

    # merged dictionary
    merged = {"name": "India billing enrichment dictionary", "version": "1.0.0", "as_of": "2026-12-16", "modules": {}, "verticals": {}}
    for f, data in mods.items():
        if f in vertical_files:
            merged["verticals"][data["id"]] = data
        else:
            merged["modules"][data.get("module", f.stem)] = data

    # alias index
    alias_index = defaultdict(set)

    def index_aliases(node, path):
        if not isinstance(node, dict) or not isinstance(node.get("id"), str):
            return
        i = node["id"]
        for key in ("name", "text"):
            if isinstance(node.get(key), str):
                alias_index[norm(node[key])].add(i)
        for k in ("latn",):
            for a in node.get(k, []) or []:
                alias_index[norm(a)].add(i)
        al = node.get("aliases")
        if isinstance(al, dict):
            for lang_vals in al.values():
                for a in lang_vals if isinstance(lang_vals, list) else [lang_vals]:
                    if isinstance(a, str):
                        alias_index[norm(a)].add(i)
        elif isinstance(al, list):
            for a in al:
                if isinstance(a, str):
                    alias_index[norm(a)].add(i)
        det = node.get("detect")
        if isinstance(det, dict):
            for a in det.get("keywords", []) or []:
                if isinstance(a, str):
                    alias_index[norm(a)].add(i)

    for data in mods.values():
        walk(data, "$", index_aliases)

    id_index = {i: {"module": v[0], "path": v[1], "name": v[2]} for i, v in sorted(defined.items())}

    # compact detection index: per vertical signals, for the JS detect() function
    detection_index = {}
    for f in sorted(vertical_files):
        v = mods[f]
        ds = v.get("detection_signals", {}) or {}
        def strs(x):
            return [s for s in (x or []) if isinstance(s, str)]
        detection_index[v["id"]] = {
            "name": v.get("name"),
            "strong": strs(ds.get("strong")), "medium": strs(ds.get("medium")), "weak": strs(ds.get("weak")),
            "negative": strs(ds.get("negative")), "hsn_prefixes": strs(ds.get("hsn_prefixes")) + strs(ds.get("sac_prefixes")),
            "units": strs(ds.get("units")),
        }
    DIST.mkdir(exist_ok=True)
    (DIST / "detection_index.json").write_text(json.dumps(detection_index, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    (DIST / "billing_enrichment_dictionary.json").write_text(json.dumps(merged, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (DIST / "alias_index.json").write_text(json.dumps({k: sorted(v) for k, v in sorted(alias_index.items()) if k}, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    (DIST / "id_index.json").write_text(json.dumps(id_index, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    (DIST / "stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote generated/ — aliases indexed: {len(alias_index)}")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
