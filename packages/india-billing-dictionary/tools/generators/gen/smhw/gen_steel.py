import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[4] / "tools/generators/gen/smhw"))
from smlib import *

V = "steel_metals_scrap"
def F(x): return f"fld.{V}.{x}"
def C(x): return f"chg.{V}.{x}"
def r2(x): return round(x + 1e-9, 2)

# ---------------- subsegments ----------------
subsegments = [
    sub(V, "tmt_rebar", "TMT bars / rebars (primary & secondary)",
        "Fe415/500/500D/550/550D/600 bars, 8-32 mm (6 and 36/40 mm on order), 12 m standard length. Primary (integrated mill brands) vs secondary (induction-furnace / re-rolling mills, Raipur, Jalna, Mandi Gobindgarh, Durg).",
        ["Priced per MT on a 'base' size (usually 12-25 mm) plus size extra for 8/10 mm (and 28/32 mm) and grade extra for Fe550D/CRS/EQR.",
         "Billed on actual weighbridge weight (most dealers) or theoretical weight (d²/162 kg/m × 12 m × pieces) — invoice must state the basis.",
         "Pieces and bundles printed for site counting; loose bars may carry 'loose extra'.",
         "Cutting & bending (CAB) charged per MT for cut-to-length / bent rebar from service centres.",
         "Binding wire (tie wire, 18/20 SWG annealed) billed as a separate item per kg — often ~1% of rebar tonnage.",
         "Price usually 'ex-yard' with freight & loading separate, or 'FOR site' with freight folded into rate."]),
    sub(V, "structural_sections", "Structural steel — angles, channels, beams, joists, flats, rounds, squares",
        "ISA (angles), ISMC (channels), ISMB/ISLB/NPB/WPB (beams), flats (patti), squares, rounds; IS 2062 E250/E350.",
        ["Per MT on theoretical sectional weight (kg/m from IS 808 handbook) × length, or actual weight.",
         "Section extra over a base section (e.g. ISA 50×50 base; heavy beams/light angles carry extras).",
         "Length extra for non-standard / cut lengths; 'cut piece' sale at retail per kg.",
         "MTC (IS 2062 grade, heat no.) demanded by projects; secondary-rolled sections sold without MTC at discount."]),
    sub(V, "flat_products", "Sheets, plates and coils — HR, CR, GP, GC, PPGI, chequered, electrical",
        "HR coils/sheets/plates (IS 2062), CR coils (IS 513), GP/GI (IS 277 zinc coat Z120-Z275), GC corrugated roofing, colour-coated PPGI/PPGL (galvalume), chequered plates.",
        ["Per MT for coils/plates; per kg or per sheet for retail; roofing sheets per running foot / per sheet / per kg.",
         "Thickness extra (below 2 mm HR / thin CR), width extra (non-standard widths), coating extra per GSM, colour extra.",
         "Service-centre processing: slitting, cut-to-length (CTL), shearing, blanking, per MT charges.",
         "Sheet weight = thickness(mm) × width(m) × length(m) × 7.85 kg; coil sold on actual weight with tag weight."]),
    sub(V, "pipes_tubes", "Pipes and tubes — ERW/GI/MS black, hollow sections, seamless",
        "IS 1239 (L/M/H class, 15-150 NB), IS 3589 large dia, IS 4923 square/rectangular hollow sections (SHS/RHS), IS 1161 structural tubes.",
        ["Per MT (dealer) or per kg / per length of 6 m (retail); GI pipe per length common in hardware shops.",
         "Class L/M/H (light/medium/heavy, 'A/B/C class' colloquially) changes weight per metre.",
         "Threading & socket extra per length; galvanizing extra per MT over black pipe."]),
    sub(V, "stainless_steel", "Stainless steel — sheets, coils, pipes, bars, utensil circles",
        "Grades 304/304L/316/202/201/409/430/J4; finishes 2B, BA, No.4, HL, mirror (No.8).",
        ["Per kg, grade-wise; 304 tracks nickel (LME Ni) + ferro-chrome; 200-series cheaper.",
         "Finish extra / PVC-coating extra per kg; cut-to-size circles (Jagadhri, Wazirpur, Ahmedabad).",
         "Weight = t × w × l × 7.93 (304) kg; grade verification via spectro / MTC."]),
    sub(V, "non_ferrous", "Non-ferrous — copper, brass, aluminium, zinc, lead, nickel",
        "Copper cathode/rods (8 mm CCR), wire, sheets; brass rods/billets (Jamnagar, Rajkot, Moradabad, Rewari); aluminium ingots, wire rods, extrusions, sheets; zinc/lead ingots.",
        ["Rate = LME (USD/t) × exchange rate + import-parity duty + premium; or MCX settlement price (₹/kg) + premium ₹/kg.",
         "Provisional invoice at day's rate, final price fixed on quotational period (QP) average → debit/credit note.",
         "Conversion/fabrication charges per kg added over metal value for rods, wires, extrusions.",
         "Brass priced as copper-zinc formula: (Cu% × Cu rate + Zn% × Zn rate) + conversion."]),
    sub(V, "scrap_trade", "Scrap — kabadi, scrap dealers, aggregators, ship-breaking, furnace supply",
        "Chain: household kabadi/pheri-wala → local godown (bhangar/aakri) → scrap dealer/aggregator → induction furnace / re-roller / foundry / secondary aluminium smelter. Ship-breaking at Alang (GJ).",
        ["Per kg (kabadi) or per MT (dealer → furnace); grades HMS 1, HMS 2, HMS 1&2 80:20, shredded, CRC bundles, turnings, borings, cast iron (CI) scrap, re-rollable plates, Al (Taint Tabor, Tense, utensil), Cu (Berry/Candy, Millberry, Birch/Cliff), brass honey, SS 304/202 scrap.",
         "Deductions at furnace gate: dust/mud (mitti kat), moisture, oil on turnings, attached non-metal, tare (bori, cart, drum), rejection of sealed/explosive items.",
         "Weighbridge slip (kanta parchi) gross/tare/net drives billing.",
         "Tax layers: GST 18%; RCM on purchases from unregistered (Oct 2024); GST TDS 2% by registered buyer on B2B metal scrap (10 Oct 2024); income-tax TCS 1% on scrap (206C(1) → sec 394)."]),
    sub(V, "semis_primary_inputs", "Semis & primary inputs — pig iron, sponge iron (DRI), billets, ingots, ferro-alloys",
        "Raipur/Durgapur/Odisha sponge iron, billets & ingots sold to re-rollers; ferro-alloys (Fe-Si, Si-Mn) to furnaces.",
        ["Per MT ex-plant; FOR destination for trucks; Fe(M) metallisation % and fines % adjustments on DRI.",
         "Quality penalties/bonus per % of Fe/C/S/P outside spec — via debit/credit note."]),
    sub(V, "fabrication_job_work", "Fabrication & job work — cutting, bending, galvanising, structural fabrication",
        "Job workers on principal's steel (sec 143 challan) and own-material fabricators (sheds, gates, grills, PEB).",
        ["Per kg / per MT fabrication rate on finished weight; galvanising per kg; painting per sq m or per kg.",
         "Job work on principal's material: invoice only for job charges; scrap/offcuts returned or adjusted.",
         "Erection at site often per MT; fabrication + erection = works contract when on immovable property."]),
    sub(V, "retail_loha_shop", "Retail loha/hardware-cum-steel shop",
        "Village or town shop selling sariya, angles, patti, GI sheets, pipes, wire by kg or piece; often composition or unregistered.",
        ["Per kg rate board updated daily ('aaj ka rate'), per piece for sheets/pipes, cash memo or kacha parchi.",
         "Weighed on platform scale; bundles broken; cutting by gas/hacksaw charged per cut."])
]

hsn_sac = [
    hsn("7201", "Pig iron and spiegeleisen", 18),
    hsn("7203", "Sponge iron / DRI", 18),
    hsn("7204", "Ferrous waste and scrap; remelting scrap ingots (HMS, turnings, CI scrap)", 18, "RCM when supplied by unregistered person to registered person (from Oct 2024 — verify notification). GST TDS 2% on B2B supply (from 10 Oct 2024)."),
    hsn("7206", "Iron & non-alloy steel ingots", 18),
    hsn("7207", "Semi-finished non-alloy steel (billets, blooms, slabs)", 18),
    hsn("7208", "Flat-rolled, width ≥600 mm, hot-rolled (HR coils/plates/sheets)", 18),
    hsn("7209", "Flat-rolled, width ≥600 mm, cold-rolled (CR)", 18),
    hsn("7210", "Flat-rolled, clad/plated/coated (GP/GI, galvalume, PPGI, tinplate)", 18),
    hsn("7211", "Flat-rolled, width <600 mm, not clad (HR/CR strips)", 18),
    hsn("7213", "Bars and rods, hot-rolled, in irregularly wound coils (wire rod)", 18),
    hsn("7214", "Other bars and rods, forged/hot-rolled (TMT rebars, rounds)", 18),
    hsn("7216", "Angles, shapes and sections (ISA, ISMC, ISMB)", 18),
    hsn("7217", "Wire of iron/non-alloy steel (binding wire, GI wire)", 18),
    hsn("7218-7223", "Stainless steel — ingots, flat-rolled (7219/7220), bars (7222), wire (7223)", 18),
    hsn("7228", "Bars, rods, angles of other alloy steel", 18),
    hsn("7304", "Seamless tubes and pipes", 18),
    hsn("7306", "Other tubes, pipes, hollow profiles (ERW, GI, SHS/RHS)", 18),
    hsn("7308", "Structures and parts (fabricated), PEB, sheds, gates", 18),
    hsn("7317", "Nails, tacks, staples", 18),
    hsn("7318", "Screws, bolts, nuts, washers", 18),
    hsn("7403", "Refined copper and copper alloys, unwrought (cathode, brass billets)", 18),
    hsn("7404", "Copper waste and scrap (incl. brass scrap)", 18, "RCM from unregistered; GST TDS 2% B2B — as for 7204."),
    hsn("7407", "Copper bars, rods, profiles (CCR, brass rods)", 18),
    hsn("7408", "Copper wire", 18),
    hsn("7409", "Copper plates, sheets, strip", 18),
    hsn("7411", "Copper tubes and pipes", 18),
    hsn("7601", "Unwrought aluminium (ingots, billets)", 18),
    hsn("7602", "Aluminium waste and scrap", 18, "RCM from unregistered; GST TDS 2% B2B."),
    hsn("7604", "Aluminium bars, rods, profiles (extrusions)", 18),
    hsn("7606", "Aluminium plates, sheets, strip", 18),
    hsn("7801/7901", "Unwrought lead / zinc", 18),
    hsn("7802/7902", "Lead / zinc waste and scrap", 18),
    hsn("7202", "Ferro-alloys", 18),
    hsn("9988", "Job work — manufacturing services on physical inputs owned by others (cutting, bending, galvanising, fabrication)", 18,
        "GST 2.0 retained 5% only for specified job work (textiles, food, printing etc.); metal job work believed 18% — verify current entry.", "verify"),
    hsn("9954", "Works contract — fabrication & erection of structures at site", 18, "Default works contract rate."),
    hsn("9965/9967", "GTA freight / supporting transport (if billed by transporter)", 5, "GTA 5% RCM/forward without ITC or 18% with ITC (opt-in)."),
]

