import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[4] / "tools/generators/gen/smhw"))
from smlib import *

V = "hardware_paints_sanitary_tiles_plywood"
def F(x): return f"fld.{V}.{x}"
def C(x): return f"chg.{V}.{x}"
def r2(x): return round(x + 1e-9, 2)
SQFT_PER_SQM = 10.7639

subsegments = [
    sub(V, "hardware_store", "General hardware store (nails, screws, hinges, locks, tools, adhesives)",
        "Village/town hardware shop to city wholesale (Masjid Bunder Mumbai, Chawri Bazar Delhi, Ranigunj Hyderabad, Budhwar Peth Pune).",
        ["Mixed units on one bill: nails per kg, screws per box/gross/dozen, hinges per pair, chain/rope per kg or ft, mesh per sqft/roll, tools per piece.",
         "MRP-based branded items (adhesives, locks, tools) sold at discount off MRP; loose items at shop rate.",
         "Many are composition dealers (1%, bill of supply, no inter-state outward supply) or unregistered; kacha chitthi common.",
         "Contractor/mistri accounts on monthly udhaar (khata) with periodic bills."]),
    sub(V, "paints_coatings", "Paints, primers, putty, wood finishes, waterproofing coatings",
        "Brand dealers with tinting machines; emulsions, enamels, distempers, putty, primers, thinners, wood polish, waterproofing.",
        ["Per pack (1/4/10/20 L tins; 1/5/20/40 kg putty bags) at MRP less dealer discount.",
         "Tinted shades: base price + tinter cost per shade (machine-dispensed) — shown as separate 'tinting/colour' line or merged.",
         "Dealer schemes: QPS (quantity purchase scheme) credit notes, slab incentives, gold coins/trips; painter loyalty points paid by brand directly.",
         "Painting contractors bill labour per sq ft (with/without material); material-plus-labour = works contract when on immovable property."]),
    sub(V, "sanitaryware_cp", "Sanitaryware, CP fittings, bath accessories, water heaters, pipes & fittings",
        "Showrooms and dealers of WC/EWC, basins, cisterns, faucets, showers, diverters, concealed bodies, sinks.",
        ["List price (MRP, GST-inclusive) less discount — 'LP less 35%', often compound '30+5'.",
         "Net rate often GST-inclusive; taxable value back-calculated ÷1.18.",
         "Concealed body + trim kit sold as separate SKUs; project orders with BOQ codes; plumber fitting labour per point."]),
    sub(V, "tiles_stone", "Ceramic / vitrified tiles, granite, marble, kota, sanitary stone",
        "Morbi (GJ) manufacturers → state dealers → retailers; marble Kishangarh/Makrana (RJ), granite (KA/TN/AP/TS).",
        ["Per box with sq ft (or sq m) per box printed; rate quoted per sq ft or per box.",
         "Grade: premium/export, standard, commercial/eco; batch, shade and caliber (size) codes must match on re-orders.",
         "Breakage claim/allowance; laying labour per sq ft; adhesive, grout, spacers extra.",
         "Marble/granite per sq ft on measured slab (L×W), with cutting & polishing extras."]),
    sub(V, "plywood_laminates", "Plywood, blockboard, flush doors, MDF/particle board, laminates, veneers, edge band",
        "Yamunanagar (HR), Perumbavoor (KL), Gandhidham/Kandla (GJ), Kolkata clusters; brand & non-brand.",
        ["Per sq ft by thickness (4/6/9/12/16/19 mm; trade calls 18 mm/19 mm interchangeably); 8×4 ft sheet = 32 sq ft; 7×4 = 28; 8×3 = 24.",
         "Grade MR (IS 303), BWR, BWP/marine (IS 710), fire-retardant (IS 5509); IS mark / CM/L no. printed.",
         "Laminates per sheet (8×4) by thickness (0.8/1.0/1.25 mm) & finish; veneer per sq ft; edge band per running metre.",
         "Cutting charges per cut; pressing/lamination charges per sheet."]),
    sub(V, "glass_aluminium", "Glass & mirror — float, toughened, laminated, DGU, frosted",
        "Glass shops cut and process sheets; toughening outsourced to toughening plant.",
        ["Per sq ft on chargeable size (rounded up, commonly to next even inch or next 3 inch for toughened); minimum chargeable area per piece.",
         "Processing: cutting, toughening per sq ft, edge polishing/bevelling per running ft, holes/cut-outs per piece, frosting/sandblasting per sq ft.",
         "Packing (wooden crate) and delivery separately; breakage risk clause."]),
    sub(V, "electricals", "Electricals — wires, cables, switches, MCB/DB, lights, fans",
        "Electrical shops (Lohar Chawl Mumbai, Bhagirath Palace Delhi, Ezra Street Kolkata).",
        ["Wires per coil of 90 m (also 180 m/45 m) by sq mm (0.75/1/1.5/2.5/4/6) and insulation FR/FRLS/HFFR/ZHFR at MRP less 35–55%.",
         "Switches per module, MCB per pole, DB per way; LED per watt/piece.",
         "Electrician installation per point / per fitting; composite sale + install."]),
    sub(V, "pipes_fittings", "Pipes & fittings — PVC/uPVC/CPVC/HDPE/GI/SWR",
        "Plumbing material shops; Jalandhar/Rajkot fittings; brand distributors.",
        ["PVC/CPVC per length (3 m/6 m) by size and pressure class/SDR; GI per length or per kg (IS 1239 light/medium/heavy).",
         "Fittings per piece at MRP less discount; solvent cement per tin.",
         "Threading/cutting charges per joint/cut."]),
    sub(V, "contract_labour_services", "Applicator/installer services attached to the trade",
        "Painters, tile layers (tile mistri), carpenters, plumbers, electricians, glass fitters billing labour per sq ft / per point.",
        ["Labour rate per sq ft (painting, tiling), per point (electrical/plumbing), per door (carpentry).",
         "Mostly unregistered individuals; registered contractors charge 18%; TDS 194C → sec 393 on business payers."])
]

hsn_sac = [
    hsn("3208", "Paints & varnishes in non-aqueous medium (enamels, PU, wood finishes)", 18),
    hsn("3209", "Paints & varnishes in aqueous medium (emulsions)", 18),
    hsn("3210", "Other paints, distempers, prepared water pigments", 18),
    hsn("3214", "Wall putty, glazier's putty, sealants, tile grout/adhesive (mastics)", 18, "Tile adhesive often under 3214 or 3824 — both 18%.", "verify"),
    hsn("3212/3204", "Stainers, tinters, colorants", 18),
    hsn("3814", "Thinners, solvents", 18),
    hsn("3506", "Adhesives (Fevicol-type, synthetic resin adhesives)", 18),
    hsn("3824/3214", "Waterproofing compounds, admixtures", 18),
    hsn("6910", "Ceramic sinks, wash basins, WC pans, cisterns, urinals", 18),
    hsn("3922", "Plastic baths, basins, WC seats & covers, cisterns", 18),
    hsn("7324", "Stainless steel sinks, sanitary ware of iron/steel", 18),
    hsn("8481", "Taps, cocks, valves, CP fittings, diverters", 18),
    hsn("6907", "Ceramic / vitrified tiles (glazed and unglazed)", 18),
    hsn("6802", "Worked monumental/building stone — polished marble, granite slabs, kota", 18,
        "GST 2.0 moved marble/granite blocks (2515/2516) and some stone items to 5%; polished slabs 6802 believed 18% — verify exact entry split.", "verify"),
    hsn("2515/2516", "Marble & granite blocks, crude or roughly trimmed", 5, "Reduced in GST 2.0 — verify.", "verify"),
    hsn("4412", "Plywood, veneered panels, laminated wood (incl. blockboard)", 18),
    hsn("4410/4411", "Particle board, MDF/HDF", 18),
    hsn("4408", "Veneer sheets", 18),
    hsn("4418", "Builders' joinery — flush doors, frames", 18, "Some wood items reduced in GST 2.0 — verify for doors/frames.", "verify"),
    hsn("4823/4814", "Decorative laminates (paper-based HPL) — classification debated (also 3921)", 18, "", "verify"),
    hsn("7005", "Float glass, sheets", 18),
    hsn("7007", "Toughened / laminated safety glass", 18),
    hsn("7009", "Glass mirrors", 18),
    hsn("8544", "Insulated wires and cables", 18),
    hsn("8536", "Switches, sockets, MCBs, fuses (≤1000 V)", 18),
    hsn("8537", "Distribution boards, panels", 18),
    hsn("9405", "Lamps and lighting fittings, LED luminaires", 18),
    hsn("8414", "Fans (ceiling, exhaust)", 18),
    hsn("3917", "Tubes, pipes, hoses and fittings of plastics (PVC/CPVC/HDPE)", 18),
    hsn("7306/7307", "GI pipes / iron & steel tube fittings", 18),
    hsn("7317", "Nails, tacks, staples", 18),
    hsn("7318", "Screws, bolts, nuts, washers, rivets", 18),
    hsn("8301", "Padlocks, locks", 18),
    hsn("8302", "Base-metal mountings, hinges, handles, tower bolts, drawer slides", 18),
    hsn("8205/8204/8203", "Hand tools — hammers, spanners, pliers, screwdrivers", 18),
    hsn("8467", "Power tools (hand-held)", 18),
    hsn("9603", "Paint brushes, rollers", 18, "Some brooms/brushes 5% — verify for paint brushes.", "verify"),
    hsn("9954", "Works contract — painting, tiling, plumbing, electrical work with material on immovable property", 18),
    hsn("9987/9954", "Installation/repair labour services (painter, plumber, electrician, tile laying)", 18),
]

