import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[2] / "tools/generators"))
from lib import V, r2, r0, gst_split, back_calc

v = V("salon_wellness_fitness")
SAC_SALON = "999721"
N5 = "GST 2.0 (22 Sep 2025): beauty & physical well-being services (salons, barbers, beauty parlours, spas, gyms, health clubs, yoga centres) 5% without ITC."

# ---------------- header fields ----------------
v.hf("outlet_code", "Outlet / branch code", "code", ["branch", "outlet", "centre", "studio code"], ex=["BLR-IND-02"])
v.hf("customer_mobile", "Customer mobile (CRM key)", "string", ["mobile", "phone", "contact no", "client no"], req=True, val="10 digits starting 6-9; salons key the customer record on mobile, not name", ex=["98450xxxxx"])
v.hf("customer_gender", "Client gender (menu selector)", "enum", ["gender", "M/F", "gents/ladies"], enum=["male", "female", "unisex", "kids"], al={"hi_latn": ["gents", "ladies"]})
v.hf("appointment_datetime", "Appointment date-time", "date", ["appointment", "slot", "booking time"])
v.hf("membership_id", "Membership / card number", "code", ["member id", "membership no", "card no", "privilege card"], ex=["GOLD-004512"])
v.hf("membership_tier", "Membership tier", "enum", ["tier", "plan", "card type"], enum=["silver", "gold", "platinum", "prepaid_wallet", "family", "corporate"])
v.hf("membership_start", "Membership start date", "date", ["start date", "valid from", "joining date", "DOJ"])
v.hf("membership_end", "Membership end / expiry date", "date", ["valid till", "expiry", "end date"], val="end >= start; extended by freeze days")
v.hf("booking_channel", "Booking channel", "enum", ["source", "booked via"], enum=["walk_in", "phone", "app_own", "aggregator", "home_service", "corporate_tieup"])
v.hf("aggregator_order_id", "Aggregator booking ID", "code", ["booking id", "order id", "UC job id"])
v.hf("bill_type", "Bill type", "enum", ["invoice type"], enum=["tax_invoice", "bill_of_supply", "receipt_voucher_package", "estimate_no_bill"])
v.hf("customer_gstin", "Client GSTIN (corporate wellness)", "code", ["GSTIN", "GST no"], val="15-char GSTIN; mostly absent (B2C)")

# ---------------- line fields ----------------
v.fld("service_name", "Service name", "string", ["service", "treatment", "particulars", "description"], req=True, ex=["Haircut - Senior Stylist", "Global Colour (Long)", "Swedish Massage 60 min"], al={"hi_latn": ["cutting", "shave", "dadhi", "champi"], "ta_latn": ["mudi vettu"]})
v.fld("service_category", "Service category", "enum", ["category", "dept"], enum=["hair", "skin", "nails", "makeup", "spa_massage", "grooming_men", "bridal", "fitness_membership", "personal_training", "group_class", "yoga", "tattoo_piercing", "retail_product", "package", "voucher"])
v.fld("service_code", "Service / SKU code", "code", ["code", "item code", "SKU"], ex=["HC-SR", "CLR-GL-L"])
v.fld("staff_code", "Stylist / therapist / trainer code", "code", ["stylist", "artist", "therapist", "trainer", "done by", "staff"], val="for commission ledger only; commission never on bill", ex=["ST07"])
v.fld("stylist_level", "Stylist level (price tier)", "enum", ["level", "grade"], enum=["junior", "senior", "art_director", "creative_director", "master"], val="price for same service differs by level in chains")
v.fld("hair_length", "Hair length band", "enum", ["length", "short/medium/long"], enum=["short", "medium", "long", "extra_long"], val="colour/keratin/smoothening priced by length")
v.fld("duration_min", "Duration (minutes)", "quantity", ["duration", "mins", "time"], unit="unit.hour", ex=[30, 60, 90], val="massage/spa priced by 30/60/90/120 min")
v.fld("qty", "Quantity / sessions", "quantity", ["qty", "nos", "sessions", "units"], req=True, unit="unit.unit_generic")
v.fld("rate", "Rate / menu price", "money", ["rate", "price", "amount", "MRP"], req=True)
v.fld("product_brand_used", "Product brand used in service", "string", ["brand", "product used", "colour brand"], ex=["L'Oreal Inoa", "Schwarzkopf Igora", "O3+"])
v.fld("product_qty_used_g", "Product quantity used (g/ml)", "quantity", ["grams", "ml used", "tube"], unit="unit.gram", val="internal consumption tracking; drives extra-product charge")
v.fld("retail_mrp", "Retail product MRP (tax-inclusive)", "money", ["MRP", "retail price"], val="retail line price <= MRP (Legal Metrology)")
v.fld("hsn_sac", "HSN / SAC", "code", ["HSN", "SAC", "HSN/SAC"], req=True, ex=["999721", "999722", "999723", "3305", "3304"])
v.fld("gst_rate", "GST rate %", "percent", ["GST %", "tax %"], enum=["0", "5", "18"], val="services 5% (no ITC); retail 5% or 18% by HSN")
v.fld("discount_pct", "Line discount %", "percent", ["disc %", "offer", "member discount"])
v.fld("package_id", "Package / series ID", "code", ["package", "series", "combo", "pack no"], ex=["PKG-HAIRSPA-6"])
v.fld("sessions_total", "Package sessions purchased", "quantity", ["total sessions", "no. of sittings"], unit="unit.unit_generic")
v.fld("sessions_used", "Sessions redeemed to date", "quantity", ["used", "availed", "consumed"], unit="unit.unit_generic", val="sessions_used <= sessions_total")
v.fld("sessions_balance", "Sessions balance", "quantity", ["balance", "remaining"], unit="unit.unit_generic", val="= sessions_total - sessions_used")
v.fld("wallet_balance", "Prepaid wallet balance", "money", ["wallet", "card balance", "prepaid balance"])
v.fld("voucher_code", "Gift voucher / coupon code", "code", ["voucher", "GV no", "gift card"], ex=["GV-2026-88213"])
v.fld("membership_term", "Membership term", "enum", ["plan", "duration", "tenure"], enum=["monthly", "quarterly", "half_yearly", "annual", "two_year", "lifetime"])
v.fld("freeze_days", "Freeze / pause days", "quantity", ["freeze", "pause", "hold days"], unit="unit.day", val="usually capped e.g. 15/30/60 days per plan")
v.fld("class_type", "Class / batch", "string", ["batch", "class", "slot"], ex=["Zumba 7 AM", "Hatha Yoga Evening", "CrossFit"])
v.fld("body_area", "Body area (waxing / tattoo / laser)", "enum", ["area", "part"], enum=["full_arms", "half_arms", "full_legs", "half_legs", "underarms", "face", "upper_lip", "full_body", "back", "forearm", "wrist", "neck", "chest"])
v.fld("tattoo_size_sq_in", "Tattoo size (sq inch)", "quantity", ["size", "sq inch", "inches"], unit="unit.unit_generic", val="price = max(min_charge, size * rate_per_sq_in)")
v.fld("tattoo_colour", "Tattoo colour type", "enum", ["colour", "black & grey"], enum=["black_grey", "colour", "white", "uv"])
v.fld("sitting_hours", "Sitting hours", "quantity", ["hours", "sitting"], unit="unit.hour")
v.fld("locker_no", "Locker number", "code", ["locker"])
v.fld("home_service_address_pin", "Home-service PIN code", "code", ["PIN", "location"], val="drives travel charge zone")
v.fld("line_amount", "Line amount", "money", ["amount", "total", "net"], req=True, val="= qty*rate - discount (±0.5)")

