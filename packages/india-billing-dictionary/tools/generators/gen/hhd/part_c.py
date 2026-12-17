from part_b import *

EX = dict(gst="exempt", rate=0, hsn="9993", itc="not_applicable_exempt_output", conf="statutory")
HOSP = ["role.service_provider"]
CH = []
def add(*a, **k):
    CH.append(chg(*a, **k))

add(C("consultation_fee"), "OPD consultation fee", "base_value", "Doctor's fee for an outpatient consultation; first visit vs follow-up (often free within 5–15 days).",
    A(["consultation", "consult fee", "OPD fee", "doctor fee", "visit fee", "fees", "consultation charges", "new case", "follow up", "revisit"],
      hi=["परामर्श शुल्क", "डॉक्टर फीस"], hi_latn=["paramarsh shulk", "dikhai", "dikhaai", "fees", "doctor fees"], mr=["सल्ला शुल्क"], mr_latn=["salla shulk", "tapasni fee"],
      bn_latn=["doctor er fees", "visit"], ta_latn=["aalosanai kattanam", "doctor fees"], te_latn=["consultation fee", "doctor fee"], gu_latn=["fee", "tapas fee"], kn_latn=["salahe shulka"], ml_latn=["consultation fee", "OP ticket"]),
    ["consultation", "consult", "opd fee", "doctor fee", "follow up"], regex=["(?i)consult(ation)?\\s*(fee|charges?)", "(?i)\\bopd\\s*fee"],
    co=[F("doctor_reg_no"), F("op_number")], neg=["consultation (legal)", "tax consultation", "consultancy charges"],
    methods=["calc.flat"], formula="fee per visit (new/follow-up/emergency/tele); 0 if follow-up within free window",
    rng={"INR": [100, 3000]}, roles=HOSP, scales=["scale.nano", "scale.micro", "scale.small", "scale.medium", "scale.large", "scale.enterprise_listed"],
    ledger="Income from medical services", printed=["Consultation", "Fee receipt on prescription pad", "OPD bill"],
    edges=["Senior consultant fee 2–3× junior; ‘super-specialist second opinion’ ₹2,000+", "Doctor in own clinic: fee receipt is the only document; no GST registration needed if only exempt services"], **EX)
add(C("emergency_charges"), "Emergency / casualty charges", "charge", "Casualty registration + emergency physician consult + triage, often a flat ER fee.",
    A(["emergency charges", "casualty", "ER charges", "triage", "emergency consultation"], hi_latn=["emergency", "aapatkalin"], ta_latn=["avasara sigichai"]),
    ["emergency", "casualty", "er charges"], methods=["calc.flat"], formula="flat ER fee (+ doctor fee if specialist called)", rng={"INR": [300, 2500]}, roles=HOSP, **EX)
add(C("registration_fee"), "Registration / file / card charge", "charge", "One-time UHID creation, OPD card or file; renewal yearly in some hospitals; govt hospitals ₹5–₹20 'parchi'.",
    A(["registration", "reg charges", "file charge", "card fee", "OPD card", "parchi"], hi_latn=["parchi", "parchi shulk", "panjikaran"], bn_latn=["ticket"], ml_latn=["OP ticket"], ta_latn=["cheetu"]),
    ["registration", "file charge", "card", "parchi"], methods=["calc.flat"], rng={"INR": [10, 500]}, roles=HOSP,
    edges=["Insurers treat registration/admission charges as non-payable (IRDAI List I/II) — patient pays."], **EX)
add(C("admission_charges"), "Admission charges / admission kit", "charge", "IPD admission processing fee; admission kit (toiletries, slippers, tooth brush) is non-medical.",
    A(["admission charges", "admission kit", "adm charges", "admission fee"], hi_latn=["bharti shulk", "admission"]),
    ["admission charge", "admission kit"], methods=["calc.flat"], rng={"INR": [300, 2000]}, roles=HOSP,
    tnotes="Kit sold standalone could be taxable; inside IPD composite exempt.", **EX)
add(C("room_rent"), "Room / bed charges", "base_value", "Per bed-day tariff by category (general, twin, single, deluxe, suite). Often includes basic nursing + diet in some hospitals.",
    A(["room rent", "bed charges", "room charges", "ward charges", "accommodation", "bed rent", "single room", "deluxe"], hi=["कमरा किराया"], hi_latn=["kamra kiraya", "bed charge", "room ka kiraya"],
      mr_latn=["kholi bhade"], ta_latn=["arai vaadagai"], te_latn=["room adde", "gadi adde"], bn_latn=["bed bhara", "cabin charge"], kn_latn=["kone baadige"], gu_latn=["room bhadu"], ml_latn=["muri vaadaka"]),
    ["room rent", "bed charges", "room charges", "ward", "accommodation"], regex=["(?i)(room|bed|ward)\\s*(rent|charges?)", "(?i)\\b(single|twin|deluxe|suite)\\s*room"],
    co=[F("ward_bed"), F("length_of_stay")], methods=["calc.per_time"], basis=F("length_of_stay"), formula="bed_days × tariff(category, payer)",
    rng={"INR_per_day": [800, 25000]}, gst="own_rate", rate=5, hsn="999311", itc="not_allowed",
    tnotes="Exempt up to ₹5,000/day/patient; if the room charge exceeds ₹5,000 per day (non-ICU/CCU/ICCU/NICU), the entire room charge is taxable at 5% without ITC (from 18 Jul 2022). Continuation after GST 2.0 to be verified. Other services stay exempt.",
    conf="verify", roles=HOSP, ledger="IPD income — room", printed=["Room Rent", "Bed Charges", "Accommodation Charges"],
    edges=["Room upgraded mid-stay: split days by category; GST only on days above ₹5,000", "Package bills: insurer/CGHS package includes room — no separate GST line usually (verify valuation)", "Half-day rule: discharge before 12 noon → no charge for discharge day in many hospitals"])