header_fields = [
    fld(V, "price_list_ref", "Price list / MRP list reference", "string", aliases=A(["price list", "PL no", "LP", "list w.e.f."], mr_latn=["yadi"]), examples=["PL-2026/07 w.e.f. 1-Jul-2026"]),
    fld(V, "price_inclusive_flag", "Rates inclusive of GST?", "boolean", req=True, aliases=A(["incl GST", "inclusive", "net incl tax", "all inclusive"], hi_latn=["tax sahit"]), validation="If true, taxable = amount ÷ (1 + rate)"),
    fld(V, "gst_reg_type", "Seller registration type", "enum", enum=["regular", "composition", "unregistered"], aliases=A(["composition dealer", "bill of supply"])),
    fld(V, "contractor_name", "Painter / plumber / contractor reference", "string", aliases=A(["painter", "mistri", "contractor", "fitter", "reference"], hi_latn=["mistri", "thekedar", "painter"])),
    fld(V, "site_address", "Site / ship-to address", "string", aliases=A(["site", "delivery at", "ship to"])),
    fld(V, "vehicle_no", "Vehicle number (tempo / truck)", "code", aliases=A(["tempo no", "vehicle", "gaadi no"])),
    fld(V, "eway_bill_no", "E-way bill number", "code", aliases=A(["EWB", "e-way"]), validation="12 digits; required > ₹50,000 inter-state"),
    fld(V, "order_ref", "Quotation / order / BOQ reference", "string", aliases=A(["quotation no", "BOQ", "order no", "estimate no"])),
    fld(V, "scheme_ref", "Dealer scheme reference", "string", aliases=A(["scheme", "QPS", "offer code"])),
    fld(V, "payment_terms", "Payment terms / credit days", "string", aliases=A(["credit", "udhaar", "cash", "CD if paid within"], hi_latn=["udhaar", "nakad"])),
    fld(V, "loyalty_id", "Painter/plumber loyalty ID (brand app)", "string", aliases=A(["painter code", "loyalty no", "member ID"])),
]

line_item_fields = [
    fld(V, "item_category", "Item category", "enum", req=True, enum=["hardware", "paint", "putty", "primer", "thinner", "adhesive", "waterproofing", "sanitaryware", "cp_fitting", "tile", "marble_granite", "plywood", "blockboard", "mdf", "laminate", "veneer", "edge_band", "door", "glass", "mirror", "wire", "switch", "mcb", "light", "fan", "pipe", "pipe_fitting", "tool", "lock", "service_labour"],
        aliases=A(["item", "category", "product"], hi_latn=["saman", "maal"])),
    fld(V, "brand", "Brand", "string", aliases=A(["make", "company", "brand"])),
    fld(V, "sku_code", "SKU / catalogue code", "code", aliases=A(["code", "cat no", "art no", "design no", "model"])),
    fld(V, "mrp_list_price", "MRP / list price per unit", "money", req=True, aliases=A(["MRP", "LP", "list", "list price", "rate list"], hi_latn=["MRP", "list rate"], mr_latn=["yadi kimmat"])),
    fld(V, "discount_pct_1", "Primary discount % off list", "percent", aliases=A(["disc", "dis", "less", "off", "D1"], hi_latn=["kam", "chhoot", "discount"], mr_latn=["sut", "kami"], gu_latn=["vatav", "kasar"]), examples=["35", "30"]),
    fld(V, "discount_pct_2", "Additional (cascading) discount %", "percent", aliases=A(["addl disc", "+5", "extra disc", "D2"]), validation="Applied on already-discounted price (compound)"),
    fld(V, "net_rate", "Net rate per unit", "money", req=True, aliases=A(["net", "net rate", "rate"], hi_latn=["net bhav"]), validation="list × (1 − d1/100) × (1 − d2/100)"),
    fld(V, "pack_size", "Pack size (L / kg / pcs per pack)", "string", aliases=A(["pack", "size", "tin", "bucket"], hi_latn=["dabba", "balti", "dibba"]), examples=["1 L", "4 L", "10 L", "20 L", "40 kg"]),
    fld(V, "shade_name_code", "Shade name / code", "string", aliases=A(["shade", "colour", "color code", "shade card no"], hi_latn=["rang", "shade"])),
    fld(V, "base_type", "Paint base (for tinting)", "enum", enum=["white", "pastel", "mid", "deep", "clear", "ready_mix"], aliases=A(["base", "P base", "D base", "N base"])),
    fld(V, "tile_size_mm", "Tile size (mm)", "string", aliases=A(["size", "tile size"]), examples=["600x600", "600x1200", "800x1600", "300x450", "300x300"]),
    fld(V, "pieces_per_box", "Pieces per box", "quantity", unit="unit.piece", aliases=A(["pcs/box", "tiles per box"])),
    fld(V, "sqft_per_box", "Sq ft (or sq m) per box", "number", unit="unit.sq_foot", aliases=A(["sqft/box", "coverage", "sqm/box"]), validation="pieces_per_box × L_mm × W_mm / 92,903.04 (±0.5%)"),
    fld(V, "boxes", "Number of boxes", "quantity", unit="unit.box", aliases=A(["box", "boxes", "ctn"], hi_latn=["dabba", "peti"])),
    fld(V, "tile_grade", "Tile grade", "enum", enum=["premium", "export", "standard", "commercial", "eco", "second"], aliases=A(["grade", "quality", "PRE", "STD", "COM"])),
    fld(V, "batch_shade_no", "Batch / shade / caliber number", "string", aliases=A(["batch", "shade no", "lot", "caliber", "tone"])),
    fld(V, "thickness_mm", "Thickness (mm)", "number", unit="unit.millimetre", aliases=A(["thk", "mm", "thickness"], hi_latn=["mota", "sut"])),
    fld(V, "sheet_size", "Sheet size (ft)", "enum", enum=["8x4", "7x4", "8x3", "7x3", "6x3", "6x4"], aliases=A(["size", "8 by 4", "8'x4'"])),
    fld(V, "sheets", "Number of sheets", "quantity", unit="unit.sheet", aliases=A(["sheets", "nos", "patra"], hi_latn=["sheet", "takhta"])),
    fld(V, "ply_grade", "Plywood grade / standard", "enum", enum=["Commercial", "MR (IS 303)", "BWR", "BWP/Marine (IS 710)", "Fire retardant (IS 5509)", "Gurjan", "Poplar", "Eucalyptus"], aliases=A(["grade", "MR", "BWR", "BWP", "marine", "ISI"])),
    fld(V, "area_sqft", "Area (sq ft) — measured or chargeable", "quantity", unit="unit.sq_foot", aliases=A(["sqft", "sq ft", "area", "SFT"], hi_latn=["fut", "square fut"])),
    fld(V, "glass_actual_size", "Glass actual size (W × H, inches/mm)", "string", aliases=A(["size", "actual size", "cut size"]), examples=["34.25 x 72.5 in"]),
    fld(V, "glass_chargeable_size", "Glass chargeable size (rounded)", "string", aliases=A(["chargeable size", "billing size"]), validation="each side rounded up to shop's step (commonly next even inch)"),
    fld(V, "running_ft", "Running feet / metres (edge polish, edge band, beading)", "quantity", unit="unit.running_foot", aliases=A(["rft", "rmt", "running ft"])),
    fld(V, "wire_sqmm", "Wire cross-section (sq mm)", "enum", enum=["0.75", "1.0", "1.5", "2.5", "4", "6", "10"], aliases=A(["sqmm", "mm2", "size"])),
    fld(V, "coil_length_m", "Coil length (m)", "number", unit="unit.metre", aliases=A(["coil", "90 m", "bundle"]), validation="standard 90 m (also 45/180 m)"),
    fld(V, "pipe_size", "Pipe size / class / SDR", "string", aliases=A(["size", "inch", "class", "SDR", "kgf"], hi_latn=["suta", "inch"]), examples=["1\" Class 3 (6 kgf)", "CPVC 3/4\" SDR 11", "GI 25 NB Medium"]),
    fld(V, "length_pcs", "Lengths (pipes)", "quantity", unit="unit.piece", aliases=A(["length", "lengths", "pcs"], hi_latn=["lambai", "lenth"])),
    fld(V, "qty", "Quantity", "quantity", req=True, aliases=A(["qty", "nos", "pcs"], hi_latn=["nag", "number"], mr_latn=["nag"])),
    fld(V, "uom", "Unit of measure", "enum", req=True, enum=["NOS", "PCS", "PAIR", "DOZ", "GROSS", "SET", "KG", "LTR", "BOX", "SQF", "SQM", "SHEET", "RFT", "RMT", "COIL", "MTR", "LENGTH", "BAG", "TIN"], aliases=A(["UOM", "unit"])),
    fld(V, "hsn", "HSN code", "code", req=True, aliases=A(["HSN"])),
    fld(V, "gst_rate", "GST rate %", "percent", req=True, aliases=A(["GST %", "tax %"]), validation="18% for almost all lines; 5% only for specific items (stone blocks etc.)"),
]