# ---------------- charges ----------------
H = {"hi": ["बाल कटाई", "हजामत"], "hi_latn": ["baal katai", "cutting", "hajamat", "shave", "dadhi"]}
v.chg("service_fee", "Service fee (menu service)", "base_value", "Price of each menu service — haircut, shave, colour, facial, massage, manicure, waxing etc.; the core line on every salon/spa bill.", ["service", "haircut", "facial", "cleanup", "massage", "treatment"], ["haircut", "hair cut", "facial", "clean up", "manicure", "pedicure", "massage", "threading", "waxing"], ["per_unit", "flat"], "qty * menu_rate(service, stylist_level, hair_length)", "own_rate", 5, sac=SAC_SALON, itc="not_available", notes=N5 + " Hair/barber 999721; cosmetic treatment, manicure/pedicure 999722; other beauty 999729.", conf="statutory", al=H, regex=["(?i)hair\\s*cut|h/c", "(?i)facial|clean\\s*-?up", "(?i)mani(cure)?|pedi(cure)?"], co=["f:staff_code", "f:service_name"], rng={"INR_nano_haircut": [40, 150], "INR_chain_haircut": [400, 2500]}, printed=["one line per service", "combo line"])
v.chg("stylist_level_premium", "Stylist level premium", "charge", "Higher price when service done by senior/art/creative director (chain practice). Usually built into a separate menu price; sometimes shown as an add-on.", ["senior stylist", "creative director", "art director", "master stylist"], ["senior stylist", "creative director", "art director", "director cut"], ["flat", "percent_of_line"], "menu_rate(level) - menu_rate(junior)  |  base * premium_pct/100", "follows_principal", 5, sac=SAC_SALON, itc="not_available", basis="f:stylist_level", rng={"pct": [20, 150]})
v.chg("hair_length_surcharge", "Hair length surcharge", "charge", "Extra for medium/long/extra-long hair on colour, keratin, smoothening, spa.", ["long hair", "extra length", "length charge"], ["long hair", "medium length", "extra long", "below shoulder", "waist length"], ["slab", "flat"], "price(length_band) - price(short)", "follows_principal", 5, sac=SAC_SALON, itc="not_available", basis="f:hair_length")
v.chg("colour_service", "Hair colour service", "base_value", "Root touch-up, global colour, highlights per streak/foil, balayage, fashion colour. Brand of colour used often printed (Inoa, Majirel, Igora).", ["root touch up", "global colour", "highlights", "balayage", "streaks", "ombre"], ["root touch", "global colour", "global color", "highlights", "balayage", "streak"], ["flat", "per_piece", "slab"], "flat by length  |  streaks * rate_per_streak", "own_rate", 5, sac=SAC_SALON, itc="not_available", conf="statutory", al={"hi_latn": ["mehendi", "colour lagana"]}, regex=["(?i)r\\.?t\\.?u|root\\s*touch", "(?i)global\\s*colou?r"], rng={"INR_root_touch": [600, 3000], "INR_global": [1500, 9000]})
v.chg("chemical_treatment", "Chemical treatment (keratin / smoothening / rebonding / botox)", "base_value", "High-ticket chemical services priced by hair length and brand.", ["keratin", "smoothening", "rebonding", "hair botox", "nanoplastia", "straightening", "perming"], ["keratin", "smoothening", "rebonding", "botox", "nanoplastia", "perm"], ["slab", "flat"], "price_table[service][length_band][brand]", "own_rate", 5, sac=SAC_SALON, itc="not_available", conf="statutory", rng={"INR": [3000, 25000]})
v.chg("product_usage_extra", "Extra product charge", "charge", "Extra tube/bowl of colour or extra ampoule when hair needs more than standard quantity.", ["extra tube", "extra colour", "additional product", "extra bowl", "ampoule"], ["extra tube", "extra colour", "extra product", "ampoule", "add on serum"], ["per_unit"], "extra_units * rate_per_tube", "follows_principal", 5, sac=SAC_SALON, itc="not_available", notes="Products consumed in a service are part of the composite service (5%), not a sale of goods at 18%.", conf="common_practice", basis="f:product_qty_used_g")
v.chg("addon_service", "Add-on (head massage, serum, mask, hot towel)", "charge", "Small add-ons sold over a base service.", ["add on", "head massage", "champi", "hot towel", "mask", "ampoule", "detan"], ["add on", "add-on", "head massage", "champi", "detan", "hot oil"], ["flat"], "flat", "follows_principal", 5, sac=SAC_SALON, itc="not_available", al={"hi_latn": ["champi", "maalish", "malish"], "ta_latn": ["thalai massage"]})
v.chg("waxing_per_area", "Waxing / threading by area", "base_value", "Priced per body area and wax type (regular / chocolate / Rica / peel-off).", ["waxing", "threading", "full arms", "full legs", "underarms", "upper lip", "Rica"], ["waxing", "wax", "threading", "eyebrow", "upper lip", "rica"], ["per_unit", "flat"], "sum(area_rate[area][wax_type])", "own_rate", 5, sac="999722", itc="not_available", conf="statutory", basis="f:body_area", al={"hi_latn": ["bhaun", "eyebrow banwana"]})
v.chg("nail_extension", "Nail extensions / nail art", "base_value", "Gel / acrylic extensions per set, refills, nail art per finger, removal charge.", ["nail extension", "gel nails", "acrylic", "nail art", "refill", "gel polish"], ["nail extension", "gel polish", "acrylic", "nail art", "refill"], ["per_piece", "flat"], "set_price  |  fingers * art_rate", "own_rate", 5, sac="999722", itc="not_available", conf="statutory")
v.chg("lash_brow_service", "Lash extensions / microblading / lamination", "base_value", "Semi-permanent cosmetic services; microblading/PMU sometimes treated like tattooing.", ["eyelash extension", "lash lift", "microblading", "brow lamination", "PMU"], ["eyelash", "lash lift", "microblading", "lamination", "permanent makeup"], ["flat"], "flat per session; touch-up within 30-45 days often free or discounted", "own_rate", 5, sac="999722", itc="not_available", conf="verify", notes="Classification 999722 vs 999729 — both 5% under GST 2.0 (verify).")
v.chg("spa_massage", "Spa / massage therapy", "base_value", "Swedish, deep tissue, Balinese, Thai, aromatherapy, Abhyanga; priced by duration.", ["massage", "spa", "body massage", "Swedish", "deep tissue", "Balinese", "Thai", "abhyanga", "reflexology"], ["massage", "spa", "60 min", "90 min", "reflexology", "body polish", "body scrub"], ["per_time", "flat"], "rate[duration_min]", "own_rate", 5, sac="999723", itc="not_available", conf="statutory", notes=N5 + " Panchakarma/Ayurvedic treatment by an authorised AYUSH practitioner in a clinical establishment is healthcare (exempt) — not a spa service.", basis="f:duration_min", rng={"INR_60min": [1200, 6000]})
v.chg("steam_sauna_jacuzzi", "Steam / sauna / jacuzzi access", "charge", "Wet-area usage charge in spa or gym.", ["steam", "sauna", "jacuzzi", "steam bath", "spa access"], ["steam", "sauna", "jacuzzi"], ["flat", "per_time"], "flat per session", "follows_principal", 5, sac="999723", itc="not_available")
v.chg("bridal_package", "Bridal / groom package", "base_value", "Bundle: HD/airbrush makeup, hairdo, draping, nail, pre-bridal sessions; priced as a package, booked with advance.", ["bridal makeup", "bridal package", "HD makeup", "airbrush makeup", "pre-bridal", "groom package", "engagement makeup"], ["bridal", "airbrush", "hd makeup", "pre bridal", "pre-bridal", "groom", "sangeet", "mehendi function"], ["flat"], "package_price (+ add-ons for extra family members)", "own_rate", 5, sac="999722", itc="not_available", notes="Composite supply; principal = beauty service at 5%. Artist's own travel/stay billed as part of the package (follows principal).", conf="statutory", al={"hi_latn": ["dulhan makeup", "shaadi makeup"], "pa_latn": ["vyah makeup"], "ta_latn": ["kalyana makeup"]})
v.chg("trial_charge", "Makeup / hair trial charge", "charge", "Trial session before the event; often adjusted in final package.", ["trial", "makeup trial", "hair trial"], ["trial"], ["flat"], "flat; adjust_against_package = true/false", "follows_principal", 5, sac="999722", itc="not_available")
v.chg("early_morning_surcharge", "Early-morning / odd-hour surcharge", "charge", "Extra for bridal slots before 6 AM or late night, or Sunday/holiday premium.", ["early morning charge", "odd hours", "before 6 am", "holiday surcharge"], ["early morning", "odd hour", "before 6", "night charges"], ["flat", "percent_of_base"], "flat | base * pct/100", "follows_principal", 5, sac="999722", itc="not_available")
v.chg("artist_travel_charge", "Artist travel / venue / outstation charge", "charge", "Travel to venue or customer's home; outstation adds stay & food at actuals or per day.", ["travel charge", "conveyance", "venue charge", "outstation", "visiting charge"], ["travel", "conveyance", "outstation", "venue", "visiting charge"], ["flat", "per_distance", "actuals"], "flat zone fee | km * rate | actuals", "follows_principal", 5, sac="999722", itc="not_available", notes="Not a pure-agent reimbursement unless the client contracts and pays the cab/hotel directly; normally part of the composite beauty service.", conf="common_practice", basis="f:home_service_address_pin")
v.chg("home_service_fee", "Home-service / doorstep fee", "charge", "Visiting fee for home salon / home spa / home PT.", ["home service charge", "doorstep fee", "visit fee", "home visit"], ["home service", "doorstep", "visit fee", "at home"], ["flat", "minimum_charge"], "flat or min order value top-up", "follows_principal", 5, sac=SAC_SALON, itc="not_available")
v.chg("hygiene_kit_charge", "Hygiene / disposable kit charge", "charge", "Single-use kit (towel, cape, blade, gloves) charged per visit — common since 2020.", ["hygiene kit", "disposable kit", "safety kit", "sanitisation charge", "PPE charge"], ["hygiene kit", "disposable kit", "safety kit", "sanitization"], ["flat"], "flat per visit (₹20-150)", "follows_principal", 5, sac=SAC_SALON, itc="not_available", notes="Consumer complaints treat compulsory unadvertised kit charges as unfair trade practice; must be on rate card.", conf="common_practice", rng={"INR": [20, 150]})
v.chg("retail_product_5", "Retail product sale @5% (shampoo, hair oil, soap, talc)", "base_value", "Take-home products sold on the same bill; GST by HSN. Under GST 2.0 hair oil, shampoo, toilet soap, toothpaste, talcum/face powder moved to 5%.", ["retail", "shampoo", "conditioner", "hair oil", "soap", "talc", "home care"], ["shampoo", "hair oil", "conditioner", "soap", "talc"], ["back_calculated_from_mrp", "per_piece"], "taxable = MRP_incl * 100/105", "own_rate", 5, sac="3305", itc="available", notes="Goods: separate supply, not composite with the service. ITC available on traded goods. Conditioner classification (3305) at 5% — verify.", conf="verify", basis="f:retail_mrp")
v.chg("retail_product_18", "Retail product sale @18% (make-up, perfume, serum, styling)", "base_value", "Make-up (3304), perfumes (3303), hair styling/serums (3305 other — verify), supplements and accessories at 18%.", ["lipstick", "foundation", "perfume", "serum", "wax", "gel", "makeup kit"], ["lipstick", "kajal", "foundation", "perfume", "serum", "hair wax", "styling gel"], ["back_calculated_from_mrp", "per_piece"], "taxable = MRP_incl * 100/118", "own_rate", 18, sac="3304", itc="available", notes="Rate by HSN; confirm each SKU's HSN against the rate schedule. Kajal/kohl 5%? — verify.", conf="verify", basis="f:retail_mrp")
v.chg("package_sale", "Package / series sale (prepaid)", "advance", "Prepaid series (e.g. 6 hair spas, 10 facials) or value package (pay ₹10,000 get ₹12,000 services). GST charged at time of sale because an advance for services is taxable on receipt.", ["package", "series", "combo", "prepaid package", "value card", "pay X get Y"], ["package", "series", "sittings", "pay 10000 get", "value card"], ["flat"], "taxable = package_price; GST 5% on package_price (not on bonus value)", "own_rate", 5, sac=SAC_SALON, itc="not_available", notes="Time of supply for services = earlier of invoice/receipt (sec 13); tax the advance. Bonus value is a discount, not taxable. Mixed packages including retail goods need goods/services split.", conf="statutory", basis="f:package_id", co=["f:sessions_total"])
v.chg("package_redemption", "Package redemption (zero-value line)", "informational", "Service availed against a prepaid package; printed at ₹0 or with 'paid by package' payment line. No fresh GST.", ["redeemed", "package redemption", "paid via package", "series used"], ["redeem", "redemption", "package used", "series"], ["manual"], "line_value_shown - package_debit = 0; sessions_balance -= qty", "not_applicable", inv=False, notes="GST already paid on package sale; charging again double-taxes. Upgrade top-ups taxed on the top-up amount only.", conf="common_practice", co=["f:sessions_balance"])
v.chg("wallet_load", "Prepaid wallet / membership card load", "advance", "Money loaded on salon card/wallet with bonus (e.g. load ₹5,000 get ₹6,000).", ["wallet", "card load", "prepaid card", "recharge", "money card"], ["wallet", "load", "top up", "recharge"], ["flat"], "taxable = amount_paid (bonus is discount); GST at load if wallet is specific to the salon's services", "own_rate", 5, sac=SAC_SALON, itc="not_available", notes="If the card can buy both 5% services and 18% retail, rate is not determinable at load — many chains tax at redemption treating load as a voucher. Verify treatment.", conf="verify", basis="f:wallet_balance")
v.chg("wallet_redemption", "Wallet / card redemption", "payment", "Bill settled from wallet balance.", ["paid by wallet", "card redemption", "wallet"], ["wallet", "card balance", "redeemed"], ["manual"], "payment = min(wallet_balance, bill_total)", "not_applicable", inv=False)
v.chg("gift_voucher_sale", "Gift voucher sale", "advance", "Gift card / voucher sold for later use. Finance Act 2025 omitted the voucher time-of-supply provisions and the GST Council (Dec 2024) recommended vouchers are neither goods nor services — GST arises only on the underlying supply at redemption.", ["gift voucher", "gift card", "GV", "e-gift card"], ["gift voucher", "gift card", "gv"], ["flat"], "no GST at issue; record liability", "not_applicable", inv=False, notes="Pre-2025 practice: GST at issue for single-purpose vouchers. Confirm notification/effective date of the omission of sec 12(4)/13(4) and the voucher circular.", conf="verify", basis="f:voucher_code")
v.chg("gift_voucher_redemption", "Gift voucher redemption", "payment", "Voucher value used as payment; GST computed on the services/products actually supplied.", ["GV redeemed", "voucher used", "gift card payment"], ["voucher", "gv", "gift card"], ["manual"], "payment = voucher_value; taxable value of services unchanged", "not_applicable", inv=False, notes="Unredeemed expired voucher (breakage): no supply → no GST under the post-2025 view (verify).", conf="verify")
v.chg("membership_fee", "Membership fee (gym / club / salon card)", "base_value", "Gym or salon membership for a term (monthly/quarterly/half-yearly/annual).", ["membership", "plan fee", "subscription", "annual membership", "quarterly plan"], ["membership", "annual plan", "quarterly", "monthly fee", "subscription"], ["per_time", "flat"], "plan_price(term); pro-rata for mid-month start = plan_price * days_left/days_in_month", "own_rate", 5, sac="999723", itc="not_available", conf="statutory", notes=N5 + " Whole term taxed upfront when invoiced/received in advance.", basis="f:membership_term", rng={"INR_month_neighbourhood_gym": [500, 1500], "INR_year_premium_chain": [15000, 60000]})
v.chg("joining_fee", "Joining / admission / registration fee", "charge", "One-time fee on enrolment; often waived in offers.", ["joining fee", "admission fee", "registration", "enrolment fee", "one-time fee"], ["joining", "admission", "registration fee", "enrolment"], ["flat"], "flat (₹500-5,000)", "follows_principal", 5, sac="999723", itc="not_available", conf="common_practice")
v.chg("pt_session_fee", "Personal training (PT) sessions", "base_value", "PT billed per session or as a pack of 12/24 sessions; trainer level pricing.", ["personal training", "PT", "PT sessions", "trainer fee", "one-on-one"], ["personal training", "pt", "pt sessions", "trainer"], ["per_unit", "flat"], "sessions * rate_per_session", "own_rate", 5, sac="999723", itc="not_available", notes="Trainer paid by the gym as employee/contractor (194J / 194C TDS by gym) — not on customer bill.", conf="statutory", al={"hi_latn": ["trainer fees"]})
v.chg("group_class_fee", "Group class / drop-in (Zumba, yoga, CrossFit, dance)", "base_value", "Per class drop-in, class pack or monthly batch fee.", ["drop in", "class pack", "zumba", "batch fee", "workshop", "bootcamp"], ["zumba", "drop-in", "class pack", "crossfit", "pilates", "aerobics", "batch"], ["per_unit", "per_time"], "classes * rate | monthly batch fee", "own_rate", 5, sac="999723", itc="not_available", conf="verify", notes="Dance classes as recreation 999723 5% vs coaching 18% (999293) — verify classification.")
v.chg("yoga_class_fee", "Yoga class / batch fee", "base_value", "Monthly batch, per session, private yoga, prenatal yoga.", ["yoga", "yoga class", "asana", "pranayama", "meditation class"], ["yoga", "pranayama", "meditation"], ["per_time", "per_unit"], "monthly fee | sessions * rate", "own_rate", 5, sac="999723", itc="not_available", conf="statutory", notes="GST 2.0 names yoga centres in the 5% no-ITC entry. Charitable-trust yoga (sec 12AB) for 'advancement of yoga' is exempt under the charitable activities entry.", al={"hi": ["योग"], "hi_latn": ["yog"]})
v.chg("yoga_ttc_fee", "Yoga teacher training course (TTC) fee", "base_value", "200/300-hr TTC certification courses.", ["TTC", "teacher training", "200 hour", "RYT", "certification course"], ["ttc", "teacher training", "200 hr", "ryt"], ["flat"], "course_fee", "own_rate", 18, sac="999293", itc="available", notes="Commercial training not leading to a qualification recognised by law → 18% (999293). If run by a school of yoga under Yoga Certification Board-recognised scheme, check education exemption. Verify.", conf="verify")
v.chg("freeze_fee", "Membership freeze / pause fee", "charge", "Fee to pause membership; extends end date by freeze days.", ["freeze", "pause", "hold", "membership freeze"], ["freeze", "pause", "hold"], ["flat", "per_time"], "flat | freeze_days * per_day_fee", "follows_principal", 5, sac="999723", itc="not_available", basis="f:freeze_days", edge="Free freeze (no fee) changes membership_end only — no bill line.")
v.chg("transfer_fee", "Membership transfer / upgrade fee", "charge", "Transfer to another person or branch, or upgrade to higher tier (difference + fee).", ["transfer fee", "upgrade", "branch transfer", "name change"], ["transfer", "upgrade", "branch change"], ["flat"], "flat + (new_plan_price - unused_value_old_plan)", "follows_principal", 5, sac="999723", itc="not_available")
v.chg("locker_towel_fee", "Locker / towel / key-card charges", "charge", "Monthly locker rent, towel service, replacement key-card.", ["locker", "towel", "key card", "access card", "RFID band"], ["locker", "towel", "key card", "access card"], ["flat", "per_time"], "flat per month/visit", "follows_principal", 5, sac="999723", itc="not_available", conf="common_practice")
v.chg("access_card_deposit", "Access-card / locker key deposit", "deposit", "Refundable deposit; not consideration until forfeited.", ["card deposit", "key deposit", "refundable deposit"], ["deposit", "refundable"], ["flat"], "flat; forfeited deposit becomes taxable at 5%", "not_applicable", inv=False, notes="Forfeiture for lost card = consideration for the service → GST at forfeiture (verify).", conf="verify")
v.chg("diet_consultation", "Diet / nutrition consultation & body composition analysis", "charge", "Dietician consult, InBody/BCA scan, fitness assessment.", ["diet plan", "nutrition", "BCA", "InBody", "fitness assessment"], ["diet", "nutrition", "bca", "inbody", "body composition"], ["flat"], "flat per consult", "own_rate", 5, sac="999723", itc="not_available", conf="verify", notes="Consult by a registered dietician as part of healthcare may be exempt; as gym add-on bundled at 5%. Verify.")
v.chg("supplement_sale", "Supplements / protein / gym merchandise sale", "base_value", "Whey protein, BCAA, shakers, gloves sold at gym counter.", ["protein", "whey", "supplement", "BCAA", "shaker", "gym gloves"], ["whey", "protein", "supplement", "bcaa", "shaker"], ["back_calculated_from_mrp", "per_piece"], "taxable = MRP * 100/(100+rate)", "own_rate", 18, sac="2106", itc="available", notes="Protein concentrates/food preparations (2106) — rate under GST 2.0 to be checked per SKU (18% assumed). FSSAI licence needed for sale.", conf="verify")
v.chg("tattoo_fee", "Tattoo fee (per sq inch / per hour)", "base_value", "Custom tattoo priced per square inch or per hour, subject to minimum; colour costs more than black & grey.", ["tattoo", "ink", "per inch", "sitting", "cover-up", "custom tattoo"], ["tattoo", "sq inch", "per inch", "sitting", "cover up"], ["per_area", "per_time", "minimum_charge"], "max(min_charge, size_sq_in * rate_sq_in[colour])  |  hours * hourly_rate", "own_rate", 5, sac="999729", itc="not_available", notes="Treated as 'other beauty treatment' (999729) within 9997 at 5% — classification not settled; some studios charge 18%. Verify.", conf="verify", basis="f:tattoo_size_sq_in", rng={"INR_per_sq_in": [300, 1500], "INR_min": [1500, 3500]})
v.chg("tattoo_design_fee", "Tattoo design / stencil fee", "charge", "Custom artwork fee, often adjusted against tattoo.", ["design fee", "custom design", "artwork", "stencil"], ["design fee", "stencil", "artwork"], ["flat"], "flat; adjustable", "follows_principal", 5, sac="999729", itc="not_available", conf="verify")
v.chg("tattoo_touchup", "Tattoo touch-up / removal / piercing", "charge", "Touch-up (often free within 30 days), laser removal per session, piercing with jewellery.", ["touch up", "laser removal", "piercing", "nose piercing", "ear piercing"], ["touch up", "touch-up", "removal", "piercing"], ["flat", "per_unit"], "flat per session; piercing jewellery is goods (3%/18% by metal)", "follows_principal", 5, sac="999729", itc="not_available", notes="Laser tattoo removal by a dermatologist clinic → healthcare? (cosmetic, not exempt). Gold/silver stud = jewellery 3%. Verify.", conf="verify")
v.chg("booking_advance", "Booking advance / token", "advance", "Advance paid to block bridal/tattoo/spa slot; adjusted in final bill. GST on advance at receipt (receipt voucher).", ["advance", "booking amount", "token", "deposit for slot"], ["advance", "booking amount", "token", "blocking"], ["flat", "percent_of_base"], "typically 25-50% of package; GST 5% on advance at receipt, adjusted in final invoice", "own_rate", 5, sac="999722", itc="not_available", conf="statutory", co=["chg.advance_adjusted"])
v.chg("cancellation_noshow_fee", "Cancellation / no-show / late fee", "charge", "Forfeited advance or fee for late cancellation or no-show.", ["cancellation charge", "no show", "late cancellation", "forfeited advance"], ["cancellation", "no show", "no-show", "forfeit"], ["flat", "percent_of_base"], "flat | advance_forfeited", "follows_principal", 5, sac="999722", itc="not_available", notes="CBIC Circular 178/10/2022-GST: cancellation charges are consideration for the main supply and taxed at its rate.", conf="statutory")
v.chg("membership_discount", "Member / package discount", "discount", "Fixed % off services for card holders, often services only (not retail).", ["member discount", "card discount", "privilege discount", "member price"], ["member discount", "membership discount", "privilege"], ["percent_of_line", "percent_of_subtotal"], "eligible_services_total * member_pct/100", "not_applicable", inv=False, notes="Pre-supply discount on invoice reduces taxable value (sec 15(3)(a)).", conf="statutory", co=["chg.loyalty_redemption"])
v.chg("happy_hour_discount", "Happy-hours / weekday / first-visit discount", "discount", "Off-peak, weekday, student, first-visit or app-booking discounts.", ["happy hours", "weekday offer", "first visit", "student discount", "flat off"], ["happy hour", "weekday", "first visit", "student", "flat off"], ["percent_of_line", "flat"], "line * pct/100 | flat", "not_applicable", inv=False, conf="common_practice")
v.chg("aggregator_platform_fee", "Aggregator platform / convenience fee (to customer)", "charge", "Fee charged by the booking app (Urban Company-type) to the customer on its own invoice — not part of salon's bill.", ["platform fee", "convenience fee", "booking fee", "visitation fee"], ["platform fee", "convenience fee", "booking fee"], ["flat"], "flat per booking", "own_rate", 18, sac="998599", itc="available", notes="Platform's own service to customer at 18%. Beauty services are not in the sec 9(5) list, so the salon partner is the supplier of the beauty service (if registered); the ECO collects TCS (sec 52). Verify SAC.", conf="verify", roles=["role.ecommerce_operator", "role.aggregator"])
v.chg("aggregator_commission", "Aggregator commission (partner side)", "deduction", "Platform's commission/take rate deducted from partner payouts; platform invoices partner with 18% GST.", ["commission", "take rate", "platform commission", "partner fee"], ["commission", "take rate", "service fee"], ["percent_of_base"], "gross_booking_value * commission_pct/100 (+18% GST)", "own_rate", 18, sac="998599", itc="available", notes="Partner salon at 5% no-ITC cannot claim this ITC (5% entry denies ITC on inputs and input services). Verify SAC.", conf="verify", rng={"pct": [15, 35]})
v.chg("product_kit_purchase_partner", "Product kit purchase by home-service partner", "deduction", "Partners buy branded product kits/consumables from platform; deducted from payout.", ["kit purchase", "product purchase", "consumables", "partner kit"], ["kit", "consumable", "product purchase"], ["per_piece"], "kit_price incl GST", "own_rate", 18, sac="3304", itc="not_available", notes="ITC blocked for partner on 5% no-ITC service.", conf="verify")
v.chg("stylist_commission_memo", "Stylist commission / incentive (internal memo)", "informational", "Per-service or target-based commission to stylists (e.g. 10-40% of service value, 5-10% on retail) tracked by staff code; never printed on customer bill.", ["commission", "incentive", "target bonus", "stylist share"], ["commission", "incentive", "staff share"], ["percent_of_line"], "sum(service_net_value_by_staff) * comm_pct/100", "not_applicable", inv=False, notes="Salary/wages to employees — no GST. Chair-rental/booth-rental model (stylist rents chair) = renting service 18% by salon to stylist — verify.", conf="common_practice", co=["f:staff_code"])
v.chg("chair_rental", "Chair / booth rental (stylist pays salon)", "base_value", "Freelance stylist rents a chair/station for a monthly fee or revenue share.", ["chair rent", "booth rent", "station rent", "revenue share"], ["chair rent", "booth rent", "station rent"], ["per_time", "percent_of_base"], "monthly rent | stylist_revenue * share_pct/100", "own_rate", 18, sac="997212", itc="available", notes="Commercial renting/space-sharing 18%; revenue-share models may be argued as joint service. Verify.", conf="verify")
v.chg("tip_to_staff", "Tip to staff", "informational", "Voluntary tip added on card/UPI; passed to staff.", ["tip", "gratuity"], ["tip", "gratuity"], ["manual"], "customer-entered", "not_applicable", inv=False, notes="Voluntary tip passed fully to staff is not consideration for the salon (verify).", conf="verify", co=["chg.tips_gratuity"])