add(C("icu_charges"), "ICU / CCU / NICU / PICU / HDU charges", "base_value", "Critical-care bed-day tariff, usually includes monitoring and intensivist round; ventilator extra.",
    A(["ICU charges", "ICCU", "CCU", "NICU", "PICU", "HDU", "MICU", "SICU", "critical care", "step down"], hi_latn=["ICU bed", "gahan chikitsa"], ta_latn=["theevira sigichai pirivu"]),
    ["icu", "iccu", "nicu", "picu", "hdu", "critical care"], regex=["(?i)\\b(m|s|n|p|i)?cc?u\\b"], methods=["calc.per_time"], formula="ICU days × tariff", rng={"INR_per_day": [3000, 40000]},
    tnotes="ICU/CCU/ICCU/NICU room charges excluded from the ₹5,000 taxable-room rule — exempt regardless of tariff.", roles=HOSP, **EX)
add(C("nursing_charges"), "Nursing charges", "charge", "Per day nursing; sometimes merged with room rent; 1:1 nursing in ICU billed higher. IRDAI lists nursing as subsumed into room charges where hospital doesn't separately charge.",
    A(["nursing charges", "nursing care", "nursing", "sister charges"], hi_latn=["nursing", "sister ka charge"], ta_latn=["sevilier kattanam"]),
    ["nursing charge", "nursing care"], methods=["calc.per_time"], formula="days × nursing rate(category)", rng={"INR_per_day": [300, 4000]}, roles=HOSP, **EX)
add(C("rmo_charges"), "RMO / duty doctor / medical officer charges", "charge", "Resident medical officer round charges per day.",
    A(["RMO charges", "duty doctor", "medical officer charges", "resident doctor"], hi_latn=["RMO"]), ["rmo", "duty doctor", "resident medical officer"],
    methods=["calc.per_time"], formula="days × RMO rate", rng={"INR_per_day": [200, 1500]}, roles=HOSP, **EX)
add(C("doctor_visit_charges"), "Consultant visit charges (IPD)", "charge", "Each visit by primary consultant during admission; tariff × room multiplier; emergency/night visit premium.",
    A(["doctor visit", "consultant visit", "visit charges", "professional charges", "doctor round"], hi_latn=["doctor visit", "round"], bn_latn=["visit"], ta_latn=["maruthuvar varugai"]),
    ["visit", "consultant visit", "doctor visit", "professional charges"], methods=["calc.per_unit"], formula="visits × visit_rate × room_multiplier",
    rng={"INR_per_visit": [300, 3000]}, roles=HOSP,
    tnotes="Hospital bills it; consultant paid by hospital (TDS 194J/393) — or hospital collects as pure agent and passes on (still exempt).", **EX)
add(C("cross_consultation"), "Cross / referral consultation (other specialist)", "charge", "Visit by a specialist of another department called by the treating consultant.",
    A(["cross consultation", "cross consult", "referral visit", "opinion"], hi_latn=["dusre doctor ki visit"]), ["cross consult", "opinion", "referral visit"],
    methods=["calc.per_unit"], formula="visits × specialist rate × room_multiplier", roles=HOSP, **EX)
add(C("surgeon_fee"), "Surgeon fee", "charge", "Operating surgeon's professional fee — fixed by procedure grade or schedule, × room multiplier.",
    A(["surgeon fee", "surgeon charges", "operation charges (surgeon)", "professional fee"], hi_latn=["operation fees", "surgeon ki fees"], ta_latn=["aruvai sigichai kattanam"], bn_latn=["operation er charge"]),
    ["surgeon fee", "surgeon charges"], co=[C("anaesthetist_fee"), C("ot_charges")], methods=["calc.flat", "calc.slab"], formula="tariff(procedure_grade, room category)",
    rng={"INR": [5000, 500000]}, roles=HOSP, **EX)
add(C("assistant_surgeon_fee"), "Assistant surgeon fee", "charge", "Typically 20–25% of surgeon fee.",
    A(["assistant surgeon", "asst surgeon", "assistant fee"]), ["assistant surgeon", "asst surgeon"], methods=["calc.percent_of_base"], basis=C("surgeon_fee"),
    formula="surgeon_fee × 20–25%", rng={"pct_of_surgeon_fee": [15, 30]}, roles=HOSP, **EX)
add(C("anaesthetist_fee"), "Anaesthetist fee", "charge", "Anaesthesia professional fee, typically 25–35% of surgeon fee; or per hour; GA vs spinal vs local.",
    A(["anaesthesia charges", "anaesthetist fee", "anesthesia", "GA charges", "spinal", "anaesthesiologist"], hi_latn=["behoshi ka charge", "anaesthesia"], ta_latn=["mayakka maruthuvar kattanam"]),
    ["anaesthe", "anesthe", "ga charges"], regex=["(?i)ana?esthe(sia|tist|siologist)"], methods=["calc.percent_of_base", "calc.per_time"], basis=C("surgeon_fee"),
    formula="surgeon_fee × 25–35%  |  hours × hourly rate", rng={"pct_of_surgeon_fee": [20, 40]}, roles=HOSP, **EX)
add(C("ot_charges"), "Operation theatre charges", "charge", "OT use by hour or by procedure grade; includes OT staff, basic instruments, sterilisation; laparoscopic/robotic tower extra.",
    A(["OT charges", "operation theatre", "theatre charges", "OT rent", "minor OT", "major OT", "cath lab charges", "robotic charges"], hi_latn=["OT charge", "operation theater ka kiraya"], ta_latn=["aruvai arangu kattanam"]),
    ["ot charges", "operation theatre", "theatre", "cath lab", "minor ot"], regex=["(?i)\\bo\\.?t\\.?\\s*(charges?|rent)"], neg=["overtime", "OT (overtime) wages"],
    methods=["calc.per_time", "calc.slab"], formula="hours × OT rate(grade) or grade flat; robotic arm usage flat", rng={"INR": [3000, 150000]}, roles=HOSP, **EX)