def S(sid, *a, **k): return chg(V, sid, *a, **k)
TR = ["role.dealer", "role.sub_dealer", "role.retailer", "role.distributor", "role.trader_stockist"]

charges = [
    S("list_price", "List price / MRP (reference)", "informational", "Brand list price or MRP per unit, GST-inclusive; starting point for 'less discount' billing.",
      A(["list price", "LP", "MRP", "rate list", "price list"], hi_latn=["list rate", "MRP"], mr_latn=["yadi kimmat", "list"], gu_latn=["list bhav"]),
      ["list price", "lp", "mrp", "list"], ["calc.per_unit"], "qty × list_price (informational; not the taxable value)", "not_applicable", False,
      rx=[r"(?i)\bl\.?p\.?\b", r"(?i)list\s*price"], co=[F("discount_pct_1")], conf="common_practice", printed=["column 'LP'", "column 'MRP'"]),
    S("discount_off_list", "Discount off list (primary)", "discount", "Percent discount off list price — the core of 'list price less discount' trade (sanitary, CP, electricals, pipes, adhesives).",
      A(["less", "disc", "dis", "% off", "discount"], hi=["छूट"], hi_latn=["kam", "chhoot", "chhut", "katauti"], mr_latn=["sut", "kami", "vajavat"], gu_latn=["vatav", "kasar", "ochha"], ta_latn=["thallupadi"], te_latn=["discount", "taggimpu"], kn_latn=["riyayiti"], bn_latn=["chhar"]),
      ["less", "disc", "% off", "discount"], ["calc.percent_of_line"], "list × qty × d1/100", "follows_principal", True,
      rx=[r"(?i)less\s*\d{1,2}(\.\d+)?\s*%", r"(?i)\d{1,2}\s*%\s*off", r"(?i)\b\d{1,2}\s*\+\s*\d{1,2}\b"], rng={"pct": [10, 60]}, rate=18,
      tnotes="On-invoice discount reduces taxable value (sec 15(3)(a)).", roles=TR,
      edge=["'30+5' = compound 33.5%, not 35%.", "Electrical wires often at 45–55% off MRP; sanitary 25–40%; CP 30–45%."]),
    S("additional_discount", "Additional / cascading discount", "discount", "Second discount applied on discounted price ('+5', 'extra 2%').",
      A(["addl disc", "extra", "+5", "special disc"], hi_latn=["upar se", "extra kam"], mr_latn=["varun sut"]), ["addl", "extra disc", "+"], ["calc.percent_of_line"],
      "list × (1 − d1/100) × d2/100", "follows_principal", True, rate=18),
    S("net_rate_inclusive_backcalc", "Net rate inclusive of GST (back-calculation)", "adjustment", "Showrooms quote GST-inclusive net prices; invoice back-calculates taxable value = net ÷ 1.18.",
      A(["incl GST", "net inclusive", "all inclusive", "tax included"], hi_latn=["tax sahit", "GST milake"], mr_latn=["kar sahit"]), ["inclusive", "incl gst", "incl. tax"], ["calc.back_calculated_from_mrp"],
      "taxable = round(net_incl / 1.18, 2); gst = net_incl − taxable", "follows_principal", True, rate=18),
    S("tinting_charges", "Tinting / machine colour charges", "charge", "Tinter value dispensed by machine for a shade over the base, per litre or per pack.",
      A(["tinting", "tinter", "colour charges", "machine colour", "shade charges"], hi_latn=["rang milai", "colour"], mr_latn=["rang"], ta_latn=["colour mixing"]),
      ["tinting", "tinter", "machine colour", "colour charge"], ["calc.per_volume", "calc.per_unit"], "litres × tint_rate_per_L (by shade depth) or per pack", "follows_principal", True,
      rx=[r"(?i)tint(ing|er)?\s*(chg|charges?)?"], rng={"INR_per_L": [5, 150]}, rate=18, hsn="3208/3209",
      tnotes="Part of composite supply of tinted paint (18%).", co=[F("shade_name_code"), F("base_type")],
      edge=["Deep shades in 'deep base' cost more; some brands publish shade-wise MRP that already includes tinter."]),
    S("painting_labour", "Painting labour per sq ft", "charge", "Painter/contractor labour for scraping, putty, primer, 2 coats — per sq ft of wall/ceiling area.",
      A(["painting labour", "labour", "majdoori", "per sqft labour", "rang kaam"], hi_latn=["majdoori", "mazdoori", "rangai", "putai"], mr_latn=["rangkam majuri"], gu_latn=["rangkam majuri"], ta_latn=["paint kooli"], te_latn=["painting kooli"], kn_latn=["paint kooli"], bn_latn=["rong mistri mojuri"]),
      ["labour", "per sqft", "painting charges", "majdoori"], ["calc.per_area"], "area_sqft × labour_rate (₹8–30/sqft by system)", "own_rate", True,
      rng={"INR_per_sqft": [6, 40]}, rate=18, hsn="9954", tnotes="Labour only by registered contractor: 18%. With material on building: works contract 18%. Unregistered painter (below threshold): no GST.",
      roles=["role.contractor", "role.service_provider"]),
    S("putty_primer_labour", "Putty / primer application labour", "charge", "Per sq ft or per coat for putty (1–2 coats), primer, sanding.",
      A(["putty labour", "primer labour", "sanding"], hi_latn=["putty ghisai", "ghasai"]), ["putty", "primer coat", "sanding"], ["calc.per_area"], "area × rate per coat", "own_rate", True, rate=18, hsn="9954"),
    S("scaffolding", "Scaffolding / ladder charges", "charge", "Exterior painting scaffold hire per day/sq ft.",
      A(["scaffolding", "paad", "palaju"], hi_latn=["paad", "dhaancha"], mr_latn=["paad"]), ["scaffolding", "paad"], ["calc.per_time", "calc.per_area", "calc.flat"], "days × rate or area × rate",
      "follows_principal", True, rate=18),
    S("painter_loyalty_points", "Painter / plumber loyalty points (brand-funded)", "informational", "Points credited by brand to painter/plumber/electrician on scanning coupons; redeemed for cash/gifts — not on the customer invoice.",
      A(["loyalty points", "painter points", "coupon scan", "reward"], hi_latn=["painter coupon", "points"]), ["loyalty", "points", "coupon", "reward"], ["calc.per_unit"],
      "packs × points_per_pack × ₹/point", "outside_scope", False, conf="verify",
      tnotes="Benefit to painter: TDS 194R (perquisite in business, 10% above ₹20,000/yr) → 2025 Act sec 393 (verify). Brand's sales-promotion expense; no impact on dealer invoice GST.",
      edge=["Coupons inside packs mean MRP partly funds painter incentive — do not treat as discount to buyer."]),
    S("qps_scheme_cn", "Dealer QPS / slab scheme credit note", "discount", "Quantity purchase scheme: per-litre/per-kg or % credit on achieving monthly/quarterly slab.",
      A(["QPS", "scheme", "slab scheme", "target scheme", "TOD"], hi_latn=["scheme", "target"]), ["qps", "scheme", "slab", "target"], ["calc.slab", "calc.percent_of_base"],
      "achieved_volume × slab_rate  |  purchases × slab_pct", "follows_principal", True, rate=18, roles=["role.dealer", "role.distributor"],
      tnotes="GST reduction via credit note only if scheme agreed in advance and linked to invoices (sec 15(3)(b)); else financial CN without GST."),
    S("price_increase_protection", "Price increase protection / old-rate billing", "adjustment", "Orders booked before price-increase date billed at old list, or difference credited.",
      A(["old rate", "price protection", "PI protection"]), ["old rate", "price protection"], ["calc.formula"], "qty × (new_list − old_list) × (1 − disc)", "follows_principal", True, rate=18),
    S("tile_breakage", "Tile / glass breakage deduction or allowance", "deduction", "Broken pieces deducted on delivery or covered by a % allowance on the invoice.",
      A(["breakage", "broken", "damage"], hi_latn=["tootfoot", "tut-fut", "breakage"], mr_latn=["futtut"], gu_latn=["tutfut"], ta_latn=["udaivu"]), ["breakage", "broken", "tootfoot"], ["calc.per_unit", "calc.percent_of_line"],
      "broken_boxes × box_rate  |  value × allowance_pct (0.5–2%)", "follows_principal", True, rate=18,
      tnotes="On-invoice: reduces taxable value. Post-delivery claim: credit note."),
    S("tile_laying_labour", "Tile laying labour per sq ft", "charge", "Tile mistri labour for floor/wall tiling; dado/skirting per rft.",
      A(["tile laying", "fixing", "tiling labour"], hi_latn=["tile lagai", "fitting majduri", "farshi"], mr_latn=["tile basavne"], ta_latn=["tile ottuthal kooli"], te_latn=["tiles fitting kooli"]),
      ["laying", "fixing", "tiling labour"], ["calc.per_area", "calc.per_length"], "area_sqft × rate (₹12–45) + skirting rft × rate", "own_rate", True, rate=18, hsn="9954"),
    S("tile_cutting", "Tile / stone cutting & chamfering", "charge", "Cutting, 45° beading/chamfer, hole cutting per piece or rft.",
      A(["cutting", "beading", "chamfer", "edge cutting"], hi_latn=["katai", "patti katai"]), ["cutting", "beading", "chamfer"], ["calc.per_piece", "calc.per_length"], "pcs × rate or rft × rate",
      "follows_principal", True, rate=18),
    S("adhesive_grout_extra", "Tile adhesive / grout / spacers extra", "base_value", "Allied materials sold with tiles as separate lines.",
      A(["adhesive", "grout", "spacer", "epoxy grout"], hi_latn=["masala", "joint filler"]), ["adhesive", "grout", "spacer"], ["calc.per_unit", "calc.per_weight"],
      "bags × rate", "own_rate", True, rate=18, hsn="3214"),
    S("stone_polishing", "Marble / granite polishing, edge moulding", "charge", "Polishing per sq ft, edge profile (bullnose, half-round) per rft.",
      A(["polishing", "ghisai", "moulding", "nosing"], hi_latn=["ghisai", "polish"], mr_latn=["ghasai"]), ["polishing", "ghisai", "moulding", "nosing"], ["calc.per_area", "calc.per_length"],
      "area × rate + rft × rate", "follows_principal", True, rate=18),
    S("ply_cutting", "Plywood / board cutting charges", "charge", "Panel-saw cuts per cut or per sheet.",
      A(["cutting", "per cut", "panel cutting"], hi_latn=["katai", "cutting"], ta_latn=["vettu"]), ["cutting", "per cut"], ["calc.per_piece"], "cuts × ₹/cut (₹5–25)", "follows_principal", True, rate=18),
    S("edge_banding", "Edge banding (PVC/ABS) per running metre", "base_value", "Edge band tape sold per metre/roll or applied per rmt.",
      A(["edge band", "edge tape", "beading", "lipping"], hi_latn=["patti", "edge patti"]), ["edge band", "edge tape", "lipping"], ["calc.per_length"], "rmt × rate", "own_rate", True, rate=18, hsn="3916/3921"),
    S("lamination_pressing", "Lamination / pressing charges", "charge", "Hot/cold press of laminate onto board, per sheet.",
      A(["pressing", "lamination charges", "press"], hi_latn=["press"]), ["pressing", "lamination charges"], ["calc.per_unit"], "sheets × rate", "follows_principal", True, rate=18),
    S("glass_cutting", "Glass cutting charges", "charge", "Per cut or per piece; often waived when sheet bought.",
      A(["cutting", "glass cutting"], hi_latn=["katai", "kaanch katai"]), ["cutting"], ["calc.per_piece"], "pieces × rate", "follows_principal", True, rate=18),
    S("glass_toughening", "Toughening charges per sq ft", "charge", "Toughening (tempering) by plant; charged per sq ft of chargeable area, often with higher rounding step and minimum area.",
      A(["toughening", "tempered", "toughened charges"], hi_latn=["toughened"]), ["toughening", "tempered", "toughened"], ["calc.per_area", "calc.minimum_charge"],
      "chargeable_sqft × rate (₹60–150) with min area per piece", "follows_principal", True, rate=18, hsn="7007"),
    S("glass_edge_polish", "Edge polishing / bevelling per running ft", "charge", "Flat polish, pencil polish, bevel on edges.",
      A(["edge polish", "bevelling", "pencil polish", "flat polish"], hi_latn=["kinara polish", "bevel"]), ["edge polish", "bevel", "pencil polish"], ["calc.per_length"],
      "perimeter_rft × rate", "follows_principal", True, rate=18),
    S("glass_holes_cutouts", "Holes / cut-outs / notches", "charge", "Drilled holes for patch fittings, cut-outs for locks/hinges per piece.",
      A(["holes", "cut out", "notch", "drilling"], hi_latn=["ched", "chhed"]), ["holes", "cut out", "notch"], ["calc.per_piece"], "holes × rate", "follows_principal", True, rate=18),
    S("glass_frosting", "Frosting / sandblasting / etching", "charge", "Frosted or designer sandblast per sq ft.",
      A(["frosting", "sandblast", "etching", "design"], hi_latn=["frosted", "dhundla"]), ["frosting", "sandblast", "etching"], ["calc.per_area"], "sqft × rate", "follows_principal", True, rate=18),
    S("chargeable_area_rounding", "Chargeable-area rounding (glass / stone)", "adjustment", "Difference between measured area and chargeable area after rounding each side up to the shop's step.",
      A(["chargeable size", "rounding", "billing size"]), ["chargeable", "billing size"], ["calc.formula"], "(ceil_step(W) × ceil_step(H) − W × H)/144 × rate", "follows_principal", True, rate=18,
      edge=["Toughening plants round to 3-inch multiples (verify per plant); shops to next even inch."]),
    S("minimum_area_charge", "Minimum chargeable area per piece", "charge", "Small pieces billed at a minimum area (e.g. 1–3 sq ft).",
      A(["minimum", "min charge", "min sqft"]), ["minimum", "min sqft"], ["calc.minimum_charge"], "max(chargeable_sqft, min_sqft) × rate", "follows_principal", True, rate=18),
    S("crate_packing", "Wooden crate / packing for glass, sanitaryware", "charge", "Crating for transport of large glass or fragile items.",
      A(["crate", "packing", "wooden box"], hi_latn=["peti", "packing"]), ["crate", "packing"], ["calc.per_piece", "calc.flat"], "pieces × rate", "follows_principal", True, rate=18),
    S("electrician_installation", "Electrician / fitter installation per point", "charge", "Installation of wiring, switch points, fans, lights, DB per point or per fitting.",
      A(["installation", "fitting", "per point", "wiring charges"], hi_latn=["fitting", "point charges", "majdoori"], ta_latn=["fitting kooli"]), ["installation", "per point", "fitting charges"], ["calc.per_unit"],
      "points × rate (₹150–600/point)", "own_rate", True, rate=18, hsn="9954",
      tnotes="With supply → composite (principal = goods) if incidental; on building wiring with material → works contract 18%."),
    S("plumbing_fitting", "Plumber fitting charges per point", "charge", "Fixing taps, WC, basin, concealed bodies per point/fixture.",
      A(["plumbing", "fitting", "per point"], hi_latn=["plumber majduri", "fitting"]), ["plumbing", "fitting", "per point"], ["calc.per_unit"], "points × rate", "own_rate", True, rate=18, hsn="9954"),
    S("pipe_threading", "Pipe threading / cutting charges", "charge", "GI pipe threading per end/joint; cutting per cut.",
      A(["threading", "chudi", "cutting"], hi_latn=["chudi", "thread"], mr_latn=["aate"]), ["threading", "chudi"], ["calc.per_piece"], "ends × rate", "follows_principal", True, rate=18),
    S("key_duplication", "Key cutting / duplicate keys", "charge", "Per key duplication at hardware shops.",
      A(["key cutting", "duplicate key"], hi_latn=["chaabi banwai"]), ["key cutting", "duplicate key"], ["calc.per_piece"], "keys × rate", "own_rate", True, rate=18, hsn="9987", scales=["scale.nano", "scale.micro"]),
    S("loose_weight_sale", "Loose items by weight (nails, wire, chain)", "base_value", "Nails/binding wire/chain/rope sold per kg on a counter scale.",
      A(["per kg", "loose", "kg rate"], hi_latn=["kilo ke bhav", "khula"], mr_latn=["kilo"]), ["per kg", "kg"], ["calc.per_weight"], "kg × rate", "follows_principal", True, rate=18, hsn="7317"),
    S("mixed_unit_counting", "Dozen / gross / pair counting", "base_value", "Screws by gross (144) or box, hinges by pair, handles by set — unit conversions on one bill.",
      A(["dozen", "gross", "pair", "set"], hi_latn=["darjan", "gurus", "jodi"], mr_latn=["dajhan", "jodi"], gu_latn=["dajan", "jod"]), ["doz", "gross", "pair", "set"], ["calc.per_unit"],
      "units × rate_per_unit (dozen = 12, gross = 144)", "follows_principal", True, rate=18),
    S("return_restocking", "Goods return / restocking deduction", "deduction", "Deduction (5–15%) when unused material is returned; tinted paint usually non-returnable.",
      A(["return", "restocking", "wapsi kat"], hi_latn=["wapsi", "maal wapas"], mr_latn=["parat"]), ["return", "restocking", "wapsi"], ["calc.percent_of_line"],
      "returned_value × deduction_pct", "follows_principal", True, rate=18, tnotes="Credit note for net returned value with GST."),
    S("cutting_wastage_allowance", "Wastage allowance in estimate (tiles/ply)", "informational", "Estimator adds 5–10% wastage to quantity on quotations.",
      A(["wastage", "extra for cutting"], hi_latn=["wastage", "barbaadi"]), ["wastage"], ["calc.percent_of_base"], "required_qty × (1 + wastage_pct/100)", "not_applicable", False),
    S("display_sample_deposit", "Sample / display / shade card deposit", "deposit", "Refundable deposit for tile samples, shade fans, display boards to contractors/dealers.",
      A(["sample deposit", "display deposit"]), ["sample deposit", "display"], ["calc.flat"], "flat refundable amount", "not_applicable", False,
      tnotes="Refundable deposit is not consideration until forfeited."),
    S("tempo_bhada", "Tempo / delivery bhada", "charge", "Local delivery by tempo/rickshaw from shop to site.",
      A(["delivery", "transport", "tempo", "bhada", "cartage"], hi=["भाड़ा"], hi_latn=["bhada", "tempo bhada", "gaadi bhada", "rickshaw bhada"], mr_latn=["bhade", "tempo bhade"], gu_latn=["bhadu"], ta_latn=["vandi vaadagai"], te_latn=["kiraya"], kn_latn=["baadige"], bn_latn=["gari bhara"]),
      ["bhada", "tempo", "delivery", "transport", "cartage"], ["calc.flat", "calc.per_trip"], "per trip (₹150–1,500 by distance)", "follows_principal", True, rate=18,
      tnotes="Supplier delivering own goods → composite supply, taxed with goods (18%)."),
    S("hamali_utrai_floor", "Unloading & carrying to floor (floor-wise hamali)", "charge", "Labour to unload and carry tiles/ply/sanitary up floors; per box/sheet per floor where no lift.",
      A(["hamali", "utrai", "floor charges", "lifting"], hi_latn=["utrai", "chadhai", "manzil chadhai"], mr_latn=["hamali", "utrai", "majla"], ta_latn=["kooli"]), ["hamali", "utrai", "floor"], ["calc.per_unit"],
      "units × floors × rate", "follows_principal", True, rate=18, states="all"),
    S("composition_no_tax", "Composition dealer bill (no GST collected)", "informational", "Composition hardware shop issues bill of supply; 1% tax paid by seller from own pocket, not shown as GST.",
      A(["composition", "bill of supply", "not eligible to collect tax"]), ["composition taxable person", "bill of supply"], ["calc.manual"], "no tax line; seller pays 1% on turnover", "not_applicable", False, conf="statutory",
      scales=["scale.nano", "scale.micro"]),
    S("tds_194r_memo", "TDS on business perquisite to painters/contractors (194R → sec 393)", "tax_withholding", "Brand/dealer deducts 10% when gifts/trips/points to a painter or retailer exceed ₹20,000 in a year.",
      A(["194R", "TDS on gifts", "perquisite TDS"]), ["194r", "tds on gift"], ["calc.percent_of_base"], "benefit_value × 10% (if > ₹20,000 per year)", "outside_scope", False, rate=10, conf="verify",
      tnotes="it_1961: 194R; it_2025: sec 393 (verify sl. no.)."),
    S("tds_194c_memo", "TDS on contractor labour (194C → sec 393) memo", "tax_withholding", "Business customer deducts 1% (individual/HUF) / 2% (others) on painter/tiling contractor bills above thresholds.",
      A(["TDS", "194C"]), ["tds", "194c"], ["calc.percent_of_base"], "labour_bill × 1% or 2% (single > ₹30,000 or aggregate > ₹1 L)", "outside_scope", False, rate=1, conf="statutory",
      tnotes="it_1961: 194C; it_2025: sec 393 (verify sl. no.)."),
]

