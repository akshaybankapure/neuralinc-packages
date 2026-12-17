import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[2] / "tools/generators"))
from lib import V, r2, r0, gst_split, back_calc

v = V("financial_services_nbfc")
EX27 = "Notification 12/2017-CT(R) entry 27: interest/discount on loans, advances, deposits exempt (credit-card interest excluded)."

# header
v.hf("entity_type", "Regulated entity type", "enum", ["entity", "RE type"], enum=["bank", "nbfc_icc", "nbfc_mfi", "hfc", "gold_loan_nbfc", "chit_fund", "ffmc_money_changer", "stock_broker", "mf_distributor", "insurance_agent", "insurer", "payment_aggregator", "pawnbroker", "coop_credit_society", "money_lender"])
v.hf("rbi_sebi_licence_no", "Regulator registration no.", "code", ["CoR no", "SEBI reg no", "IRDAI licence", "ARN", "FFMC licence", "pawnbroker licence"], ex=["N-13.0xxxx", "INZ000xxxxxx", "ARN-12345"])
v.hf("loan_account_no", "Loan account number", "code", ["LAN", "loan a/c no", "agreement no", "contract no"], ex=["PL0012345678"])
v.hf("customer_pan", "Customer PAN", "code", ["PAN"], val="AAAAA9999A")
v.hf("ucc", "Unique client code (broker)", "code", ["UCC", "client code", "client ID"])
v.hf("contract_note_no", "Contract note no.", "code", ["CN no", "contract note"])
v.hf("trade_date", "Trade date / settlement no.", "date", ["trade date", "settlement no", "T day"])
v.hf("policy_no", "Policy number", "code", ["policy no", "certificate no", "COI"])
v.hf("policy_period", "Policy period", "string", ["period of insurance", "from-to"])
v.hf("statement_period", "Statement period", "string", ["statement from", "period"])
v.hf("kfs_apr", "Annual percentage rate (KFS)", "percent", ["APR", "annualised rate", "all-in cost"], val="KFS mandatory for retail & MSME loans from 1 Oct 2024; APR includes all fees except contingent charges")
v.hf("place_of_supply", "Place of supply", "code", ["POS", "state"], val="financial services: location of recipient on records (sec 12(12)/(13) IGST); broker often IGST")

# line fields
v.fld("product_type", "Loan / product type", "enum", ["product", "scheme"], req=True, enum=["personal_loan", "business_loan", "lap", "home_loan", "vehicle_loan", "consumer_durable", "gold_loan", "mfi_jlg", "credit_card", "bnpl", "chit", "forex", "equity_delivery", "equity_intraday", "fno", "mutual_fund", "life_insurance", "health_insurance", "motor_insurance", "general_insurance", "bank_account", "pawn"])
v.fld("sanctioned_amount", "Sanctioned amount", "money", ["sanction", "loan amount", "limit"], req=True)
v.fld("disbursed_amount", "Net disbursed amount", "money", ["disbursed", "net disbursal", "amount credited"], val="= sanctioned - upfront deductions")
v.fld("roi_pct", "Rate of interest % p.a.", "percent", ["ROI", "interest rate", "rate"], ex=[10.5, 14, 24])
v.fld("rate_type", "Fixed / floating", "enum", ["rate type"], enum=["fixed", "floating", "flat", "reducing"], val="flat-rate quotes must be converted to reducing APR in KFS")
v.fld("tenure_months", "Tenure (months)", "quantity", ["tenure", "term", "months"], unit="unit.month")
v.fld("emi", "EMI amount", "money", ["EMI", "instalment"], val="EMI = P*r*(1+r)^n/((1+r)^n-1), r=ROI/1200 (±₹1)")
v.fld("emi_date", "EMI due date", "date", ["due date", "EMI date", "cycle date"])
v.fld("principal_component", "Principal component", "money", ["principal"])
v.fld("interest_component", "Interest component", "money", ["interest"])
v.fld("outstanding_principal", "Principal outstanding", "money", ["POS", "outstanding", "balance principal"])
v.fld("dpd", "Days past due", "quantity", ["DPD", "overdue days", "bucket"], unit="unit.day", val="SMA-0 1-30, SMA-1 31-60, SMA-2 61-90, NPA > 90")
v.fld("bounce_count", "EMI bounce count", "quantity", ["bounces", "returns"], unit="unit.unit_generic")
v.fld("gross_weight_g", "Gold gross weight (g)", "quantity", ["gross wt", "GW"], unit="unit.gram")
v.fld("net_weight_g", "Gold net weight (g)", "quantity", ["net wt", "NW"], unit="unit.gram", val="net <= gross; stones/lac deducted")
v.fld("purity_karat", "Gold purity", "enum", ["karat", "purity", "carat"], enum=["24K", "22K", "20K", "18K"], unit="unit.karat")
v.fld("rate_per_gram", "Loan rate per gram / gold valuation rate", "money", ["per gram", "rate/gm", "appraised rate"])
v.fld("ltv_pct", "Loan-to-value %", "percent", ["LTV", "margin"], val="RBI cap 75% for gold loans; tiered higher LTV for small-ticket under 2025 directions (verify)")
v.fld("chit_value", "Chit value", "money", ["chit amount", "chit value", "sala"], al={"ta_latn": ["chit thogai"], "te_latn": ["chit paata"]})
v.fld("chit_subscription", "Monthly subscription", "money", ["instalment", "kist", "subscription"], al={"hi_latn": ["kist", "bhishi hapta"]})
v.fld("chit_ticket_no", "Chit ticket / group no.", "code", ["ticket no", "group", "member no"])
v.fld("auction_discount", "Auction bid discount", "money", ["bid", "discount", "kasar"], val="<= statutory max discount % of chit value (Chit Funds Act — verify cap)")
v.fld("currency_code", "Foreign currency", "code", ["currency", "FCY"], ex=["USD", "AED", "EUR"])
v.fld("fcy_units", "Foreign currency units", "quantity", ["units", "amount FCY"], unit="unit.unit_generic")
v.fld("exchange_rate", "Buy/sell rate", "money", ["rate", "exchange rate"])
v.fld("rbi_reference_rate", "RBI / FBIL reference rate", "money", ["reference rate", "RBI rate", "FBIL"], val="used for Rule 32(2)(a) value")
v.fld("isin", "ISIN / scrip / contract", "code", ["ISIN", "scrip", "symbol", "contract"], ex=["INE002A01018"])
v.fld("trade_side", "Buy / sell", "enum", ["B/S", "side"], enum=["buy", "sell"])
v.fld("trade_qty", "Trade quantity", "quantity", ["qty", "shares", "lots"], unit="unit.unit_generic")
v.fld("trade_price", "Trade price", "money", ["price", "WAP", "rate"])
v.fld("exchange_segment", "Exchange / segment", "enum", ["exchange", "segment"], enum=["NSE_CM", "BSE_CM", "NSE_FO", "BSE_FO", "MCX", "NCDEX", "NSE_CDS"])
v.fld("sum_insured", "Sum insured / IDV", "money", ["SI", "IDV", "cover"])
v.fld("policy_type", "Policy type", "enum", ["plan type"], enum=["individual_life", "individual_health", "family_floater", "group_life", "group_health", "motor_od", "motor_tp", "fire", "marine", "travel", "credit_life_group"], val="individual life/health exempt from 22 Sep 2025; group 18%")
v.fld("card_network", "Card / payment network", "enum", ["network", "mode"], enum=["rupay_debit", "upi_p2m", "visa_debit", "mastercard_debit", "credit_card", "amex", "netbanking", "wallet"])
v.fld("mdr_pct", "MDR %", "percent", ["MDR", "discount rate", "TDR"], val="0 for RuPay debit & BHIM-UPI P2M (PSS Act s.10A / IT s.269SU)")
v.fld("txn_amount", "Transaction amount", "money", ["amount", "txn value"], req=True)

