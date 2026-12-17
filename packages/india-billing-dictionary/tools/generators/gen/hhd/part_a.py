import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[4] / "tools/generators/gen"))
from helpers import *

V = "healthcare_hospitals_diagnostics"
P = f"vert.{V}"
F = lambda x: f"fld.{V}.{x}"
C = lambda x: f"chg.{V}.{x}"

META = {
  "id": P,
  "name": "Healthcare: hospitals, nursing homes, clinics, diagnostics, dental, dialysis, physiotherapy, ambulance, veterinary",
  "sector": "services",
  "summary": ("Bills raised by clinical establishments and practitioners: OPD fee receipts, IPD interim/final bills with room-category tariffs, "
              "doctor/OT/anaesthesia fees, pharmacy and implants (MRP/NPPA ceilings), investigations, packages vs itemised billing, deposits and refunds, "
              "and the payer layer on top of the hospital bill — TPA/insurer cashless (approved vs billed, IRDAI non-payable items, proportionate deduction, "
              "co-pay, deductible, sub-limits), corporate credit, CGHS/ECHS/PM-JAY/state-scheme package rates. Healthcare services by a clinical "
              "establishment, authorised medical practitioner or paramedic are GST-exempt (entry 74 of the services exemption notification 12/2017-CT(R)); "
              "carve-outs: non-ICU room rent above ₹5,000/day/patient taxed at 5% without ITC (verify continuing after GST 2.0), cosmetic/aesthetic "
              "procedures not for restoring/reconstructing anatomy at 18%, OPD/walk-in pharmacy sales at goods rates (mostly 5%), canteen/parking/"
              "attendant services taxable. Scale runs from a village RMP's unwritten fee and a GP's chit to listed chains (Apollo, Max, Fortis, Narayana, "
              "Dr Lal PathLabs, Metropolis) on SAP/Oracle/in-house HIS with payer-wise tariff engines."),
}