uses_universal = ["chg.base_price", "chg.mrp", "chg.trade_discount", "chg.cash_discount", "chg.quantity_discount", "chg.scheme_discount", "chg.special_discount", "chg.festive_offer_discount",
                  "chg.loyalty_redemption", "chg.free_goods", "chg.rate_difference", "chg.turnover_discount", "chg.freight_outward", "chg.packing_forwarding", "chg.loading", "chg.unloading",
                  "chg.hamali_labour", "chg.delivery_charge", "chg.installation", "chg.insurance_transit", "chg.damage_deduction", "chg.card_surcharge", "chg.late_payment_interest",
                  "chg.round_off", "chg.advance_adjusted", "chg.previous_balance", "chg.credit_note_adjusted", "chg.tax_inclusive_adjustment", "chg.cgst", "chg.sgst", "chg.igst",
                  "chg.tds_income_tax", "chg.extended_warranty", "chg.carry_bag"]

computation_order = [
    step(1, "Quantity normalisation", "tiles: sqft = boxes × sqft_per_box; ply: sqft = sheets × 32 (8×4); glass: chargeable_sqft = ceil_step(W)×ceil_step(H)/144 per piece, max(min_area); wire: coils × 90 m; dozen/gross → pieces", "qty"),
    step(2, "Net rate from list", "net_rate = list × (1 − d1/100) × (1 − d2/100)  (or shop rate for loose items)", "net_rate"),
    step(3, "Line amount", "line = qty × net_rate (+ tinting per L, cutting/processing lines)", "line_amount"),
    step(4, "Inclusive-price back-calculation", "if price_inclusive: taxable_line = line / (1 + gst_rate/100); else taxable_line = line", "taxable_line"),
    step(5, "Services & delivery", "+ labour/installation lines, tempo bhada, hamali, crate packing (taxable at 18%)", "subtotal"),
    step(6, "Invoice-level discount", "taxable_value = subtotal − invoice-level discounts (cash/special on invoice)", "taxable_value"),
    step(7, "GST", "intra: CGST 9 + SGST 9; inter: IGST 18 (5% for stone blocks etc. if present); composition: none on bill", "gst"),
    step(8, "Round off", "invoice_total = round(taxable_value + gst)", "invoice_total"),
    step(9, "Post-sale", "QPS/slab/rate-difference/return credit notes; painter loyalty off-invoice", "cn"),
]

