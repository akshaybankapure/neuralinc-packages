"""Shared helpers for building modules 03 and 04."""

LANGS = ["en", "hi", "gu", "mr", "pa", "bn", "ta", "te", "kn", "ml", "or", "as", "ur", "mwr", "sd", "kok"]


def al(**kw):
    """aliases: al(en=[..], hi=[..], hi_latn=[..]) -> dict with only non-empty keys."""
    out = {}
    for k, v in kw.items():
        if v:
            out[k] = list(v) if isinstance(v, (list, tuple)) else [v]
    return out


def F(spec):
    """'field|description|rule' -> dict"""
    parts = [p.strip() for p in spec.split("|")]
    while len(parts) < 3:
        parts.append("")
    return {"field": parts[0], "description": parts[1], "rule": parts[2]}


def FL(*specs):
    return [F(s) for s in specs]


def L(ref, note="", conf="statutory"):
    return {"ref": ref, "note": note, "confidence": conf}


def DS(strong, medium, weak, regex):
    return {"strong": strong, "medium": medium, "weak": weak, "regex": regex}


DOC_KEYS = ["id", "name", "aliases", "purpose", "issued_by", "issued_to", "legal_basis", "when_mandatory",
            "mandatory_fields", "optional_fields", "numbering_rules", "copies", "time_limits",
            "linked_documents", "digital_variants", "detection_signals", "applies_to_verticals",
            "scale_notes", "state_notes"]


def D(**kw):
    d = {}
    for k in DOC_KEYS:
        d[k] = kw.pop(k, None)
    # defaults
    if d["optional_fields"] is None:
        d["optional_fields"] = []
    if d["copies"] is None:
        d["copies"] = []
    if d["time_limits"] is None:
        d["time_limits"] = []
    if d["digital_variants"] is None:
        d["digital_variants"] = []
    if d["state_notes"] is None:
        d["state_notes"] = []
    if d["linked_documents"] is None:
        d["linked_documents"] = []
    if d["applies_to_verticals"] is None:
        d["applies_to_verticals"] = "all"
    d.update(kw)  # extra keys (edge_cases, legends, examples, etc.)
    missing = [k for k in DOC_KEYS if d.get(k) is None]
    if missing:
        raise ValueError(f"{d.get('id')} missing {missing}")
    return d


def SN(nano, micro=None, small=None, medium=None, large=None, ent=None, govt=None):
    out = {"scale.nano": nano}
    if micro:
        out["scale.micro"] = micro
    if small:
        out["scale.small"] = small
    if medium:
        out["scale.medium"] = medium
    if large:
        out["scale.large"] = large
    if ent:
        out["scale.enterprise_listed"] = ent
    if govt:
        out["scale.government"] = govt
    return out


def ST(state, detail, conf="regional_practice", terms=None):
    d = {"state": state, "detail": detail, "confidence": conf}
    if terms:
        d["terms"] = terms
    return d


# Common field specs reused across GST documents
SUPPLIER = [
    "supplier_name|Legal/trade name of supplier|Must match GSTIN registration (legal or trade name)",
    "supplier_address|Principal/additional place of business address|Must be a registered place of business of that GSTIN",
    "supplier_gstin|15-char GSTIN of supplier|Regex ^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z][1-9A-Z]Z[0-9A-Z]$ with mod-36 check digit; first 2 digits = state code",
]
DOCNO = "document_number|Consecutive serial number, one or multiple series|<=16 characters; only A-Z a-z 0-9, hyphen '-' and slash '/'; unique per financial year (Apr-Mar) per GSTIN"
DOCDATE = "document_date|Date of issue|Cannot be a future date; Indian FY Apr-Mar decides the series"
RECIP_REG = "recipient_name_address_gstin|Name, address and GSTIN/UIN of recipient|Required if recipient is registered; GSTIN state code drives place of supply checks"
RECIP_URD = "recipient_name_address_unregistered|Name and address of recipient + delivery address + state name and code|Required when recipient unregistered and taxable value >= Rs 50,000 (or on request); state name/code needed for inter-state B2C"
SIGN = "signature|Signature or digital signature of supplier or authorised representative|Physical/DSC/e-sign; not required on an e-invoice authenticated by IRN (verify current proviso)"