add(C("ot_consumables"), "OT / surgical consumables & instruments", "charge", "Sutures, staplers, trocars, drapes, laparoscopic kit, disposable instruments used in OT; at MRP.",
    A(["OT consumables", "surgical consumables", "lap kit", "disposables", "staplers", "sutures", "instrument charges"], hi_latn=["saamaan", "OT ka saamaan"]),
    ["ot consumable", "surgical consumable", "suture", "stapler", "trocar", "disposable"], methods=["calc.actuals"], formula="Σ qty × MRP (≤ MRP)", roles=HOSP,
    tnotes="Part of composite IPD healthcare → exempt; hospital cannot claim ITC on purchases (exempt output).", **EX)
add(C("implant_charges"), "Implants / prosthesis / stent", "charge", "Stents, orthopaedic implants (knee, hip, plates, screws), IOLs, pacemakers, valves, mesh — at MRP/NPPA ceiling with sticker.",
    A(["implant", "prosthesis", "stent", "DES", "knee implant", "IOL", "lens", "pacemaker", "valve", "plate & screw", "mesh"], hi_latn=["implant", "stent", "rod", "plate", "lens daali"], ta_latn=["implant"]),
    ["implant", "stent", "prosthesis", "iol", "pacemaker", "mesh", "plate"], co=[F("implant_sticker")], methods=["calc.actuals"], formula="qty × min(MRP, NPPA ceiling)",
    roles=HOSP, edges=["Coronary stents and knee implants under NPPA price control (ceiling revised annually — verify current); bill > ceiling = overcharging", "Insurer sub-limit on implants or cataract IOL may cap payable"],
    tnotes="Exempt within IPD; implant sold separately (e.g., hearing aid counter) → goods rate.", **EX)
add(C("pharmacy_ipd"), "Pharmacy — medicines issued to in-patient", "charge", "Drugs/IV fluids/injections issued from hospital pharmacy against IP number, at MRP; returns credited.",
    A(["pharmacy", "medicines", "drugs", "pharmacy charges", "IP pharmacy", "drug charges", "IV fluids", "injections"], hi=["दवाइयाँ"], hi_latn=["dawai", "dawa", "davai"], ta_latn=["marunthu"], te_latn=["mandulu"], bn_latn=["oshudh"], mr_latn=["aushadh"], kn_latn=["aushadhi"], gu_latn=["dava"], ml_latn=["marunnu"]),
    ["pharmacy", "medicine", "drug", "iv fluid", "injection"], methods=["calc.actuals"], formula="Σ (issued − returned) × MRP − pharmacy discount", roles=HOSP,
    tnotes="Supplied as part of composite inpatient healthcare → exempt (CBIC FAQ/AAR view); ITC not available. Billed at ≤ MRP.", **EX)
add(C("pharmacy_opd_sale"), "OPD / walk-in pharmacy sale", "base_value", "Retail sale of medicines to outpatients/public from hospital pharmacy — a separate taxable supply of goods.",
    A(["pharmacy bill", "OP pharmacy", "medicine bill", "chemist bill"], hi_latn=["dawai ka bill"]), ["pharmacy bill", "op pharmacy", "batch", "exp"],
    co=[F("batch_no"), F("expiry"), F("mrp")], methods=["calc.back_calculated_from_mrp"], formula="taxable = MRP_incl × qty ÷ (1 + rate/100)", gst="own_rate", rate=5, hsn="3004", itc="available",
    tnotes="Most medicines 5% post GST 2.0; notified life-saving drugs nil (verify). Needs drug licence Form 20/21 and GST registration.", conf="verify", roles=["role.retailer"])
add(C("medical_consumables"), "Ward / medical consumables", "charge", "Syringes, cannula, catheter, gloves, dressings, IV sets used on ward.",
    A(["consumables", "medical consumables", "ward consumables", "disposables", "surgicals"], hi_latn=["saamaan", "consumable"]), ["consumable", "cannula", "syringe", "catheter", "gloves", "dressing material"],
    methods=["calc.actuals"], formula="Σ qty × MRP", roles=HOSP, tnotes="Items like gloves (non-sterile), masks, thermometers may be IRDAI non-payable.", **EX)
add(C("lab_investigations"), "Laboratory investigations", "charge", "Pathology tests (haematology, biochemistry, microbiology, histopathology) by test rate × room multiplier (IPD).",
    A(["investigations", "lab charges", "pathology", "laboratory", "blood tests", "tests"], hi=["जाँच"], hi_latn=["jaanch", "test", "khoon ki jaanch"], ta_latn=["parisothanai"], te_latn=["pariksha"], bn_latn=["porikkha", "test"], mr_latn=["chachani"], gu_latn=["tapas", "riport"]),
    ["investigation", "lab", "pathology", "cbc", "lft", "kft", "hba1c", "culture"], methods=["calc.per_unit"], formula="Σ test_rate(payer) × room_multiplier", roles=HOSP, **EX)
add(C("radiology_imaging"), "Radiology / imaging", "charge", "X-ray (per view), USG, CT, MRI, PET-CT, mammography, Doppler, fluoroscopy.",
    A(["radiology", "imaging", "X-ray", "USG", "sonography", "CT scan", "MRI", "Doppler", "PET CT"], hi_latn=["x-ray", "sonography", "MRI"], ta_latn=["scan"], bn_latn=["USG"], gu_latn=["sonography"]),
    ["x-ray", "xray", "usg", "ultrasound", "ct scan", "mri", "doppler", "mammography"], regex=["(?i)\\b(x-?ray|usg|ct|mri|hrct|cect|ncct)\\b"],
    methods=["calc.per_unit"], formula="Σ study rate (plain/contrast, region, views)", roles=HOSP, **EX)
add(C("contrast_charges"), "Contrast agent / injector charges", "charge", "Iodinated/gadolinium contrast and pressure injector for CT/MRI.",
    A(["contrast", "contrast charges", "gadolinium", "injector charges"]), ["contrast", "gadolinium", "omnipaque", "injector"], methods=["calc.flat", "calc.actuals"],
    rng={"INR": [800, 6000]}, roles=HOSP, **EX)