header_fields = [
    fld(V, "weighbridge_slip_no", "Weighbridge / kanta slip number", "string", aliases=A(["WB slip", "kanta parchi", "weighment slip", "weight slip"], hi_latn=["kanta parchi", "dharam kanta parchi"], mr_latn=["vajan pavti"]), examples=["WB/2312/4471"]),
    fld(V, "vehicle_no", "Vehicle number", "code", req=True, aliases=A(["truck no", "veh no", "lorry no", "gaadi no"], hi_latn=["gaadi number"]), validation="^[A-Z]{2}[0-9]{1,2}[A-Z]{0,3}[0-9]{4}$", examples=["MH21AB4512"]),
    fld(V, "gross_weight", "Gross weight (loaded vehicle)", "quantity", unit="unit.kilogram", aliases=A(["gross", "gr wt", "bhara vajan"], hi_latn=["bhari gaadi"])),
    fld(V, "tare_weight", "Tare weight (empty vehicle)", "quantity", unit="unit.kilogram", aliases=A(["tare", "empty wt", "khali gaadi"], hi_latn=["khali vajan", "tare"])),
    fld(V, "net_weight", "Net weight", "quantity", unit="unit.kilogram", req=True, aliases=A(["net", "net wt", "N.W."], hi_latn=["shuddh vajan", "net vajan"]), validation="gross − tare (± 0 kg; WB resolution 10/20 kg)"),
    fld(V, "price_basis", "Price basis / delivery terms", "enum", enum=["ex_yard", "ex_works", "ex_godown", "FOR_destination", "FOR_site", "FOT"], aliases=A(["ex-works", "ex-yard", "FOR", "delivered", "door delivery"])),
    fld(V, "weight_basis", "Weight basis", "enum", enum=["actual_weighbridge", "theoretical", "tag_weight", "mill_weight"], req=True, aliases=A(["wt basis", "actual wt", "theoretical wt", "TW", "AW"])),
    fld(V, "mtc_no", "Mill test certificate number", "string", aliases=A(["MTC", "TC no", "test certificate", "mill TC"]), examples=["MTC/24-25/88123"]),
    fld(V, "lr_no", "LR / bilty number", "string", aliases=A(["GR no", "bilty", "LR", "builty"])),
    fld(V, "eway_bill_no", "E-way bill number", "code", aliases=A(["EWB", "e-way", "eway no"]), validation="12 digits"),
    fld(V, "price_reference", "Metal price reference (LME/MCX/mill price list date)", "string", aliases=A(["LME", "MCX", "base price ref", "price list no", "mill circular"]), examples=["MCX Cu 15-Dec-2026 settlement", "LME Al cash 3-month avg Nov-26"]),
    fld(V, "exchange_rate", "Exchange rate used (USD/INR)", "number", aliases=A(["RBI ref rate", "TT selling", "SBI TT", "ex rate"])),
    fld(V, "tcs_applicable", "TCS (scrap/income-tax) applicable", "boolean", aliases=A(["TCS 206C(1)", "TCS 1%", "TCS u/s 394"])),
    fld(V, "gst_tds_applicable", "GST TDS on metal scrap applicable", "boolean", aliases=A(["GST TDS 2%", "TDS u/s 51", "scrap TDS"])),
    fld(V, "buyer_pan", "Buyer PAN (TCS/194Q)", "code", aliases=A(["PAN"]), validation="^[A-Z]{5}[0-9]{4}[A-Z]$"),
    fld(V, "po_no", "Purchase order / rate contract no", "string", aliases=A(["PO", "order no", "RC no"])),
    fld(V, "site_address", "Delivery site / ship-to", "string", aliases=A(["site", "ship to", "consignee", "delivery at"])),
    fld(V, "rcm_flag", "Reverse charge applicable", "boolean", aliases=A(["RCM", "reverse charge Y/N", "tax payable on reverse charge"])),
    fld(V, "qp_period", "Quotational period for final pricing", "string", aliases=A(["QP", "M+1 average", "pricing period"]), examples=["M-1 LME avg", "Day of dispatch"]),
]

line_item_fields = [
    fld(V, "product_category", "Product category", "enum", req=True, enum=["TMT", "wire_rod", "angle", "channel", "beam", "flat", "round", "square", "HR_coil", "HR_sheet", "plate", "CR_coil", "CR_sheet", "GP_coil", "GC_sheet", "PPGI", "chequered_plate", "ERW_pipe", "GI_pipe", "SHS_RHS", "SS_sheet", "SS_pipe", "copper", "brass", "aluminium", "zinc", "lead", "scrap", "pig_iron", "sponge_iron", "billet", "binding_wire"],
        aliases=A(["item", "material", "product"], hi_latn=["saman", "maal"])),
    fld(V, "dia_mm", "Bar diameter (mm)", "enum", unit="unit.millimetre", enum=["6", "8", "10", "12", "16", "20", "25", "28", "32", "36", "40"],
        aliases=A(["dia", "size", "Ø", "mm", "sut"], hi_latn=["sut", "soot", "mm"], gu_latn=["sut"], mr_latn=["soot"]), validation="TMT standard diameters per IS 1786", examples=["8", "12", "16"]),
    fld(V, "grade", "Steel grade", "enum", enum=["Fe415", "Fe415D", "Fe500", "Fe500D", "Fe550", "Fe550D", "Fe600", "CRS", "E250", "E350", "E410", "IS513 CR1-CR5", "SS304", "SS304L", "SS316", "SS202", "SS201", "SS409", "SS430"],
        aliases=A(["grade", "Fe", "quality"]), examples=["Fe500D", "E250BR", "304"]),
    fld(V, "length_m", "Bar / section / pipe length (m)", "number", unit="unit.metre", aliases=A(["length", "L", "lambai"], hi_latn=["lambai"]), validation="TMT standard 12 m; pipes 6 m; sections 5.5–13 m", examples=["12", "6"]),
    fld(V, "pieces", "Number of pieces / bars", "quantity", unit="unit.piece", aliases=A(["pcs", "nos", "bars", "lengths"], hi_latn=["nag", "number", "piece"], mr_latn=["nag"], gu_latn=["nang"])),
    fld(V, "bundles", "Number of bundles", "quantity", unit="unit.bundle", aliases=A(["bdl", "bundles", "bundle"], hi_latn=["bandal", "gaddi", "bhari"], gu_latn=["bandal"], mr_latn=["bandal"], ta_latn=["kattu"])),
    fld(V, "theoretical_weight_kg", "Theoretical weight (kg)", "quantity", unit="unit.kilogram", aliases=A(["TW", "theo wt", "calc wt", "sectional wt"]), validation="TMT: d²/162 × length_m × pieces"),
    fld(V, "actual_weight_kg", "Actual (weighed) weight (kg)", "quantity", unit="unit.kilogram", aliases=A(["AW", "actual wt", "kanta wt", "weighbridge wt"], hi_latn=["kanta vajan", "asli vajan"])),
    fld(V, "billed_qty_mt", "Billed quantity (MT)", "quantity", unit="unit.metric_ton", req=True, aliases=A(["qty MT", "tonnage", "MT", "ton"], hi_latn=["ton", "tan"])),
    fld(V, "base_rate", "Base rate per MT / kg", "money", req=True, aliases=A(["basic", "base price", "basic rate", "BP"], hi_latn=["base rate", "bhav"], gu_latn=["bhav"], mr_latn=["dar"])),
    fld(V, "size_extra", "Size extra per MT", "money", aliases=A(["size extra", "SE", "dia extra", "size diff"])),
    fld(V, "grade_extra", "Grade extra per MT", "money", aliases=A(["grade extra", "GE", "550 extra", "D extra"])),
    fld(V, "net_rate", "Net rate per MT / kg", "money", req=True, aliases=A(["rate", "net rate", "landed rate"], hi_latn=["bhav", "rate"]), validation="base_rate + size_extra + grade_extra + other extras − discounts"),
    fld(V, "thickness_mm", "Thickness (mm) / gauge (SWG/BWG)", "number", unit="unit.millimetre", aliases=A(["thk", "thickness", "gauge", "SWG", "gej"], hi_latn=["mota", "gej", "gauge"])),
    fld(V, "width_mm", "Width (mm)", "number", unit="unit.millimetre", aliases=A(["width", "W", "chaudai"], hi_latn=["chaudai"])),
    fld(V, "coating_gsm", "Zinc / AZ coating (GSM)", "string", aliases=A(["coating", "zinc coat", "Z120", "Z275", "AZ150", "GSM"]), examples=["Z120", "Z275", "AZ150"]),
    fld(V, "section_designation", "Section designation", "string", aliases=A(["section", "size", "ISA", "ISMC", "ISMB"]), examples=["ISA 50x50x6", "ISMC 100", "ISMB 200", "Flat 50x6"]),
    fld(V, "pipe_nb_od", "Pipe NB / OD", "string", aliases=A(["NB", "OD", "inch", "suta"]), examples=["25 NB (1\")", "48.3 OD"]),
    fld(V, "pipe_class", "Pipe class", "enum", enum=["L", "M", "H", "A", "B", "C"], aliases=A(["class", "light", "medium", "heavy", "B class", "C class"])),
    fld(V, "ss_finish", "Stainless finish", "enum", enum=["2B", "BA", "No.1", "No.4", "HL", "Mirror", "PVC"], aliases=A(["finish", "matt", "mirror", "BA"])),
    fld(V, "lme_mcx_price", "Underlying metal price (LME USD/t or MCX ₹/kg)", "money", aliases=A(["LME", "MCX", "base metal price", "LME cash"])),
    fld(V, "premium", "Premium over LME/MCX", "money", aliases=A(["premium", "prem", "conversion premium"])),
    fld(V, "metal_content_pct", "Metal content / composition (%)", "percent", aliases=A(["Cu %", "Zn %", "recovery", "yield"]), examples=["Cu 58 / Zn 39 / Pb 3"]),
    fld(V, "scrap_grade", "Scrap grade", "enum", enum=["HMS1", "HMS2", "HMS1&2 80:20", "shredded", "CRC_bundle", "turnings", "borings", "CI_scrap", "re_rollable", "MS_mixed", "Al_tense", "Al_taint_tabor", "Al_utensil", "Cu_berry_candy", "Cu_millberry", "Cu_birch_cliff", "brass_honey", "SS304_scrap", "SS202_scrap", "battery_lead"],
        aliases=A(["grade", "scrap type", "maal"], hi_latn=["loha", "bhangar", "kabaad"], mr_latn=["bhangar"], ml_latn=["aakri"], kn_latn=["aakri"], ta_latn=["pazhaya irumbu", "scrap"])),
    fld(V, "impurity_pct", "Impurity / dust deduction (%)", "percent", aliases=A(["dust", "mitti", "kachra", "impurity"], hi_latn=["mitti kat", "dhool kat", "kachra"])),
    fld(V, "moisture_pct", "Moisture / oil deduction (%)", "percent", aliases=A(["moisture", "oil", "wet"], hi_latn=["nami", "geela", "tel kat"])),
    fld(V, "heat_no", "Heat number / cast number", "string", aliases=A(["heat no", "cast no", "batch"])),
    fld(V, "brand_mill", "Brand / mill", "string", aliases=A(["brand", "make", "company", "mill"])),
    fld(V, "is_standard", "IS standard / BIS licence", "string", aliases=A(["IS", "ISI", "BIS", "CM/L"]), examples=["IS 1786:2008", "IS 2062:2011", "IS 277:2018", "IS 1239-1"]),
    fld(V, "hsn", "HSN code", "code", req=True, aliases=A(["HSN", "HSN/SAC"]), validation="4/6/8 digits; chapter 72-81 or 9988"),
    fld(V, "uom", "Unit of measure", "enum", enum=["MT", "KG", "QTL", "NOS", "BDL", "MTR", "SHEET", "RFT", "LENGTH"], aliases=A(["UOM", "unit"])),
]