v.chg("nano_cash_service", "Nano barber cash service (no bill)", "base_value", "Roadside/one-chair barber: price board, cash/UPI, no bill; turnover far below ₹20 L, unregistered.", ["kati", "cutting", "shave", "dadhi"], ["cutting", "shave", "dadhi", "champi"], ["flat"], "sum(price_board[service])", "not_applicable", inv=False, notes="Unregistered (below threshold): no GST charged; any slip is an estimate/cash memo, not a tax invoice.", conf="statutory", al={"hi_latn": ["kating", "dadhi banana", "baal katwana"], "mr_latn": ["dadhi", "kesh kartan"], "ta_latn": ["savaram", "mudi vettu"], "te_latn": ["kshavaram"], "bn_latn": ["chul kata", "dari kamano"]}, scales=["scale.nano"])

data = {
    "id": "vert.salon_wellness_fitness",
    "name": "Salons, spas, gyms, yoga, fitness classes and tattoo studios",
    "sector": "services",
    "summary": "Personal-care and physical well-being services billed per service from a menu (by stylist level, hair length, duration or body area), by term memberships (gym/yoga), by prepaid packages/series and wallets with later redemption, and by per-sq-inch/per-hour (tattoo). Under GST 2.0 (22 Sep 2025) salons, barbers, beauty parlours, spas, wellness centres, gyms, health clubs and yoga centres pay 5% without ITC (SAC 99972x). Retail products sold on the same bill are separate supplies at 5% or 18% by HSN. Ranges from the unregistered one-chair barber (cash, price board, no bill) to listed/franchise chains with CRM-driven bills, packages, gift cards and aggregator (home-service app) bookings.",
    "subsegments": [
        {"id": "vert.salon_wellness_fitness.unisex_salon_chain", "name": "Unisex salon chains / franchise salons", "notes": "Naturals, Lakme Salon, Green Trends, Toni&Guy, Jawed Habib, Enrich, BBlunt type franchise/COCO.", "billing_specifics": ["Menu priced by stylist level & hair length", "Membership cards with % off services", "Prepaid value packages (pay 10k get 12k)", "Retail products at MRP with HSN-wise GST 5%/18% on same bill", "Franchise royalty to brand 18% (not on customer bill)", "CRM bill keyed on mobile number, SMS/WhatsApp e-bill"]},
        {"id": "vert.salon_wellness_fitness.neighbourhood_parlour", "name": "Neighbourhood beauty parlour (ladies)", "notes": "Home-run or single-shop parlours; threading, waxing, facials, bridal.", "billing_specifics": ["Handwritten receipt or no bill", "Mostly unregistered (< ₹20 L)", "Bridal packages with advance in cash/UPI", "Products used are local/brand mixed"]},
        {"id": "vert.salon_wellness_fitness.mens_barber", "name": "Men's barber / grooming lounge", "notes": "From roadside barber to premium men's grooming studios.", "billing_specifics": ["Haircut + shave + beard styling + head massage", "Nano: price board, cash, no bill", "Premium: POS bill with GST 5%"]},
        {"id": "vert.salon_wellness_fitness.spa_wellness", "name": "Day spa / wellness centre / hotel spa", "notes": "Massage, body treatments, Ayurveda wellness.", "billing_specifics": ["Priced by duration (60/90/120 min)", "Couple packages", "Hotel spa charged to room folio", "Ayurvedic treatment by AYUSH doctor may be healthcare exempt; wellness massage 5%"]},
        {"id": "vert.salon_wellness_fitness.gym_fitness", "name": "Gyms, fitness centres, CrossFit boxes", "notes": "Cult.fit, Gold's, Anytime Fitness, local gyms.", "billing_specifics": ["Monthly/quarterly/half-yearly/annual plan billed upfront", "Joining fee", "PT packs of 12/24 sessions", "Freeze/pause and transfer fees", "Supplements at 18% (verify) at counter", "EMI on cards for annual plans"]},
        {"id": "vert.salon_wellness_fitness.yoga_studio", "name": "Yoga studios, pilates, meditation centres", "notes": "Batch-based monthly fees, workshops, TTCs.", "billing_specifics": ["Monthly batch fee", "Drop-in class", "TTC courses possibly 18%", "Charitable yoga by registered trusts exempt"]},
        {"id": "vert.salon_wellness_fitness.fitness_classes", "name": "Dance / Zumba / martial arts / aerobic classes", "notes": "Class packs and batch fees.", "billing_specifics": ["Monthly batch fee", "Class pack with validity", "Dance coaching vs recreation classification issue"]},
        {"id": "vert.salon_wellness_fitness.tattoo_studio", "name": "Tattoo & piercing studios", "notes": "Custom tattoo, cover-ups, piercing, removal.", "billing_specifics": ["Per sq inch or per hour with minimum", "Design fee adjustable", "Booking advance non-refundable", "Piercing jewellery is goods (3% gold/silver)"]},
        {"id": "vert.salon_wellness_fitness.home_services_aggregator", "name": "Home salon / spa via aggregator app", "notes": "Urban Company, Yes Madam type.", "billing_specifics": ["Customer gets a partner invoice for service (5%) plus the platform's own invoice for platform/convenience fee (18%)", "Platform deducts commission (18%) and TCS 0.5% (sec 52) from registered partners", "Partner buys product kits from platform"]},
        {"id": "vert.salon_wellness_fitness.bridal_studio", "name": "Bridal makeup artists (freelance / studio)", "notes": "Instagram-led freelance MUAs.", "billing_specifics": ["Package per function", "Advance to block date", "Travel/stay for outstation", "Often unregistered or below threshold; UPI receipts only"]}
    ],
    "typical_roles": ["role.service_provider", "role.retailer", "role.franchisee", "role.franchisor", "role.ecommerce_seller", "role.aggregator"],
    "typical_channels": ["chan.walk_in_counter", "chan.b2c_retail", "chan.door_to_door", "chan.marketplace", "chan.subscription", "chan.d2c_website", "chan.tele_order"],
    "hsn_sac": [
        {"code": "999721", "description": "Hairdressing and barbers' services", "gst_rate_pct": 5, "notes": "No ITC (GST 2.0)", "confidence": "statutory"},
        {"code": "999722", "description": "Cosmetic treatment, manicuring and pedicuring services", "gst_rate_pct": 5, "notes": "No ITC; cosmetic surgery by hospitals is a separate question (verify)", "confidence": "statutory"},
        {"code": "999723", "description": "Physical well-being services incl. health clubs & fitness centres (gyms, spas, yoga)", "gst_rate_pct": 5, "notes": "No ITC", "confidence": "statutory"},
        {"code": "999729", "description": "Other beauty treatment services n.e.c. (tattoo, PMU — verify)", "gst_rate_pct": 5, "notes": "Inclusion of tattoo in 5% entry — verify", "confidence": "verify"},
        {"code": "999293", "description": "Commercial training/coaching (yoga TTC, fitness certification)", "gst_rate_pct": 18, "notes": "verify", "confidence": "verify"},
        {"code": "997212", "description": "Renting of non-residential property (chair/booth rental)", "gst_rate_pct": 18, "notes": "", "confidence": "common_practice"},
        {"code": "3305", "description": "Hair preparations — shampoo, hair oil", "gst_rate_pct": 5, "notes": "GST 2.0; other hair preparations may differ (verify)", "confidence": "verify"},
        {"code": "3401", "description": "Toilet soap", "gst_rate_pct": 5, "notes": "GST 2.0", "confidence": "verify"},
        {"code": "3304", "description": "Beauty/make-up preparations, manicure preparations", "gst_rate_pct": 18, "notes": "Talcum/face powder 5% under GST 2.0 (verify)", "confidence": "verify"},
        {"code": "3303", "description": "Perfumes and toilet waters", "gst_rate_pct": 18, "notes": "", "confidence": "verify"},
        {"code": "2106", "description": "Protein supplements / food preparations n.e.c.", "gst_rate_pct": 18, "notes": "verify per SKU", "confidence": "verify"},
        {"code": "7113", "description": "Piercing jewellery of gold/silver", "gst_rate_pct": 3, "notes": "", "confidence": "statutory"}
    ],
    "billing_models": ["bm.per_piece", "bm.time_based", "bm.subscription", "bm.package", "bm.mrp_based", "bm.area_based", "bm.commission", "bm.prepaid_recharge"],
    "uses_universal_charges": ["chg.base_price", "chg.mrp", "chg.coupon_discount", "chg.festive_offer_discount", "chg.loyalty_redemption", "chg.special_discount", "chg.convenience_fee", "chg.platform_fee", "chg.card_surcharge", "chg.emi_processing_fee", "chg.tips_gratuity", "chg.service_charge", "chg.advance_adjusted", "chg.deposit_refundable", "chg.round_off", "chg.cgst", "chg.sgst", "chg.igst", "chg.utgst", "chg.gst_tcs", "chg.tds_income_tax", "chg.tax_inclusive_adjustment", "chg.carry_bag"],
    "computation_order": [
        {"step": 1, "name": "Service lines", "formula": "for each service: qty * menu_rate(service, stylist_level, hair_length, duration) + add-ons + surcharges", "output": "services_gross"},
        {"step": 2, "name": "Package / wallet redemptions", "formula": "redeemed lines carried at ₹0 taxable (already taxed at sale); sessions_balance -= qty", "output": "services_chargeable"},
        {"step": 3, "name": "Service discounts", "formula": "member% on eligible services + offers + coupon (on-invoice, pre-supply)", "output": "services_discount"},
        {"step": 4, "name": "Service taxable value", "formula": "services_chargeable - services_discount", "output": "services_taxable"},
        {"step": 5, "name": "Service GST", "formula": "services_taxable * 5% → CGST 2.5% + SGST 2.5% (intra) | IGST 5% (rare: home-service across border)", "output": "services_gst"},
        {"step": 6, "name": "Retail products (MRP inclusive)", "formula": "per SKU: taxable = round(MRP_after_discount * 100/(100+rate),2); tax = MRP_after_discount - taxable; group by rate 5/18", "output": "retail_taxable_by_rate, retail_gst_by_rate"},
        {"step": 7, "name": "Membership / package sale (if any)", "formula": "taxable = price paid (bonus value ignored); GST 5%", "output": "advance_taxable"},
        {"step": 8, "name": "Advance adjustment", "formula": "less booking advance already taxed on receipt voucher (reduce both value and GST)", "output": "net_after_advance"},
        {"step": 9, "name": "Invoice total", "formula": "services_taxable + services_gst + retail_incl + advance_taxable*1.05 - advance_adjusted", "output": "grand_total_before_round"},
        {"step": 10, "name": "Round off", "formula": "round to nearest rupee", "output": "grand_total"},
        {"step": 11, "name": "Payments", "formula": "cash + UPI + card + wallet + gift voucher = grand_total (tip recorded separately)", "output": "payments"}
    ],
    "documents": [
        {"doc": "doc.tax_invoice", "when": "registered salon/gym/spa for every service or sale (B2C invoice may be issued without customer name; consolidated daily invoice allowed for B2C below ₹200 if customer doesn't ask — Rule 46 proviso)", "mandatory": True},
        {"doc": "doc.pos_receipt", "when": "chain POS bill doubling as tax invoice", "mandatory": False},
        {"doc": "doc.receipt_voucher", "when": "advance for bridal/tattoo booking or package/membership sold before service (Rule 50)", "mandatory": True},
        {"doc": "doc.refund_voucher", "when": "advance refunded on cancellation where no service supplied (Rule 51)", "mandatory": False},
        {"doc": "doc.bill_of_supply", "when": "composition (services 6%) or wholly exempt supplier", "mandatory": False},
        {"doc": "doc.cash_memo", "when": "unregistered parlour/barber giving a handwritten slip", "mandatory": False},
        {"doc": "doc.estimate_kacha_bill", "when": "bridal quote / informal slip with no GST", "mandatory": False},
        {"doc": "doc.credit_note", "when": "membership cancellation refund, retail return", "mandatory": False},
        {"doc": "doc.marketplace_settlement", "when": "aggregator payout statement to partner (commission, TCS, kit purchases)", "mandatory": False},
        {"doc": "doc.tcs_certificate", "when": "ECO TCS (GSTR-8) credit visible to registered partner", "mandatory": False}
    ],
    "taxes": [
        {"tax": "tax.gst.cgst", "when": "intra-state services 2.5% / retail 2.5% or 9%", "notes": "5% services without ITC"},
        {"tax": "tax.gst.sgst", "when": "intra-state", "notes": ""},
        {"tax": "tax.gst.utgst", "when": "UTs without legislature (Chandigarh, Ladakh, etc.)", "notes": ""},
        {"tax": "tax.gst.igst", "when": "inter-state (rare; home-service/bridal outside state where supplier is located — place of supply for performance-based services = where performed)", "notes": "sec 12(3)/(4) IGST Act — performance-based services: location where actually performed"},
        {"tax": "tax.gst.tcs_sec52", "when": "aggregator collects 0.5% from registered partners", "notes": ""},
        {"tax": "tax.it.tds", "when": "gym/salon pays trainers/stylists as professionals/contractors (194J/194C → 393); corporate wellness client deducts 194J/194C on bills (verify which)", "notes": "it_1961: 194J/194C; it_2025: 393(1) Table (verify sl. no.)"},
        {"tax": "tax.state.professional_tax", "when": "employer deducts from staff salary (state-wise)", "notes": "not on customer bill"},
        {"tax": "tax.local.trade_licence", "when": "municipal trade/health licence for salons/spas/gyms", "notes": "annual fee, not on bill"}
    ],
    "compliance": [
        {"id": "comp.salon_wellness_fitness.gst_5_no_itc", "name": "5% without ITC — no ITC on rent, products used, equipment", "applies_when": "salon/spa/gym/yoga services from 22 Sep 2025", "detail": "Supplier cannot claim ITC on goods/services used for these services; ITC on traded retail goods still allowed. Mixed suppliers must apportion common ITC (Rule 42/43).", "confidence": "statutory"},
        {"id": "comp.salon_wellness_fitness.shops_establishment", "name": "Shops & Establishments registration", "applies_when": "any premises with staff (state Act)", "detail": "State Shops & Establishments Act registration/intimation; working hours, weekly off, register of employees.", "confidence": "statutory"},
        {"id": "comp.salon_wellness_fitness.trade_health_licence", "name": "Municipal trade / health licence", "applies_when": "salons, spas, gyms in municipal limits", "detail": "E.g. BBMP trade licence (Bengaluru), MCD health trade licence (Delhi), BMC/Mumbai licence under MMC Act sec 394 — names & fees vary; verify.", "confidence": "verify"},
        {"id": "comp.salon_wellness_fitness.spa_regulation", "name": "Spa / massage centre licensing", "applies_when": "massage parlours/spas", "detail": "Several cities require police/municipal spa licence, CCTV, cross-gender massage rules (e.g. Delhi spa guidelines; High Court directions) — verify locally.", "confidence": "verify"},
        {"id": "comp.salon_wellness_fitness.fire_noc", "name": "Fire NOC", "applies_when": "larger gyms/spas, malls, basements", "detail": "State fire service NOC based on area/occupancy.", "confidence": "regional_practice"},
        {"id": "comp.salon_wellness_fitness.legal_metrology_mrp", "name": "Retail at or below MRP", "applies_when": "selling pre-packaged products", "detail": "Legal Metrology (Packaged Commodities) Rules — cannot charge above MRP; salon retail line must not exceed printed MRP.", "confidence": "statutory"},
        {"id": "comp.salon_wellness_fitness.fssai_supplements", "name": "FSSAI registration for supplements", "applies_when": "gym sells protein/supplements", "detail": "FSSAI basic registration/state licence by turnover.", "confidence": "statutory"},
        {"id": "comp.salon_wellness_fitness.consumer_protection", "name": "Consumer protection — rate card & refund terms", "applies_when": "all", "detail": "Display rate list; hidden charges (hygiene kit), non-refundable membership clauses challenged under Consumer Protection Act 2019; CCPA guidelines on service charge (2022) apply by analogy — verify.", "confidence": "verify"},
        {"id": "comp.salon_wellness_fitness.tattoo_hygiene", "name": "Tattoo hygiene & age rules", "applies_when": "tattoo/piercing studios", "detail": "No central statute; some municipalities/health departments issue guidelines (sterilisation, minors consent). Verify locally.", "confidence": "verify"},
        {"id": "comp.salon_wellness_fitness.eco_tcs_registration", "name": "Registration for aggregator partners", "applies_when": "partner supplying through an ECO", "detail": "Sec 24(ix) compulsory registration for suppliers through ECO who must collect TCS, but service suppliers below threshold are exempted (Notification 65/2017-CT — verify).", "confidence": "verify"}
    ],
    "scale_variations": {
        "scale.nano": "One-chair barber / home parlour: price board on wall (cutting ₹50-150, shave ₹30-60), cash/UPI QR, no bill or a hand-written slip, unregistered (< ₹20 L). No GST, no CRM; bridal advance in UPI with WhatsApp confirmation.",
        "scale.micro": "Single unisex salon or local gym: billing app/Excel or printed receipt book; may be GST registered if > ₹20 L or because of aggregator/corporate clients; 5% on services, retail few SKUs; memberships in a register.",
        "scale.small": "2-5 outlets or franchisee of a chain: POS/salon software (Zenoti, Salonist, Dingg type), CRM on mobile, packages and wallets, staff-wise commission reports, retail HSN-wise 5%/18%.",
        "scale.medium": "Regional chain/franchisee group or multi-branch gym: central CRM, gift cards, app bookings, card EMI on annual plans, franchise royalty & marketing fee (18%) invoices from brand.",
        "scale.large": "National chains (salon/gym), premium spas in hotels: multi-state GSTINs, e-invoicing for B2B corporate wellness tie-ups if AATO > ₹5 cr, aggregated gift-card liability, deferred revenue on memberships (Ind AS 115).",
        "scale.enterprise_listed": "Listed fitness/wellness or beauty companies: memberships recognised over time (Ind AS 115) though GST paid upfront; breakage estimates for vouchers/packages; franchise royalty income; ECO & app platform.",
        "scale.government": "Government gyms/yoga centres (sports authority, municipal gyms) charge nominal membership; local authority services may be outside GST or exempt (verify); AYUSH wellness centres free/nominal."
    },
    "role_variations": {
        "role.service_provider": "Bills services at 5% without ITC; issues receipt vouchers for advances.",
        "role.retailer": "Same counter sells products at MRP; ITC on goods purchased for resale allowed; apportion common ITC.",
        "role.franchisee": "Pays franchise fee (one-time) and royalty 4-10% of revenue + marketing fee to brand at 18% — cannot claim ITC on these for the 5% services.",
        "role.franchisor": "Bills royalty/brand fee 18%; may supply products to franchisees (goods at HSN rate).",
        "role.ecommerce_seller": "Home-service partner: invoices customer via app; receives payout net of commission, kit purchases and 0.5% TCS.",
        "role.aggregator": "Platform invoices customer its own platform/convenience fee at 18% and partner its commission at 18%; collects TCS under sec 52."
    },
    "state_variations": [
        {"state": "state.MH", "detail": "Mumbai/Pune: Maharashtra Shops & Establishments (Regulation of Employment) Act 2017 registration; BMC trade licence; Pune/Mumbai spa raids → police licence practices. Professional tax on staff ₹200/month (₹300 Feb).", "terms": ["dadhi", "kesh kartan"], "confidence": "regional_practice"},
        {"state": "state.KA", "detail": "Bengaluru: BBMP trade licence; Karnataka Shops & Commercial Establishments Act 1961; professional tax ₹200/month above salary threshold.", "terms": ["kudalu kattu"], "confidence": "regional_practice"},
        {"state": "state.TN", "detail": "Chennai: Greater Chennai Corporation trade licence; Tamil terms savaram (shave), mudi vettu (haircut); many barber shops run by caste-based traditional workers, cash only.", "terms": ["savaram", "mudi vettu"], "confidence": "regional_practice"},
        {"state": "state.DL", "detail": "Delhi: MCD health trade licence; Delhi spa guidelines (police verification of staff, CCTV) — verify current status; no professional tax in Delhi.", "terms": ["cutting", "facial"], "confidence": "verify"},
        {"state": "state.KL", "detail": "Kerala: strong Ayurveda wellness segment — Ayurveda resorts/clinics; Green Leaf/Olive Leaf classification by Kerala Tourism for Ayurveda centres; treatments by registered Ayurveda doctors may be healthcare-exempt, wellness massage 5%.", "terms": ["uzhichil", "abhyangam", "pizhichil"], "confidence": "regional_practice"},
        {"state": "state.GA", "detail": "Goa: tourist-driven spas, tattoo studios (Baga/Anjuna); Goa Registration of Tourist Trade Act registration may be needed for tourist-facing businesses (verify).", "terms": [], "confidence": "verify"},
        {"state": "state.WB", "detail": "Kolkata: chul kata (haircut), dari kamano (shave); parlour culture strong; professional tax WB slabs on staff.", "terms": ["chul kata", "dari kamano"], "confidence": "regional_practice"},
        {"state": "state.PB", "detail": "Punjab: bridal/wedding makeup heavy season (Nov-Feb); 'vyah' makeup packages; many freelance MUAs on UPI.", "terms": ["vyah makeup"], "confidence": "regional_practice"},
        {"state": "state.UP", "detail": "UP: nano barbers dominant in small towns; 'kating/cutting' at ₹40-80; unregistered.", "terms": ["kating", "hajamat"], "confidence": "regional_practice"},
        {"state": "state.TS", "detail": "Hyderabad: GHMC trade licence; Telugu kshavaram (shave).", "terms": ["kshavaram"], "confidence": "regional_practice"},
        {"state": "state.LA", "detail": "Ladakh (UT without legislature): UTGST instead of SGST.", "terms": [], "confidence": "statutory"},
        {"state": "state.CH", "detail": "Chandigarh (UT): CGST + UTGST.", "terms": [], "confidence": "statutory"}
    ],
    "regional_terms": [
        {"term": "cutting / kating", "lang": "hi_latn", "means": "c:service_fee"},
        {"term": "hajamat", "lang": "hi_latn", "means": "c:service_fee"},
        {"term": "dadhi", "lang": "hi_latn", "means": "c:service_fee"},
        {"term": "champi", "lang": "hi_latn", "means": "c:addon_service"},
        {"term": "maalish", "lang": "hi_latn", "means": "c:spa_massage"},
        {"term": "mehendi (hair)", "lang": "hi_latn", "means": "c:colour_service"},
        {"term": "dulhan makeup", "lang": "hi_latn", "means": "c:bridal_package"},
        {"term": "savaram", "lang": "ta_latn", "means": "c:service_fee"},
        {"term": "mudi vettu", "lang": "ta_latn", "means": "c:service_fee"},
        {"term": "kshavaram", "lang": "te_latn", "means": "c:service_fee"},
        {"term": "chul kata", "lang": "bn_latn", "means": "c:service_fee"},
        {"term": "uzhichil / abhyangam", "lang": "ml_latn", "means": "c:spa_massage"},
        {"term": "kesh kartan", "lang": "mr_latn", "means": "c:service_fee"},
        {"term": "bhaun / eyebrow", "lang": "hi_latn", "means": "c:waxing_per_area"},
        {"term": "series / sittings", "lang": "en", "means": "c:package_sale"}
    ],
    "detection_signals": {
        "strong": ["haircut", "hair spa", "global colour", "root touch up", "keratin", "facial", "clean up", "waxing", "threading", "manicure", "pedicure", "stylist", "bridal makeup", "membership + joining fee + PT", "SAC 999721/999722/999723", "tattoo per sq inch"],
        "medium": ["massage 60 min", "package balance", "sessions remaining", "freeze", "locker", "Zumba", "yoga batch", "trainer"],
        "weak": ["service", "therapist", "member", "wallet"],
        "hsn_prefixes": ["99972", "999721", "999722", "999723", "999729", "3305", "3304", "3303"],
        "units": ["unit.hour", "unit.month", "unit.unit_generic", "unit.piece"],
        "negative": ["consultation fee by MBBS doctor", "OPD", "pet grooming (999792)", "dry cleaning (99971)", "hotel room night", "per kg"]
    },
    "validation_rules": [
        {"id": "rule.salon_wellness_fitness.service_rate_5", "check": "service lines with SAC 99972x carry GST 5% (from 22 Sep 2025); 18% on these is an error unless invoice date < 22 Sep 2025", "severity": "error"},
        {"id": "rule.salon_wellness_fitness.no_itc_claim", "check": "supplier's purchase register: no ITC on salon/gym inputs once 5% no-ITC rate used (except goods for resale)", "severity": "warn"},
        {"id": "rule.salon_wellness_fitness.retail_mrp", "check": "retail line inclusive price <= MRP; taxable = incl*100/(100+rate) ±₹0.02", "severity": "error"},
        {"id": "rule.salon_wellness_fitness.package_balance", "check": "sessions_balance = sessions_total - sessions_used and >= 0", "severity": "error"},
        {"id": "rule.salon_wellness_fitness.redemption_not_taxed", "check": "lines paid by package/series carry zero additional GST", "severity": "error"},
        {"id": "rule.salon_wellness_fitness.gst_arith", "check": "CGST = SGST = round(taxable*rate/2/100,2) per rate group (±₹0.01 each, ±₹1 total)", "severity": "error"},
        {"id": "rule.salon_wellness_fitness.membership_dates", "check": "membership_end = membership_start + term + freeze_days (±1 day)", "severity": "warn"},
        {"id": "rule.salon_wellness_fitness.payment_match", "check": "sum(payments excluding tip) = grand_total (±₹1)", "severity": "error"},
        {"id": "rule.salon_wellness_fitness.voucher_no_gst_at_issue", "check": "gift voucher sale lines carry no GST post Finance Act 2025 change (verify effective date)", "severity": "warn"},
        {"id": "rule.salon_wellness_fitness.unregistered_no_tax", "check": "bill without GSTIN must not show CGST/SGST", "severity": "error"},
        {"id": "rule.salon_wellness_fitness.advance_adjust", "check": "advance adjusted on final invoice <= advance receipts; GST on advance reversed in final invoice", "severity": "warn"}
    ],
    "edge_cases": [
        "Package sold before 22 Sep 2025 at 18% and redeemed after: no re-computation on redemption; refunds of unused value use original rate.",
        "Mixed package with services (5%) and retail kit (18%): split value by stand-alone prices; if a single price with no split, principal-supply test (composite) may push whole to one rate — verify.",
        "Customer redeems package at another branch in another state: branches are distinct persons; inter-branch cross-charge (ISD/cross-charge) needed — verify.",
        "Gym annual plan refunded mid-way: issue credit note for unused portion; GST reversal only if credit note within sec 34 time limit (30 Nov of next FY).",
        "Free trial class / free first haircut: no consideration → no supply; no invoice needed.",
        "Hotel spa charged to room folio: spa service 5%; it's not part of room tariff composite unless packaged (verify).",
        "Stylist renting chair and billing customers directly: salon's invoice is for rent (18%); stylist invoices services (5%) if registered.",
        "Aggregator home-salon booking cancelled by customer: platform charges cancellation fee — whose supply? Usually platform's own fee at 18% (verify).",
        "Unregistered parlour shows '5% GST' on a slip: illegal collection — flag.",
        "Corporate wellness (gym access for employees) billed B2B: 5% no ITC; corporate cannot claim ITC either (sec 17(5)(b) blocks fitness/health club membership).",
        "Tattoo partly done over two sittings with advance: advance taxed on receipt; final invoice nets advance.",
        "Ayurvedic massage by a registered BAMS doctor at a clinic: healthcare exempt; same massage in a spa: 5%.",
        "Card surcharge (2%) added at POS: part of value (sec 15) → taxed at 5%."
    ],
    "related_verticals": ["vert.cosmetics_personal_care", "vert.hotels_hospitality", "vert.healthcare_hospitals_diagnostics", "vert.education_training", "vert.ecommerce_marketplace_seller", "vert.jewellery_bullion"],
    "sources_to_verify": ["CBIC rate notifications effective 22 Sep 2025 (GST 2.0) — heading 9997 beauty & physical well-being services 5% no ITC", "Rate schedule for 3303/3304/3305/3401/2106 post GST 2.0", "Finance Act 2025 omission of sec 12(4)/13(4) CGST Act (vouchers) and related CBIC voucher circular", "CBIC Circular 178/10/2022-GST (cancellation charges, liquidated damages)", "Sec 17(5)(b) CGST Act — blocked ITC on health/fitness club membership", "IGST Act sec 12/13 place of supply for performance-based services", "State Shops & Establishments Acts; city spa guidelines; municipal trade licence schedules"]
}