add(C("film_cd_report"), "Film / CD / report reprint charges", "charge", "Extra films, CD/DVD of images, duplicate report.",
    A(["film charges", "CD charges", "DVD", "duplicate report", "report reprint"]), ["film charge", "cd charge", "duplicate report"], methods=["calc.per_piece"], rng={"INR": [50, 500]}, roles=HOSP,
    tnotes="Ancillary to diagnosis → exempt; standalone copy of records to third parties may be taxable 18% (verify).", **EX)
add(C("equipment_charges"), "Equipment / machine usage charges", "charge", "Ventilator, cardiac monitor, infusion/syringe pump, BiPAP, warmer, phototherapy, DVT pump per day/hour.",
    A(["equipment charges", "ventilator charges", "monitor charges", "syringe pump", "infusion pump", "BiPAP", "phototherapy", "warmer"], hi_latn=["machine charge", "ventilator"]),
    ["ventilator", "monitor", "syringe pump", "infusion pump", "bipap", "cpap", "phototherapy", "equipment"], methods=["calc.per_time"], formula="days/hours × machine rate",
    rng={"INR_per_day": [300, 8000]}, roles=HOSP, edges=["IRDAI: monitor charges often subsumed in ICU charges (List II) — insurer disallows"], **EX)
add(C("oxygen_gases"), "Oxygen / medical gases", "charge", "Oxygen per hour or per day; nitrous oxide in OT; nebulisation.",
    A(["oxygen", "O2 charges", "oxygen per hour", "gases", "nebulization"], hi_latn=["oxygen", "nebulizer"]), ["oxygen", "o2", "nebuli", "medical gas"], regex=["(?i)\\bo2\\b"],
    methods=["calc.per_time", "calc.metered"], formula="hours × rate/hour  |  litres × rate", rng={"INR_per_hour": [50, 300]}, roles=HOSP, **EX)
add(C("blood_bank_charges"), "Blood transfusion / blood bank processing charges", "charge", "Processing/testing charges per unit (whole blood, PRBC, FFP, platelets, SDP); blood itself not sold.",
    A(["blood charges", "blood bank", "transfusion", "PRBC", "FFP", "SDP", "platelets", "cross matching"], hi_latn=["khoon", "blood ka charge"]),
    ["blood bank", "transfusion", "prbc", "ffp", "platelet", "cross match"], methods=["calc.per_unit"], formula="units × processing charge (NBTC/state cap — verify)", roles=HOSP,
    tnotes="Human blood and components nil; processing charges exempt as healthcare.", conf="verify", gst="exempt", rate=0, hsn="999317", itc="not_applicable_exempt_output")
add(C("procedure_charges"), "Bedside / minor procedure charges", "charge", "Dressing, suturing, catheterisation, Ryle's tube, injection/IV administration, ECG, endoscopy, biopsy, plaster.",
    A(["procedure charges", "dressing", "suturing", "injection charges", "ECG", "catheterization", "plaster", "POP", "endoscopy"], hi_latn=["patti", "tanka", "injection lagai", "plaster"], ta_latn=["kattu"], bn_latn=["dressing", "selai"]),
    ["procedure", "dressing", "suturing", "injection charge", "ecg", "plaster", "catheter"], methods=["calc.per_unit"], rng={"INR": [50, 15000]}, roles=HOSP, **EX)
add(C("physiotherapy_session"), "Physiotherapy session", "charge", "Per session in IPD/OPD/home; packages of sessions.",
    A(["physiotherapy", "physio", "session", "rehab", "exercise therapy", "IFT", "TENS", "ultrasound therapy"], hi_latn=["kasrat", "physio"]),
    ["physio", "physiotherapy", "rehab", "ift", "tens"], methods=["calc.per_unit"], formula="sessions × rate (+ home visit)", rng={"INR_per_session": [300, 2000]}, roles=HOSP,
    tnotes="Exempt when by physiotherapist recognised as paramedic/in clinical establishment; gym-style wellness = taxable.", conf="verify", gst="exempt", rate=0, hsn="999314", itc="not_applicable_exempt_output")
add(C("patient_diet"), "Patient diet / dietician charges", "charge", "Patient meals per day and dietician consultation; IRDAI List II: subsumed in room charges.",
    A(["diet charges", "patient diet", "food charges", "dietician", "meals"], hi_latn=["khana", "bhojan"], ta_latn=["unavu"], bn_latn=["khabar"]),
    ["diet", "dietician", "patient food", "meals"], methods=["calc.per_time"], formula="days × diet rate", rng={"INR_per_day": [200, 1200]}, roles=HOSP,
    tnotes="Patient food within IPD composite → exempt.", **EX)
add(C("attendant_charges"), "Attendant bed / food / pass charges", "charge", "Bed, food, visitor pass for the attendant — non-medical; IRDAI non-payable.",
    A(["attendant charges", "attendant bed", "attendant food", "visitor pass", "relative bed"], hi_latn=["attendant", "saath wale ka khana"]),
    ["attendant", "visitor pass", "relative"], methods=["calc.per_time"], rng={"INR_per_day": [100, 1500]}, gst="own_rate", rate=5, hsn="996331", itc="not_allowed",
    tnotes="Food to attendants held taxable in some AARs (restaurant/outdoor catering 5%); attendant bed — verify. Practice varies; many hospitals treat as exempt within composite.", conf="verify", roles=HOSP)
add(C("package_charges"), "Package charges (fixed procedure package)", "base_value", "All-inclusive procedure price for stated LOS and room category: surgery, OT, anaesthesia, room, nursing, routine meds/consumables, routine investigations.",
    A(["package", "package charges", "all inclusive", "fixed package", "PM-JAY package", "CGHS package", "surgical package"], hi_latn=["package", "pura kharcha"], ta_latn=["package"], bn_latn=["package"]),
    ["package", "all inclusive", "package rate"], co=[F("package_code")], methods=["calc.flat"], formula="package_rate(procedure, room category, payer)", roles=HOSP,
    edges=["Excluded items (implants, blood, high-end drugs, extra days) billed extra", "PM-JAY/state schemes: beneficiary must not be charged anything for covered package"], **EX)