# ---------------- charges ----------------
def S(sid, *a, **k): return chg(V, sid, *a, **k)
ST = ["role.manufacturer", "role.dealer", "role.distributor", "role.sub_dealer", "role.retailer", "role.wholesaler"]
SCR = ["role.wholesaler", "role.trader_stockist", "role.dealer", "role.retailer"]

charges = [
    S("metal_value", "Basic metal value (qty × base rate)", "base_value", "Quantity (MT/kg) × base rate for the grade/size.",
      A(["basic", "basic value", "material value", "amount"], hi=["मूल्य"], hi_latn=["maal ki keemat", "rakam"], gu_latn=["rakam"], mr_latn=["rakkam"]),
      ["basic", "base rate", "rate/mt", "pmt"], ["calc.per_weight"], "billed_qty_mt × base_rate", "follows_principal", True,
      rx=[r"(?i)\b(rate|basic)\s*/?\s*(p\.?m\.?t|mt|ton)\b"], basis=F("billed_qty_mt"), rate=18, hsn="7214", itc="available", conf="statutory",
      roles=ST, ledger="Sales — iron & steel", printed=["line amount"]),
    S("size_extra", "Size extra (dia / section extra)", "charge", "Premium per MT for sizes other than the base size (8/10 mm and 28/32 mm TMT; light/heavy sections).",
      A(["size extra", "SE", "dia extra", "size diff"], hi_latn=["size extra", "sut extra"], gu_latn=["size vadharo"], mr_latn=["size jada"]),
      ["size extra", "dia extra", "size diff"], ["calc.per_weight"], "billed_qty_mt × size_extra_per_mt (e.g. 8 mm +₹2,000–3,500; 10 mm +₹1,000–2,000; 32 mm +₹500–1,500)",
      "follows_principal", True, rx=[r"(?i)size\s*(extra|diff)"], rng={"INR_per_MT": [0, 4000]}, rate=18, co=[F("dia_mm")],
      edge=["Often merged into rate; for audit split net_rate − base_rate."], printed=["separate column", "merged into rate"]),
    S("grade_extra", "Grade extra (Fe550D / CRS / EQR)", "charge", "Premium for higher or special grades over Fe500/Fe500D base.",
      A(["grade extra", "GE", "550D extra", "CRS extra"], hi_latn=["grade extra"]), ["grade extra", "550d", "crs extra"], ["calc.per_weight"],
      "billed_qty_mt × grade_extra_per_mt", "follows_principal", True, rng={"INR_per_MT": [300, 2500]}, rate=18),
    S("section_length_extra", "Section / length extra", "charge", "Extra for non-standard sections, odd lengths, heavy/light sections, cut lengths from mill.",
      A(["length extra", "section extra", "cut length extra", "odd length"]), ["length extra", "section extra", "odd length"], ["calc.per_weight"],
      "billed_qty_mt × extra_per_mt", "follows_principal", True, rate=18),
    S("thickness_width_extra", "Thickness / width extra (flat products)", "charge", "Extra per MT for thin gauges, non-standard widths, tight tolerance.",
      A(["thickness extra", "width extra", "gauge extra", "thk extra"]), ["thickness extra", "width extra", "gauge extra"], ["calc.per_weight"],
      "billed_qty_mt × (thk_extra + width_extra)", "follows_principal", True, rate=18, co=[F("thickness_mm"), F("width_mm")]),
    S("coating_colour_extra", "Coating / colour extra (GP, PPGI)", "charge", "Extra per MT for zinc coating class (Z120→Z275), AZ coating or colour (PPGI/PPGL).",
      A(["coating extra", "zinc extra", "colour extra", "GSM extra"]), ["coating extra", "zinc extra", "colour extra", "gsm"], ["calc.per_weight"],
      "billed_qty_mt × coating_extra_per_mt", "follows_principal", True, rate=18, co=[F("coating_gsm")]),
    S("loose_bundle_extra", "Loose / bundle-break extra", "charge", "Retail/dealer extra when bundles are broken and loose bars sold.",
      A(["loose extra", "bundle break", "loose bar"], hi_latn=["khula maal extra", "bandal tod"]), ["loose extra", "bundle break"], ["calc.per_weight", "calc.per_piece"],
      "loose_qty_mt × extra or pieces × ₹/piece", "follows_principal", True, rate=18, scales=["scale.nano", "scale.micro", "scale.small"]),
    S("cutting_bending", "Cutting & bending (CAB) charges", "charge", "Cut-to-length and bending of rebars as per bar bending schedule (BBS) at service centre or site.",
      A(["cutting bending", "CAB", "C&B", "BBS charges", "cut & bend"], hi_latn=["katai mudai", "katai-modai", "cutting bending"], mr_latn=["kapne vakavne"], ta_latn=["vettu madippu"]),
      ["cutting & bending", "cab", "c&b", "bbs"], ["calc.per_weight"], "cab_qty_mt × rate_per_mt (₹1,500–3,500/MT)", "follows_principal", True,
      rx=[r"(?i)\bc\s*&\s*b\b", r"(?i)cut(ting)?\s*(&|and)\s*bend"], rng={"INR_per_MT": [1200, 4000]}, rate=18,
      tnotes="With supply of bars → composite supply, principal = steel (18%). Standalone on customer's bars → job work 9988 (18%, verify).",
      edge=["Process scrap (end cuts) may be retained by processor and credited or ignored."]),
    S("cutting_per_cut", "Cutting charges per cut (retail / sections / pipes)", "charge", "Hacksaw/gas/chop-saw cuts charged per cut at retail.",
      A(["cutting", "cut charges", "per cut"], hi_latn=["katai", "kataai", "cutting"], gu_latn=["kapai"], mr_latn=["kapai"], ta_latn=["vettu kooli"]),
      ["cutting", "per cut", "katai"], ["calc.per_piece"], "number_of_cuts × rate_per_cut (₹10–100)", "follows_principal", True, rate=18, scales=["scale.nano", "scale.micro", "scale.small"]),
    S("slitting_ctl", "Slitting / cut-to-length / shearing charges", "charge", "Service-centre processing of coils into slits or sheets.",
      A(["slitting", "CTL", "cut to length", "shearing", "decoiling"]), ["slitting", "ctl", "cut to length", "shearing", "decoiling"], ["calc.per_weight"],
      "processed_qty_mt × rate (₹400–1,200/MT)", "follows_principal", True, rate=18, rng={"INR_per_MT": [300, 1500]}),
    S("binding_wire", "Binding wire (tie wire)", "base_value", "Annealed binding wire sold with rebar, separate line per kg.",
      A(["binding wire", "tie wire", "BW", "annealed wire"], hi_latn=["bandhai taar", "baandhne ka taar", "binding taar"], mr_latn=["bandhani tar"], ta_latn=["kattu kambi"], te_latn=["binding wire"]),
      ["binding wire", "tie wire", "bandhai"], ["calc.per_weight"], "kg × rate_per_kg (≈1% of rebar weight is typical consumption)", "own_rate", True,
      rate=18, hsn="7217", tnotes="Separate goods; 18%.", co=[F("dia_mm")]),
    S("loading_mt", "Loading charges per MT (crane / hydra / manual)", "charge", "Loading at yard by crane, hydra or labour; per MT or per vehicle.",
      A(["loading", "crane loading", "hydra charges", "lifting"], hi_latn=["chadhai", "lodding", "loading"], mr_latn=["chadhai", "loding"], gu_latn=["chadhamani"], ta_latn=["etrukooli"], te_latn=["loading hamali"], kn_latn=["hamali"], bn_latn=["bojhai"]),
      ["loading", "crane", "hydra", "chadhai"], ["calc.per_weight", "calc.per_trip"], "qty_mt × ₹/MT (₹100–400) or flat per truck", "follows_principal", True, rate=18,
      tnotes="Part of composite supply when supplier loads goods it sells."),
    S("mathadi_levy", "Mathadi / union hamali levy (Maharashtra) / headload union charges (Kerala)", "charge", "Statutory-board-linked loading/unloading levy in Maharashtra markets (Kalamboli steel market) and union headload charges in Kerala.",
      A(["mathadi", "hamali levy", "union charges", "headload"], mr=["माथाडी"], mr_latn=["mathadi", "mathadi levy", "hamali"], ml_latn=["chumattu kooli", "nokku kooli"]),
      ["mathadi", "hamali levy", "nokku kooli", "chumattu"], ["calc.per_weight", "calc.per_unit"], "qty × board rate (verify current board rate)", "follows_principal", True, rate=18,
      conf="verify", states=["state.MH", "state.KL"],
      tnotes="When recovered by supplier as part of sale → composite; when paid on behalf of buyer at actuals, may be pure-agent reimbursement.",
      edge=["Kerala 'nokku kooli' (charge without work) is unlawful; still appears on informal slips — flag."]),
    S("yard_storage", "Yard rent / storage / holding charges", "charge", "Charged when buyer delays lifting booked material beyond free days.",
      A(["yard rent", "storage", "holding charges", "ground rent"], hi_latn=["godown bhada", "jagah bhada"]), ["yard rent", "storage", "holding"], ["calc.per_time", "calc.per_weight"],
      "qty_mt × ₹/MT/day × days beyond free period", "own_rate", True, rate=18, hsn="9967"),
    S("theoretical_actual_adjustment", "Theoretical vs actual weight adjustment", "adjustment", "Credit/debit for difference between theoretical and weighed weight when contract is on one basis and supply billed on the other.",
      A(["weight difference", "TW/AW diff", "weight variation", "rolling margin"], hi_latn=["vajan farak", "kam vajan", "kanta farak"]),
      ["weight difference", "weight variation", "tw/aw", "rolling margin"], ["calc.formula"], "(contract_basis_weight − billed_weight) × net_rate", "follows_principal", True, rate=18,
      tnotes="Post-sale correction via credit/debit note (sec 34) with GST.",
      edge=["Secondary mills roll on the minus side (bar lighter than nominal); buyer on theoretical billing overpays — rule rule.steel_metals_scrap.rolling_tolerance flags it."]),
    S("short_weight_deduction", "Short weight deduction at receiver's weighbridge", "deduction", "Buyer deducts difference when its weighbridge shows less than invoice weight beyond tolerance (often 0.2–0.5%).",
      A(["short weight", "shortage", "weight short"], hi_latn=["kam vajan", "shortage", "ghat"], mr_latn=["kami vajan"]), ["short weight", "shortage", "weight short"], ["calc.formula"],
      "max(0, invoice_wt − receiver_wt − tolerance_wt) × rate", "follows_principal", True, rate=18, tnotes="Settled by debit note from buyer / credit note by seller."),
    S("scrap_dust_deduction", "Dust / mud / impurity deduction (scrap)", "deduction", "Percentage or kg cut from scrap weight for dust, mud, rust flakes, attached non-metals.",
      A(["dust deduction", "impurity", "kachra cut", "dirt"], hi=["मिट्टी कट"], hi_latn=["mitti kat", "mitti kaat", "dhool kat", "kachra kat", "katauti", "kat"], mr_latn=["mati kapat", "ghat"], gu_latn=["dhul kapat", "kapat"], ta_latn=["mann kazhivu"], pa_latn=["mitti kaat"]),
      ["mitti", "dust", "impurity", "kachra", "katauti"], ["calc.percent_of_base", "calc.per_weight"], "net_wt × impurity_pct/100 (deducted kg) — typical 0.5–5%",
      "follows_principal", True, rx=[r"(?i)(mitti|dhool|dust)\s*(kat|kaat|cut)"], rng={"pct": [0.5, 5]}, rate=18, roles=SCR,
      tnotes="Reduces quantity/value before tax.", printed=["deducted kg", "less x%"]),
    S("moisture_oil_deduction", "Moisture / oil deduction (turnings, borings, wet scrap)", "deduction", "Cut for coolant/oil on turnings and moisture on rain-soaked scrap.",
      A(["moisture", "oil cut", "wet deduction"], hi_latn=["nami kat", "tel kat", "geela kat"]), ["moisture", "oil cut", "wet"], ["calc.percent_of_base"],
      "net_wt × moisture_pct/100", "follows_principal", True, rate=18, roles=SCR),
    S("tare_bag_deduction", "Tare / bori / cart deduction", "deduction", "Weight of gunny bags, drums, handcart deducted at kabadi godown.",
      A(["tare", "bori kat", "bag weight", "box weight"], hi_latn=["bori kat", "bardana kat", "tare"], mr_latn=["pote kapat"]), ["tare", "bori", "bardana"], ["calc.per_weight", "calc.per_piece"],
      "bags × kg_per_bag (0.5–1 kg)", "not_applicable", False, roles=SCR, scales=["scale.nano", "scale.micro"]),
    S("quality_rejection", "Quality rejection / penalty (scrap, DRI, billets)", "deduction", "Penalty per MT for off-spec chemistry (S, P, Cu), metallisation shortfall, sealed containers or mixed grade.",
      A(["quality penalty", "rejection", "off grade", "downgrade"], hi_latn=["maal kharab", "rejection", "grade kam"]), ["rejection", "penalty", "downgrade", "off grade"], ["calc.per_weight", "calc.formula"],
      "rejected_mt × rate  |  qty × penalty_per_pct × (spec − actual)", "follows_principal", True, rate=18),
    S("ldt_price", "Ship-breaking LDT price (Alang)", "base_value", "Ship bought by light displacement tonne (LDT) in USD/LDT; re-rollable plates & scrap later sold per MT.",
      A(["LDT", "light displacement tonnage", "per LDT"]), ["ldt", "light displacement"], ["calc.per_weight"], "LDT × USD_per_LDT × exchange_rate (+ customs on import)",
      "follows_principal", True, rate=18, states=["state.GJ"], conf="common_practice"),
    S("lme_metal_component", "LME / MCX metal component", "base_value", "Underlying metal price: LME USD/t × exchange rate ÷ 1000 (₹/kg) or MCX ₹/kg on the pricing date / QP average.",
      A(["LME", "MCX", "metal price", "LME cash", "MCX settlement"]), ["lme", "mcx", "cash settlement", "3-month"], ["calc.formula"],
      "qty_kg × (LME_usd_t × fx /1000)  |  qty_kg × MCX_rs_kg", "follows_principal", True, rate=18, hsn="7403",
      rx=[r"(?i)\b(lme|mcx)\b"], co=[F("lme_mcx_price"), F("exchange_rate")]),
    S("premium_over_lme", "Premium over LME/MCX (producer/dealer premium)", "charge", "Location/product premium per kg or per MT added to metal component.",
      A(["premium", "prem", "producer premium", "dealer premium"]), ["premium", "prem"], ["calc.per_weight"], "qty × premium_per_kg", "follows_principal", True, rate=18),
    S("conversion_charge", "Conversion / fabrication charges (non-ferrous rods, wire, extrusions)", "charge", "Per-kg conversion over metal value (e.g. brass rods ₹/kg, Al extrusion ₹/kg, Cu wire drawing).",
      A(["conversion", "labour", "making", "fabrication charges"], hi_latn=["majduri", "conversion", "banwai"], gu_latn=["majuri", "banamani"]), ["conversion", "making", "fabrication charge"], ["calc.per_weight"],
      "finished_kg × conversion_rate", "follows_principal", True, rate=18,
      tnotes="Own-metal sale: part of goods value. Customer's metal (job work): SAC 9988 18% (verify)."),
    S("price_fixation_adjustment", "Final price fixation adjustment (QP / LME average)", "adjustment", "Debit/credit note for difference between provisional and final metal price after quotational period.",
      A(["price fixation", "final price", "QP adjustment", "provisional to final"]), ["price fixation", "final price", "qp", "provisional"], ["calc.formula"],
      "qty × (final_price − provisional_price)", "follows_principal", True, rate=18, tnotes="Debit note (increase) or credit note (decrease) under sec 34."),
    S("price_difference_cn", "Price drop / rate difference credit (mill to dealer)", "adjustment", "Mill passes market price drop on stock or monthly price support via credit note.",
      A(["rate difference", "price support", "price protection", "RD"], hi_latn=["rate farak"]), ["rate difference", "price support", "price protection"], ["calc.per_weight"],
      "eligible_qty_mt × ₹/MT", "follows_principal", True, rate=18, roles=["role.manufacturer", "role.distributor", "role.dealer"],
      tnotes="GST reduction allowed only if sec 15(3)/34 conditions met (agreement pre-exists, linked to invoices); otherwise commercial CN without GST."),
    S("dealer_incentive_cn", "Dealer volume incentive / target CN", "discount", "Monthly/quarterly tonnage target incentive per MT by credit note.",
      A(["target incentive", "volume incentive", "QD", "slab discount"], hi_latn=["target scheme"]), ["incentive", "target", "volume discount"], ["calc.slab", "calc.per_weight"],
      "achieved_mt × slab_rate", "follows_principal", True, rate=18, roles=["role.dealer", "role.distributor"]),
    S("galvanising_job", "Galvanising charges", "charge", "Hot-dip galvanising per kg (on post-galvanised weight).",
      A(["galvanizing", "HDG", "zinc coating charges"], hi_latn=["galvanize"]), ["galvanizing", "galvanising", "hdg"], ["calc.per_weight"],
      "galvanised_kg × rate (₹18–35/kg)", "own_rate", True, rate=18, hsn="9988", conf="verify"),
    S("fabrication_charges", "Fabrication charges (per kg / per MT)", "charge", "Cutting, drilling, welding, assembly of structures; on finished weight.",
      A(["fabrication", "fab charges", "welding", "majduri"], hi_latn=["fabrication", "welding majduri", "banwai"]), ["fabrication", "welding", "fab"], ["calc.per_weight"],
      "finished_kg × rate (₹12–40/kg)", "own_rate", True, rate=18, hsn="9988", conf="verify",
      tnotes="Own-material fabricated structures: goods 7308 18%. Fabrication+erection fixed to building: works contract 9954 18%."),
    S("erection_charges", "Erection charges", "charge", "Site erection of structural steel / PEB per MT.",
      A(["erection", "installation"], hi_latn=["fitting", "erection"]), ["erection"], ["calc.per_weight"], "erected_mt × rate", "own_rate", True, rate=18, hsn="9954"),
    S("painting_primer", "Primer / painting charges", "charge", "Shot blasting, red-oxide/epoxy primer per kg or per sq m.",
      A(["painting", "primer", "shot blasting", "red oxide"]), ["primer", "painting", "shot blast"], ["calc.per_weight", "calc.per_area"],
      "kg × rate or sqm × rate", "follows_principal", True, rate=18),
    S("machining_drilling", "Machining / drilling / hole punching", "charge", "Per hole / per piece machining.",
      A(["drilling", "punching", "holes", "machining"], hi_latn=["ched", "drill"]), ["drilling", "punching", "holes"], ["calc.per_piece"], "holes × rate", "follows_principal", True, rate=18),
    S("third_party_testing", "Third-party testing / inspection", "charge", "NABL lab testing of rebar samples, TPI, spectro test for SS.",
      A(["testing", "TPI", "lab test", "spectro"]), ["testing", "tpi", "spectro", "inspection"], ["calc.flat", "calc.actuals"], "per sample fee or actuals",
      "follows_principal", True, rate=18, tnotes="If incurred as pure agent at actuals in buyer's name → reimbursement outside value."),
    S("kabadi_commission", "Kabadi / aggregator commission (dalali)", "charge", "Commission to middleman for arranging scrap lots.",
      A(["dalali", "commission", "brokerage"], hi_latn=["dalali", "aadhat", "commission"]), ["dalali", "commission"], ["calc.per_weight", "calc.percent_of_base"],
      "qty × ₹/kg or % of value", "own_rate", True, rate=18, hsn="9961", roles=["role.broker", "role.commission_agent"], conf="common_practice"),
    S("offcut_buyback", "Offcut / end-cut scrap buyback credit", "adjustment", "Credit for process scrap returned by fabricator or retained by processor.",
      A(["offcut credit", "scrap return", "end cut"], hi_latn=["kattan wapsi", "tukda"]), ["offcut", "end cut", "scrap return"], ["calc.per_weight"],
      "scrap_kg × scrap_rate", "follows_principal", True, rate=18,
      tnotes="Separate supply of scrap by the returner; if job worker returns principal's scrap under challan, no supply."),
    S("rcm_scrap", "RCM on scrap bought from unregistered seller", "tax", "Registered buyer pays GST 18% under reverse charge on metal scrap purchased from unregistered person; issues self-invoice and payment voucher.",
      A(["RCM", "reverse charge", "self invoice"]), ["reverse charge", "rcm", "self invoice"], ["calc.percent_of_base"], "purchase_value × 18% (CGST 9 + SGST 9, or IGST 18)",
      "rcm", False, rate=18, conf="verify", itc="available",
      tnotes="Notified Oct 2024 for metal scrap (ch. 72-81) from unregistered to registered — verify notification and effective date.",
      roles=SCR, ledger="Duties & taxes — RCM payable", side="cr"),
    S("gst_tds_scrap", "GST TDS 2% on B2B metal scrap", "tax_withholding", "Registered buyer deducts 2% GST TDS (1% CGST + 1% SGST, or 2% IGST) on taxable value of metal scrap from registered seller.",
      A(["GST TDS", "TDS 2%", "TDS u/s 51", "scrap TDS"]), ["gst tds", "tds 2%", "sec 51"], ["calc.percent_of_base"], "taxable_value × 2% (when contract value > ₹2.5 L — verify threshold)",
      "not_applicable", False, rate=2, conf="verify",
      tnotes="From 10 Oct 2024; memo on invoice, deducted at payment; seller claims credit in electronic cash ledger.",
      ledger="GST TDS receivable", side="dr"),
    S("tcs_scrap", "Income-tax TCS 1% on scrap (206C(1) → sec 394)", "tax_withholding", "Seller collects 1% TCS from buyer on sale of scrap (waste from manufacture/mechanical working).",
      A(["TCS", "TCS on scrap", "206C", "TCS 1%"]), ["tcs", "206c", "tcs on scrap"], ["calc.percent_of_base"], "invoice_value_incl_gst × 1% (practice; verify inclusion of GST)",
      "outside_scope", False, rate=1, conf="statutory",
      tnotes="it_1961: 206C(1) scrap; it_2025: sec 394 table (verify sl. no.). Not collected if buyer furnishes declaration for manufacturing use (verify) or is govt etc.",
      ledger="TCS payable", side="cr"),
    S("tds_194q_memo", "TDS on purchase of goods 0.1% (194Q → sec 393) memo", "tax_withholding", "Buyer with turnover > ₹10 cr deducts 0.1% on purchases above ₹50 L from a seller in the year.",
      A(["194Q", "TDS 0.1%", "TDS on purchase"]), ["194q", "tds 0.1"], ["calc.percent_of_base"], "(cumulative_purchase − 50,00,000) × 0.1%",
      "outside_scope", False, rate=0.1, conf="statutory", tnotes="it_1961: 194Q; it_2025: sec 393 (verify sl. no.). Where TCS on scrap applies, TCS prevails and 194Q not applied (verify)."),
    S("royalty_ore_inputs", "Mineral royalty / transit fee recovery (DRI/pig iron inputs)", "reimbursement", "Rare on steel invoices; appears when iron ore fines or flux are resold with royalty pass.",
      A(["royalty", "transit pass fee"]), ["royalty", "transit fee"], ["calc.per_weight"], "qty × royalty_rate", "follows_principal", True, conf="verify"),
    S("freight_for_rate", "Freight included in FOR rate", "informational", "FOR destination price embeds freight; no separate line but landed rate > ex-yard rate.",
      A(["FOR", "delivered rate", "landed"], hi_latn=["gaadi bhada shamil", "bhada sahit"]), ["for site", "delivered", "landed"], ["calc.formula"],
      "FOR_rate − ex_yard_rate = embedded freight/MT", "follows_principal", True, rate=18, tnotes="Composite supply with steel; whole value 18%."),
]