# charges
v.chg("loan_interest", "Interest on loan", "base_value", "Interest on EMI/term/demand loans by banks, NBFCs, HFCs, MFIs, coop societies.", ["interest", "ROI", "interest component", "int"], ["interest", "int.", "roi"], ["formula", "percent_of_base"], "outstanding_principal * ROI/100 * days/365 (daily reducing) | EMI split", "exempt", inv=False, notes=EX27, conf="statutory", al={"hi": ["ब्याज"], "hi_latn": ["byaj", "vyaj", "sood"], "gu_latn": ["vyaj"], "mr_latn": ["vyaj"], "ta_latn": ["vatti"], "te_latn": ["vaddi"], "kn_latn": ["baddi"], "bn_latn": ["sud"], "ml_latn": ["palisa"]}, basis="f:outstanding_principal", edge="Business borrowers deduct 194A TDS (10%) on interest paid to NBFCs (banks exempt) — it_2025 s.393 (verify).")
v.chg("broken_period_interest", "Broken-period / pre-EMI interest", "base_value", "Interest from disbursal to first EMI cycle date; deducted upfront or added to first EMI.", ["broken period interest", "BPI", "pre-EMI interest", "gap interest"], ["broken period", "bpi", "pre-emi"], ["formula"], "principal * ROI/100 * gap_days/365", "exempt", inv=False, notes=EX27, conf="statutory")
v.chg("penal_interest_legacy", "Additional / overdue interest on delayed EMI", "base_value", "Interest on overdue instalments; RBI penal charges framework (from 1 Jan 2024) requires 'penal charges' not added to the rate for new loans.", ["overdue interest", "additional interest", "penal interest", "default interest"], ["overdue interest", "penal interest", "additional interest"], ["formula"], "overdue_amount * rate/100 * days/365", "exempt", inv=False, notes="Circular 102/21/2019-GST: additional interest on delayed EMI is exempt as interest; fixed late fee is not. RBI 'Fair Lending Practice – Penal Charges in Loan Accounts' (Aug 2023) — verify.", conf="verify")
v.chg("processing_fee", "Loan processing fee", "charge", "Upfront fee for appraisal/processing, % of loan with min/max; deducted from disbursal.", ["processing fee", "PF", "processing charges", "admin fee", "upfront fee"], ["processing fee", "processing charge", "pf", "admin fee"], ["percent_of_base", "flat"], "max(min_fee, sanctioned * pf_pct/100) capped at max_fee", "own_rate", 18, sac="997113", itc="available", conf="statutory", al={"hi_latn": ["processing fees", "file charge"]}, basis="f:sanctioned_amount", rng={"pct": [0.5, 3]}, co=["chg.emi_processing_fee"])
v.chg("login_fee", "Login / application fee", "charge", "Non-refundable fee at application (LAP/home loans), adjusted in processing fee.", ["login fee", "application fee", "file login charge"], ["login fee", "application fee"], ["flat"], "flat (₹1,000-10,000)", "own_rate", 18, sac="997113", itc="available")
v.chg("documentation_charges", "Documentation charges", "charge", "Agreement/document preparation fee.", ["documentation charges", "doc charges", "documentation fee"], ["documentation", "doc charges"], ["flat"], "flat", "own_rate", 18, sac="997113", itc="available", co=["chg.documentation_fee"])
v.chg("valuation_legal_fee", "Valuation / technical / legal verification fee", "charge", "Property valuation, legal title search, technical inspection (LAP/home loan).", ["valuation fee", "technical fee", "legal fee", "title search", "vetting charges"], ["valuation", "technical", "legal verification", "title search"], ["flat", "actuals"], "flat or actual empanelled-valuer cost", "own_rate", 18, sac="997113", itc="available", notes="If valuer invoices borrower directly, lender is not supplier.", conf="common_practice")
v.chg("stamp_duty_loan", "Stamp duty on loan agreement / MoD", "reimbursement", "State stamp duty on loan agreement, hypothecation, mortgage by deposit of title deeds; collected from borrower and paid to state.", ["stamp duty", "e-stamp", "franking"], ["stamp duty", "e-stamp", "franking"], ["actuals", "percent_of_base"], "state rate * loan amount (often capped)", "non_gst", inv=False, notes="Pure agent (Rule 33) — excluded from value. Rates vary by state (e.g., MoD in Maharashtra 0.3% capped) — verify.", conf="verify", co=["chg.stamp_duty"])
v.chg("cersai_charges", "CERSAI registration charges", "reimbursement", "Fee for registering security interest on CERSAI, recovered from borrower.", ["CERSAI", "CERSAI charges", "security interest registration"], ["cersai"], ["actuals"], "per registration (₹50/₹100 + GST by CERSAI)", "follows_principal", inv=True, rate=18, sac="997113", notes="Many lenders recover with GST as their own charge; pure-agent treatment possible if conditions met. Verify.", conf="verify")
v.chg("nach_mandate_charges", "NACH / e-mandate / repayment swap charges", "charge", "Mandate registration, swap of repayment instrument, PDC swap.", ["NACH charges", "mandate charges", "swap charges", "ECS charges", "PDC swap"], ["nach", "mandate", "swap", "ecs"], ["flat"], "flat per event", "own_rate", 18, sac="997113", itc="available")
v.chg("emi_bounce_charge", "EMI / cheque / NACH bounce charges", "charge", "Flat fee per dishonoured EMI instrument (₹350-750).", ["bounce charges", "cheque return charges", "dishonour charges", "NACH return", "ECS bounce"], ["bounce", "dishonour", "return charges", "nach return"], ["flat"], "flat per bounce", "outside_scope", rate=18, inv=False, notes="CBIC Circular 178/10/2022-GST: fine/penalty for cheque dishonour is not consideration → no GST; Dec 2024 clarification that RBI-framework penal charges by REs are not taxable (verify circular no.). Many lenders still levy 18% — flag.", conf="verify", basis="f:bounce_count", al={"hi_latn": ["bounce charge", "cheque wapas"]})
v.chg("penal_charges", "Penal charges (RBI framework)", "charge", "Flat penal charge for non-compliance of loan terms (delay, covenant breach) — not capitalised, no interest on it.", ["penal charges", "late payment charges", "LPC", "default charges"], ["penal charge", "late payment charge", "lpc"], ["flat", "percent_of_base"], "per KFS schedule; reasonable & proportionate", "outside_scope", rate=18, inv=False, notes="GST Council 55th meeting recommended no GST on penal charges levied by RBI-regulated entities; CBIC circular (Dec 2024/Jan 2025 — verify).", conf="verify")
v.chg("foreclosure_charges", "Foreclosure / pre-closure charges", "charge", "Fee on full prepayment (2-5% of outstanding) — prohibited on floating-rate loans to individuals (non-business) and, under RBI 2025 directions, many MSE loans sanctioned from 1 Jan 2026 (verify).", ["foreclosure charges", "pre-closure", "prepayment penalty", "FC charges"], ["foreclosure", "pre-closure", "preclosure", "prepayment"], ["percent_of_base"], "outstanding_principal * fc_pct/100", "own_rate", 18, sac="997113", itc="available", notes="Most lenders charge 18%; Circular 178/10/2022 discussion and rulings differ — verify.", conf="verify", basis="f:outstanding_principal")
v.chg("part_prepayment_charges", "Part-prepayment charges", "charge", "Fee on part prepayment above free limit.", ["part prepayment", "part payment charges"], ["part prepayment", "part payment"], ["percent_of_base"], "prepaid_amount * pct/100", "own_rate", 18, sac="997113", itc="available", conf="verify")
v.chg("statement_noc_charges", "Statement / duplicate NOC / document retrieval charges", "charge", "Duplicate statement, amortisation schedule, NOC, list of documents, original document retrieval.", ["statement charges", "duplicate NOC", "foreclosure letter", "document retrieval", "SOA charges"], ["statement charge", "noc", "document retrieval", "duplicate"], ["flat"], "flat per request", "own_rate", 18, sac="997113", itc="available")
v.chg("repossession_collection", "Repossession / collection / legal charges", "charge", "Recovery costs debited to borrower (repossession agency, legal notice, SARFAESI).", ["repossession charges", "collection charges", "legal charges", "recovery charges", "parking charges"], ["repossession", "collection charge", "legal charge", "recovery"], ["actuals", "flat"], "actual cost recovered", "own_rate", 18, sac="997113", itc="available", notes="Recovery agent services to banks/NBFCs are under RCM (lender pays). Debit to borrower — verify GST treatment.", conf="verify")
v.chg("insurance_premium_crosssell", "Insurance premium funded / collected with loan", "reimbursement", "Credit-life / health / asset insurance premium collected and remitted to insurer; often funded into loan.", ["insurance", "credit shield", "loan protection", "insurance premium"], ["insurance premium", "credit shield", "loan protect", "life cover"], ["actuals"], "premium as per insurer COI (incl. insurer's GST)", "not_applicable", inv=False, notes="Lender is not supplier; insurer charges GST — 18% on group credit-life; individual life/health policies exempt from 22 Sep 2025.", conf="verify")
v.chg("insurance_commission_corporate_agent", "Insurance commission earned (corporate agent / bank)", "base_value", "Commission from insurer to bank/NBFC as corporate agent.", ["insurance commission", "corporate agency commission", "bancassurance fee"], ["insurance commission", "corporate agent", "bancassurance"], ["percent_of_base"], "premium * IRDAI commission % (EoM framework 2023)", "rcm", rate=18, sac="997161", itc="available", notes="RCM applies to services by insurance agents to insurers — whether corporate agents fall within it: verify; banks frequently pay forward charge.", conf="verify", roles=["role.commission_agent"])
v.chg("dsa_commission", "DSA / connector payout", "base_value", "Commission paid by lender to direct selling agents/connectors.", ["DSA payout", "connector fee", "sourcing commission"], ["dsa", "connector", "payout"], ["percent_of_base"], "disbursed * payout_pct", "rcm", rate=18, sac="997119", itc="available", notes="RCM on DSA services (other than body corporate/firm/LLP) to banks/NBFCs; corporate DSAs forward charge. TDS 194H 2% (→ s.393).", conf="verify")
v.chg("gold_appraisal_charge", "Gold appraisal / valuation charge", "charge", "Fee for appraising pledged gold (purity/weight testing).", ["appraisal charges", "valuation charges", "assaying fee", "touch testing"], ["appraisal", "valuation charge", "assay"], ["flat", "percent_of_base"], "flat per packet | pct of loan", "own_rate", 18, sac="997113", itc="available", conf="common_practice", al={"ml_latn": ["mathippu charge"], "ta_latn": ["mathippeedu"]}, co=["f:net_weight_g"])
v.chg("gold_loan_interest_slab", "Gold loan interest (scheme slab / rebate)", "base_value", "Scheme rates rising with tenure/LTV; rebate if paid monthly.", ["gold loan interest", "scheme interest", "interest rebate"], ["gold loan", "scheme", "rebate"], ["slab", "formula"], "principal * slab_rate(days, LTV)/100 * days/365 - rebate", "exempt", inv=False, notes=EX27, conf="statutory", basis="f:ltv_pct")
v.chg("gold_auction_sale", "Auction of pledged gold (default)", "base_value", "Lender auctions ornaments after notice; surplus refunded to borrower, shortfall recovered.", ["auction", "gold auction", "public auction", "auction proceeds"], ["auction", "auction notice", "surplus"], ["formula"], "auction_price; surplus = price - (principal+interest+charges)", "own_rate", 3, sac="7113", itc="available", notes="Sale of repossessed goods by lender is a supply of goods (3%). Rule 32(6) valuation for repossessed goods sold to unregistered buyers — applicability to pledged gold: verify.", conf="verify")
v.chg("auction_notice_charges", "Auction notice / advertisement charges", "charge", "Registered-post notices, newspaper ads recovered from borrower.", ["notice charges", "auction notice", "advertisement charges"], ["notice charge", "advertisement"], ["actuals"], "actual cost", "own_rate", 18, sac="997113", itc="available", conf="verify")
v.chg("mfi_processing_fee", "Microfinance processing fee", "charge", "JLG/SHG loan processing fee (~1%).", ["processing fee", "MFI fee", "loan fee"], ["processing fee", "jlg", "group loan"], ["percent_of_base"], "loan * 1%", "own_rate", 18, sac="997113", itc="available", notes="RBI MFI Directions 2022: pricing disclosed via fact sheet; no prepayment penalty on microfinance loans.", conf="statutory")
v.chg("credit_card_finance_charges", "Credit card finance charges / interest", "base_value", "Interest on revolving balance (3-3.75% p.m.).", ["finance charges", "interest", "revolving interest"], ["finance charge", "revolving"], ["formula"], "avg_daily_balance * monthly_rate", "own_rate", 18, sac="997113", itc="available", notes="Credit-card interest is excluded from the interest exemption → 18%.", conf="statutory")
v.chg("credit_card_fees", "Credit card fees (annual, late, cash advance, over-limit, forex markup)", "charge", "Card fee schedule items.", ["annual fee", "late payment fee", "cash advance fee", "over limit fee", "forex markup", "fuel surcharge"], ["annual fee", "late fee", "cash advance", "overlimit", "markup"], ["flat", "percent_of_base", "slab"], "per schedule (late fee by balance slab)", "own_rate", 18, sac="997113", itc="available", conf="statutory")
v.chg("chit_subscription", "Chit subscription (instalment)", "payment", "Member's periodic contribution — not consideration for a service.", ["subscription", "instalment", "kist", "chit amount"], ["subscription", "instalment", "kist"], ["flat"], "chit_value / members - dividend", "not_applicable", inv=False, conf="common_practice", al={"hi_latn": ["kist", "bishi", "bhishi"], "ta_latn": ["chit kattu"], "te_latn": ["chit kattu"], "ml_latn": ["kuri"]}, basis="f:chit_subscription")
v.chg("chit_foreman_commission", "Foreman's commission", "base_value", "Commission retained by foreman from the prize/discount each instalment; Chit Funds Act cap raised to 7% by 2019 amendment.", ["foreman commission", "commission", "company commission"], ["foreman", "commission"], ["percent_of_base"], "chit_value * commission_pct/100 (<= 7%)", "own_rate", 18, sac="997119", itc="available", notes="Pre-22 Sep 2025: 12%. Post GST 2.0 rate for chit fund services — verify (18% assumed). ITC position under old 12% entry was restricted.", conf="verify", basis="f:chit_value")
v.chg("chit_dividend", "Dividend (share of discount)", "informational", "Discount less foreman commission, distributed equally to members; reduces next subscription.", ["dividend", "labham", "share of discount"], ["dividend", "share of discount"], ["formula"], "(auction_discount - foreman_commission) / members", "not_applicable", inv=False, conf="common_practice")
v.chg("chit_prize_amount", "Prize amount (to winning bidder)", "payment", "Chit value less bid discount paid to auction winner (against security).", ["prize amount", "prized money", "bid amount payable"], ["prize amount", "prized"], ["formula"], "chit_value - auction_discount", "not_applicable", inv=False, basis="f:auction_discount")
v.chg("forex_exchange_value", "Money-changing — value of supply (Rule 32(2))", "base_value", "Taxable value of currency exchange: (a) |rate - RBI ref rate| × units; or (b) optional slab: 1% of gross up to ₹1 L (min ₹250); ₹1,000 + 0.5% of amount over ₹1 L up to ₹10 L; ₹5,000 + 0.1% over ₹10 L, max ₹60,000.", ["exchange", "currency exchange", "money changing", "forex"], ["forex", "currency", "money changer", "rbi reference"], ["formula", "slab"], "(a) abs(rate - ref_rate) * units | (b) slab on gross INR", "own_rate", 18, sac="997157", itc="available", notes="CGST Rule 32(2); where RBI ref rate unavailable under (a), 1% of gross INR. Option (b) once chosen applies for the FY.", conf="statutory", basis="f:rbi_reference_rate", co=["f:currency_code", "f:fcy_units"])
v.chg("forex_card_fees", "Forex card issuance / reload / remittance fee", "charge", "Card issue, reload, wire-transfer, SWIFT fees.", ["card issuance fee", "reload fee", "remittance charges", "SWIFT charges"], ["issuance", "reload", "swift", "remittance fee"], ["flat"], "flat", "own_rate", 18, sac="997157", itc="available")
v.chg("lrs_tcs", "TCS on LRS remittance / forex purchase", "tax_withholding", "TCS on foreign remittance under LRS above threshold (education/medical lower rates); 206C(1G) → s.394.", ["TCS", "TCS on LRS", "tax collected at source"], ["tcs", "lrs"], ["percent_of_base"], "(remittance - ₹10 L threshold) * rate (20% general; 5% education/medical; nil for education loan)", "not_applicable", inv=False, notes="it_1961: 206C(1G); it_2025: 394 Table (verify sl. no.). Rates/threshold per Finance Act 2025; Budget 2026-27 changes — verify.", conf="verify", co=["chg.tcs_income_tax"])
v.chg("brokerage", "Brokerage", "base_value", "Broker's fee per trade: % of turnover or flat per order (discount brokers ₹20/order; delivery often ₹0).", ["brokerage", "brok", "commission"], ["brokerage", "brok."], ["percent_of_base", "flat"], "min(turnover * brok_pct/100, flat_cap) per order", "own_rate", 18, sac="997152", itc="available", conf="statutory", al={"gu_latn": ["dalali"], "hi_latn": ["dalali"]}, basis="f:trade_price", rng={"pct_delivery_fullservice": [0.1, 0.5], "INR_per_order_discount": [0, 20]})
v.chg("exchange_txn_charges", "Exchange transaction charges", "charge", "Exchange fee passed through by broker; uniform flat rates per segment since 1 Oct 2024 (e.g., NSE cash ~0.00297% — verify).", ["exchange transaction charges", "ETC", "txn charges", "turnover charges"], ["exchange transaction", "txn charges", "turnover charges"], ["percent_of_base"], "turnover * etc_rate", "follows_principal", 18, sac="997152", itc="available", notes="Included in GST base by brokers.", conf="verify")
v.chg("sebi_turnover_fee", "SEBI turnover fee", "charge", "₹10 per crore of turnover (0.0001%).", ["SEBI fee", "SEBI turnover fees"], ["sebi fee", "sebi turnover"], ["percent_of_base"], "turnover * 10 / 1e7", "follows_principal", 18, sac="997152", itc="available", notes="GST charged on it by brokers.", conf="statutory")
v.chg("ipft_clearing_charges", "IPFT / clearing charges", "charge", "Investor Protection Fund Trust charge (₹10/crore NSE) and clearing member charges.", ["IPFT", "clearing charges", "investor protection"], ["ipft", "clearing charge"], ["percent_of_base"], "turnover * rate", "follows_principal", 18, sac="997152", itc="available", conf="verify")
v.chg("stt", "Securities Transaction Tax (STT) / CTT", "tax", "Central levy on securities trades: delivery 0.1% buy & sell; intraday 0.025% sell; options 0.1% of premium sell; futures 0.02% sell (rates per Finance (No.2) Act 2024; Budget 2026-27 changes — verify). CTT 0.01% on non-agri commodity futures.", ["STT", "securities transaction tax", "CTT"], ["stt", "ctt", "securities transaction tax"], ["percent_of_base"], "turnover * stt_rate(segment, side)", "non_gst", inv=False, notes="Not part of GST base.", conf="verify", basis="f:exchange_segment")
v.chg("stamp_duty_securities", "Stamp duty on securities (buyer)", "tax", "Collected centrally by exchanges since 1 Jul 2020: delivery 0.015%, intraday & futures 0.002%/0.003%, options 0.003% of premium — buyer only.", ["stamp duty", "stamp charges"], ["stamp duty"], ["percent_of_base"], "buy_turnover * stamp_rate(segment)", "non_gst", inv=False, notes="Indian Stamp Act as amended 2019/2020 — rates verify.", conf="verify", co=["chg.stamp_duty"])
v.chg("dp_charges", "DP charges (demat debit on sell)", "charge", "Depository participant charge per scrip sold (CDSL/NSDL fee + DP fee).", ["DP charges", "demat charges", "depository charges"], ["dp charge", "demat"], ["flat"], "per ISIN per sell day", "own_rate", 18, sac="997154", itc="available", conf="common_practice")
v.chg("delayed_payment_charges_broker", "Delayed payment / MTF interest (broker)", "charge", "Interest on debit balance / margin trading funding (12-18% p.a.).", ["DPC", "delayed payment charges", "MTF interest", "interest on debit balance"], ["dpc", "delayed payment", "mtf"], ["formula"], "debit_balance * rate/100 * days/365", "own_rate", 18, sac="997152", itc="available", notes="Brokers generally charge GST treating it as charge, not interest on loan — MTF interest exemption view possible. Verify.", conf="verify")
v.chg("call_trade_squareoff", "Call & trade / auto square-off charges", "charge", "Dealer-assisted order, RMS auto square-off fees.", ["call and trade", "auto square off", "RMS square off"], ["call & trade", "square off", "call and trade"], ["flat"], "flat per order (₹20-50)", "own_rate", 18, sac="997152", itc="available")
v.chg("mf_distributor_commission", "Mutual fund distributor commission (trail / upfront)", "base_value", "Trail commission from AMC to ARN holder.", ["trail commission", "brokerage from AMC", "MFD commission"], ["trail", "arn", "amc commission"], ["percent_of_base"], "AUM * trail_pct/100 / 12 per month", "own_rate", 18, sac="997152", itc="available", notes="Forward charge (distributor pays if registered; below ₹20 L exempt from registration). No RCM for MF distributors. TDS 194H 2% by AMC (→ s.393).", conf="verify", roles=["role.commission_agent"])
v.chg("insurance_agent_commission", "Insurance agent commission", "base_value", "Commission to individual agents (POSP/agent) from insurer.", ["agent commission", "insurance commission", "POSP payout"], ["agent commission", "posp"], ["percent_of_base"], "premium * commission %", "rcm", rate=18, sac="997161", itc="available", notes="RCM — insurer pays GST on services of insurance agents (Notification 13/2017-CT(R)). Agent's statement shows no GST. TDS 194D (→ s.393, verify).", conf="statutory", roles=["role.commission_agent"])
v.chg("insurance_broker_fee", "Insurance broker remuneration", "base_value", "IRDAI-licensed broker's remuneration from insurer.", ["broker remuneration", "brokerage", "reward"], ["broker remuneration", "insurance broker"], ["percent_of_base"], "premium * %", "own_rate", 18, sac="997161", itc="available", notes="Forward charge (brokers not under agent RCM).", conf="common_practice")
v.chg("premium_individual_life_health", "Premium — individual life / health insurance", "base_value", "Individual life (term, endowment, ULIP), individual health, family floater, senior citizen policies and their reinsurance.", ["premium", "term plan", "health policy", "mediclaim", "family floater"], ["premium", "term", "mediclaim", "health insurance", "family floater"], ["flat"], "premium per insurer table", "exempt", inv=False, notes="Exempt from 22 Sep 2025 (GST 2.0). Insurer loses ITC on related inputs.", conf="statutory", basis="f:policy_type")
v.chg("premium_general_insurance", "Premium — general / group insurance", "base_value", "Motor OD, fire, marine, travel, group health/life, commercial lines.", ["premium", "OD premium", "fire premium", "group mediclaim", "travel insurance"], ["premium", "own damage", "fire", "marine", "group health"], ["flat", "percent_of_base"], "sum_insured * rate - discounts (NCB)", "own_rate", 18, sac="997136", itc="available", notes="Group policies remain 18% (verify any GST 2.0 change).", conf="verify", basis="f:sum_insured")
v.chg("premium_motor_tp", "Premium — motor third-party liability", "base_value", "IRDAI-notified TP premium by vehicle class.", ["TP premium", "third party", "liability premium", "Act only"], ["third party", "tp premium", "liability"], ["flat"], "IRDAI TP table[cc/kW, vehicle type]", "own_rate", 18, sac="997133", itc="available", notes="TP for goods carriages had a concessional rate (12% pre-GST 2.0) — now 5%? verify.", conf="verify")
v.chg("ncb_discount", "No-claim bonus (NCB) discount", "discount", "20-50% discount on OD premium for claim-free years.", ["NCB", "no claim bonus"], ["ncb", "no claim"], ["percent_of_line"], "od_premium * ncb_pct", "not_applicable", inv=False, conf="statutory")
v.chg("bank_account_charges", "Bank account / service charges", "charge", "Non-maintenance of minimum balance, cheque book, DD/PO commission, SMS alerts, IMPS, debit-card annual fee, locker rent, cash handling.", ["service charges", "MAB charges", "min balance charges", "cheque book charges", "SMS charges", "locker rent", "debit card fee"], ["service charge", "mab", "min bal", "chq book", "sms chg", "locker rent", "dc fee"], ["flat", "slab"], "per bank tariff", "own_rate", 18, sac="997112", itc="available", notes="Banks levy 18%; free services to customers maintaining balance are not taxed (CBIC clarification — verify).", conf="common_practice")
v.chg("atm_interchange_fee", "ATM transaction charges beyond free limit", "charge", "Per transaction beyond free ATM uses (₹23 max from 1 May 2025 per RBI).", ["ATM charges", "ATM txn fee", "interchange"], ["atm", "atm charges"], ["per_unit"], "excess_txns * ₹23 + GST", "own_rate", 18, sac="997112", itc="available", conf="verify")
v.chg("mdr", "Merchant discount rate (MDR) — PA / acquirer", "deduction", "Fee deducted from merchant settlement for card/wallet/netbanking; zero on RuPay debit & BHIM-UPI P2M.", ["MDR", "TDR", "discount rate", "PG charges", "gateway fee"], ["mdr", "tdr", "pg charges", "gateway fee"], ["percent_of_base"], "txn_amount * mdr_pct/100 (+18% GST); 0 for RuPay debit/UPI P2M", "own_rate", 18, sac="997158", itc="available", notes="Zero MDR mandate: PSS Act s.10A / IT Act s.269SU (from 1 Jan 2020). Acquiring-bank exemption for settlement ≤ ₹2,000 per card txn (entry 34) — applicability to PAs debated — verify.", conf="verify", basis="f:mdr_pct", co=["f:card_network"])
v.chg("pawn_interest", "Pawnbroker interest (per month)", "base_value", "Interest on pledge, usually per month with part-month counted as full month or min 15 days; capped by state Money-Lenders/Pawnbrokers Acts.", ["vatti", "byaj", "interest per month", "pawn interest"], ["vatti", "byaj", "per month", "pawn"], ["formula", "slab"], "loan * monthly_rate * months (part month rounding per state rules)", "exempt", inv=False, notes=EX27 + " Interest caps notified by state govts — verify current caps.", conf="verify", al={"ta_latn": ["vatti", "adagu"], "hi_latn": ["byaj", "girvi"], "gu_latn": ["vyaj", "girvi"], "mwr_latn": ["byaj", "girvi"], "te_latn": ["vaddi", "kuduva"], "kn_latn": ["baddi", "adavu"], "ml_latn": ["palisa", "panayam"], "mr_latn": ["vyaj", "gahan"]}, scales=["scale.nano", "scale.micro"])
v.chg("pawn_ticket_charges", "Pawn ticket / form charges", "charge", "Small fee for pawn ticket/packet.", ["ticket charges", "form charges", "packet charges"], ["ticket", "packet charge"], ["flat"], "flat (₹5-50)", "own_rate", 18, sac="997113", itc="available", notes="State Acts often prohibit charges beyond permitted interest — verify; nano pawnbrokers are unregistered for GST.", conf="verify", scales=["scale.nano"])
v.chg("coop_share_capital", "Co-operative society share capital / thrift deposit", "deposit", "Share money and compulsory thrift deposits of members.", ["share capital", "share money", "thrift deposit", "compulsory deposit"], ["share capital", "thrift", "share money"], ["flat"], "per bye-laws", "not_applicable", inv=False, notes="Capital contribution — not a supply.", conf="common_practice")
v.chg("coop_admission_fee", "Co-operative admission / membership fee", "charge", "Entrance/admission fee and service charges to members.", ["admission fee", "entrance fee", "membership fee"], ["admission fee", "entrance fee"], ["flat"], "flat", "own_rate", 18, sac="997119", itc="available", notes="Post sec 7(1)(aa) (retrospective from 1 Jul 2017), services by a society to members are supply; small societies below threshold unregistered. Verify.", conf="verify")
v.chg("loan_disbursal_deduction_summary", "Upfront deductions from disbursal", "deduction", "Processing fee + GST, documentation, insurance, stamp duty, BPI deducted before crediting borrower.", ["deductions", "net disbursal", "less charges"], ["net disbursal", "deductions"], ["formula"], "sanctioned - (PF+GST) - doc - insurance - stamp - BPI", "not_applicable", inv=False, conf="common_practice", basis="f:disbursed_amount")