SUBSEGMENTS = [
  {"id": f"{P}.multispecialty_hospital", "name": "Multi-/super-speciality hospital (IPD + OPD)",
   "notes": "100–1,500 beds, NABH, HIS-driven, TPA desk, payer-wise tariffs (cash, insurer PPN, corporate, CGHS, ECHS, PSU, PM-JAY, state scheme).",
   "billing_specifics": ["Interim (running) bill daily or on request; final bill at discharge with department-wise summary + itemised annexure",
                         "Tariff varies by room category: doctor visit, nursing, investigations, OT charges often carry a multiplier (e.g. general 1.0, twin 1.1, single 1.25, deluxe 1.5, suite 2.0)",
                         "Bed day counted per midnight census or 24-hour cycle; checkout time (often 12 noon) decides an extra day",
                         "Pharmacy & consumables issued against IP number, billed at MRP; returns credited before final bill",
                         "Implant sticker (brand, size, lot, serial, MRP) pasted on bill/annexure; stents & knee implants capped by NPPA ceiling",
                         "Deposit at admission (₹10k–₹2L by procedure), top-ups, refund cheque/NEFT after final settlement",
                         "Cashless: pre-auth → initial approval → enhancement → final approval; patient pays non-payables, co-pay, deductions"]},
  {"id": f"{P}.nursing_home_small_hospital", "name": "Nursing home / small hospital (10–50 beds)",
   "notes": "Owner-doctor run, often maternity/surgery; partially computerised.",
   "billing_specifics": ["Package quotes common: 'normal delivery ₹25,000 all-inclusive 2 days', 'LSCS ₹55,000 3 days'",
                         "Medicines often bought by patient from attached/nearby medical store on separate bill",
                         "Bill book or Excel/basic HMIS; one-page bill with 6–12 heads; doctor fees lumped as 'professional charges'",
                         "Cash/UPI dominant; TPA cashless only if empanelled with a few TPAs/PPN"]},
  {"id": f"{P}.clinic_gp_specialist", "name": "Clinic: GP, specialist chamber, polyclinic",
   "notes": "Consultation fee receipt; often no printed bill at all.",
   "billing_specifics": ["Fee written on prescription pad or a numbered receipt; follow-up free within 5–15 days (doctor-specific)",
                         "Small procedures billed as fixed fees: dressing, suturing, injection, nebulisation, ECG",
                         "Dispensing doctors (common in UP, Bihar, WB, Odisha, rural everywhere) bundle 2–3 days' medicines into the fee"]},
  {"id": f"{P}.village_rmp_dawakhana", "name": "Rural RMP / 'doctor babu' / dawakhana / vaidya / hakeem",
   "notes": "Informal or AYUSH practitioners; payment in cash, sometimes deferred to harvest or in kind.",
   "billing_specifics": ["No bill; amount told verbally ('fees + dawa ₹150'); khata for regular families",
                         "Ayurvedic/Unani/Homeopathic practitioners dispense their own preparations; fee and medicine merged"]},
  {"id": f"{P}.diagnostic_lab_pathology", "name": "Pathology / diagnostic laboratory and collection centres",
   "notes": "Standalone labs, chains (hub-and-spoke), franchised collection centres, hospital labs.",
   "billing_specifics": ["Test-wise MRP from rate list; profiles/packages (e.g. 'full body checkup 60 tests ₹1,499')",
                         "Home collection charge ₹50–₹300, waived above a bill value", "Urgent/STAT surcharge; report delivery by WhatsApp/email/app",
                         "B2B rates to hospitals/clinics/collection centres (30–60% off MRP) billed monthly on statement",
                         "Referring-doctor share ('cut') never printed — hidden as marketing/consultancy or not booked; it is unethical under NMC regulations"]},
  {"id": f"{P}.radiology_imaging", "name": "Radiology / imaging centre (X-ray, USG, CT, MRI, PET-CT, mammography)",
   "notes": "Per study/region pricing; contrast and film/CD extra.",
   "billing_specifics": ["X-ray per view (AP/LAT), CT/MRI per region; plain vs contrast", "Contrast agent and injector charge as separate line",
                         "Obstetric USG needs PCPNDT Form F and declaration; sex determination prohibited — bill shows 'USG obstetric' only",
                         "Film/CD/report reprint charges; tele-radiology reporting fees between centres (B2B)"]},
  {"id": f"{P}.dental_clinic", "name": "Dental clinic / dental chain",
   "notes": "Per-tooth and per-sitting billing; lab work (crowns, aligners) passed through.",
   "billing_specifics": ["Tooth number (FDI 11–48) per line; RCT per canal/tooth; crown by material (PFM, zirconia, E-max)",
                         "Treatment plan estimate with staged payments; EMI via fintech", "Teeth whitening, veneers for smile design = cosmetic → 18% (verify per case)"]},
  {"id": f"{P}.dialysis_centre", "name": "Dialysis centre",
   "notes": "Per-session billing; PPP centres under Pradhan Mantri National Dialysis Programme.",
   "billing_specifics": ["Per session ₹1,500–₹4,000; dialyser single-use vs reuse charge; EPO/iron injections extra", "Monthly statement for 8–13 sessions"]},
  {"id": f"{P}.physiotherapy_rehab", "name": "Physiotherapy / rehabilitation / home nursing",
   "notes": "Per session or package of sessions; home visits extra.",
   "billing_specifics": ["Session pack '10 sessions ₹5,000'; home visit charge", "Home nursing per 12/24-hour shift; attendant (non-nursing) per day"]},
  {"id": f"{P}.ambulance_services", "name": "Ambulance (BLS/ALS), hearse, air ambulance",
   "notes": "Base fare + per km + waiting; 108/102 government ambulances free.",
   "billing_specifics": ["Base for first 10 km + ₹/km thereafter + waiting per hour; ALS adds paramedic/doctor and oxygen", "Hearse/dead-body van per trip"]},
  {"id": f"{P}.ivf_fertility_specialty_daycare", "name": "IVF/fertility, eye, day-care and cosmetic/aesthetic centres",
   "notes": "Cycle-based or procedure packages; aesthetic procedures taxable.",
   "billing_specifics": ["IVF cycle package + drugs + embryo freezing/storage per year", "Cataract package by IOL type (monofocal/multifocal/toric)",
                         "Hair transplant per graft, botox per unit, laser per session — 18% when cosmetic"]},
  {"id": f"{P}.govt_scheme_hospital", "name": "Government / scheme-empanelled billing (CGHS, ECHS, PM-JAY, state schemes, ESIC)",
   "notes": "Package-rate claims through scheme portals (TMS/BIS for PM-JAY, CGHS/ECHS bill portals).",
   "billing_specifics": ["Package code + rate as per scheme HBP; beneficiary pays nothing for covered package", "Room entitlement by CGHS pay level (general/semi-private/private)",
                         "Pre-auth on portal, claim with discharge summary, deductions for missing documents"]},
  {"id": f"{P}.veterinary_clinic", "name": "Veterinary clinic / pet hospital",
   "notes": "Health care of animals/birds exempt; grooming/boarding/pet food sale taxable.",
   "billing_specifics": ["Consult + vaccine + deworming lines; pet name, species, breed on bill", "Grooming/boarding at 18%; pet food/accessories at goods rates"]},
]