uses_universal = ["chg.base_price", "chg.trade_discount", "chg.cash_discount", "chg.quantity_discount", "chg.turnover_discount", "chg.rate_difference",
                  "chg.freight_outward", "chg.freight_inward", "chg.loading", "chg.unloading", "chg.hamali_labour", "chg.handling", "chg.weighment", "chg.toll",
                  "chg.insurance_transit", "chg.demurrage", "chg.detention", "chg.late_payment_interest", "chg.testing_inspection", "chg.certification_fee",
                  "chg.quality_deduction", "chg.shortage_deduction", "chg.damage_deduction", "chg.brokerage_commission", "chg.advance_adjusted", "chg.previous_balance",
                  "chg.credit_note_adjusted", "chg.round_off", "chg.cgst", "chg.sgst", "chg.igst", "chg.tcs_income_tax", "chg.tds_income_tax", "chg.gst_tds",
                  "chg.compensation_cess_legacy", "chg.dharmada_charity"]

computation_order = [
    step(1, "Determine billed weight", "weight_basis=actual → net_wt = gross − tare (WB slip); theoretical → Σ pieces × length_m × d²/162 (TMT) or sectional kg/m × length", "billed_qty"),
    step(2, "Scrap deductions", "payable_wt = net_wt − tare_bags − net_wt×(impurity_pct + moisture_pct)/100", "payable_wt"),
    step(3, "Net rate", "net_rate = base_rate + size_extra + grade_extra + section/thickness/coating extras (non-ferrous: LME×fx/1000 or MCX + premium + conversion)", "net_rate"),
    step(4, "Line value", "line_value = billed_qty × net_rate", "line_value"),
    step(5, "Processing & service lines", "+ cutting_bending + slitting + cutting_per_cut + loading + freight (if supplier delivers) + binding wire line", "gross_value"),
    step(6, "On-invoice discounts", "taxable_value = gross_value − trade/cash/quantity discounts shown on invoice", "taxable_value"),
    step(7, "GST", "intra: CGST 9% + SGST 9% of taxable_value; inter: IGST 18%; RCM purchase: no GST on seller's bill, buyer self-invoices", "gst"),
    step(8, "Invoice total and round off", "invoice_total = round(taxable_value + gst)", "invoice_total"),
    step(9, "TCS (scrap)", "tcs = 1% × invoice_total (if scrap & seller liable) → added to amount receivable", "tcs"),
    step(10, "Memo withholdings by buyer", "gst_tds = 2% × taxable_value (B2B scrap); tds_194q = 0.1% over ₹50 L; net_receivable = invoice_total + tcs − gst_tds − tds", "net_receivable"),
    step(11, "Post-sale adjustments", "price fixation / weight difference / rate difference / incentive → debit or credit note with GST", "dn_cn"),
]