data = {
    "id": "vert.financial_services_nbfc",
    "name": "Banking, NBFC lending, gold loans, microfinance, chit funds, forex, broking, insurance distribution, payments, pawnbroking",
    "sector": "services",
    "summary": "Financial-services billing is mostly statements, not invoices: interest (exempt under entry 27 of Notification 12/2017-CT(R), except credit-card interest) sits beside taxable fees at 18% (processing, documentation, foreclosure, bank service charges, brokerage, MDR). Specific valuation rules apply: money changers (Rule 32(2) slabs), stock brokers (contract note with STT and stamp duty outside GST), insurance (individual life & health exempt from 22 Sep 2025; general/group 18%; agent commission under RCM), chit funds (GST only on foreman's commission — rate verify). RBI's penal-charges framework (2024) and the Dec 2024 GST clarification remove GST from penal charges (verify). Gold loans and pawnbrokers price by weight/purity with LTV caps and state-law interest ceilings; nano pawnbrokers and money-lenders keep pawn tickets and ledgers only.",
    "subsegments": [
        {"id": "vert.financial_services_nbfc.nbfc_retail_lending", "name": "NBFC / bank retail & MSME loans", "notes": "Personal, business, LAP, vehicle, consumer durable, BNPL.", "billing_specifics": ["KFS with APR before sanction", "Upfront deductions (PF+GST, docs, insurance, stamp, BPI)", "Monthly EMI with principal/interest split", "Fee invoices at 18% (often monthly consolidated)", "Penal charges per RBI framework", "Foreclosure letter with charges"]},
        {"id": "vert.financial_services_nbfc.gold_loan", "name": "Gold loan NBFCs & bank gold loans", "notes": "Muthoot, Manappuram-type; banks; coop banks.", "billing_specifics": ["Pledge/pawn ticket with gross/net wt, purity, rate per gram, LTV", "Appraisal charges 18%", "Scheme-based interest slabs with rebate", "Auction after notice; surplus refund"]},
        {"id": "vert.financial_services_nbfc.microfinance", "name": "Microfinance (JLG/SHG)", "notes": "NBFC-MFIs, SFBs.", "billing_specifics": ["Weekly/fortnightly collection sheets at centre meetings", "Processing fee ~1% + GST", "Group credit-life insurance premium (18%)", "Loan card (passbook) in local language"]},
        {"id": "vert.financial_services_nbfc.chit_fund", "name": "Registered chit funds", "notes": "Shriram, Margadarsi, KSFE (Kerala govt), local registered chits; unregistered 'bhishi' in MH.", "billing_specifics": ["Monthly subscription less dividend", "Auction with bid discount", "Foreman commission (≤7%) taxable", "Prize money against surety"]},
        {"id": "vert.financial_services_nbfc.money_changer", "name": "FFMCs / AD Cat-II money changers", "notes": "Thomas Cook, airport counters, local FFMCs.", "billing_specifics": ["Encashment/purchase certificate", "GST on Rule 32(2) value not on full amount", "LRS TCS for remittances/cards", "PAN & passport KYC"]},
        {"id": "vert.financial_services_nbfc.stock_broker", "name": "Stock & commodity brokers / depository participants", "notes": "Full-service and discount brokers.", "billing_specifics": ["Contract note within 24 h of trade (SEBI format)", "Brokerage + exchange txn + SEBI fee + IPFT + GST 18%", "STT and stamp duty shown separately (non-GST)", "DP charges on sell", "Global/annual P&L statements"]},
        {"id": "vert.financial_services_nbfc.mf_distributor", "name": "Mutual fund distributors (ARN holders)", "notes": "Individuals to national distributors.", "billing_specifics": ["Monthly commission statement from AMC/CAMS/KFin", "Self-invoice to AMC with GST if registered", "TDS 194H"]},
        {"id": "vert.financial_services_nbfc.insurance_distribution", "name": "Insurance agents, POSPs, brokers, corporate agents", "notes": "", "billing_specifics": ["Agent: commission statement, RCM by insurer", "Broker: tax invoice to insurer at 18%", "Bank/NBFC corporate agents: verify RCM vs forward"]},
        {"id": "vert.financial_services_nbfc.insurer_premium", "name": "Insurance premium receipts/invoices", "notes": "Life, health, general insurers.", "billing_specifics": ["Individual life/health premium exempt (22 Sep 2025)", "Motor OD+TP+PA with NCB, 18%", "Group policies 18%", "Premium receipt doubles as tax invoice"]},
        {"id": "vert.financial_services_nbfc.bank_charges", "name": "Banks — account & transaction charges", "notes": "", "billing_specifics": ["Charges debited in passbook with GST lines", "Monthly/quarterly GST invoice on request or in statement", "ATM interchange beyond free limit"]},
        {"id": "vert.financial_services_nbfc.payment_aggregator", "name": "Payment aggregators / gateways / POS acquirers", "notes": "", "billing_specifics": ["Settlement report: gross, MDR, GST on MDR, net", "Zero MDR on RuPay debit & UPI P2M", "Monthly tax invoice for fees", "Chargeback / refund adjustments"]},
        {"id": "vert.financial_services_nbfc.pawnbroker", "name": "Licensed pawnbrokers / money-lenders", "notes": "Marwari/Gujarati/Chettiar traditions; licensed under state Acts.", "billing_specifics": ["Pawn ticket in local language with article description", "Interest per month, capped by state", "Redemption period (often 12 months) then auction notice", "Mostly cash; GST-unregistered (interest exempt)"]},
        {"id": "vert.financial_services_nbfc.coop_credit_society", "name": "Co-operative credit societies / PACS / urban coop banks", "notes": "", "billing_specifics": ["Share capital & thrift deposits", "Interest exempt", "Admission fees/services to members taxable post sec 7(1)(aa) (verify)", "Passbook entries"]}
    ],
    "typical_roles": ["role.service_provider", "role.commission_agent", "role.broker", "role.aggregator", "role.cooperative_society", "role.auctioneer"],
    "typical_channels": ["chan.walk_in_counter", "chan.door_to_door", "chan.d2c_website", "chan.b2b_credit", "chan.tele_order", "chan.dealer_network", "chan.auction"],
    "hsn_sac": [
        {"code": "997112", "description": "Deposit services (bank account services)", "gst_rate_pct": 18, "notes": "Interest on deposits exempt", "confidence": "common_practice"},
        {"code": "997113", "description": "Credit-granting services incl. loan fees, credit cards", "gst_rate_pct": 18, "notes": "Interest exempt (entry 27); credit-card interest 18%", "confidence": "statutory"},
        {"code": "997114", "description": "Financial leasing", "gst_rate_pct": 18, "notes": "", "confidence": "common_practice"},
        {"code": "997119", "description": "Other financial services (chit fund foreman, coop services)", "gst_rate_pct": 18, "notes": "Chit fund rate post GST 2.0 — verify (12% earlier)", "confidence": "verify"},
        {"code": "997131", "description": "Life insurance services", "gst_rate_pct": 0, "notes": "Individual policies exempt from 22 Sep 2025; group 18%", "confidence": "statutory"},
        {"code": "997132", "description": "Accident and health insurance", "gst_rate_pct": 0, "notes": "Individual exempt; group 18%", "confidence": "statutory"},
        {"code": "997133", "description": "Motor vehicle insurance", "gst_rate_pct": 18, "notes": "Goods-carriage TP concessional — verify", "confidence": "verify"},
        {"code": "997136", "description": "Other property insurance", "gst_rate_pct": 18, "notes": "", "confidence": "common_practice"},
        {"code": "997152", "description": "Brokerage and related securities & commodities services", "gst_rate_pct": 18, "notes": "", "confidence": "statutory"},
        {"code": "997154", "description": "Trust and custody (depository) services", "gst_rate_pct": 18, "notes": "", "confidence": "common_practice"},
        {"code": "997157", "description": "Foreign exchange services", "gst_rate_pct": 18, "notes": "Value per Rule 32(2)", "confidence": "statutory"},
        {"code": "997158", "description": "Financial transaction processing & clearing (PA/PG, MDR)", "gst_rate_pct": 18, "notes": "", "confidence": "common_practice"},
        {"code": "997161", "description": "Insurance brokerage and agency", "gst_rate_pct": 18, "notes": "Agents under RCM", "confidence": "statutory"},
        {"code": "7113", "description": "Auctioned gold jewellery", "gst_rate_pct": 3, "notes": "", "confidence": "statutory"}
    ],
    "billing_models": ["bm.emi_instalment", "bm.percentage_of_value", "bm.commission", "bm.running_account", "bm.weight_based", "bm.auction", "bm.subscription", "bm.contract_rate"],
    "uses_universal_charges": ["chg.emi_processing_fee", "chg.documentation_fee", "chg.stamp_duty", "chg.late_payment_interest", "chg.bank_charges", "chg.card_surcharge", "chg.brokerage_commission", "chg.reimbursement_pure_agent", "chg.convenience_fee", "chg.cgst", "chg.sgst", "chg.igst", "chg.utgst", "chg.tds_income_tax", "chg.tcs_income_tax", "chg.round_off", "chg.previous_balance"],
    "computation_order": [
        {"step": 1, "name": "EMI", "formula": "r = ROI/1200; EMI = P*r*(1+r)^n / ((1+r)^n - 1)", "output": "emi"},
        {"step": 2, "name": "Amortisation", "formula": "interest_k = outstanding_{k-1} * r; principal_k = EMI - interest_k; outstanding_k = outstanding_{k-1} - principal_k", "output": "schedule"},
        {"step": 3, "name": "Upfront fees & GST", "formula": "PF = clamp(P*pf%, min, max); GST 18% on PF, documentation, valuation; stamp duty/CERSAI as pass-through", "output": "upfront_charges"},
        {"step": 4, "name": "Net disbursal", "formula": "P - PF - GST - doc - insurance - stamp - BPI(if deducted)", "output": "net_disbursal"},
        {"step": 5, "name": "APR (KFS)", "formula": "IRR of cash flows: +net_disbursal at t0, -EMI each month → APR = monthly IRR * 12", "output": "apr"},
        {"step": 6, "name": "Gold loan eligibility", "formula": "net_weight_g * rate_per_gram(purity) * LTV%", "output": "max_loan"},
        {"step": 7, "name": "Forex taxable value", "formula": "Rule 32(2)(a): |rate - RBI_ref| * units; or (b): gross≤1L → max(1%,₹250); 1L-10L → 1000 + 0.5%*(gross-1L); >10L → min(5000 + 0.1%*(gross-10L), 60000); GST 18%", "output": "forex_gst"},
        {"step": 8, "name": "Contract note", "formula": "per trade: brokerage; ETC = turnover*rate; SEBI = turnover*1e-6; STT by segment/side; stamp on buy; GST 18% on (brokerage + ETC + SEBI + IPFT + clearing); net obligation = buy value - sell value + all charges", "output": "net_obligation"},
        {"step": 9, "name": "Chit auction", "formula": "dividend_per_member = (discount - foreman_commission)/members; net subscription = chit_value/members - dividend; prize = chit_value - discount; GST on foreman_commission", "output": "chit_month"},
        {"step": 10, "name": "Insurance premium", "formula": "(OD - NCB) + TP + PA + add-ons; GST 18% (general) / nil (individual life/health)", "output": "premium_total"},
        {"step": 11, "name": "PA settlement", "formula": "net = gross - sum(MDR) - 18% GST on MDR - refunds - chargebacks", "output": "settlement"}
    ],
    "documents": [
        {"doc": "doc.statement_of_account", "when": "loan SOA/repayment schedule, broker ledger, chit passbook, PA settlement", "mandatory": False},
        {"doc": "doc.tax_invoice", "when": "fees (processing, brokerage, MDR); bank charges (consolidated monthly invoice allowed for banks/NBFCs — Rule 54(2))", "mandatory": True},
        {"doc": "doc.receipt_voucher", "when": "EMI/premium receipt; advance fees", "mandatory": False},
        {"doc": "doc.insurance_policy", "when": "policy schedule with premium breakup", "mandatory": True},
        {"doc": "doc.cash_receipt", "when": "pawnbroker/MFI collection receipts", "mandatory": False},
        {"doc": "doc.ledger_khata", "when": "pawnbroker/money-lender registers", "mandatory": False},
        {"doc": "doc.self_invoice_rcm", "when": "insurer self-invoices for agent commission under RCM; lender for DSA RCM", "mandatory": True},
        {"doc": "doc.tds_certificate", "when": "194A on NBFC interest, 194H/194D on commission", "mandatory": False},
        {"doc": "doc.tcs_certificate", "when": "LRS TCS", "mandatory": False},
        {"doc": "doc.credit_note", "when": "fee reversals, chargebacks", "mandatory": False},
        {"doc": "doc.hundi", "when": "traditional indigenous credit instrument (rare)", "mandatory": False},
        {"doc": "doc.debit_note", "when": "additional charges after invoice", "mandatory": False}
    ],
    "taxes": [
        {"tax": "tax.gst.cgst", "when": "fees intra-state", "notes": "Financial institutions often centralise and use IGST based on recipient location"},
        {"tax": "tax.gst.sgst", "when": "fees intra-state", "notes": ""},
        {"tax": "tax.gst.igst", "when": "inter-state recipient; broker/insurer national billing", "notes": ""},
        {"tax": "tax.gst.rcm", "when": "insurance agent commission, DSA (non-corporate), recovery agents, business facilitators/correspondents to banks", "notes": "Recipient (insurer/bank/NBFC) pays"},
        {"tax": "tax.it.tds", "when": "194A on interest to NBFCs (banks exempt), 194H commission, 194D insurance commission, 194A on deposits", "notes": "it_1961 → it_2025 s.393 (verify sl. no.)"},
        {"tax": "tax.it.tcs", "when": "LRS remittance/forex card loads beyond threshold", "notes": "206C(1G) → s.394"},
        {"tax": "tax.state.stamp_duty", "when": "loan agreements/mortgage; securities stamp via exchanges", "notes": ""}
    ],
    "compliance": [
        {"id": "comp.financial_services_nbfc.kfs", "name": "Key Fact Statement (KFS) & APR", "applies_when": "all retail and MSME term loans by REs from 1 Oct 2024", "detail": "Standard KFS with APR, fee schedule; charges not in KFS cannot be levied without consent.", "confidence": "statutory"},
        {"id": "comp.financial_services_nbfc.penal_charges", "name": "RBI penal charges framework", "applies_when": "loans by banks/NBFCs (new loans from 1 Jan 2024; existing from renewal / 1 Apr 2024)", "detail": "Penal charges, not penal interest; no capitalisation; disclosed in KFS.", "confidence": "statutory"},
        {"id": "comp.financial_services_nbfc.prepayment_directions", "name": "Pre-payment charge restrictions", "applies_when": "floating-rate loans to individuals (non-business); RBI 2025 directions for loans sanctioned from 1 Jan 2026 (incl. MSE)", "detail": "No foreclosure/prepayment charges in covered cases — verify scope.", "confidence": "verify"},
        {"id": "comp.financial_services_nbfc.gold_loan_directions", "name": "RBI gold loan norms", "applies_when": "lending against gold", "detail": "LTV cap 75% (tiered higher for small loans under 2025 directions — verify), valuation at 30-day average of IBJA 22K rate, auction notice and surplus refund within prescribed days.", "confidence": "verify"},
        {"id": "comp.financial_services_nbfc.mfi_directions", "name": "RBI Microfinance Directions 2022", "applies_when": "collateral-free loans to households with income ≤ ₹3 L", "detail": "Repayment ≤ 50% of household income; no prepayment penalty; pricing policy; fact sheet.", "confidence": "statutory"},
        {"id": "comp.financial_services_nbfc.chit_funds_act", "name": "Chit Funds Act 1982 & state rules", "applies_when": "chit business", "detail": "Registration of each chit; security deposit by foreman; commission cap 7% (2019 amendment); max discount cap (verify); state registrar filings.", "confidence": "verify"},
        {"id": "comp.financial_services_nbfc.sebi_contract_note", "name": "SEBI contract note & charges disclosure", "applies_when": "stock brokers", "detail": "Contract note within 24 h; uniform exchange charges since 1 Oct 2024 must be passed on as-is ('true to label').", "confidence": "statutory"},
        {"id": "comp.financial_services_nbfc.ffmc_rules", "name": "FEMA / RBI Master Direction for money changing", "applies_when": "FFMC / AD Cat-II", "detail": "Encashment certificates, cash limits for foreign currency purchase, KYC/PAN.", "confidence": "statutory"},
        {"id": "comp.financial_services_nbfc.zero_mdr", "name": "Zero MDR on RuPay debit & BHIM-UPI", "applies_when": "merchant acquiring", "detail": "PSS Act s.10A and IT Act s.269SU — no MDR on prescribed modes.", "confidence": "statutory"},
        {"id": "comp.financial_services_nbfc.pawnbroker_licence", "name": "State Money-Lenders / Pawnbrokers licence", "applies_when": "pawnbroking and private money-lending", "detail": "Annual licence, registers, pawn tickets in prescribed form, interest caps, auction procedure.", "confidence": "statutory"},
        {"id": "comp.financial_services_nbfc.gst_consolidated_invoice", "name": "Consolidated invoice for banks/NBFCs (Rule 54(2))", "applies_when": "banking company / financial institution incl. NBFC", "detail": "May issue tax invoice or any document in lieu (statement) — need not be serially numbered and may omit recipient address.", "confidence": "statutory"},
        {"id": "comp.financial_services_nbfc.itc_50pct", "name": "50% ITC option (sec 17(4))", "applies_when": "banks, FIs, NBFCs", "detail": "May avail 50% of eligible ITC every month instead of Rule 42 apportionment.", "confidence": "statutory"}
    ],
    "scale_variations": {
        "scale.nano": "Village pawnbroker / money-lender / bhishi organiser: pawn ticket book, khata, cash; interest per month (2-3% common in informal market, often above legal caps); no GST registration (interest exempt).",
        "scale.micro": "Single-branch coop credit society, local chit company, small FFMC, sub-broker/MFD/insurance agent: passbooks, receipts, commission statements; GST only on fee income if over threshold.",
        "scale.small": "Small NBFCs (base layer), regional gold-loan firms: loan software (LMS), consolidated fee invoices, CERSAI filings.",
        "scale.medium": "Middle-layer NBFCs/HFCs/MFIs: KFS automation, penal charge framework, 50% ITC option, multi-state IGST/CGST billing, co-lending statements.",
        "scale.large": "Upper-layer NBFCs, private banks, large brokers & insurers: e-invoicing not applicable to banks/NBFCs/insurers (exempted class — verify), GST ISD, monthly consolidated statements.",
        "scale.enterprise_listed": "Listed banks/NBFCs/insurers/brokers/PAs: Ind AS 109 EIR (fees amortised in effective interest), segment-wise GST, RCM self-invoicing on agents.",
        "scale.government": "Public sector banks, LIC, PSU general insurers, state finance corporations, KSFE (Kerala chits), India Post (savings/PLI): same GST rules; post office savings interest exempt."
    },
    "role_variations": {
        "role.service_provider": "Lender/insurer/broker billing fees to customers.",
        "role.commission_agent": "MF distributor (forward charge), insurance agent (RCM), DSA (RCM if non-corporate).",
        "role.broker": "Stock/insurance broker — forward charge 18%.",
        "role.aggregator": "Payment aggregator — MDR deduction & settlement.",
        "role.cooperative_society": "Members' share capital, thrift; admission fees taxable post 7(1)(aa).",
        "role.auctioneer": "Gold auction by lender or appointed auctioneer; auctioneer commission 18%."
    },
    "state_variations": [
        {"state": "state.TN", "detail": "Tamil Nadu Pawnbrokers Act 1943 — licence, pawn ticket in Tamil/English, interest ceiling notified by govt (verify current); TN Prohibition of Charging Exorbitant Interest Act 2003 (anti-kandhu vatti).", "terms": ["adagu kadai", "vatti", "kandhu vatti", "meter vatti"], "confidence": "verify"},
        {"state": "state.KA", "detail": "Karnataka Money Lenders and Pawn Brokers Act 1961 — interest caps notified (verify current); Karnataka Microfinance (Prevention of Coercive Actions) Ordinance/Act 2025 — verify.", "terms": ["adavu", "baddi"], "confidence": "verify"},
        {"state": "state.KL", "detail": "Kerala Money Lenders Act 1958 — max interest linked to bank rate (verify); KSFE (govt chit fund) 'kuri'; Kerala Prohibition of Charging Exorbitant Interest Act 2012 ('Operation Kubera').", "terms": ["kuri", "panayam", "palisa"], "confidence": "verify"},
        {"state": "state.MH", "detail": "Maharashtra Money-Lending (Regulation) Act 2014 — govt-notified max rates for secured/unsecured loans (verify); 'bhishi' informal chits common; MH stamp duty on loan/MoD.", "terms": ["bhishi", "sawkar", "gahan"], "confidence": "verify"},
        {"state": "state.GJ", "detail": "Gujarat Money Lenders Act 2011 — licence & rate caps (verify); Gujarati 'girvi' shops.", "terms": ["girvi", "vyaj"], "confidence": "verify"},
        {"state": "state.AP", "detail": "AP Pawnbrokers Act 1943 / AP Money Lenders Act; AP Microfinance Institutions (Regulation) Act 2011 legacy; Margadarsi chit funds.", "terms": ["kuduva", "vaddi", "chit"], "confidence": "verify"},
        {"state": "state.TS", "detail": "Telangana: same lineage as AP Acts; chit funds widespread.", "terms": ["chit", "vaddi"], "confidence": "verify"},
        {"state": "state.WB", "detail": "Bengal Money-Lenders Act 1940; chit fund/collective-scheme history (Saradha) — WB Protection of Interest of Depositors Act 2013.", "terms": ["sud", "bandhak"], "confidence": "verify"},
        {"state": "state.PB", "detail": "Punjab Registration of Money-Lenders Act 1938 (also applied in HR/DL/HP historically) — verify current.", "terms": ["byaj", "girvi"], "confidence": "verify"},
        {"state": "state.RJ", "detail": "Rajasthan Money Lenders Act (verify year); Marwari 'byaj' & 'girvi' tradition; hundi legacy.", "terms": ["byaj", "girvi", "hundi"], "confidence": "verify"},
        {"state": "state.DL", "detail": "Delhi: Punjab Registration of Money-Lenders Act 1938 as extended (verify); stamp duty on loan documents via e-stamp.", "terms": ["girvi"], "confidence": "verify"},
        {"state": "state.UP", "detail": "UP Regulation of Money-Lending Act (verify); MFI reach high in eastern UP.", "terms": ["byaj", "girvi"], "confidence": "verify"},
        {"state": "state.OD", "detail": "Odisha Money Lenders Act 1939 (verify); MFI-heavy.", "terms": [], "confidence": "verify"},
        {"state": "state.AS", "detail": "Assam Micro Finance Institutions (Regulation of Money Lending) Act 2020.", "terms": [], "confidence": "verify"}
    ],
    "regional_terms": [
        {"term": "byaj / sood", "lang": "hi_latn", "means": "c:loan_interest"},
        {"term": "vatti", "lang": "ta_latn", "means": "c:pawn_interest"},
        {"term": "vaddi", "lang": "te_latn", "means": "c:loan_interest"},
        {"term": "girvi", "lang": "hi_latn", "means": "c:pawn_interest"},
        {"term": "adagu", "lang": "ta_latn", "means": "c:pawn_interest"},
        {"term": "panayam", "lang": "ml_latn", "means": "c:pawn_interest"},
        {"term": "kuri", "lang": "ml_latn", "means": "c:chit_subscription"},
        {"term": "bhishi", "lang": "mr_latn", "means": "c:chit_subscription"},
        {"term": "kist", "lang": "hi_latn", "means": "f:chit_subscription"},
        {"term": "dalali", "lang": "hi_latn", "means": "c:brokerage"},
        {"term": "kasar (chit)", "lang": "mr_latn", "means": "f:auction_discount"},
        {"term": "mathippu", "lang": "ml_latn", "means": "c:gold_appraisal_charge"}
    ],
    "detection_signals": {
        "strong": ["loan account no", "EMI", "processing fee", "foreclosure", "KFS", "APR", "pawn ticket", "net weight + LTV", "contract note", "STT", "SEBI turnover fees", "exchange transaction charges", "chit value", "foreman commission", "RBI reference rate", "MDR", "premium", "IDV", "NCB"],
        "medium": ["interest", "principal", "DPD", "bounce", "brokerage", "ARN", "policy no", "UCC", "settlement"],
        "weak": ["charges", "fee", "balance"],
        "hsn_prefixes": ["9971", "99711", "99713", "99715", "99716", "997113", "997152", "997157", "997161"],
        "units": ["unit.gram", "unit.month", "unit.day", "unit.karat"],
        "negative": ["jewellery sale with making charges (see jewellery)", "freight", "per kg rate for goods", "room tariff"]
    },
    "validation_rules": [
        {"id": "rule.financial_services_nbfc.emi_formula", "check": "EMI = P*r*(1+r)^n/((1+r)^n-1) within ±₹1", "severity": "error"},
        {"id": "rule.financial_services_nbfc.no_gst_on_interest", "check": "no GST on loan interest lines (except credit-card finance charges)", "severity": "error"},
        {"id": "rule.financial_services_nbfc.pf_gst", "check": "GST on processing fee = 18% (±₹1)", "severity": "error"},
        {"id": "rule.financial_services_nbfc.net_disbursal", "check": "net_disbursal = sanctioned - sum(upfront deductions) (±₹1)", "severity": "error"},
        {"id": "rule.financial_services_nbfc.penal_no_gst", "check": "penal/bounce charges carrying GST after Dec 2024 clarification ⇒ warn (verify)", "severity": "warn"},
        {"id": "rule.financial_services_nbfc.gold_ltv", "check": "loan <= net_weight * rate_per_gram * LTV cap", "severity": "error"},
        {"id": "rule.financial_services_nbfc.forex_value", "check": "GST base for money changing = Rule 32(2) value, not gross INR; slab (b) min ₹250 / max ₹60,000", "severity": "error"},
        {"id": "rule.financial_services_nbfc.cn_gst_base", "check": "contract-note GST = 18% × (brokerage + ETC + SEBI fee + IPFT/clearing); STT & stamp duty excluded (±₹0.05)", "severity": "error"},
        {"id": "rule.financial_services_nbfc.chit_dividend", "check": "dividend × members + foreman commission = auction discount (±₹1)", "severity": "error"},
        {"id": "rule.financial_services_nbfc.individual_policy_exempt", "check": "individual life/health premium after 22 Sep 2025 with GST ⇒ error", "severity": "error"},
        {"id": "rule.financial_services_nbfc.zero_mdr", "check": "MDR on RuPay debit / UPI P2M must be 0", "severity": "error"},
        {"id": "rule.financial_services_nbfc.agent_rcm", "check": "individual insurance agent commission statement should not charge GST (RCM by insurer)", "severity": "warn"}
    ],
    "edge_cases": [
        "Flat-rate loan quoted by dealer finance (e.g., 7% flat) is ~13% reducing — KFS APR must show reducing equivalent.",
        "Processing fee refunded on loan cancellation before disbursal: credit note to reverse GST.",
        "Gold loan renewed by paying only interest: new pawn ticket; no fresh appraisal charge in many schemes.",
        "Gold auction surplus not claimed by borrower: held as liability; unclaimed after years — verify treatment.",
        "Chit subscriber defaults after taking prize: penal interest on overdue subscription — exempt as interest? verify.",
        "Money changer buying USD from tourist below RBI reference rate: value = (ref - buy rate) × units; if ref rate unavailable (exotic currency) use 1% of gross.",
        "Broker charges GST as IGST for clients in other states; clients' place of supply = address on records.",
        "Group credit-life premium collected by MFI from borrowers: insurer's 18% GST embedded; MFI's commission from insurer (corporate agent) — RCM? verify.",
        "Bank debits 'GST' on ATM charges in passbook as separate line — reconcile charge + GST.",
        "PA debits MDR on credit card at 1.9% + 18% GST; RuPay credit card on UPI attracts MDR (not covered by zero-MDR mandate — verify).",
        "Pawnbroker charging 3% per month in a state capping at ~1.5%: legal non-compliance flag (not GST).",
        "Co-lending (bank 80% + NBFC 20%): borrower sees one EMI; servicing fee between lenders is taxable 18%.",
        "Credit card EMI conversion: interest exempt? No — credit card interest excluded from exemption → 18% (verify for card EMI)."
    ],
    "related_verticals": ["vert.jewellery_bullion", "vert.travel_tourism_ticketing", "vert.automobile_dealership_service", "vert.consumer_electronics_mobile", "vert.rent_leasing_property", "vert.ecommerce_marketplace_seller"],
    "sources_to_verify": ["Notification 12/2017-CT(R) entries 27 and 34", "GST 2.0 notifications — insurance exemption (individual life/health) and chit fund rate", "CGST Rules 32(2), 32(6), 33, 54(2)", "CBIC Circular 102/21/2019-GST (additional interest)", "CBIC Circular 178/10/2022-GST (cheque dishonour, LD)", "CBIC clarification on penal charges (Dec 2024/Jan 2025)", "RBI KFS circular (Apr 2024), Penal Charges circular (Aug 2023), Pre-payment Charges Directions 2025", "RBI gold loan directions 2025", "SEBI circular on uniform exchange charges (Oct 2024)", "STT / stamp duty rates after Budget 2026-27", "TCS on LRS thresholds/rates after Budget 2026-27", "State Money-Lenders / Pawnbrokers Acts and notified interest caps", "Chit Funds (Amendment) Act 2019"]
}