# ---------------- examples (computed) ----------------
ex = []
# 1 nano barber UP
lines = [("Cutting", 1, 80), ("Shave", 1, 40), ("Champi (head massage)", 1, 50)]
tot = sum(q * r for _, q, r in lines)
ex.append({"title": "Nano barber shop, Kanpur — cash, no bill", "scale": "scale.nano", "state": "state.UP",
           "header": {"document": "doc.estimate_kacha_bill", "registered": False, "payment": "cash/UPI QR", "note": "price board on wall; no slip unless asked"},
           "lines": [{"service": s, "qty": q, "rate": r, "amount": q * r, "gst": 0} for s, q, r in lines],
           "totals": {"total": tot, "gst": 0, "paid_cash": tot},
           "notes": "Turnover ~₹4 L/year, unregistered; no GST may be collected. Recognise as service_fee lines with 'not_applicable' GST."})

# 2 salon chain Bengaluru
svc = [("Haircut - Senior Stylist", 1, 900), ("Global Colour (Long) - Inoa", 1, 3800), ("Hair Spa (Medium)", 1, 1500)]
svc_gross = sum(q * r for _, q, r in svc)
disc = r2(svc_gross * 0.10)
svc_tax = r2(svc_gross - disc)
g = gst_split(svc_tax, 5)
sh_t, sh_g = back_calc(750, 5)
wx_t, wx_g = back_calc(650, 18)
grand = r2(svc_tax + g["cgst"] + g["sgst"] + 750 + 650)
ro = r2(r0(grand) - grand)
ex.append({"title": "Unisex salon franchise, Indiranagar Bengaluru — services 5% + retail 5%/18% with member discount", "scale": "scale.small", "state": "state.KA",
           "header": {"document": "doc.tax_invoice", "invoice_no": "IND/25-26/04812", "date": "2026-11-14", "supplier_gstin": "29AAxxxxxxx1Z5", "customer_mobile": "98450xxxxx", "membership_tier": "gold (10% on services)", "place_of_supply": "29-Karnataka"},
           "lines": [{"service": s, "sac": "999721", "qty": q, "rate": r, "amount": q * r, "gst_rate": 5} for s, q, r in svc] + [
               {"item": "Shampoo 1L (retail)", "hsn": "3305", "mrp_incl": 750, "taxable": sh_t, "gst_rate": 5, "gst": sh_g},
               {"item": "Hair styling wax 100g (retail)", "hsn": "3305", "mrp_incl": 650, "taxable": wx_t, "gst_rate": 18, "gst": wx_g, "note": "rate assumed 18% — verify HSN"}],
           "totals": {"services_gross": svc_gross, "member_discount_10pct": disc, "services_taxable": svc_tax, "cgst_2_5": g["cgst"], "sgst_2_5": g["sgst"],
                      "retail_taxable_5": sh_t, "retail_gst_5": sh_g, "retail_taxable_18": wx_t, "retail_gst_18": wx_g,
                      "grand_total_before_round": grand, "round_off": ro, "grand_total": r0(grand), "paid": {"card": r0(grand)}, "tip_on_card_separate": 200},
           "notes": "Retail GST split shown inside MRP. Retail CGST/SGST each = half of retail_gst. Tip ₹200 to stylist ST07 recorded outside invoice total."})