add(C("package_excess_overstay"), "Beyond-package / overstay / exclusions", "charge", "Extra days beyond package LOS, ICU beyond limit, excluded consumables, complications.",
    A(["beyond package", "over and above package", "overstay", "extra days", "package exclusion", "outside package"], hi_latn=["package ke bahar", "extra din"]),
    ["beyond package", "outside package", "overstay", "exclusion"], methods=["calc.per_time", "calc.actuals"], formula="extra days × itemised per-day rate + excluded items at actuals", roles=HOSP, **EX)
add(C("daycare_charges"), "Day-care charges", "charge", "Procedures under 24 h: chemotherapy, cataract, dialysis, lithotripsy — day-care bed charge.",
    A(["day care", "daycare charges", "DC bed", "short stay"]), ["day care", "daycare", "short stay"], methods=["calc.flat"], rng={"INR": [500, 5000]}, roles=HOSP, **EX)
add(C("medical_records_charges"), "Medical records / file / discharge-summary copy charges", "charge", "Certified copies of records, case sheet photocopy for insurance claims.",
    A(["MRD charges", "medical records", "case sheet copy", "file charges", "documentation charges"], hi_latn=["file ki copy"]), ["mrd", "medical record", "case sheet", "documentation charge"],
    methods=["calc.flat", "calc.per_piece"], rng={"INR": [100, 1500]}, gst="own_rate", rate=18, hsn="999319", itc="available",
    tnotes="Inside IPD bill: treated as exempt by most; separate copying for a third party (insurer/lawyer) may be taxable 18% — verify. IRDAI non-payable.", conf="verify", roles=HOSP)
add(C("certificate_mlc_charges"), "Medical certificate / fitness certificate / MLC charges", "charge", "Fitness, sick-leave, disability, MLC report, post-mortem report copy.",
    A(["medical certificate", "fitness certificate", "MLC charges", "sick certificate", "disability certificate"], hi_latn=["certificate", "fitness"]),
    ["certificate", "fitness", "mlc"], methods=["calc.flat"], rng={"INR": [100, 2000]}, roles=HOSP,
    tnotes="Certificate after examination = healthcare (exempt) — verify for pure documentation certificates.", gst="exempt", rate=0, hsn="9993", itc="not_applicable_exempt_output", conf="verify")
add(C("biomedical_waste_charge"), "Bio-medical waste / infection control charge", "charge", "Flat or per-day charge some hospitals add; IRDAI non-payable/subsumed.",
    A(["BMW charges", "biomedical waste", "infection control", "sterilisation charges", "housekeeping"], hi_latn=["kachra charge"]), ["biomedical", "bmw", "infection control", "housekeeping"],
    methods=["calc.flat", "calc.per_time"], rng={"INR": [100, 1500]}, roles=HOSP, **EX)
add(C("hospital_service_charge"), "Hospital service / administrative charge (%)", "charge", "% of bill (5–10%) added by some hospitals as service/admin charge; IRDAI non-payable; restricted in some states.",
    A(["service charge", "admin charges", "hospital charges", "surcharge", "management charges"], hi_latn=["service charge"]), ["service charge", "admin charge", "surcharge"],
    methods=["calc.percent_of_subtotal"], formula="subtotal × service%", rng={"pct": [3, 10]}, roles=HOSP,
    tnotes="Part of the composite healthcare supply → exempt; check state CE rules (e.g., WB) on undisclosed charges.", **EX)
add(C("ambulance_charges"), "Ambulance charges", "charge", "Base fare (first 5–10 km) + per km + waiting; ALS with doctor/paramedic; inter-city transfer.",
    A(["ambulance", "ambulance charges", "BLS", "ALS", "cardiac ambulance", "patient transport"], hi_latn=["ambulance", "gaadi bhada"], ta_latn=["ambulance"], bn_latn=["ambulance bhara"]),
    ["ambulance", "bls", "als", "patient transport"], methods=["calc.per_distance", "calc.minimum_charge"], formula="base + max(0, km − free_km) × rate + waiting_hours × rate",
    rng={"INR_per_km": [15, 60], "INR_base": [500, 3000]}, gst="exempt", rate=0, hsn="999315", itc="not_applicable_exempt_output",
    tnotes="Transportation of patient to/from clinical establishment within 'health care services' → exempt. Hearse/dead-body transport: funeral-related exemption (verify).", conf="verify",
    roles=HOSP + ["role.transporter"], edges=["Insurers usually cap road ambulance (₹2,000–₹5,000 per hospitalisation)"])
add(C("mortuary_charges"), "Mortuary / cold chamber charges", "charge", "Per day body storage; embalming; freezer box.",
    A(["mortuary", "cold storage body", "embalming", "freezer box"], hi_latn=["shav grih", "mortuary"]), ["mortuary", "embalm", "freezer box"], methods=["calc.per_time"],
    gst="exempt", rate=0, tnotes="Mortuary services exempt (funeral/burial/mortuary exemption — verify entry).", conf="verify", roles=HOSP)
add(C("home_collection_charge"), "Home sample collection charge", "charge", "Phlebotomist home visit fee; often waived above a bill value or for packages.",
    A(["home collection", "home visit charges", "sample collection charges", "doorstep collection", "HC charges"], hi_latn=["ghar se sample"], ta_latn=["veettil sample"]),
    ["home collection", "sample collection", "home visit"], methods=["calc.flat"], rng={"INR": [50, 300]}, roles=HOSP,
    tnotes="Ancillary to diagnostic service (composite) → exempt.", edges=["Waiver shown as negative line or 'FREE'"], **EX)