ex = []
# 1 NBFC personal loan disbursal
P = 500000; roi = 14.0; n = 36
r = roi / 1200
emi = r2(P * r * (1 + r) ** n / ((1 + r) ** n - 1))
pf = r2(P * 0.02); pf_g = r2(pf * 0.18)
doc = 1500; doc_g = r2(doc * 0.18)
stamp = 500; ins = 6000
gap_days = 12
bpi = r2(P * roi / 100 * gap_days / 365)
net = r2(P - pf - pf_g - doc - doc_g - stamp - ins - bpi)
int1 = r2(P * r); prin1 = r2(emi - int1)
ex.append({"title": "NBFC personal loan ₹5 L, Pune — disbursal advice + KFS + fee invoice", "scale": "scale.medium", "state": "state.MH",
           "header": {"document": "doc.tax_invoice", "loan_account_no": "PL00MH2612xxxx", "date": "2026-11-18", "roi_pct": roi, "tenure_months": n, "rate_type": "fixed, reducing"},
           "lines": [{"desc": "Processing fee 2%", "sac": "997113", "amount": pf, "gst_18": pf_g},
                     {"desc": "Documentation charges", "sac": "997113", "amount": doc, "gst_18": doc_g},
                     {"desc": "Stamp duty (Maharashtra e-stamp, pass-through)", "amount": stamp, "gst": 0},
                     {"desc": "Group credit-life premium (insurer invoice, incl. insurer GST)", "amount": ins, "gst": "in insurer's invoice"},
                     {"desc": f"Broken-period interest {gap_days} days (exempt)", "amount": bpi, "gst": 0}],
           "totals": {"sanctioned": P, "fee_gst_total": r2(pf_g + doc_g), "cgst": r2((pf_g + doc_g) / 2), "sgst": r2(pf_g + doc_g - r2((pf_g + doc_g) / 2)), "net_disbursal": net, "emi": emi, "emi1_interest": int1, "emi1_principal": prin1},
           "notes": "Fee invoice shows only PF and documentation with GST; stamp & insurance pass-through. APR in KFS (higher than 14% because of fees) computed as IRR of net disbursal vs EMIs."})