documents = [
    doc("doc.tax_invoice", "registered regular dealer sales"),
    doc("doc.bill_of_supply", "composition dealer sales (legend mandatory)", False),
    doc("doc.cash_memo", "small retail cash sales (B2C)", False),
    doc("doc.estimate_kacha_bill", "village shop chitthi / pre-billing estimate / painter's material list", False),
    doc("doc.quotation", "showroom/project quotation with list & discount", False),
    doc("doc.delivery_challan", "goods sent on approval / to site before billing / tinted paint batches", False),
    doc("doc.e_way_bill", "consignment > ₹50,000 inter-state (intra-state per state limit)", False),
    doc("doc.e_invoice_irn", "AATO > ₹5 cr (distributors, tile/ply manufacturers)", False),
    doc("doc.credit_note", "returns, breakage, QPS/slab schemes, price protection", False),
    doc("doc.debit_note", "short-billing, rate revisions", False),
    doc("doc.ledger_khata", "contractor/mistri udhaar account", False),
    doc("doc.statement_of_account", "monthly to contractors and sub-dealers", False),
    doc("doc.warranty_card", "CP fittings, sanitaryware, wires, fans, water heaters", False),
    doc("doc.lorry_receipt", "factory dispatches (Morbi tiles, Yamunanagar ply)", False),
    doc("doc.service_invoice", "labour-only painting/tiling/electrical contracts", False),
    doc("doc.measurement_book", "painting/tiling contracts billed by measured sq ft", False),
]

taxes = [
    tax("tax.gst.cgst", "intra-state", "9% (most items)"),
    tax("tax.gst.sgst", "intra-state", "9%"),
    tax("tax.gst.igst", "inter-state (factory → state dealer)", "18%"),
    tax("tax.it.tds", "contractor labour (194C → 393); business perquisites to painters (194R → 393); purchases > ₹50 L (194Q → 393)", "rates per SCHEMA §8"),
    tax("tax.gst.compensation_cess", "never on these goods; legacy detection only", "abolished 1 Feb 2026"),
    tax("tax.customs.anti_dumping", "imported tiles/glass/fittings from specified countries", "verify current"),
]

compliance = [
    comp(V, "legal_metrology_mrp", "Legal Metrology (Packaged Commodities) — MRP, net quantity on packs", "pre-packed paints, adhesives, fittings, wires",
         "Selling above MRP is an offence; MRP inclusive of all taxes; discounts below MRP allowed."),
    comp(V, "bis_qco", "BIS Quality Control Orders", "notified products — e.g. plywood/board (IS 303, IS 710, IS 1659), sanitaryware & CP fittings, PVC pipes, wires & cables, switches, MCBs, LED, glass (verify list)",
         "Selling non-BIS notified products is prohibited; IS mark & CM/L on product/invoice.", "verify"),
    comp(V, "composition_legend", "Composition bill of supply legend", "composition hardware shops", "'composition taxable person, not eligible to collect tax on supplies'; no inter-state outward supply; 1% on turnover."),
    comp(V, "voc_paints", "Lead content in paints (Household & Decorative Paints Rules)", "manufacture/sale of decorative paints", "Lead limit 90 ppm and labelling (verify current rule).", "verify"),
    comp(V, "forest_transit_ply", "Timber transit / legality for plywood logs", "ply manufacturers buying logs", "State forest transit pass for logs; imported timber phytosanitary.", "verify"),
    comp(V, "eway_tiles", "E-way bill for heavy, low-value-per-kg loads", "tile/ply trucks", "Tiles trucks routinely > ₹50,000 → EWB with vehicle; distance-based validity."),
    comp(V, "hsn_digits", "HSN digits on invoice", "all", "4-digit HSN if AATO ≤ ₹5 cr, 6-digit above; B2C optional for small taxpayers (verify)."),
]