documents = [
    doc("doc.tax_invoice", "every taxable sale by registered dealer/mill"),
    doc("doc.weighbridge_slip", "every truck dispatch / scrap receipt; basis for actual-weight billing"),
    doc("doc.e_way_bill", "consignment > ₹50,000 (inter-state; intra-state as per state limit) — vehicle no. mandatory in Part B"),
    doc("doc.e_invoice_irn", "seller AATO > ₹5 cr"),
    doc("doc.test_certificate", "mill test certificate with heat no. for TMT/structural/plates; demanded by projects/govt", False),
    doc("doc.lorry_receipt", "when goods move through a GTA", False),
    doc("doc.delivery_challan", "stock transfer, job work send-out, goods on approval", False),
    doc("doc.job_work_challan", "sending steel to job worker for cutting/bending/galvanising (sec 143)", False),
    doc("doc.self_invoice_rcm", "registered buyer purchasing metal scrap from unregistered kabadi"),
    doc("doc.payment_voucher", "RCM payment to unregistered supplier"),
    doc("doc.purchase_bill_urd", "internal record of kabadi purchase (name, address, weight, rate)", False),
    doc("doc.estimate_kacha_bill", "village loha shop / kabadi parchi", False),
    doc("doc.credit_note", "rate difference, incentive, short weight, price fixation down", False),
    doc("doc.debit_note", "price fixation up, quality penalty by buyer", False),
    doc("doc.tcs_certificate", "quarterly to scrap buyers from whom TCS collected", False),
    doc("doc.tds_certificate", "GST TDS certificate (GSTR-7A) / income-tax TDS certificate", False),
    doc("doc.loading_slip", "yard dispatch slip with bundle/piece count", False),
    doc("doc.purchase_order", "project / OEM purchases with rate contract", False),
]

taxes = [
    tax("tax.gst.cgst", "intra-state sale", "9% on iron/steel/non-ferrous/scrap"),
    tax("tax.gst.sgst", "intra-state sale", "9%"),
    tax("tax.gst.igst", "inter-state sale / import", "18%"),
    tax("tax.gst.rcm", "metal scrap bought from unregistered by registered person", "18% paid by buyer (verify notification date Oct 2024)"),
    tax("tax.gst.tds_sec51", "registered recipient of metal scrap from registered supplier; govt/PSU contracts", "2% of taxable value (10 Oct 2024)"),
    tax("tax.it.tcs", "sale of scrap", "1% — 206C(1) (1961) / sec 394 (2025 Act)"),
    tax("tax.it.tds", "buyer purchases > ₹50 L (194Q → 393); contractor payments for fabrication (194C → 393)", "0.1% / 1-2%"),
    tax("tax.gst.compensation_cess", "never applied to steel; listed only for legacy detection", "Abolished 1 Feb 2026"),
    tax("tax.customs.bcd", "imported scrap, steel, copper, aluminium", "BCD varies by heading; steel scrap BCD nil (verify); anti-dumping on certain flat products/SS"),
    tax("tax.customs.anti_dumping", "imports of specified steel/aluminium products from specified countries", "verify current duties"),
    tax("tax.customs.safeguard", "steel flat products safeguard duty (provisional 2025 — verify status)"),
]

compliance = [
    comp(V, "bis_qco_steel", "BIS certification under Steel Quality Control Orders", "manufacture, import, sale of notified steel products (TMT IS 1786, IS 2062, IS 277, IS 513, SS flat products etc.)",
         "Selling non-BIS notified steel is an offence; invoice should carry IS no./licence; secondary mills need BIS licence (verify product list).", "verify"),
    comp(V, "mtc_traceability", "Mill test certificate & heat traceability", "project / govt supplies", "MTC with chemical & mechanical properties, heat no. tagged to bundles; dealer passes on mill MTC copy.", "common_practice"),
    comp(V, "scrap_rcm_self_invoice", "Self-invoice & RCM for scrap from unregistered", "registered dealer buys scrap from kabadi", "Self-invoice within 30 days, pay RCM in cash, ITC thereafter; keep kabadi ID/address.", "verify"),
    comp(V, "gst_tds_scrap_registration", "GST TDS registration & GSTR-7 for scrap buyers", "registered buyers of metal scrap from registered sellers", "Buyer obtains TDS registration (gstreg.tds_deductor), files GSTR-7 monthly by 10th.", "verify"),
    comp(V, "tcs_scrap_returns", "TCS on scrap — collection, deposit, quarterly statement", "seller of scrap", "Collect at debit or receipt, deposit by 7th, quarterly TCS statement and certificate (2025 Act forms — verify).", "statutory"),
    comp(V, "pcb_hazardous_waste", "Pollution control / hazardous waste rules for scrap", "importers & processors of metal scrap, battery lead, e-waste",
         "SPCB authorisation, Hazardous & Other Wastes Rules; imported scrap pre-shipment inspection certificate (PSIC) and radiation check (verify).", "verify"),
    comp(V, "metal_scrap_recycling_policy", "Steel Scrap Recycling Policy / vehicle scrapping (RVSF)", "registered vehicle scrapping facilities, shredders", "Certificate of deposit for scrapped vehicles; RVSF registration (verify).", "verify"),
    comp(V, "cash_limit", "Cash payment/receipt limits", "kabadi purchases in cash; retail sales",
         "Payer: business expense in cash > ₹10,000/day to one person disallowed (40A(3) in 1961 Act — verify 2025 Act section); receiver: ₹2 L cash prohibition (269ST).", "verify"),
    comp(V, "weights_measures", "Legal Metrology — weighbridge verification", "every weighbridge/scale used for trade", "Annual stamping/verification of weighbridges & platform scales by state Legal Metrology.", "statutory"),
    comp(V, "eway_vehicle", "E-way bill with vehicle number; re-weighment checks", "every steel/scrap truck", "Mobile squads check weight vs EWB; mismatch → detention/penalty u/s 129.", "statutory"),
]