# 2 gold loan Kerala
gw = 41.2; nw = 38.6; rate_g = 9000; ltv = 0.75
val = r2(nw * rate_g); max_loan = r2(val * ltv); loan = 250000
app = 500; app_g = r2(app * 0.18)
days = 92; roi_g = 12
interest = r2(loan * roi_g / 100 * days / 365)
ex.append({"title": "Gold loan, Thrissur Kerala — pledge, appraisal, closure after 92 days", "scale": "scale.large", "state": "state.KL",
           "header": {"document": "doc.statement_of_account", "pledge_no": "TSR/GL/2608/1123", "pledge_date": "2026-08-20", "closure_date": "2026-11-20", "purity": "22K", "valuation_rate_per_g_22k": rate_g, "note": "valuation rate illustrative (lender-notified 30-day average)"},
           "lines": [{"article": "2 bangles + 1 chain (22K)", "gross_weight_g": gw, "net_weight_g": nw, "value": val, "ltv_cap_75pct": max_loan},
                     {"desc": "Loan sanctioned", "amount": loan},
                     {"desc": "Appraisal charge", "sac": "997113", "amount": app, "gst_18": app_g},
                     {"desc": f"Interest {roi_g}% p.a. × {days} days (exempt)", "amount": interest}],
           "totals": {"loan": loan, "appraisal_with_gst": r2(app + app_g), "net_disbursed": r2(loan - app - app_g), "closure_payment": r2(loan + interest), "gst_total": app_g},
           "notes": "Interest exempt; only appraisal charge taxable. Loan ≤ 75% LTV cap."})