scale_variations = {
    "scale.nano": "Village hardware/paint shop: handwritten chitthi with item, qty, rate, total; mixed units (kg nails, pair hinges, length pipe); 'kam' rounding; udhaar in khata; unregistered or composition; brand MRP less a flat few %.",
    "scale.micro": "Town hardware-cum-paint shop: Vyapar/Tally invoices, tinting machine on loan from brand, list-less-discount for branded items, cash memo B2C, tax invoice to contractors; painter coupons; often composition until ₹1.5 cr.",
    "scale.small": "Authorised paint/sanitary/tile dealer: GST invoice with LP, disc %, net, HSN; QPS credit notes from brand; delivery tempo; quotation with BOQ; e-way bill for bulk; 194Q not usually triggered.",
    "scale.medium": "Distributor / large showroom / tile manufacturer (Morbi) / ply factory (Yamunanagar): ERP, e-invoice, ex-factory truckload billing per box/sq ft, scheme and slab CNs, dealer credit limits, transport to-pay vs paid.",
    "scale.large": "Brand regional depots & multi-city showroom chains: depot-to-dealer invoices with price list version, cash discount for early payment, schemes on DMS portal, painter/plumber loyalty programmes, project (builder) pricing.",
    "scale.enterprise_listed": "Listed paint/ply/tile/sanitary/electrical majors: DMS with dealer billing, tinting system integration (shade code to SKU), digital loyalty & 194R compliance, channel finance, retail franchise stores, B2B project contracts with installation services."
}

role_variations = {
    "role.manufacturer": "Bills distributor/dealer at dealer price (list less channel discount) or per box/sqft ex-factory; schemes by CN; e-invoice; depot transfers.",
    "role.distributor": "Buys from brand depot, bills sub-dealers/retailers; passes schemes; carries tinting machines for retailers.",
    "role.dealer": "Showroom/shop: list less discount to end users and contractors; contractor credit; installation coordination.",
    "role.sub_dealer": "Buys from dealer at dealer + margin; village/town retail; often composition.",
    "role.retailer": "Counter sales per piece/kg/litre; cash memo/kacha; tinting on demand.",
    "role.trader_stockist": "Retail + dealer combo: two price levels (dealer net for mistris/sub-dealers, list less smaller discount for walk-ins) on same software.",
    "role.contractor": "Painting/tiling/plumbing/electrical contractor: per sq ft/per point labour; material either customer-supplied or included (works contract 18%).",
    "role.service_provider": "Installer/applicator (painter, mistri, carpenter) — usually unregistered individual; labour per sqft or daily wage (dihadi)."
}

state_variations = [
    stv("state.MH", "Pune/Mumbai 'list price less discount' culture for sanitary, CP, electricals, pipes (LP less 30+5); Masjid Bunder & Lohar Chawl wholesale; mathadi hamali in Mumbai/Pune markets; Marathi 'sut' for discount.", ["LP less", "sut", "mathadi", "hamali"]),
    stv("state.GJ", "Morbi — national ceramic/vitrified tile and sanitaryware hub: ex-factory truckload billing per box/sq ft, 'Morbi rate', grades PRE/STD/COM; Rajkot/Jamnagar brass & CP parts; Gandhidham/Kandla ply & timber.", ["Morbi rate", "vatav"]),
    stv("state.RJ", "Kishangarh/Makrana marble, Udaipur/Rajsamand; per sq ft on measured slab, 'gang-saw' cutting & polishing; Jalore/Barmer granite.", ["ghisai", "slab", "gang saw"]),
    stv("state.HR", "Yamunanagar — largest plywood/veneer cluster: per sq ft by mm ex-factory, poplar/eucalyptus core; Bahadurgarh footwear not relevant.", ["poplar", "core", "face"]),
    stv("state.KL", "Perumbavoor plywood cluster; Kerala headload-worker union charges for unloading tiles/ply; Malayalam 'kooli'.", ["chumattu kooli", "kooli"], "verify"),
    stv("state.DL", "Chawri Bazar (sanitary/hardware), Bhagirath Palace (electricals), Kirti Nagar (ply/furniture); MRP less discount with GST-inclusive net quotes.", ["net rate", "kam"]),
    stv("state.PB", "Jalandhar — CP fittings, pipe fittings, sanitary; Ludhiana hand tools, fasteners; 'gurus' (gross) counting.", ["gurus"]),
    stv("state.UP", "Aligarh locks & hardware; Khurja ceramics; Lucknow/Kanpur hardware markets; Hindi 'kam', 'chhoot', 'darjan'.", ["darjan", "chhoot"]),
    stv("state.KA", "Bengaluru tile laying labour per sq ft; granite from Chamarajanagar; Kannada 'riyayiti' (discount), 'baadige' (rent/transport).", ["baadige"]),
    stv("state.TN", "Chennai glass & ply markets (Broadway/Parrys); granite Krishnagiri/Hosur; Tamil 'thallupadi' (discount), 'kooli' (labour).", ["thallupadi", "kooli"]),
    stv("state.AP", "Granite (Ongole/Prakasam black galaxy); Telugu 'kooli', 'kiraya'.", ["kiraya"]),
    stv("state.TS", "Hyderabad Ranigunj hardware & Begum Bazar; glass shops round chargeable size to next even inch.", []),
    stv("state.WB", "Kolkata Ezra Street (electricals), Canning St hardware; Bengali 'chhar' (discount), 'gari bhara'.", ["chhar", "gari bhara"]),
    stv("state.MP", "Indore Siyaganj hardware market; per kg nails/wire; Hindi trade terms.", []),
    stv("state.BR", "Village shops with kacha bills; composition common; 'udhaar khata' for masons.", ["udhaar"]),
    stv("state.GA", "Goa — Konkani/Marathi terms; tourism-driven renovation; high share of imported tiles/fittings.", []),
    stv("state.AS", "Guwahati Fancy Bazar hardware; inbound from Morbi/Delhi with long transit — breakage claims frequent.", []),
    stv("state.JK", "Winter slack; plywood/glass sourced from Punjab; double-glazing (DGU) demand.", []),
]

regional_terms = [
    term("LP", "en", "chg." + V + ".list_price"), term("less", "en", C("discount_off_list")), term("kam", "hi_latn", C("discount_off_list")),
    term("chhoot", "hi_latn", C("discount_off_list")), term("sut", "mr_latn", C("discount_off_list")), term("vatav", "gu_latn", C("discount_off_list")),
    term("kasar", "gu_latn", C("discount_off_list")), term("thallupadi", "ta_latn", C("discount_off_list")), term("chhar", "bn_latn", C("discount_off_list")),
    term("rang milai", "hi_latn", C("tinting_charges")), term("majdoori", "hi_latn", C("painting_labour")), term("putai", "hi_latn", C("painting_labour")),
    term("tootfoot", "hi_latn", C("tile_breakage")), term("tile lagai", "hi_latn", C("tile_laying_labour")), term("ghisai", "hi_latn", C("stone_polishing")),
    term("katai", "hi_latn", C("ply_cutting")), term("chudi", "hi_latn", C("pipe_threading")), term("chaabi", "hi_latn", C("key_duplication")),
    term("darjan", "hi_latn", C("mixed_unit_counting")), term("gurus", "hi_latn", C("mixed_unit_counting")), term("jodi", "hi_latn", C("mixed_unit_counting")),
    term("bhada", "hi_latn", C("tempo_bhada")), term("tempo bhade", "mr_latn", C("tempo_bhada")), term("baadige", "kn_latn", C("tempo_bhada")),
    term("utrai", "hi_latn", C("hamali_utrai_floor")), term("hamali", "mr_latn", C("hamali_utrai_floor")), term("paad", "hi_latn", C("scaffolding")),
    term("dabba", "hi_latn", F("boxes")), term("balti", "hi_latn", F("pack_size")), term("takhta", "hi_latn", F("sheets")), term("fut", "hi_latn", F("area_sqft")),
    term("mistri", "hi_latn", F("contractor_name")), term("udhaar", "hi_latn", F("payment_terms")),
]

detection_signals = {
    "strong": ["LP / list price + less %", "30+5 discount", "tinting / shade code", "sqft per box + boxes", "8x4 sheets + mm + BWP/MR", "toughened glass chargeable sqft", "90 m coil sq mm", "CPVC SDR", "painter code / loyalty", "batch/shade no. on tiles"],
    "medium": ["emulsion/enamel/putty 20 L/40 kg", "EWC/basin/diverter/concealed", "PVC Class 3 / 6 kgf", "edge band rmt", "laying labour per sqft", "per point installation"],
    "weak": ["pcs", "nos", "box", "sqft", "ltr", "discount"],
    "hsn_prefixes": ["3208", "3209", "3210", "3214", "3506", "6907", "6910", "6802", "4412", "4410", "4411", "4408", "7005", "7007", "7009", "8481", "8544", "8536", "3917", "7317", "7318", "8302", "8301", "8205", "3922"],
    "units": ["unit.piece", "unit.box", "unit.sq_foot", "unit.sq_metre", "unit.sheet", "unit.litre", "unit.kilogram", "unit.coil", "unit.running_foot", "unit.running_metre", "unit.dozen", "unit.gross", "unit.pair", "unit.set", "unit.tin_dabba", "unit.bag"],
    "negative": ["TMT per MT with dia", "cement bags 50 kg OPC/PPC", "sand per brass", "making charges/HUID", "RA bill cumulative quantities"],
}