# 3 gym annual Pune
plan = 18000; join = 1000; pt = 12 * 800
gross = plan + join + pt
offer = 1000  # joining fee waived
tax = gross - offer
g = gst_split(tax, 5)
gt = r2(tax + g["cgst"] + g["sgst"])
ex.append({"title": "Gym annual membership + 12 PT sessions, Baner Pune — joining fee waived", "scale": "scale.micro", "state": "state.MH",
           "header": {"document": "doc.tax_invoice", "invoice_no": "BNR/2627/0317", "date": "2026-10-03", "membership_id": "BNR-1192", "membership_start": "2026-10-03", "membership_end": "2027-10-02", "freeze_allowed_days": 30},
           "lines": [{"item": "Annual membership", "sac": "999723", "amount": plan, "gst_rate": 5},
                     {"item": "Joining fee", "sac": "999723", "amount": join, "gst_rate": 5},
                     {"item": "PT pack 12 sessions @800", "sac": "999723", "qty": 12, "rate": 800, "amount": pt, "gst_rate": 5},
                     {"item": "Offer: joining fee waived", "amount": -offer}],
           "totals": {"gross": gross, "discount": offer, "taxable": tax, "cgst_2_5": g["cgst"], "sgst_2_5": g["sgst"], "grand_total": gt, "payment": "credit card 6-month no-cost EMI (bank subvention borne by gym — separate)"},
           "notes": "Whole year taxed upfront (advance for services). Gym books deferred revenue monthly for accounts but GST is not spread."})

