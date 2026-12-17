import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from h import AS
import s1, s2, s3, s4
from p_national import NATIONAL_RULES
from p_cross import CROSS

ROOT = Path(str(__import__("pathlib").Path(__file__).resolve().parents[3]))
reg = json.loads((ROOT / "modules/_registry.json").read_text())
order = list(reg["states"].keys())

states = {s["id"]: s for s in s1.STATES + s2.STATES + s3.STATES + s4.STATES}
missing = [i for i in order if i not in states]
extra = [i for i in states if i not in order]
assert not missing and not extra, (missing, extra)
ordered = [states[i] for i in order]

NATIONAL_RULES["gst_state_code_table"] = [
    {"code": s["gst_state_code"], "state": s["id"], "name": s["name"], "type": s["type"], "intra_state_tax": s["gst_tax_type"]} for s in ordered
]

module = {
    "module": "states",
    "version": "1.0.0",
    "as_of": AS,
    "description": "State/UT-wise rules that change when the same bill is issued in a different state: GST code and tax head, registration/composition thresholds, intra-state e-way bill limits, VAT on petroleum, liquor regime, electricity duty, stamp duty, mandi fees, professional tax, road tax, other state/local levies, local billing practices and regional units. Facts marked 'verify' must be checked before relying on them.",
    "sources": [
        {"what": "Petrol/diesel VAT", "url": "https://ppac.gov.in/prices/vat-sales-tax-gst-rates", "note": "PPAC page last updated 16-12-2026 (statement dated 12.08.2026)"},
        {"what": "Intra-state e-way bill thresholds", "url": "https://taxguru.in/goods-and-service-tax/synopsis-intra-state-e-way-bill.html", "note": "2021 synopsis with notification refs"},
        {"what": "Intra-state e-way bill thresholds (2026 review)", "url": "https://mybillbook.in/s/eway-bill-limit/"},
        {"what": "Chhattisgarh EWB ₹1 lakh from 1 Apr 2025", "url": "https://taxguru.in/goods-and-service-tax/chhattisgarh-gst-dept-raises-intra-state-e-way-bill-limit-april-01-2025.html"},
        {"what": "West Bengal PT schedule from 1 Oct 2026", "url": "https://www.taxaj.com/learn/west-bengal-professional-tax-new-slabs-2026/"},
        {"what": "Karnataka PT amendment 2025", "url": "https://ksandk.com/newsletter/karnataka-professional-tax-higher-income/"},
        {"what": "Karnataka registration fee 2%", "url": "https://ksandk.com/newsletter/karnataka-doubles-property-registration-fee-in-2025/"},
        {"what": "Chennai PT revision", "url": "https://ascent-hr.com/notification/professional-tax-slab-revision-chennai/"},
        {"what": "Telangana stamp duty structure", "url": "https://mcrhrdi.gov.in/2026/group1/week4/Rajiv%20Gandhi%20Hanumanthu,%20IAS%20MCRHRDI%20-%20R&S%2012.02.2026.pdf"},
        {"what": "Arhtiya commission revision 2026-27", "url": "https://www.newsonair.gov.in/govt-revises-commission-rates-for-wheat-and-paddy-procurement-from-rabi-2026-27"},
        {"what": "AP excise policy 2024-26", "url": "https://indianstates.csis.org/articles/2024-10-09-andhra-pradesh-announces-the-andhra-pradesh-excise-policy-2024-26-allowing-private-entities-to-sell-liquor-through-3-396-shops-from-october-12-up-to-september-30-2026/andhra-pradesh-announces-the-andhra-pradesh-excise-policy-2024-26-allowing-private-entities-to-sell-liquor-through-3-396-shops-from-october-12-up-to-september-30-2026"},
        {"what": "Stamp duty overview 2026", "url": "https://www.squareyards.com/blog/stamp-duty-and-registration-charges-guide"}
    ],
    "national_rules": NATIONAL_RULES,
    "states": ordered,
    "cross_state_rules": CROSS,
}

out = ROOT / "modules/06_states.json"
out.write_text(json.dumps(module, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("wrote", out, out.stat().st_size, "bytes;", len(ordered), "states;", len(CROSS), "cross rules")
