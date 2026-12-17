AS = "2026-12-16"
PPAC = "https://ppac.gov.in/prices/vat-sales-tax-gst-rates"
PPAC_NOTE = "PPAC 'Statement showing the actual rates of state taxes' (page last updated 16-12-2026; statement file dated 12.08.2026)"


def blk(conf="verify", as_of=AS, **kw):
    d = dict(kw)
    d["confidence"] = conf
    d["as_of"] = as_of
    return d


def sc(art279a, goods=4000000, services=2000000, comp=15000000, note="", conf="statutory"):
    return {
        "art_279A_special_category": art279a,
        "goods_registration_threshold_inr": goods,
        "services_registration_threshold_inr": services,
        "composition_limit_inr": comp,
        "composition_services_10_2A_limit_inr": 5000000,
        "notes": note,
        "confidence": conf,
        "as_of": AS,
    }


def ewb(intra, exemptions=None, notes="", conf="verify", sources=None, specified_goods_only=False, special_limits=None):
    d = {
        "inter_state_threshold": 50000,
        "intra_state_threshold": intra,
        "intra_state_specified_goods_only": specified_goods_only,
        "intra_state_exemptions": exemptions or [],
        "special_limits": special_limits or [],
        "notes": notes,
        "confidence": conf,
        "as_of": AS,
    }
    if sources:
        d["sources"] = sources
    return d


def r(text, pct=None, per_l=None, min_l=None, cess=None):
    d = {"text": text}
    if pct is not None:
        d["ad_valorem_pct"] = pct
    if per_l is not None:
        d["specific_inr_per_litre"] = per_l
    if min_l is not None:
        d["minimum_inr_per_litre"] = min_l
    if cess:
        d["cess"] = cess
    return d


def fuel(petrol, diesel, atf, ng, notes="", dealer_commission_taxed=False):
    return {
        "tax": "tax.vat.state_petroleum",
        "petrol": petrol,
        "diesel": diesel,
        "atf": atf,
        "natural_gas": ng,
        "vat_on_dealer_commission": dealer_commission_taxed,
        "notes": notes,
        "source": PPAC_NOTE + " — " + PPAC,
        "confidence": "statutory",
        "atf_natural_gas_confidence": "verify",
        "as_of": AS,
    }


def liquor(regime, retail, wholesale, vat, excise, billing=None, conf="verify"):
    return {
        "taxes": ["tax.excise.state_liquor", "tax.vat.state_liquor"],
        "regime": regime,
        "retail_corp_or_retail_model": retail,
        "wholesale_corp": wholesale,
        "vat_or_sales_tax": vat,
        "excise_notes": excise,
        "billing_notes": billing or [],
        "documents": ["doc.excise_permit", "doc.transit_pass"],
        "confidence": conf,
        "as_of": AS,
    }


def eduty(dom, com, ind, notes="", conf="verify"):
    return {"tax": "tax.state.electricity_duty", "domestic": dom, "commercial": com, "industrial": ind,
            "notes": notes, "confidence": conf, "as_of": AS}


def stamp(sale, women, reg, lease, receipts="Revenue stamp ₹1 on receipts for money > ₹5,000 (Indian Stamp Act Sch. I art. 53 as adopted by the state); exempt: receipts for salary-like payments, deposits in bank etc. Many states have their own Stamp Act — amount ₹1 unchanged in most.",
          other=None, notes="", conf="verify", sources=None):
    d = {"taxes": ["tax.state.stamp_duty", "tax.state.registration_fee"], "sale_deed": sale, "women_concession": women,
         "registration_fee": reg, "lease_rent_agreement": lease, "receipts_revenue_stamp": receipts,
         "other_instruments": other or [], "notes": notes, "confidence": conf, "as_of": AS}
    if sources:
        d["sources"] = sources
    return d


def apmc(act, status, fee, rdf, arhat, other=None, fv="", forms=None, notes="", conf="verify"):
    return {"taxes": ["tax.state.mandi_fee", "tax.state.rural_development_fee"], "act": act, "status": status,
            "market_fee": fee, "rural_development_fee_or_cess": rdf, "arhat_commission": arhat,
            "other_levies": other or [], "fruits_vegetables_deregulated": fv, "forms": forms or [],
            "documents": ["doc.mandi_sale_bill", "doc.mandi_purchase_form", "doc.weighbridge_slip"],
            "related_charges": ["chg.hamali_labour", "chg.brokerage_commission", "chg.packing_material", "chg.quality_deduction"],
            "notes": notes, "confidence": conf, "as_of": AS}


def pt(applies, law="", basis="monthly", rows=None, regs=None, due="", notes="", conf="verify", sources=None):
    d = {"tax": "tax.state.professional_tax", "applies": applies, "law": law, "slab_basis": basis,
         "slabs": [{"min_inr": a, "max_inr": b, "pt_inr": c} for (a, b, c) in (rows or [])],
         "annual_max_inr": 2500 if applies else 0, "registrations": regs or [], "due_dates": due,
         "notes": notes, "confidence": conf, "as_of": AS}
    if sources:
        d["sources"] = sources
    return d


NO_PT = lambda note="": pt(False, notes=("No professional tax levied. " + note).strip(), conf="common_practice")


def road(tw, car, ev, basis="One-time (lifetime, 15 years) for private non-transport vehicles; periodic (quarterly/annual) for transport vehicles", notes="", conf="verify"):
    return {"tax": "tax.state.road_tax", "two_wheeler": tw, "car": car, "ev_concession": ev, "basis": basis,
            "notes": notes, "confidence": conf, "as_of": AS}


def lev(name, detail, tax=None, conf="verify"):
    d = {"name": name, "detail": detail, "confidence": conf}
    if tax:
        d["tax"] = tax
    return d


def unit(name, value, unit_id=None, notes="", conf="regional_practice"):
    d = {"local_name": name, "value": value, "notes": notes, "confidence": conf}
    if unit_id:
        d["unit"] = unit_id
    return d


def juris(lines, misc="", conf="common_practice"):
    return {"typical_jurisdiction_lines": lines, "notes": misc, "confidence": conf}


def state(**kw):
    order = ["id", "name", "type", "gst_state_code", "legacy_codes", "gst_tax_type", "special_category", "capital",
             "major_trade_hubs", "languages", "billing_language_notes", "eway_bill", "petroleum_vat", "liquor",
             "electricity_duty", "stamp_duty_registration", "apmc_mandi", "professional_tax", "road_tax_vehicle",
             "other_state_levies", "tcs_or_state_specific_compliance", "local_billing_practices", "regional_units",
             "jurisdiction_and_misc"]
    out = {k: kw[k] for k in order if k in kw}
    for k, v in kw.items():
        if k not in out:
            out[k] = v
    return out


def hub(city, trades):
    return {"city": city, "trades": trades}