add(C("urgent_stat_surcharge"), "Urgent / STAT / out-of-hours surcharge", "charge", "Premium for urgent reporting, night/Sunday tests, emergency imaging.",
    A(["urgent charges", "STAT", "emergency charges (lab)", "night charges", "holiday surcharge"]), ["urgent", "stat", "night charge"], methods=["calc.percent_of_line", "calc.flat"],
    rng={"pct": [10, 50]}, roles=HOSP, **EX)
add(C("dialysis_session"), "Dialysis session charges", "base_value", "Haemodialysis per session; HDF premium; peritoneal dialysis fluids sold separately.",
    A(["dialysis", "HD session", "haemodialysis", "HDF", "CAPD"], hi_latn=["dialysis"]), ["dialysis", "haemodialysis", "hemodialysis", "hdf"], methods=["calc.per_unit"],
    formula="sessions × rate", rng={"INR_per_session": [1000, 4500]}, roles=HOSP, **EX)
add(C("dialyser_kit"), "Dialyser / tubing / reuse charges", "charge", "Dialyser (single-use or reuse count), blood lines, AV fistula needles.",
    A(["dialyser", "dialyzer reuse", "tubing set", "AVF needle", "kit charges"]), ["dialyser", "dialyzer", "tubing", "fistula needle"], methods=["calc.per_piece", "calc.actuals"],
    roles=HOSP, **EX)
add(C("vaccination_charges"), "Vaccination (vaccine + administration)", "charge", "Vaccine at MRP plus administration fee in clinics/hospitals.",
    A(["vaccination", "vaccine", "immunization", "injection charges", "administration charges"], hi_latn=["teeka", "tika", "vaccine"], ta_latn=["thadupoosi"], bn_latn=["tika"], mr_latn=["lasikaran"]),
    ["vaccine", "vaccination", "immunization", "teeka"], methods=["calc.actuals", "calc.flat"], formula="vaccine MRP + admin fee", gst="exempt", rate=0, hsn="9993", itc="not_applicable_exempt_output",
    tnotes="Administered in a clinical establishment as part of healthcare → exempt as composite (verify); vaccine sold over the counter → goods rate 5%.", conf="verify", roles=HOSP)
add(C("dental_procedure"), "Dental procedure (per tooth / canal / sitting)", "charge", "Scaling, filling, RCT, extraction, crown, bridge, implant, orthodontic braces/aligners.",
    A(["RCT", "root canal", "scaling", "filling", "extraction", "crown", "cap", "bridge", "dental implant", "braces", "aligners", "IOPA"], hi_latn=["daant", "daant nikalna", "cap lagana"], ta_latn=["pal"], bn_latn=["daant"], mr_latn=["daat"]),
    ["rct", "root canal", "scaling", "crown", "extraction", "aligner", "braces", "iopa"], co=[F("tooth_number")], methods=["calc.per_unit", "calc.flat"],
    formula="teeth/canals × rate + lab work at actuals", rng={"INR": [300, 60000]}, roles=HOSP,
    tnotes="Dental treatment exempt; teeth whitening, veneers for aesthetics → 18% (verify).", **EX)
add(C("dental_lab_work"), "Dental lab work (crown, denture, aligner) pass-through", "charge", "Crown/bridge/denture fabricated by outside dental lab, billed to patient.",
    A(["lab charges", "crown lab", "zirconia", "PFM", "E-max", "denture"]), ["zirconia", "pfm", "e-max", "denture", "lab work"], methods=["calc.actuals"],
    gst="follows_principal", tnotes="Part of exempt dental treatment to patient; dental lab's invoice to dentist: goods (9021) at goods rate — 5% verify.", conf="verify", roles=HOSP)
add(C("cosmetic_procedure"), "Cosmetic / aesthetic procedure", "base_value", "Hair transplant, botox, fillers, laser hair removal, liposuction, rhinoplasty (non-reconstructive), teeth whitening.",
    A(["cosmetic surgery", "aesthetic", "hair transplant", "botox", "filler", "laser hair removal", "liposuction", "rhinoplasty", "tummy tuck", "PRP", "skin glow"], hi_latn=["baal lagwana", "cosmetic"]),
    ["cosmetic", "aesthetic", "hair transplant", "botox", "filler", "liposuction", "laser hair", "grafts"], regex=["(?i)\\d+\\s*grafts?"],
    methods=["calc.per_unit", "calc.flat"], formula="grafts × rate/graft  |  units × rate  |  sessions × rate", gst="own_rate", rate=18, hsn="999319", itc="available",
    tnotes="Cosmetic/plastic surgery except to restore/reconstruct anatomy or functions affected by congenital defect, injury, trauma or disease is outside 'health care services' → 18% (verify whether GST 2.0 wellness cut changes this).", conf="verify",
    roles=HOSP, edges=["Reconstructive plastic surgery after burns/accident = exempt; same surgeon, different tax", "Mixed bill → invoice-cum-bill of supply"])
add(C("health_checkup_package"), "Preventive health check-up package", "base_value", "Executive/master/full-body packages; corporate annual health checks billed to employer.",
    A(["health checkup", "full body checkup", "executive health check", "wellness package", "master health check", "preventive health"], hi_latn=["pura body checkup"]),
    ["health check", "full body", "executive check", "wellness package"], methods=["calc.flat"], rng={"INR": [499, 25000]}, roles=HOSP,
    tnotes="Diagnosis → exempt (incl. corporate B2B). Spa/wellness add-ons taxable.", **EX)
add(C("telemedicine_fee"), "Teleconsultation fee", "base_value", "Video/phone consultation per Telemedicine Practice Guidelines 2020; platform convenience fee separate.",
    A(["teleconsultation", "video consultation", "online consultation", "e-consult"]), ["teleconsult", "video consult", "online consult"], methods=["calc.flat"], roles=HOSP + ["role.aggregator"],
    tnotes="Doctor's fee exempt; platform convenience/booking fee charged by aggregator → 18%.", **EX)