scale_variations = {
    "scale.nano": "Kabadi/pheri-wala and village loha shop: per-kg rate chalked daily, platform scale, kacha parchi with item, kg, rate, amount; mitti/bori cut by eye; cash; no GST (unregistered). Retail shop sells sariya by piece/kg, angles per kg, GI sheets per sheet, cutting per cut.",
    "scale.micro": "Town steel shop / scrap godown, often composition (1%, bill of supply) or regular small taxpayer: handwritten or Tally/Vyapar invoice, rate per kg/quintal, weight from nearby dharam kanta; RCM self-invoices often missed (risk).",
    "scale.small": "Authorised TMT dealer / scrap dealer: GST invoice per MT with dia-wise lines, pieces & bundles, size/grade extra, loading & freight; WB slip attached; e-way bill per truck; TCS on scrap; GST TDS memo from buyer; monthly CN for mill incentives.",
    "scale.medium": "Distributor / stockyard / service centre / secondary mill: ERP invoices, e-invoice IRN, MTC per heat, CAB/slitting lines, price circulars with size/grade extra matrix, credit limits, rate-difference CNs, 194Q handling; induction furnaces buying 25–35 MT scrap trucks with lab/visual deductions.",
    "scale.large": "Integrated mill regional sales / large non-ferrous producer: price list per region with ex-stockyard/FOR rates, freight equalisation, rake dispatch with RR, QP-based provisional invoices then final DN/CN, project contracts with escalation linked to price index.",
    "scale.enterprise_listed": "Listed steel/non-ferrous majors: SAP e-invoices, distributor-dealer-retailer channel portals, digital MTC/QR on bundles, export invoices (LUT), auction/e-sale of process scrap with TCS & GST TDS, formula pricing (LME + premium + duty parity), hedging-linked settlement."
}

role_variations = {
    "role.manufacturer": "Mill invoices distributors/dealers ex-works or FOR at price-circular rate; size/grade extras; MTC; monthly target and price-support CNs; sells process scrap with TCS 1%.",
    "role.distributor": "Stockyard buys trucks/rakes from mill, sells to dealers & projects; adds yard handling, CAB; passes mill schemes via CN.",
    "role.dealer": "Buys from mill/distributor at dealer price; sells per MT to builders & retailers; actual weight billing; freight local; earns per-MT margin and target incentive.",
    "role.sub_dealer": "Buys from dealer at dealer + margin; sells to retail/local masons; loose bundles; often composition.",
    "role.retailer": "Loha shop: per kg/piece, cutting per cut, kacha bill or cash memo; combines with hardware/cement.",
    "role.wholesaler": "Scrap dealer / aggregator: buys per kg from kabadis (RCM), sorts/grades, sells per MT to furnaces with TCS; GST TDS deducted by buyer.",
    "role.job_worker": "Cutting/bending, galvanising, slitting on principal's material under sec 143 challan; invoices only processing charges (9988).",
    "role.contractor": "Fabricator/erector: fabrication + erection per MT or per kg; works contract if fixed to structure; TDS 194C → 393.",
    "role.importer": "Imports scrap/non-ferrous: BCD + SWS + IGST; PSIC; sells per MT; price linked to CFR USD/t.",
    "role.trader_stockist": "Retail+dealer combo: same shop issues per-MT B2B invoices to builders and per-kg cash memos to walk-ins; two price lists."
}

state_variations = [
    stv("state.PB", "Mandi Gobindgarh — India's largest secondary steel (re-rolling, induction furnace) cluster; imported & domestic scrap, 'Gobindgarh rate' benchmark for HMS and ingots; Ludhiana for fasteners & cycles.", ["Gobindgarh rate", "billet", "patti"]),
    stv("state.CG", "Raipur/Durg/Bhilai — sponge iron, billets, TMT secondary mills; 'Raipur rate' for TMT & sponge daily; heavy trade in ingots; coal-based DRI fines/char.", ["Raipur rate", "sponge", "billet"]),
    stv("state.MH", "Jalna TMT hub ('Jalna rate'); Kalamboli (Navi Mumbai) iron & steel market with mathadi hamali levy; Mumbai Bhangarwalas (Kurla, Dharavi); Pune per-MT 'actual weight' billing; Marathi 'bhangar', 'loha'.", ["Jalna rate", "mathadi", "bhangar", "lokhand"], ),
    stv("state.GJ", "Alang/Sosiya ship-breaking (per LDT; re-rollable plates sold per MT), Bhavnagar/Sihor re-rolling mills; Jamnagar brass parts (brass rods/scrap per kg linked to Cu/Zn); Ahmedabad SS pipes & sheets.", ["LDT", "re-rollable", "pitai"]),
    stv("state.HR", "Jagadhri — brass, aluminium utensils & non-ferrous scrap hub; Rewari brassware; Faridabad/Gurugram auto component steel & CR coil service centres; Bahadurgarh.", ["Jagadhri", "bartan scrap"]),
    stv("state.UP", "Muzaffarnagar/Ghaziabad/Meerut induction furnace & rolling mill cluster consuming HMS; Moradabad brassware (brass scrap & sheets); Kanpur scrap trade; Hindi 'kabaad', 'sariya'.", ["kabaad", "sariya", "patti"]),
    stv("state.DL", "Mayapuri (vehicle scrap/auto parts), Mundka, Loha Mandi Naraina (steel stockists), Wazirpur (SS pipes/utensil circles); per-kg 'aaj ka bhav'.", ["loha mandi", "mayapuri"]),
    stv("state.WB", "Howrah/Durgapur — castings, re-rolling, secondary steel; Kolkata Burrabazar iron dealers; Bengali 'lohar rod', 'chhat'.", ["lohar rod", "chhat"]),
    stv("state.JH", "Jamshedpur/Bokaro — integrated mill dispatch, ancillary fabrication; Giridih sponge iron.", []),
    stv("state.OD", "Rourkela, Kalinganagar, Angul, Jharsuguda — integrated steel & sponge iron; aluminium smelters (primary Al ingots, wire rods) with LME-linked pricing.", []),
    stv("state.KA", "Ballari/Koppal/Vijayanagara steel belt; Bengaluru dealers; Kannada 'kambi' (rod), 'aakri' (scrap shop).", ["kambi", "aakri"]),
    stv("state.TN", "Chennai (Parrys/Broadway iron dealers), Coimbatore foundries buying CI & borings; Tamil 'kambi' for TMT, 'irumbu' iron, 'pazhaya saman kadai' scrap.", ["kambi", "irumbu", "pazhaya irumbu"]),
    stv("state.KL", "Kerala 'kambi' for TMT; 'aakri kada' scrap shops; headload worker union charges at unloading ('nokku kooli' unlawful but reported).", ["kambi", "aakri", "chumattu kooli", "nokku kooli"], "verify"),
    stv("state.AP", "Visakhapatnam steel plant dispatch; Vijayawada dealers; Telugu 'kaddi'/'rod', 'inumu' (iron), 'paata saamaanu' scrap.", ["inumu", "kaddi"]),
    stv("state.TS", "Hyderabad (Ranigunj/Feelkhana) iron market; Telugu/Urdu mix 'sariya', 'loha'.", ["sariya"]),
    stv("state.RJ", "Bhiwadi/Neemrana secondary steel & rolling; Jaipur dealers; Marwari 'lohe ri chhad'.", ["chhad"]),
    stv("state.MP", "Pithampur/Indore steel traders, Gwalior/Malanpur re-rolling; Hindi 'sariya', 'gaddar' (girder).", ["gaddar", "sariya"]),
    stv("state.BR", "Patna/Muzaffarpur dealers; per-kg village sale; Bhojpuri 'chhad', 'sariya'.", ["chhad"]),
    stv("state.AS", "Guwahati dealers; inbound from mills; special-category registration threshold ₹40 L goods applies (only Manipur, Mizoram, Nagaland, Tripura, etc. at ₹20 L — verify list).", [], "verify"),
    stv("state.GA", "Goa — imports of ship scrap/ores via Mormugao; Konkani 'lokhond'.", ["lokhond"]),
]

regional_terms = [
    term("sariya", "hi_latn", F("product_category")), term("saria", "hi_latn", F("product_category")), term("chhad", "hi_latn", F("product_category")),
    term("kambi", "ta_latn", F("product_category")), term("kambi", "ml_latn", F("product_category")), term("kambi", "kn_latn", F("product_category")),
    term("kaddi", "te_latn", F("product_category")), term("patti", "hi_latn", F("product_category")), term("chadar", "hi_latn", F("product_category")),
    term("patra", "hi_latn", F("product_category")), term("gaddar", "hi_latn", F("product_category")), term("jist", "hi_latn", F("section_designation")),
    term("sut", "gu_latn", F("dia_mm")), term("soot", "mr_latn", F("dia_mm")), term("nag", "hi_latn", F("pieces")), term("bandal", "hi_latn", F("bundles")),
    term("kanta parchi", "hi_latn", F("weighbridge_slip_no")), term("dharam kanta", "hi_latn", "chg.weighment"), term("tulai", "hi_latn", "chg.weighment"),
    term("chadhai", "hi_latn", C("loading_mt")), term("utrai", "hi_latn", "chg.unloading"), term("bhada", "hi_latn", "chg.freight_outward"),
    term("katai mudai", "hi_latn", C("cutting_bending")), term("bandhai taar", "hi_latn", C("binding_wire")),
    term("mitti kat", "hi_latn", C("scrap_dust_deduction")), term("dhool kat", "hi_latn", C("scrap_dust_deduction")), term("katauti", "hi_latn", C("scrap_dust_deduction")),
    term("bori kat", "hi_latn", C("tare_bag_deduction")), term("nami kat", "hi_latn", C("moisture_oil_deduction")),
    term("kabaad", "hi_latn", F("scrap_grade")), term("bhangar", "mr_latn", F("scrap_grade")), term("aakri", "ml_latn", F("scrap_grade")), term("aakri", "kn_latn", F("scrap_grade")),
    term("pazhaya irumbu", "ta_latn", F("scrap_grade")), term("raddi", "hi_latn", F("scrap_grade")),
    term("mathadi", "mr_latn", C("mathadi_levy")), term("nokku kooli", "ml_latn", C("mathadi_levy")),
    term("bhav", "hi_latn", F("base_rate")), term("vajan", "hi_latn", F("net_weight")), term("dalali", "hi_latn", C("kabadi_commission")),
]