# 3 money changer Delhi
units = 1000; rate = 88.50; ref = 88.00
gross = r2(units * rate)
val_a = r2(abs(rate - ref) * units); gst_a = r2(val_a * 0.18)
val_b = max(250, r2(gross * 0.01)) if gross <= 100000 else None
gst_b = r2(val_b * 0.18)
ex.append({"title": "FFMC sells USD 1,000 to traveller, Connaught Place Delhi — Rule 32(2) both options", "scale": "scale.small", "state": "state.DL",
           "header": {"document": "doc.tax_invoice", "invoice_no": "CP/FX/26-27/2219", "date": "2026-12-10", "customer_pan": "AAAPxxxxxQ", "purpose": "private visit (LRS)"},
           "lines": [{"currency": "USD", "units": units, "sell_rate": rate, "rbi_reference_rate": ref, "gross_inr": gross}],
           "totals": {"option_a_value": val_a, "option_a_gst_18": gst_a, "option_a_customer_pays": r2(gross + gst_a),
                      "option_b_value_1pct": val_b, "option_b_gst_18": gst_b, "option_b_customer_pays": r2(gross + gst_b),
                      "lrs_tcs": 0, "tcs_note": "below ₹10 L LRS threshold (verify Budget 2026-27)"},
           "notes": "Dealer uses one option for the whole FY. GST is on the deemed value, not on ₹88,500. CGST/SGST halves."})