add(C("platform_booking_fee"), "Appointment booking / convenience fee (platform)", "charge", "App/portal convenience fee for appointment or lab booking.",
    A(["convenience fee", "booking fee", "platform fee", "handling fee"]), ["convenience fee", "booking fee", "platform fee"], methods=["calc.flat"], rng={"INR": [10, 199]},
    gst="own_rate", rate=18, hsn="998599", itc="available", tnotes="Not a healthcare service; taxable booking/IT-enabled service (SAC verify).", conf="verify", roles=["role.aggregator"])
add(C("non_medical_taxable_services"), "Non-medical services (parking, canteen, guest room, telephone, TV)", "charge", "Ancillary non-healthcare supplies sold to patients/visitors.",
    A(["parking", "canteen", "cafeteria", "guest room", "telephone charges", "TV charges", "laundry", "internet"], hi_latn=["parking", "canteen"]),
    ["parking", "canteen", "cafeteria", "telephone", "laundry", "guest room"], methods=["calc.flat", "calc.per_time"], gst="own_rate", rate=18,
    tnotes="Parking 18%; canteen 5% without ITC; guest-house rooms ≤ ₹7,500 5% — separate supplies, not healthcare. Inside IPD bill as patient's convenience (TV/telephone) also IRDAI non-payable.", conf="common_practice", roles=HOSP)
add(C("equipment_rental_home"), "Home medical equipment rental", "charge", "Oxygen concentrator, hospital bed, wheelchair, BiPAP rental per month + refundable deposit.",
    A(["rental", "oxygen concentrator rent", "hospital bed rent", "wheelchair rent"], hi_latn=["kiraye pe machine"]), ["rent", "rental", "concentrator", "wheelchair"],
    methods=["calc.per_time"], formula="months × rent", gst="own_rate", rate=5, itc="available",
    tnotes="Rental of goods taxed at same rate as supply of those goods (medical devices 5% post GST 2.0) — verify per device.", conf="verify", roles=["role.rental_provider"])
add(C("veterinary_services"), "Veterinary consultation / treatment", "base_value", "Consultation, surgery, vaccination of animals/birds at vet clinic.",
    A(["vet consultation", "veterinary", "pet consultation", "deworming", "spay", "neuter", "anti-rabies"], hi_latn=["janwar ka doctor", "pashu chikitsa"], mr_latn=["pashu vaidya"]),
    ["veterinary", "vet", "pet", "deworming", "spay", "neuter", "canine", "feline"], co=[F("pet_details")], methods=["calc.flat", "calc.actuals"],
    gst="exempt", rate=0, hsn="9983", itc="not_applicable_exempt_output", tnotes="Services by veterinary clinic in relation to health care of animals or birds exempt (verify entry/SAC).", conf="verify", roles=HOSP)
add(C("pet_grooming_boarding"), "Pet grooming / boarding / daycare", "charge", "Non-medical pet services at vet clinics.",
    A(["grooming", "boarding", "pet hostel", "bath & trim", "pet daycare"]), ["grooming", "boarding", "pet hostel"], methods=["calc.flat", "calc.per_time"],
    gst="own_rate", rate=18, itc="available", tnotes="Not veterinary health care → taxable 18% (verify SAC).", conf="verify", roles=HOSP)
# ---- discounts / concessions
add(C("hospital_discount"), "Hospital / management discount", "discount", "Discretionary discount at discharge, approved by medical superintendent/billing manager.",
    A(["discount", "management discount", "MS discount", "concession", "special discount", "rebate"], hi_latn=["chhoot", "chhut", "kam kiya"], ta_latn=["thallupadi"], bn_latn=["chhar"], te_latn=["discount"]),
    ["discount", "concession", "rebate"], methods=["calc.flat", "calc.percent_of_subtotal"], inval=True, gst="not_applicable", tnotes="Reduces exempt value; if on taxable room rent, reduces taxable value only if shown on invoice.", roles=HOSP)
add(C("payer_tariff_discount"), "Negotiated tariff / PPN / MOU discount", "discount", "Contracted discount for insurer PPN, corporate or PSU panel (e.g., 10–20% on tariff, excluding pharmacy/implants).",
    A(["PPN discount", "MOU discount", "corporate discount", "tariff discount", "agreed discount"]), ["ppn", "mou discount", "corporate discount", "agreed tariff"],
    methods=["calc.percent_of_subtotal"], formula="Σ eligible heads × agreed%", rng={"pct": [5, 25]}, inval=True, gst="not_applicable", roles=HOSP)
add(C("concession_charity"), "Charity / EWS / indigent concession", "discount", "Free or concessional treatment under trust-hospital schemes, land-allotment conditions, or poor patient fund.",
    A(["charity", "EWS", "free bed", "IPF", "indigent patient fund", "poor patient", "concession"], hi_latn=["muft ilaaj", "garib marij"], mr_latn=["dharmadaya", "nirdhan rugna"]),
    ["charity", "ews", "indigent", "free bed", "poor patient"], methods=["calc.percent_of_subtotal", "calc.flat"], formula="100% (free) or 50% (concessional) of bill",
    inval=True, gst="not_applicable", conf="regional_practice", roles=HOSP,
    edges=["Maharashtra charitable trust hospitals: reserved beds free for indigent, concession for weaker sections (Bombay Public Trusts Act sec 41AA — verify %)", "Delhi hospitals on concessional land: EWS free IPD/OPD quota (verify %)"])
add(C("staff_senior_discount"), "Staff / senior citizen / doctor-family discount", "discount", "Category discounts (senior citizen 10% on OPD/lab, staff 25–50%, armed forces).",
    A(["senior citizen discount", "staff discount", "employee concession", "doctor family", "ex-servicemen"]), ["senior citizen", "staff discount", "employee"],
    methods=["calc.percent_of_line"], rng={"pct": [5, 50]}, inval=True, gst="not_applicable", roles=HOSP)