detection_signals = {
    "strong": ["Fe500D", "Fe550D", "TMT", "per MT with dia mm columns", "size extra", "ISMB/ISMC/ISA", "HMS 1&2", "MTC / heat no.", "LME + premium", "MCX copper", "TCS 206C(1) scrap", "GST TDS 2% scrap", "IS 1786", "IS 2062", "kanta parchi with gross/tare/net", "mitti kat"],
    "medium": ["bundles + pieces", "binding wire", "cutting & bending", "GP/GC sheet", "SWG/gauge", "Z120/Z275", "NB pipe class", "SS 304/202", "turnings/borings", "brass honey", "LDT"],
    "weak": ["kg", "MT", "ton", "rate per kg", "loading", "vehicle no"],
    "hsn_prefixes": ["72", "73", "74", "75", "76", "78", "79", "7204", "7214", "7216", "7208", "7210", "7306", "7404", "7602", "9988"],
    "units": ["unit.metric_ton", "unit.kilogram", "unit.quintal", "unit.piece", "unit.bundle", "unit.coil", "unit.sheet", "unit.metre", "unit.running_foot"],
    "negative": ["per bag 50 kg cement", "per brass sand", "per sq ft tiles", "karat/HUID (jewellery)", "per litre paint", "mustard/grain per quintal at mandi"],
}

validation_rules = [
    rule(V, "tmt_theoretical_weight", "TMT kg/m = d²/162 (8 mm 0.395, 10 mm 0.617, 12 mm 0.889, 16 mm 1.580, 20 mm 2.469, 25 mm 3.858, 28 mm 4.840, 32 mm 6.321); theoretical_weight_kg = pieces × length_m × d²/162 (±0.5%)", "error", "0.5%"),
    rule(V, "rolling_tolerance", "IS 1786 mass tolerance per bar: 8–10 mm ±7%, 12–16 mm ±5%, >16 mm ±3% (batch tolerance tighter — verify); if actual < theoretical beyond tolerance on theoretical-basis billing → warn underweight bars", "warn", "per dia band"),
    rule(V, "bundle_count", "Typical pieces per bundle (12 m): 8 mm 10, 10 mm 7, 12 mm 5, 16 mm 3, 20 mm 2, 25/28/32 mm 1 → pieces ≈ bundles × std_count (mill-specific; warn only)", "info"),
    rule(V, "wb_net", "net_weight = gross_weight − tare_weight exactly; billed qty ≤ net_weight (+0) for actual-basis bills", "error", "0 kg"),
    rule(V, "line_amount", "line_amount = billed_qty × net_rate (±₹1 per line)", "error", "₹1"),
    rule(V, "net_rate_build", "net_rate = base_rate + size_extra + grade_extra + other extras (±₹1/MT)", "warn", "₹1/MT"),
    rule(V, "sheet_weight", "sheet/plate kg = thickness_mm × width_m × length_m × density (7.85 MS, 7.93 SS304, 2.70 Al, 8.96 Cu, 8.5 brass) (±2%)", "warn", "2%"),
    rule(V, "pipe_weight", "MS pipe kg/m = (OD_mm − t_mm) × t_mm × 0.02466 (±4%)", "warn", "4%"),
    rule(V, "scrap_payable_wt", "payable_wt = net_wt − tare − net_wt × (impurity_pct + moisture_pct)/100 (±1 kg)", "error", "1 kg"),
    rule(V, "gst_rate", "Iron/steel/non-ferrous/scrap GST must be 18%; 28% or 12% on a post-22-Sep-2025 bill = error; 5% only for GTA freight line", "error"),
    rule(V, "scrap_tax_layers", "If HSN 7204/7404/7602/7802/7902 and buyer registered → expect GST TDS 2% memo (from 10 Oct 2024) and TCS 1%; if seller unregistered → buyer self-invoice RCM", "warn"),
    rule(V, "non_ferrous_price", "LME component ₹/kg = LME_usd_t × fx / 1000 (±0.5%); brass rate ≈ Cu%×Cu + Zn%×Zn + conversion", "warn", "0.5%"),
    rule(V, "eway_vehicle", "Invoice > ₹50,000 moving by road must cite e-way bill with vehicle no.; WB net weight should match EWB qty", "warn"),
    rule(V, "tcs_base", "TCS = 1% of sale consideration (practice: incl. GST — verify) rounded to rupee", "warn", "₹1"),
]

# ---------------- examples ----------------
ex = []
# 1 Nano kabadi parchi + RCM self invoice
iron_gross, iron_tare = 412, 12
iron_net = iron_gross - iron_tare
iron_cut = round(iron_net * 0.02)
iron_pay = iron_net - iron_cut
l1 = iron_pay * 30
l2 = 18 * 140
l3 = 2.5 * 720
tot1 = l1 + l2 + l3
rcm = gst_split(tot1, 18)
ex.append({
    "title": "Kabadi kacha parchi to scrap godown, Ghaziabad (and the godown's RCM self-invoice)",
    "scale": "scale.nano", "state": "state.UP", "document": "doc.estimate_kacha_bill",
    "header": {"seller": "Rafiq (pheri-wala, unregistered)", "buyer": "Shree Balaji Scrap Traders (registered regular)", "date": "2026-12-12", "weighing": "godown platform scale", "payment": "cash ₹ 9,000 + UPI balance"},
    "lines": [
        {"item": "Loha (mixed MS scrap)", "gross_kg": iron_gross, "bori_cart_tare_kg": iron_tare, "net_kg": iron_net, "mitti_kat_2pct_kg": iron_cut, "payable_kg": iron_pay, "rate_per_kg": 30, "amount": l1},
        {"item": "Aluminium bartan (utensil scrap)", "kg": 18, "rate_per_kg": 140, "amount": l2},
        {"item": "Tamba jali (copper wire, burnt)", "kg": 2.5, "rate_per_kg": 720, "amount": l3},
    ],
    "totals": {"parchi_total": tot1, "gst_on_parchi": 0,
               "buyer_self_invoice_rcm": {"taxable_value": tot1, "cgst_9": rcm["cgst"], "sgst_9": rcm["sgst"], "rcm_payable_cash": r2(rcm["cgst"] + rcm["sgst"])}},
    "notes": "Parchi lines: 'loha 412-12=400, mitti 8, 392 × 30 = 11,760'. Kabadi is unregistered so no GST on parchi; the registered godown pays 18% RCM on metal scrap from unregistered (from Oct 2024 — verify) via self-invoice and payment voucher, then takes ITC. Cash > ₹10,000 per day to one person is disallowed as expense (40A(3) — verify 2025 Act section), hence split cash/UPI."
})

