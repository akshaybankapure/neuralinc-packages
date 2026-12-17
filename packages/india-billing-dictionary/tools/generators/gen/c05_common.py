"""Shared helpers for building modules/05_universal_charges.json."""

ALL_SCALES = ["scale.nano", "scale.micro", "scale.small", "scale.medium", "scale.large",
              "scale.enterprise_listed", "scale.government"]
TRADE_ROLES = ["role.manufacturer", "role.wholesaler", "role.distributor", "role.super_stockist",
               "role.retailer", "role.dealer", "role.trader_stockist"]
ELEMENTS = []


def al(**kw):
    """Aliases dict; drops empty."""
    return {(k[:-1] if k.endswith("_") else k): v for k, v in kw.items() if v}


def tt(in_tv, gst, notes, confidence, rate_pct=None, hsn_sac=None, itc=None, legal_basis=None, **extra):
    d = {"in_taxable_value": in_tv, "gst": gst, "rate_pct": rate_pct, "hsn_sac": hsn_sac,
         "itc": itc, "notes": notes, "confidence": confidence}
    if legal_basis:
        d["legal_basis"] = legal_basis
    d.update(extra)
    return d


def E(id, name, kind, description, aliases, keywords, regex, co, neg, methods, basis, formula,
      rng, rounding, stage, before_tax, tax, applies, acct, printed, edge, **extra):
    el = {
        "id": id,
        "name": name,
        "kind": kind,
        "description": description,
        "aliases": aliases,
        "detect": {"keywords": keywords, "regex": regex, "co_occurs_with": co, "negative_keywords": neg},
        "calc": {"methods": methods, "basis": basis, "formula": formula, "typical_range": rng,
                 "rounding": rounding, "stage": stage, "applied_before_tax": before_tax},
        "tax_treatment": tax,
        "applies_to": applies,
        "accounting": acct,
        "printed_as": printed,
        "edge_cases": edge,
    }
    el.update(extra)
    ELEMENTS.append(el)
    return el


def AP(roles="all", scales="all", states="all", **extra):
    d = {"roles": roles, "scales": scales, "states": states}
    d.update(extra)
    return d


def AC(ledger_group, side, buyer_ledger_group=None, ledger_names=None, notes=None):
    d = {"ledger_group": ledger_group, "side": side}
    if buyer_ledger_group:
        d["buyer_ledger_group"] = buyer_ledger_group
    if ledger_names:
        d["tally_ledger_name_examples"] = ledger_names
    if notes:
        d["notes"] = notes
    return d