# 4 bridal Delhi with advance
pkg = 45000; trial = 3000; travel = 2500; extra = 2 * 4000
adv = 15000
adv_t, adv_g = back_calc(adv, 5)
total_tax = pkg + trial + travel + extra
bal_tax = r2(total_tax - adv_t)
gb = gst_split(bal_tax, 5)
gfull = gst_split(total_tax, 5)
balance_due = r2(bal_tax + gb["cgst"] + gb["sgst"])
ex.append({"title": "Bridal makeup studio, South Delhi — package with advance adjusted (receipt voucher earlier)", "scale": "scale.micro", "state": "state.DL",
           "header": {"document": "doc.tax_invoice", "invoice_no": "MUA/26-27/041", "date": "2026-12-05", "earlier_receipt_voucher": "RV/26-27/019 dated 2026-09-28 for ₹15,000 incl. GST"},
           "lines": [{"item": "Bridal HD makeup + hairdo + draping (wedding day)", "sac": "999722", "amount": pkg, "gst_rate": 5},
                     {"item": "Makeup trial", "sac": "999722", "amount": trial, "gst_rate": 5},
                     {"item": "Venue travel (Gurugram farmhouse)", "sac": "999722", "amount": travel, "gst_rate": 5, "note": "inter-state performance location: place of supply = Haryana → IGST would apply for this function (verify); simplified here as intra-state"},
                     {"item": "Family makeup x2 @4,000", "sac": "999722", "qty": 2, "rate": 4000, "amount": extra, "gst_rate": 5}],
           "totals": {"taxable_total": total_tax, "gst_on_total": r2(gfull["cgst"] + gfull["sgst"]), "advance_received_incl": adv, "advance_taxable": adv_t, "advance_gst": adv_g,
                      "balance_taxable": bal_tax, "balance_cgst": gb["cgst"], "balance_sgst": gb["sgst"], "balance_due": balance_due, "round_off": r2(r0(balance_due) - balance_due), "balance_paid_upi": r0(balance_due)},
           "notes": "Advance taxed on receipt voucher (₹14,285.71 + ₹714.29). Final invoice shows full value and deducts advance; only the balance GST is paid now. If wedding venue is in Haryana, the service is performed there → IGST; flag."})