# 2 Small TMT dealer Pune
base = 52000; se8 = 2500; ge = 750
lines2 = []
def tmtline(dia, pcs, actual_kg, rate):
    kgm = round(dia * dia / 162, 3)
    theo = round(pcs * 12 * dia * dia / 162, 1)
    amt = r2(actual_kg / 1000 * rate)
    return {"item": f"TMT {dia} mm Fe550D, 12 m", "hsn": "7214", "dia_mm": dia, "kg_per_m": kgm, "pieces": pcs,
            "bundles": {8: pcs // 10, 12: pcs // 5, 16: pcs // 3}[dia], "theoretical_kg": theo, "actual_kg_weighbridge": actual_kg,
            "qty_mt": actual_kg / 1000, "base_rate": base, "size_extra": se8 if dia == 8 else 0, "grade_extra": ge,
            "net_rate_per_mt": rate, "amount": amt}
lines2.append(tmtline(8, 250, 1185, base + se8 + ge))
lines2.append(tmtline(12, 320, 3420, base + ge))
lines2.append(tmtline(16, 150, 2844, base + ge))
bw = r2(20 * 78)
lines2.append({"item": "Binding wire 20 SWG", "hsn": "7217", "qty_kg": 20, "rate_per_kg": 78, "amount": bw})
tot_mt = (1185 + 3420 + 2844) / 1000
loading = r2(tot_mt * 250)
lines2.append({"item": "Loading by hydra", "qty_mt": tot_mt, "rate_per_mt": 250, "amount": loading})
lines2.append({"item": "Freight to site (local, 10-wheeler)", "amount": 3500.0})
tv2 = r2(sum(l["amount"] for l in lines2))
g2 = gst_split(tv2, 18)
gross2 = r2(tv2 + g2["cgst"] + g2["sgst"])
rt2 = round(gross2)
ex.append({
    "title": "TMT dealer tax invoice to builder, Pune (actual weight, size & grade extra, FOR site)",
    "scale": "scale.small", "state": "state.MH", "document": "doc.tax_invoice",
    "header": {"seller": "Shivam Steel Traders, Hadapsar (GSTIN 27…)", "buyer": "Sai Developers (GSTIN 27…)", "invoice_no": "SST/26-27/1184", "date": "2026-12-14",
               "price_basis": "FOR_site", "weight_basis": "actual_weighbridge", "weighbridge_slip_no": "WB/1412/0457", "vehicle_no": "MH12QW4412", "eway_bill_no": "1412 3456 7890", "mtc_no": "MTC/JLN/26/7781 (mill copy)", "place_of_supply": "27-Maharashtra"},
    "lines": lines2,
    "totals": {"taxable_value": tv2, "cgst_9": g2["cgst"], "sgst_9": g2["sgst"], "gross": gross2, "round_off": r2(rt2 - gross2), "invoice_total": rt2,
               "memo": "Buyer turnover > ₹10 cr: 194Q TDS 0.1% only once cumulative purchases cross ₹50 L in FY (it_2025 sec 393 — verify)."},
    "notes": "8 mm: 250 bars × 12 m × 0.395 = 1,185 kg = actual (on-weight); 12 mm theoretical 3,413.8 kg vs actual 3,420 kg (+0.18%); 16 mm 2,844 kg = theoretical. Loading & freight by the supplier delivering its own goods are part of a composite supply → 18%."
})

# 3 Medium scrap dealer to furnace, UP
net3 = 24860
ded3 = round(net3 * 0.015)
pay3 = net3 - ded3
rate3 = 34500
tv3 = r2(pay3 / 1000 * rate3)
g3 = gst_split(tv3, 18)
inv3 = round(tv3 + g3["cgst"] + g3["sgst"])
ro3 = r2(inv3 - (tv3 + g3["cgst"] + g3["sgst"]))
tcs3 = round(inv3 * 0.01)
ctds3 = r2(tv3 * 0.01)
gtds3 = r2(2 * ctds3)
ex.append({
    "title": "Scrap dealer to induction furnace — HMS 1&2 (80:20), Ghaziabad → Muzaffarnagar, with TCS 1% and GST TDS 2%",
    "scale": "scale.medium", "state": "state.UP", "document": "doc.tax_invoice",
    "header": {"seller": "Ganga Metal Recyclers (GSTIN 09…)", "buyer": "Shakti Ispat Pvt Ltd (induction furnace, GSTIN 09…, TDS-registered)", "invoice_no": "GMR/2627/0932", "date": "2026-12-10",
               "vehicle_no": "UP14KT9081", "weighbridge": "buyer gate WB: gross 39,240 kg, tare 14,380 kg, net 24,860 kg", "eway_bill_no": "1912 0071 2290"},
    "lines": [{"item": "Ferrous scrap HMS 1&2 (80:20)", "hsn": "7204", "net_kg": net3, "impurity_deduction_1_5pct_kg": ded3, "payable_kg": pay3, "rate_per_mt": rate3, "amount": tv3}],
    "totals": {"taxable_value": tv3, "cgst_9": g3["cgst"], "sgst_9": g3["sgst"], "round_off": ro3, "invoice_total": inv3, "tcs_1pct_206C1_sec394": tcs3,
               "amount_receivable": inv3 + tcs3, "buyer_gst_tds_2pct_memo": gtds3, "cgst_tds_1pct": ctds3, "sgst_tds_1pct": ctds3,
               "net_expected_payment": r2(inv3 + tcs3 - gtds3)},
    "notes": "Furnace's gate weighbridge and visual inspection decide the 1.5% dust/rust deduction; invoice raised on payable weight. TCS computed on invoice value incl. GST (common practice — verify). GST TDS 2% on taxable value of B2B metal scrap (from 10 Oct 2024) is deducted by buyer and appears in seller's cash ledger."
})

# 4 Large: HR coil service centre TN -> KA inter-state with slitting
qty4 = 18.420
rate4 = 48500
v4 = r2(qty4 * rate4)
thk_extra = r2(qty4 * 1000)
slit = r2(qty4 * 650)
fr = r2(qty4 * 1100)
tv4 = r2(v4 + thk_extra + slit + fr)
ig4 = gst_split(tv4, 18, inter=True)["igst"]
inv4 = round(tv4 + ig4)
ex.append({
    "title": "Steel service centre — HR coil slit, Chennai → Hosur? no: Chennai (TN) → Bengaluru (KA) auto ancillary, IGST + e-invoice",
    "scale": "scale.large", "state": "state.TN", "document": "doc.tax_invoice",
    "header": {"seller": "Coromandel Steel Processors Ltd (GSTIN 33…, AATO > ₹5 cr)", "buyer": "Precision Pressings Pvt Ltd (GSTIN 29…)", "irn": "64-char IRN + QR", "price_basis": "FOR_destination",
               "weight_basis": "actual_weighbridge", "mtc_no": "HRC heat 7A44821", "place_of_supply": "29-Karnataka", "eway_bill_no": "3312 9001 4471"},
    "lines": [
        {"item": "HR coil IS 2062 E250, 2.5 mm × 1250 mm, slit to 4 × 310 mm", "hsn": "7208", "qty_mt": qty4, "base_rate": rate4, "amount": v4},
        {"item": "Thickness extra (2.5 mm)", "qty_mt": qty4, "rate_per_mt": 1000, "amount": thk_extra},
        {"item": "Slitting charges", "qty_mt": qty4, "rate_per_mt": 650, "amount": slit},
        {"item": "Freight to Bengaluru (FOR)", "qty_mt": qty4, "rate_per_mt": 1100, "amount": fr},
    ],
    "totals": {"taxable_value": tv4, "igst_18": ig4, "round_off": r2(inv4 - tv4 - ig4), "invoice_total": inv4},
    "notes": "Slitting and freight are part of a composite supply of the slit coil → all at 18% IGST. Width 310 mm after slitting would fall in 7211 if sold as strip — classification follows the goods actually supplied (verify heading for slit coils)."
})
ex[-1]["title"] = "Steel service centre — HR coil slit, Chennai (TN) → Bengaluru (KA) auto ancillary, IGST + e-invoice"

# 5 Non-ferrous copper Jamnagar: MCX + premium, brass rods conversion
mcx = 845.0; prem = 9.0; qty5 = 500
cu_val = r2(qty5 * (mcx + prem))
cu_pct, zn_pct = 0.58, 0.39
zn = 285.0
brass_metal = r2(cu_pct * mcx + zn_pct * zn)
conv = 48.0
brass_rate = r2(brass_metal + conv)
bq = 1200
brass_val = r2(bq * brass_rate)
tv5 = r2(cu_val + brass_val)
g5 = gst_split(tv5, 18)
inv5 = round(tv5 + g5["cgst"] + g5["sgst"])
ex.append({
    "title": "Non-ferrous trader — copper rod at MCX + premium and brass rods by Cu/Zn formula + conversion, Jamnagar",
    "scale": "scale.small", "state": "state.GJ", "document": "doc.tax_invoice",
    "header": {"seller": "Navkar Metals, Jamnagar (GSTIN 24…)", "buyer": "Om Brass Parts, Jamnagar (GSTIN 24…)", "price_reference": "MCX Cu Dec contract settlement 15-Dec-2026 ₹845/kg (illustrative); Zn ₹285/kg", "date": "2026-12-15"},
    "lines": [
        {"item": "Copper rod 8 mm (CCR)", "hsn": "7407", "qty_kg": qty5, "mcx_rs_per_kg": mcx, "premium_rs_per_kg": prem, "rate": mcx + prem, "amount": cu_val},
        {"item": "Brass rod (CuZn39Pb3) 12 mm hex", "hsn": "7407", "qty_kg": bq, "metal_formula": f"0.58×{mcx} + 0.39×{zn} = {brass_metal}", "conversion_rs_per_kg": conv, "rate": brass_rate, "amount": brass_val},
    ],
    "totals": {"taxable_value": tv5, "cgst_9": g5["cgst"], "sgst_9": g5["sgst"], "round_off": r2(inv5 - tv5 - g5["cgst"] - g5["sgst"]), "invoice_total": inv5},
    "notes": "Lead (3%) content ignored in metal formula (common practice; some add Pb value). Prices illustrative. If price is 'unfixed', invoice is provisional and a debit/credit note follows after fixation."
})

edge_cases = [
    "Theoretical-basis bill on under-rolled secondary TMT: buyer pays for steel not delivered — compare actual WB weight vs pieces × d²/162 × 12.",
    "Same truck weighed at seller's and buyer's weighbridge differs by 40–120 kg; contracts carry 0.2–0.5% tolerance before short-weight debit note.",
    "Size extra merged into rate on dealer bills but shown separately on mill bills — normalise to base + extras before price comparison.",
    "Scrap bought from kabadi in cash without self-invoice → missed RCM; GST officers reverse ITC on onward sale; also 40A(3) disallowance on cash > ₹10,000/day.",
    "Furnace deducts dust/moisture after invoice → seller must issue credit note (with GST) or buyer debit note; TCS and GST TDS recomputed on reduced value.",
    "GST TDS 2% on scrap applies only between registered persons; govt auction of scrap (e-auction by PSU) also attracts TCS 1% on buyer.",
    "TCS on scrap not applicable where buyer uses scrap for manufacturing and gives declaration? (1961 Act Form 27C was for 206C(1) goods used for manufacturing — verify continuation under sec 394).",
    "Ship-breaking: ship imported at USD/LDT with customs; re-rollable plates sold as 'scrap' vs 'plates' changes TCS applicability — classification disputes.",
    "Non-ferrous provisional invoices: GST charged on provisional price; final price DN/CN must link original invoice; e-way bill on provisional value.",
    "Job worker cutting-bending principal's TMT: offcuts are principal's scrap — if job worker sells them, it must invoice on principal's behalf or principal invoices; no TCS on job worker if not seller.",
    "Composition dealer (village loha shop) cannot buy RCM scrap without paying RCM; cannot sell inter-state; bill of supply must carry composition legend.",
    "Binding wire billed at TMT rate on one line (per MT) vs separate line per kg — HSN 7217 vs 7214; both 18% so tax unaffected but HSN summary differs.",
    "Old bills (before 22 Sep 2025) for steel at 18% unchanged; but some fabricated items earlier at 12%? (none for steel) — any 28% steel bill is an OCR/rate error.",
    "Steel safeguard / anti-dumping duties change landed cost of imported coils; domestic invoices may show 'price revision' debit notes after duty notification.",
]

data = {
    "id": "vert.steel_metals_scrap",
    "name": "Steel, metals and scrap (ferrous, stainless, non-ferrous, scrap recycling)",
    "sector": "mixed",
    "summary": "Trading, processing and manufacture of iron & steel (TMT, structurals, flat products, pipes), stainless steel, non-ferrous metals (copper, brass, aluminium, zinc, lead) and the scrap chain (kabadi → dealer → furnace). Billing is weight-based (MT/kg) with size/grade/section extras over a base rate, theoretical vs actual weight bases, weighbridge slips, processing lines (cutting-bending, slitting, fabrication), LME/MCX-linked non-ferrous pricing, and scrap-specific tax layers (GST 18%, RCM from unregistered, GST TDS 2% B2B scrap, income-tax TCS 1%).",
    "subsegments": subsegments,
    "typical_roles": ["role.manufacturer", "role.distributor", "role.dealer", "role.sub_dealer", "role.retailer", "role.wholesaler", "role.trader_stockist", "role.job_worker", "role.contractor", "role.importer", "role.broker"],
    "typical_channels": ["chan.b2b_credit", "chan.b2b_cash", "chan.walk_in_counter", "chan.dealer_network", "chan.institutional", "chan.b2g_tender", "chan.gem_portal", "chan.auction", "chan.import", "chan.branch_transfer"],
    "hsn_sac": hsn_sac,
    "billing_models": ["bm.weight_based", "bm.per_piece", "bm.length_based", "bm.contract_rate", "bm.job_work_conversion", "bm.auction", "bm.cost_plus"],
    "header_fields": header_fields,
    "line_item_fields": line_item_fields,
    "charge_elements": charges,
    "uses_universal_charges": uses_universal,
    "computation_order": computation_order,
    "documents": documents,
    "taxes": taxes,
    "compliance": compliance,
    "scale_variations": scale_variations,
    "role_variations": role_variations,
    "state_variations": state_variations,
    "regional_terms": regional_terms,
    "detection_signals": detection_signals,
    "validation_rules": validation_rules,
    "example_invoices": ex,
    "edge_cases": edge_cases,
    "related_verticals": ["vert.cement_building_materials", "vert.hardware_paints_sanitary_tiles_plywood", "vert.construction_contracting_real_estate", "vert.mining_coal_minerals", "vert.manufacturing_job_work", "vert.road_transport_gta", "vert.import_export_trade", "vert.automobile_dealership_service", "vert.government_supply_b2g"],
    "sources_to_verify": [
        "CBIC GST rate notifications effective 22 Sep 2025 (chapters 72-81 at 18%; job work entries under heading 9988)",
        "CBIC notification (Oct 2024) — RCM on metal scrap supplied by unregistered person to registered person",
        "CBIC notification (Oct 2024) — GST TDS 2% on supply of metal scrap (ch. 72-81) between registered persons; threshold",
        "Income-tax Act, 2025 sec 394 TCS table — scrap 1%; sec 393 — 194Q/194C equivalents; cash payment disallowance section",
        "Ministry of Steel Steel & Steel Products (Quality Control) Orders — current product list",
        "IS 1786:2008 mass tolerance clause; IS 808 sectional weights",
        "DGTR/CBIC current anti-dumping and safeguard duties on steel flat products and aluminium",
        "Hazardous and Other Wastes Rules — metal scrap import conditions (PSIC, radiation check)",
        "Maharashtra Mathadi Board levy rates for iron & steel market (Kalamboli)",
    ],
}

if __name__ == "__main__":
    sys.exit(write(data, "steel_metals_scrap"))