HSN = [
  hsn("9993", "Human health and social care services (SAC group)", 0, "Exempt when healthcare service by clinical establishment / authorised medical practitioner / paramedic (entry 74, 12/2017-CT(R))."),
  hsn("999311", "Inpatient services", 0, "Exempt; room rent (non-ICU/CCU/ICCU/NICU) > ₹5,000 per day per patient taxed 5% without ITC (verify post GST 2.0)."),
  hsn("999312", "Medical and dental services (OPD consultation, procedures)", 0, "Exempt; cosmetic/plastic surgery other than reconstructive is taxable 18%."),
  hsn("999313", "Childbirth and related services", 0, "Exempt.", "verify"),
  hsn("999314", "Nursing and physiotherapeutic services", 0, "Exempt when by recognised paramedic/clinical establishment.", "verify"),
  hsn("999315", "Ambulance services", 0, "Transportation of patient to/from clinical establishment is within 'health care services' definition.", "verify"),
  hsn("999316", "Medical laboratory and diagnostic-imaging services", 0, "Exempt as healthcare (diagnosis)."),
  hsn("999317", "Blood, sperm and organ bank services", 0, "Exempt; human blood and its components (3002) nil.", "verify"),
  hsn("999319", "Other human health services (incl. cosmetic procedures)", 18, "Exempt if diagnosis/treatment; 18% for cosmetic/aesthetic not reconstructive.", "verify"),
  hsn("999311", "Room rent > ₹5,000/day (non-ICU)", 5, "5% without ITC on the room charge only (whole room charge, not excess). Verify continuing after GST 2.0.", "verify"),
  hsn("9983", "Veterinary services (SAC 99835x)", 0, "Services by a veterinary clinic in relation to health care of animals or birds exempt (verify SAC digit and entry).", "verify"),
  hsn("999722", "Beauty/cosmetic & non-medical wellness treatment", 18, "Aesthetic clinics, spa; GST 2.0 cut salon/beauty to 5% without ITC — verify whether medical-aesthetic clinics fall here or 18%.", "verify"),
  hsn("996331", "Canteen/cafeteria food to attendants/visitors", 5, "Restaurant service 5% without ITC.", "common_practice"),
  hsn("996743", "Parking services", 18, "Hospital paid parking.", "common_practice"),
  hsn("3004", "Medicaments (OPD/walk-in pharmacy sale)", 5, "Most medicines 5% post GST 2.0; notified life-saving drugs nil (verify list). IPD medicines inside composite healthcare supply → exempt.", "verify"),
  hsn("3002", "Vaccines, blood fractions, immunological products", 5, "Human blood & components nil; vaccines 5% (verify individual items).", "verify"),
  hsn("3006", "Diagnostic reagents, surgical sutures, blood-grouping reagents", 5, "Post GST 2.0 rate cut on diagnostic kits/reagents (verify).", "verify"),
  hsn("9021", "Orthopaedic appliances, stents, implants, hearing aids", 5, "When sold separately; inside IPD composite → exempt. Hearing aids 0/5 verify.", "verify"),
  hsn("9018", "Medical, surgical, dental instruments and appliances", 5, "GST 2.0 moved most medical devices to 5% (verify).", "verify"),
  hsn("2804", "Medical grade oxygen", 5, "When sold (home cylinders/concentrator refills).", "verify"),
  hsn("9004", "Spectacles, corrective", 5, "Hospital optical counter.", "verify"),
  hsn("997319", "Rental of medical equipment (oxygen concentrator, hospital bed at home)", 18, "Leasing/rental of goods — follows goods rate under rental entry; verify (may be 5% if goods at 5%).", "verify"),
]