validation_rules = [
    rule(V, "compound_discount", "net_rate = list × (1 − d1/100) × (1 − d2/100) (±₹0.05 per unit); effective % = 1 − (1−d1)(1−d2), so '30+5' = 33.5%", "error", "₹0.05"),
    rule(V, "tile_box_sqft", "sqft_per_box = pieces_per_box × L_mm × W_mm / 92,903.04 (±0.5%); e.g. 600×600×4 = 1.44 m² = 15.50 sqft; 600×1200×2 = 15.50; 800×1600×2 = 27.56", "warn", "0.5%"),
    rule(V, "tile_amount", "if rate per sqft: amount = boxes × sqft_per_box × rate (±₹1); if per box: boxes × box_rate", "error", "₹1"),
    rule(V, "ply_area", "sheet area: 8×4 = 32 sqft, 7×4 = 28, 8×3 = 24, 7×3 = 21, 6×3 = 18; amount = sheets × area × rate_per_sqft (±₹1)", "error", "₹1"),
    rule(V, "glass_chargeable", "chargeable_sqft per piece = ceil_step(W_in) × ceil_step(H_in) / 144, ≥ min area; billed sqft ≥ actual sqft", "warn"),
    rule(V, "wire_coil", "wire qty in metres = coils × 90 (or 45/180); MRP per coil", "info"),
    rule(V, "inclusive_backcalc", "if prices GST-inclusive: taxable = round(total_incl / 1.18, 2) and taxable + gst = total_incl (±₹0.02)", "error", "₹0.02"),
    rule(V, "price_vs_mrp", "Retail selling price per unit must not exceed MRP (Legal Metrology)", "error"),
    rule(V, "composition_no_gst", "If seller is composition: no CGST/SGST lines; 'bill of supply' + legend present; no IGST/inter-state", "error"),
    rule(V, "gst_rate", "Hardware/paints/sanitary/tiles/ply/glass/electricals at 18%; 28% (paints/cement-era) or 12% on a bill dated ≥ 22 Sep 2025 → error", "error"),
    rule(V, "dozen_gross", "dozen = 12, gross = 144 pieces, pair = 2 when converting qty", "info"),
    rule(V, "pipe_length", "PVC/CPVC lengths: 3 m or 6 m (CPVC 3 m typical); qty_m = lengths × length_m", "info"),
]

# ---------------- examples ----------------
ex = []
# 1 Nano Bihar kacha
l = [("Keel (wire nails 2\")", "kg", 2, 90), ("Kabza (hinges 4\")", "pair", 3, 45), ("PVC pipe 1\" (6 m)", "length", 3, 180),
     ("Fevicol 1 kg", "pc", 1, 420), ("Brush 2\"", "pc", 2, 40)]
lines1 = [{"item": a, "uom": u, "qty": q, "rate": r, "amount": q * r} for a, u, q, r in l]
t1 = sum(x["amount"] for x in lines1)
ex.append({"title": "Village hardware shop kacha chitthi, Muzaffarpur (unregistered, udhaar)", "scale": "scale.nano", "state": "state.BR", "document": "doc.estimate_kacha_bill",
           "header": {"seller": "Maa Durga Hardware (unregistered)", "buyer": "Ramesh mistri (khata no. 41)", "date": "2026-12-11", "payment": "udhaar — added to khata"},
           "lines": lines1, "totals": {"total": t1, "kam_rounding": -5, "payable": t1 - 5, "previous_baaki": 2350, "khata_balance": t1 - 5 + 2350},
           "notes": "No GST (unregistered, turnover below ₹40 L goods threshold — Bihar is not a special-category state). Mixed units: kg, pair, length, piece. 'Kam' ₹5 rounding is a discount."})

# 2 Pune sanitary showroom inclusive
items2 = [("Wall-hung EWC (rimless)", "6910", 1, 18900, 30, 5), ("Concealed cistern frame", "3922", 1, 14250, 30, 5),
          ("Thermostatic diverter (trim + body)", "8481", 1, 8450, 35, 0), ("Single-lever basin mixer", "8481", 1, 6200, 35, 0)]
lines2 = []
for nm, h, q, lp, d1, d2 in items2:
    net = r2(lp * (1 - d1 / 100) * (1 - d2 / 100))
    lines2.append({"item": nm, "hsn": h, "qty": q, "list_price_mrp": lp, "disc_1_pct": d1, "disc_2_pct": d2, "net_incl_gst": r2(net * q)})
lines2.append({"item": "Delivery to site (Baner)", "hsn": "", "qty": 1, "net_incl_gst": 300.0})
incl2 = r2(sum(x["net_incl_gst"] for x in lines2))
tv2 = r2(incl2 / 1.18)
gst2 = r2(incl2 - tv2)
c2 = r2(gst2 / 2); s2 = r2(gst2 - c2)
rt2 = round(incl2)
ex.append({"title": "Sanitary & CP showroom invoice, Pune — list price less 30+5 / 35%, net GST-inclusive", "scale": "scale.small", "state": "state.MH", "document": "doc.tax_invoice",
           "header": {"seller": "Aqua Bath Studio, Baner (GSTIN 27…)", "buyer": "Mrs. K. Joshi (B2C, Pune)", "invoice_no": "ABS/2627/0712", "date": "2026-12-13", "price_inclusive_flag": True, "price_list_ref": "Brand PL w.e.f. 1-Jul-2026"},
           "lines": lines2,
           "totals": {"total_inclusive": incl2, "taxable_value_backcalc": tv2, "cgst_9": c2, "sgst_9": s2, "round_off": r2(rt2 - incl2), "invoice_total": rt2,
                      "effective_discount_30_plus_5": "33.5%"},
           "notes": "EWC: 18,900 × 0.70 × 0.95 = 12,568.50. Showroom quotes GST-inclusive nets; invoice back-calculates taxable ÷1.18 on the total (line-wise back-calc may differ by paise). Delivery by seller is part of composite supply → 18%."})

# 3 Morbi -> Rajasthan tiles
sqft_box = round(4 * 600 * 600 / 92903.04, 2)
p_boxes, s_boxes = 800, 200
p_rate, s_rate = 27.50, 24.00
p_val = r2(p_boxes * sqft_box * p_rate)
s_val = r2(s_boxes * sqft_box * s_rate)
scheme = r2(p_boxes * sqft_box * 1.0)
tv3 = r2(p_val + s_val - scheme)
ig3 = gst_split(tv3, 18, inter=True)["igst"]
inv3 = round(tv3 + ig3)
ex.append({"title": "Morbi vitrified tile manufacturer → Jaipur dealer, ex-factory truckload, IGST + e-invoice", "scale": "scale.medium", "state": "state.GJ", "document": "doc.tax_invoice",
           "header": {"seller": "Sunrise Vitrified LLP, Morbi (GSTIN 24…)", "buyer": "Shree Tiles & Sanitary, Jaipur (GSTIN 08…)", "place_of_supply": "08-Rajasthan", "price_basis": "ex-factory, freight to-pay by buyer",
                      "vehicle_no": "GJ36T7781", "eway_bill_no": "2412 7781 0034", "irn": "64-char IRN + QR", "lr_no": "MRB/8812"},
           "lines": [
               {"item": "GVT 600×600 mm Premium, design 'Statuario Gold', batch B-2611 shade 3", "hsn": "6907", "pieces_per_box": 4, "sqft_per_box": sqft_box, "boxes": p_boxes, "sqft": r2(p_boxes * sqft_box), "rate_per_sqft": p_rate, "amount": p_val},
               {"item": "GVT 600×600 mm Standard, same design, batch B-2611", "hsn": "6907", "pieces_per_box": 4, "sqft_per_box": sqft_box, "boxes": s_boxes, "sqft": r2(s_boxes * sqft_box), "rate_per_sqft": s_rate, "amount": s_val},
               {"item": "Less: Dec scheme ₹1/sqft on Premium", "amount": -scheme}],
           "totals": {"taxable_value": tv3, "igst_18": ig3, "round_off": r2(inv3 - tv3 - ig3), "invoice_total": inv3},
           "notes": "600×600 × 4 = 1.44 m² = 15.50 sqft per box. Freight to-pay is paid by the dealer to the transporter (GTA 5% RCM or forward), so not on this invoice. On-invoice scheme reduces taxable value."})

# 4 Bengaluru paint dealer to contractor
pl = []
def pline(nm, h, q, lp, d, extra=None):
    net = r2(lp * (1 - d / 100))
    d_ = {"item": nm, "hsn": h, "qty": q, "list_price": lp, "disc_pct": d, "net_rate": net, "amount": r2(net * q)}
    if extra: d_.update(extra)
    return d_
pl.append(pline("Interior emulsion, pastel base, 20 L — shade 'Ivory Mist'", "3209", 2, 7850, 22, {"shade_name_code": "8291"}))
pl.append({"item": "Tinting (machine colour) 40 L", "hsn": "3209", "qty": 40, "rate_per_L": 18, "amount": 720.0})
pl.append(pline("Wall putty 40 kg", "3214", 5, 950, 10))
pl.append(pline("Interior primer (water-based) 20 L", "3209", 1, 3200, 20))
tv4 = r2(sum(x["amount"] for x in pl))
g4 = gst_split(tv4, 18)
inv4 = round(tv4 + g4["cgst"] + g4["sgst"])
ex.append({"title": "Paint dealer invoice to painting contractor with tinting line, Bengaluru", "scale": "scale.small", "state": "state.KA", "document": "doc.tax_invoice",
           "header": {"seller": "Colour World Paints, Jayanagar (GSTIN 29…)", "buyer": "Manju Painting Works (GSTIN 29…)", "loyalty_id": "painter code PW-55102 (points credited by brand app, off-invoice)", "date": "2026-12-09", "payment_terms": "15 days; 2% CD within 7 days"},
           "lines": pl,
           "totals": {"taxable_value": tv4, "cgst_9": g4["cgst"], "sgst_9": g4["sgst"], "round_off": r2(inv4 - tv4 - g4["cgst"] - g4["sgst"]), "invoice_total": inv4,
                      "cash_discount_if_paid_in_7_days": "2% via credit note (GST reduction only if terms pre-agreed and linked — sec 15(3))"},
           "notes": "Tinting is part of the composite supply of tinted paint (18%). Painter loyalty points are paid by the brand; if a painter's yearly benefit exceeds ₹20,000, brand deducts TDS 194R (→ sec 393, verify)."})