# 4 contract note Mumbai
buy = 200000; sell = 150000; turnover = buy + sell
brok = r2(buy * 0.0025 + sell * 0.0025)
etc = r2(turnover * 0.0000297)
sebi = r2(turnover * 0.000001)
stt = r2(turnover * 0.001)
stamp = r2(buy * 0.00015)
gst = r2((brok + etc + sebi) * 0.18)
net_obl = r2(buy - sell + brok + etc + sebi + gst + stt + stamp)
ex.append({"title": "Full-service broker contract note — equity delivery buy ₹2 L + sell ₹1.5 L (client in Mumbai)", "scale": "scale.large", "state": "state.MH",
           "header": {"document": "doc.tax_invoice", "variant": "contract note cum tax invoice", "contract_note_no": "CN/NSE/26/7788123", "trade_date": "2026-12-11", "ucc": "MUM12345", "exchange_segment": "NSE_CM"},
           "lines": [{"isin": "INE002A01018", "side": "buy", "qty": 160, "price": 1250.00, "value": buy, "brokerage_0_25pct": r2(buy * 0.0025)},
                     {"isin": "INE467B01029", "side": "sell", "qty": 40, "price": 3750.00, "value": sell, "brokerage_0_25pct": r2(sell * 0.0025)}],
           "totals": {"brokerage": brok, "exchange_txn_charges_0_00297pct": etc, "sebi_fee": sebi, "gst_18_on_brok_etc_sebi": gst, "igst_or_cgst_sgst": "CGST/SGST 9%+9% (intra-state)",
                      "stt_0_1pct_both_sides": stt, "stamp_duty_0_015pct_buy": stamp, "net_amount_payable_by_client": net_obl},
           "notes": "Exchange/STT/stamp rates illustrative as of 2024-25 — verify current. STT and stamp outside GST."})