# 5 tattoo Goa
size = 16; rate_sq = 450; minimum = 2500; design = 1500
tat = max(minimum, size * rate_sq)
tax = tat + design
g = gst_split(tax, 5)
gt = r2(tax + g["cgst"] + g["sgst"])
ex.append({"title": "Tattoo studio, Anjuna Goa — colour tattoo 16 sq in with design fee", "scale": "scale.micro", "state": "state.GA",
           "header": {"document": "doc.tax_invoice", "invoice_no": "INK/26/233", "date": "2026-12-12", "customer": "walk-in tourist (B2C)"},
           "lines": [{"item": "Custom colour tattoo (forearm) 4x4 in", "sac": "999729", "size_sq_in": size, "rate_per_sq_in": rate_sq, "minimum": minimum, "amount": tat, "gst_rate": 5},
                     {"item": "Custom design fee", "sac": "999729", "amount": design, "gst_rate": 5}],
           "totals": {"taxable": tax, "cgst_2_5": g["cgst"], "sgst_2_5": g["sgst"], "grand_total": gt, "round_off": r2(r0(gt) - gt), "paid": r0(gt)},
           "notes": "Rate 5% assumes tattoo falls in 9997 beauty services entry — verify; some studios charge 18%."})
data["example_invoices"] = ex
v.write(data)