# 5 Chennai plywood
pl5 = [{"item": "Plywood BWP (IS 710) 18 mm 8×4", "hsn": "4412", "sheets": 6, "sqft": 6 * 32, "rate_per_sqft": 135, "amount": 6 * 32 * 135.0},
       {"item": "Plywood MR (IS 303) 12 mm 8×4", "hsn": "4412", "sheets": 4, "sqft": 4 * 32, "rate_per_sqft": 68, "amount": 4 * 32 * 68.0},
       {"item": "Decorative laminate 1 mm 8×4 suede", "hsn": "4823", "sheets": 6, "rate_per_sheet": 1450, "amount": 6 * 1450.0},
       {"item": "PVC edge band 22×0.8 mm", "hsn": "3916", "rmt": 50, "rate": 12, "amount": 600.0},
       {"item": "Panel cutting", "cuts": 20, "rate": 10, "amount": 200.0},
       {"item": "Transport (tempo) to Velachery", "amount": 500.0}]
tv5 = r2(sum(x["amount"] for x in pl5))
g5 = gst_split(tv5, 18)
inv5 = round(tv5 + g5["cgst"] + g5["sgst"])
ex.append({"title": "Plywood & laminate shop invoice to interior carpenter, Chennai", "scale": "scale.micro", "state": "state.TN", "document": "doc.tax_invoice",
           "header": {"seller": "Sri Murugan Plywoods, Broadway (GSTIN 33…)", "buyer": "Kumar Interiors (GSTIN 33…)", "date": "2026-12-15"},
           "lines": pl5, "totals": {"taxable_value": tv5, "cgst_9": g5["cgst"], "sgst_9": g5["sgst"], "round_off": r2(inv5 - tv5 - g5["cgst"] - g5["sgst"]), "invoice_total": inv5},
           "notes": "8×4 = 32 sqft per sheet. Laminate HSN shown as 4823 (classification debated — verify); 18% either way. Cutting and transport are part of composite supply."})

# 6 Hyderabad toughened glass
import math
W, H = 34.25, 72.5
def ceil_even(x): return math.ceil(x / 2) * 2
cw, ch = ceil_even(W), ceil_even(H)
sqft_each = r2(cw * ch / 144)
pcs = 3
glass_amt = r2(sqft_each * pcs * 230)
perim_ft = math.ceil(2 * (W + H) / 12)
edge_amt = r2(perim_ft * pcs * 18)
holes_amt = 4 * pcs * 60
tv6 = r2(glass_amt + edge_amt + holes_amt)
g6 = gst_split(tv6, 18)
inv6 = round(tv6 + g6["cgst"] + g6["sgst"])
ex.append({"title": "Glass shop — 12 mm toughened shower panels with chargeable-size rounding, Hyderabad", "scale": "scale.micro", "state": "state.TS", "document": "doc.tax_invoice",
           "header": {"seller": "Deccan Glass House, Ranigunj (GSTIN 36…)", "buyer": "A. Reddy (B2C)", "date": "2026-12-12"},
           "lines": [{"item": "12 mm clear toughened glass", "hsn": "7007", "pieces": pcs, "actual_size_in": f"{W} × {H}", "chargeable_size_in": f"{cw} × {ch}", "sqft_each": sqft_each, "sqft_total": r2(sqft_each * pcs), "rate_per_sqft": 230, "amount": glass_amt},
                     {"item": "Edge polishing (flat)", "rft_each_rounded": perim_ft, "rft_total": perim_ft * pcs, "rate_per_rft": 18, "amount": edge_amt},
                     {"item": "Holes for patch fittings", "holes": 4 * pcs, "rate": 60, "amount": float(holes_amt)}],
           "totals": {"taxable_value": tv6, "cgst_9": g6["cgst"], "sgst_9": g6["sgst"], "round_off": r2(inv6 - tv6 - g6["cgst"] - g6["sgst"]), "invoice_total": inv6},
           "notes": f"Each side rounded up to next even inch: {W}→{cw}, {H}→{ch}; {cw}×{ch}/144 = {sqft_each} sqft vs actual {r2(W*H/144)} sqft. Perimeter {r2(2*(W+H)/12)} ft rounded up to {perim_ft} rft."})

edge_cases = [
    "'30+5' read as 35% by OCR/parsers — must compound (33.5%); '35/5' sometimes means 35 then 5.",
    "GST-inclusive net quotes: line-wise vs total back-calculation differs by paise; allow ±₹0.02 per line.",
    "MRP on CP fittings is per piece, but concealed body and trim kit sold separately — total MRP differs from the catalogue 'set' price.",
    "Tiles quoted per sq ft but invoiced per box (or vice-versa); sqft/box printed as 15.5 vs exact 15.50 vs 1.44 m² — normalise.",
    "Different batch/shade numbers in one order cause rejection; returns of tinted paint usually refused (custom-made).",
    "Composition hardware shop issuing 'tax invoice' with CGST/SGST is illegal; buyer cannot take ITC.",
    "Painter loyalty points and gold coins are brand-to-painter benefits (194R) — not discounts on the customer's invoice; dealer QPS schemes are dealer CNs.",
    "Plywood '19 mm' vs '18 mm' used interchangeably; non-brand ply sold 'ISI' without valid CM/L under QCO.",
    "Glass: chargeable size rounding and minimum area raise billed sqft 5–25% above actual; toughening plant rounds differently from the shop.",
    "Painting contract with material on a residential flat: works contract 18%; labour-only by unregistered painter: no GST, but TDS 194C if paid by a business.",
    "Hardware shop also sells cement & TMT — mixed-vertical invoice (combine with cement/steel modules); cement now 18% so single-rate bill post-22-Sep-2025.",
    "Marble/granite blocks at 5% vs polished slabs at 18% after GST 2.0 — classification disputes on 'semi-polished' slabs (verify).",
]

data = {
    "id": "vert.hardware_paints_sanitary_tiles_plywood",
    "name": "Hardware, paints, sanitaryware & CP, tiles & stone, plywood & laminates, glass, electricals, pipes",
    "sector": "trading",
    "summary": "Building-finishing and hardware trade from village hardware shops to listed paint/ply/tile majors. Billing mixes piece, kg, dozen/gross, litre/kg packs, box-with-sqft, sheet-sqft-by-thickness, chargeable glass sqft and coil/length units; branded items follow 'list price (MRP) less discount' (often compound '30+5', GST-inclusive nets in Pune/Mumbai), with tinting, cutting/processing and installer labour lines, dealer QPS schemes via credit note and brand-funded painter/plumber loyalty off-invoice. Almost everything is 18% GST post GST 2.0; composition and unregistered shops are common at the small end.",
    "subsegments": subsegments,
    "typical_roles": ["role.manufacturer", "role.brand_owner", "role.distributor", "role.dealer", "role.sub_dealer", "role.retailer", "role.trader_stockist", "role.contractor", "role.service_provider"],
    "typical_channels": ["chan.walk_in_counter", "chan.b2b_credit", "chan.b2b_cash", "chan.b2c_retail", "chan.dealer_network", "chan.general_trade", "chan.institutional", "chan.marketplace", "chan.d2c_website", "chan.b2g_tender"],
    "hsn_sac": hsn_sac,
    "billing_models": ["bm.per_piece", "bm.mrp_based", "bm.area_based", "bm.weight_based", "bm.volume_based", "bm.length_based", "bm.contract_rate"],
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
    "related_verticals": ["vert.cement_building_materials", "vert.steel_metals_scrap", "vert.construction_contracting_real_estate", "vert.furniture_home_furnishing", "vert.chemicals_plastics_packaging", "vert.consumer_electronics_mobile", "vert.timber_forest_produce", "vert.repair_maintenance_amc"],
    "sources_to_verify": [
        "CBIC GST rate notifications effective 22 Sep 2025 — chapters 32, 44, 68, 69, 70, 73, 74, 83, 84, 85, 94 (wood products and stone entries changed in GST 2.0)",
        "Classification of decorative laminates (4823 vs 3921) — rulings",
        "BIS QCOs for plywood/boards, sanitaryware & fittings, PVC pipes, cables, switches, LED (current list)",
        "Income-tax Act, 2025 sec 393 equivalents of 194C/194R/194Q",
        "Legal Metrology (Packaged Commodities) Rules — MRP declaration",
        "Household and Decorative Paints (Regulation of Lead Contents) Rules — current limits",
    ],
}

if __name__ == "__main__":
    sys.exit(write(data, "hardware_paints_sanitary_tiles_plywood"))