# 5 chit fund Chennai
chit = 500000; members = 50; sub = chit / members; disc = 75000; comm = r2(chit * 0.05)
gst_c = r2(comm * 0.18)
div = r2((disc - comm) / members)
ex.append({"title": "Registered chit, Chennai — month-12 auction statement (₹5 L × 50 members)", "scale": "scale.small", "state": "state.TN",
           "header": {"document": "doc.tax_invoice", "variant": "auction statement + foreman commission invoice", "chit_group": "CHN-A50-05", "auction_month": 12},
           "lines": [{"desc": "Chit value", "amount": chit}, {"desc": "Winning bid discount", "amount": disc},
                     {"desc": "Foreman commission 5% of chit value", "sac": "997119", "amount": comm, "gst_rate": 18, "gst": gst_c},
                     {"desc": "Dividend per member", "amount": div}],
           "totals": {"prize_amount_to_winner": chit - disc, "dividend_pool": r2(disc - comm), "net_subscription_per_member": r2(sub - div),
                      "gst_on_commission": gst_c, "gst_note": "18% assumed post GST 2.0 (was 12%) — verify; who bears GST per bye-laws/contract"},
           "notes": "Subscriptions are not consideration; only foreman's commission is taxable. Discount cap per Chit Funds Act — verify."})
# 6 nano pawnbroker TN
loan = 20000; mrate = 1.25; months = 4
intr = r2(loan * mrate / 100 * months)
ex.append({"title": "Neighbourhood pawnbroker (adagu kadai), Madurai — pawn ticket & redemption", "scale": "scale.nano", "state": "state.TN",
           "header": {"document": "doc.cash_receipt", "variant": "pawn ticket (Tamil/English)", "ticket_no": "1287", "date": "2026-08-02", "registered_gst": False},
           "lines": [{"article": "gold ear studs pair + small chain", "gross_weight_g": 6.1, "loan": loan, "interest_rate_per_month_pct": mrate},
                     {"desc": f"Interest {months} months (part month counted full)", "amount": intr}],
           "totals": {"redemption_amount": r2(loan + intr), "gst": 0, "paid": "cash"},
           "notes": "Interest exempt; licensed under TN Pawnbrokers Act; state interest cap must be checked (verify)."})
data["example_invoices"] = ex
v.write(data)