# ---- deposits / payments
add(C("deposit_advance"), "Admission deposit / advance", "advance", "Amount collected at admission and top-ups during stay; adjusted against final bill.",
    A(["deposit", "advance", "admission deposit", "top up", "amount received", "IP deposit"], hi_latn=["jama", "advance", "peshgi"], ta_latn=["munpanam"], bn_latn=["agrim", "advance"], mr_latn=["anamat"], gu_latn=["upad", "jama"]),
    ["deposit", "advance", "received", "top up"], methods=["calc.manual"], inval=False, gst="not_applicable",
    tnotes="No GST on advance for exempt services; receipt voucher issued. If room>₹5,000 GST applies, advance attributable to it is taxable on receipt (services) — verify practice.", conf="verify",
    roles=HOSP, edges=["Cash ≥ ₹2 lakh from one person per event is prohibited (269ST / 2025 Act equivalent) — collect by card/UPI/NEFT"])
add(C("deposit_refund"), "Refund of excess deposit", "payment", "Excess deposit returned after final bill or insurer settlement.",
    A(["refund", "refundable", "excess deposit", "balance refund"], hi_latn=["wapsi", "refund"]), ["refund", "excess deposit"], methods=["calc.formula"],
    formula="max(0, deposits − patient_payable)", inval=False, gst="not_applicable", roles=HOSP)
add(C("insurer_approved_amount"), "Insurer / TPA approved (cashless) amount", "payment", "Final approved amount payable by insurer/TPA/scheme directly to hospital.",
    A(["approved amount", "TPA approved", "cashless approved", "final approval", "insurance payable", "settled amount", "claim amount"], hi_latn=["insurance se"], ta_latn=["kaapeedu"]),
    ["approved", "tpa", "cashless", "authorization", "final approval"], co=[F("preauth_number"), F("tpa_name")], methods=["calc.formula"],
    formula="bill − non_payables − proportionate_deduction − excess_over_tariff − sublimit_cap − deductible − copay  (≤ balance sum insured)",
    inval=False, gst="not_applicable", roles=HOSP)
add(C("tpa_non_payable"), "Non-payable items (IRDAI lists) — patient share", "deduction", "Items insurers never pay or treat as subsumed: toiletries, admission kit, registration, attendant charges, laundry, food other than patient diet, telephone, BMW, documentation, some consumables (List I) and items subsumed into room/procedure/treatment (Lists II–IV).",
    A(["non payable", "non-medical", "NME", "non medical expenses", "not payable", "excluded items"], hi_latn=["non-payable"]),
    ["non payable", "non-medical", "nme", "not payable"], methods=["calc.actuals"], formula="Σ lines with payable_flag ≠ payable", inval=False, gst="not_applicable",
    tnotes="IRDAI standardisation guidelines / Master Circular on Health Insurance 2024 annexure lists — verify current list.", conf="verify", roles=HOSP)
add(C("proportionate_deduction"), "Proportionate (room-rent) deduction", "deduction", "When patient occupies a room above policy eligibility, associated medical expenses are paid in the ratio eligible_room_rent / actual_room_rent; not applied to pharmacy, consumables, implants, ICU (IRDAI).",
    A(["proportionate deduction", "room rent capping", "associated expenses", "PD", "ratio deduction"]), ["proportionate", "room rent capping", "associated expenses"],
    methods=["calc.formula"], formula="Σ associated_heads × (1 − eligible_rent/actual_rent)", inval=False, gst="not_applicable", conf="verify", roles=HOSP,
    edges=["Policies with no room cap or 'any room' → zero", "Eligibility often 1% of SI/day normal, 2% ICU"])
add(C("copay"), "Co-payment", "deduction", "Policy % borne by insured (senior-citizen policies 10–30%, zone-based co-pay, network/non-network).",
    A(["co-pay", "copay", "co payment", "patient share %"]), ["co-pay", "copay", "co payment"], methods=["calc.percent_of_subtotal"],
    formula="admissible_after_deductions × copay%", rng={"pct": [5, 30]}, inval=False, gst="not_applicable", roles=HOSP)
add(C("deductible"), "Deductible / aggregate deductible", "deduction", "Fixed amount per claim/year borne by insured (top-up/super top-up policies).",
    A(["deductible", "voluntary deductible", "aggregate deductible"]), ["deductible"], methods=["calc.flat"], inval=False, gst="not_applicable", roles=HOSP)
add(C("sublimit_cap"), "Sub-limit / disease-wise cap", "deduction", "Policy caps on specific procedures (cataract ₹25k–₹50k/eye, maternity), modern treatments, ambulance, or room rent.",
    A(["sub-limit", "sublimit", "capping", "limit exceeded", "disease wise limit"]), ["sub-limit", "sublimit", "capping"], methods=["calc.formula"],
    formula="max(0, admissible − sublimit)", inval=False, gst="not_applicable", roles=HOSP)
add(C("excess_over_tariff"), "Excess over agreed tariff / reasonable & customary", "deduction", "Difference between hospital tariff and PPN/agreed/'reasonable and customary' rate disallowed by TPA.",
    A(["excess over tariff", "over agreed rate", "R&C deduction", "reasonable and customary", "tariff difference"]), ["excess over tariff", "reasonable and customary", "tariff difference"],
    methods=["calc.formula"], formula="Σ (billed_rate − agreed_rate) × qty", inval=False, gst="not_applicable", roles=HOSP,
    tnotes="Under PPN agreements the hospital must absorb this (cannot bill patient) — verify contract.")
add(C("referral_fee_hidden"), "Referral fee / cut (never on patient bill)", "informational", "Kickback to referring doctors by labs/hospitals; unethical under NMC Registered Medical Practitioner (Professional Conduct) Regulations; appears only in internal ledgers as 'consultancy', 'marketing', 'professional fees'.",
    A(["referral fee", "cut", "commission", "doctor share", "RMP share", "incentive"], hi_latn=["cut", "commission", "doctor ka hissa"]),
    ["referral fee", "doctor share", "cut practice"], methods=["calc.percent_of_base"], rng={"pct": [10, 50]}, inval=False, gst="not_applicable",
    tnotes="If paid as professional fee: TDS 194J/393; not part of patient bill. Detect in vendor/expense ledgers, never in sales.", conf="common_practice", roles=HOSP)
