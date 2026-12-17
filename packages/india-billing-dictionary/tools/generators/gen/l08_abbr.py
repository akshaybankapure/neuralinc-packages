# abbr | expansions (;) | context / disambiguation | maps_to ('-' none)
ABBR_TXT = r"""
CD|Cash discount;Compact disc;Consumer durable (loan)|On trade/pharma bills = cash discount; 'CD loan' on electronics bills = consumer-durable finance; CD-ROM is goods.|chg.cash_discount
TD|Trade discount;Term deposit|Bill context = trade discount; bank statements = term deposit.|chg.trade_discount
QD|Quantity discount|Distribution bills.|chg.quantity_discount
RD|Rate difference;Recurring deposit|Credit notes = rate difference; bank = recurring deposit.|chg.rate_difference
SD|Security deposit;Special discount;Stamp duty;Sub-divisional|RA bills = security deposit; retail/trade = special discount; property/vehicle = stamp duty. Resolve by document type.|chg.security_deposit_deduction
AD|Additional discount;Authorised dealer (bank);Anti-dumping|Trade bills = additional discount; forex = AD bank; customs = anti-dumping (ADD).|chg.special_discount
TOT|Total;Turnover (discount)|On invoice footers usually = total; on credit notes 'TOT disc' = turnover discount.|-
TOD|Turnover discount|Year-end rebate credit notes.|chg.turnover_discount
QPS|Quantity purchase scheme|FMCG/pharma volume scheme.|chg.turnover_discount
SCH|Scheme|Scheme discount / scheme quantity.|chg.scheme_discount
FOC|Free of cost|Free quantity or free sample.|chg.free_goods
PTR|Price to retailer|Pharma/FMCG: rate charged to retailer (usually MRP ex-GST less ~20%).|chg.base_price
PTS|Price to stockist|Pharma: rate to stockist (PTR less ~10%).|chg.base_price
PTD|Price to distributor|FMCG distributor landing price.|chg.base_price
NRV|Net realisable value;Net rate value|Accounting = net realisable value; some distribution bills = net rate after all discounts.|-
NR|Net rate|Rate after discounts.|-
MRP|Maximum retail price|Inclusive of all taxes.|chg.mrp
RSP|Retail sale price|Used for valuation of notified goods and on labels.|chg.mrp
MOQ|Minimum order quantity|Quotation/PO terms.|-
MSP|Minimum support price|Government procurement price for crops; not a bill charge.|-
F.O.R.|Free on rail / road (delivered)|'FOR destination' = freight included to buyer's place.|chg.freight_outward
EXW|Ex-works (Incoterm)|Buyer bears transport from seller's premises.|-
Ex-godown|Ex-godown|Price at seller's godown; freight extra.|-
Ex-mill|Ex-mill|Price at mill gate (textile, sugar, steel).|-
Ex-factory|Ex-factory|Price at factory gate.|-
Ex-showroom|Ex-showroom|Vehicle price before RTO, insurance, accessories.|chg.base_price
FOB|Free on board (Incoterm)|Export value up to loading on vessel; customs value basis for exports.|-
CIF|Cost, insurance & freight (Incoterm)|Import assessable value basis.|-
CFR|Cost and freight (Incoterm);C&F|Seller pays freight to port, not insurance.|-
C&F|Cost and freight;Carrying and forwarding (agent)|Incoterm context vs 'C&F agent' (company depot).|role.c_and_f_agent
CNF|Cost and freight;Carrying and forwarding|Same as C&F.|-
DAP|Delivered at place (Incoterm)|Seller delivers to named place, duty unpaid.|-
DDP|Delivered duty paid (Incoterm)|Seller bears duties too.|-
DPU|Delivered at place unloaded (Incoterm)|Incoterms 2020.|-
FCA|Free carrier (Incoterm)|Seller hands to buyer's carrier.|-
CPT|Carriage paid to (Incoterm)|Seller pays carriage.|-
CIP|Carriage and insurance paid to (Incoterm)|Seller pays carriage + insurance.|-
FAS|Free alongside ship (Incoterm)|Bulk cargo.|-
TBB|To be billed|Freight to be billed to consignor/party later (transport LR).|chg.freight_outward
To Pay|Freight to pay|Consignee pays freight at delivery.|chg.freight_outward
Paid|Freight paid|Consignor paid freight at booking; also 'PAID' stamp on settled bills.|-
GR|Goods receipt (lorry receipt);Goods return|Transport = GR/bilty; inventory = goods return. North India uses GR for LR.|doc.lorry_receipt
LR|Lorry receipt|Consignment note by transporter.|doc.lorry_receipt
RR|Railway receipt|Rail freight document.|doc.railway_receipt
CN|Consignment note;Credit note|Transport = consignment note; accounting = credit note.|doc.consignment_note
DN|Debit note;Delivery note|Accounting = debit note; some ERPs = delivery note.|doc.debit_note
AWB|Air waybill|Air cargo; domestic courier docket also called AWB.|doc.airway_bill_master
MAWB|Master air waybill|Airline-issued.|doc.airway_bill_master
HAWB|House air waybill|Forwarder-issued.|doc.airway_bill_house
BL|Bill of lading|Ocean transport document.|doc.bill_of_lading_master
B/L|Bill of lading|Ocean.|doc.bill_of_lading_master
MBL|Master bill of lading|Carrier-issued.|doc.bill_of_lading_master
HBL|House bill of lading|NVOCC/forwarder-issued.|doc.bill_of_lading_house
DO|Delivery order|Shipping line/airline release document; 'DO charges'.|doc.delivery_order
ODC|Over-dimensional cargo|E-way bill validity 1 day per 20 km.|-
ODA|Out of delivery area|Courier surcharge for remote pin codes.|chg.surcharge
FOV|Freight on value|Courier/transport risk charge as % of declared value (carrier's/owner's risk).|chg.insurance_transit
FSC|Fuel surcharge|% of freight (courier/air).|chg.fuel_surcharge
THC|Terminal handling charges|Port/airport handling (ocean/air).|chg.handling
BAF|Bunker adjustment factor|Ocean fuel surcharge.|chg.fuel_surcharge
CAF|Currency adjustment factor|Ocean freight currency surcharge.|chg.surcharge
IHC|Inland haulage charges|Ocean: inland container movement.|chg.freight_outward
CFS|Container freight station|Port-side stuffing/destuffing facility; 'CFS charges'.|chg.handling
ICD|Inland container depot|Dry port.|-
CHA|Custom house agent (customs broker)|Customs clearance agent.|role.customs_broker
POD|Proof of delivery;Port of discharge;Pay on delivery|Courier/transport = proof of delivery; ocean = port of discharge; e-commerce = pay on delivery (COD).|doc.pod
POL|Port of loading|Ocean.|-
COD|Cash on delivery|Payment mode / COD fee.|chg.cod_fee
PDC|Post-dated cheque|Payment instrument dated in future.|-
NEFT|National Electronic Funds Transfer|Payment mode.|chg.payment_received
RTGS|Real Time Gross Settlement|Payment mode (≥ ₹2 lakh).|chg.payment_received
IMPS|Immediate Payment Service|Payment mode.|chg.payment_received
UPI|Unified Payments Interface|Payment mode; 'UPI Ref No.'.|chg.payment_received
DD|Demand draft;Door delivery|Payment = demand draft; transport LR = door delivery.|-
Chq|Cheque|Payment instrument.|chg.payment_received
A/c|Account|'A/c payee', 'A/c No.'.|-
A/c Payee|Account payee (crossed cheque)|Payment term.|-
Vch|Voucher|Tally voucher number ('Vch No.').|-
Dr|Debit|Ledger side.|-
Cr|Credit|Ledger side.|-
B/F|Brought forward|Previous balance carried in.|chg.previous_balance
C/F|Carried forward|Balance carried to next page/period.|-
O/S|Outstanding|Amount due.|chg.previous_balance
Bal|Balance|Balance due/remaining.|chg.previous_balance
Op Bal|Opening balance|Statement start.|chg.previous_balance
Cl Bal|Closing balance|Statement end.|-
Qty|Quantity|Line field.|-
Wt|Weight|Line field.|-
G.Wt|Gross weight|Jewellery/transport/mandi.|-
N.Wt|Net weight|Jewellery/transport/mandi.|-
S.Wt|Stone weight;Shipping weight|Jewellery = stone weight; logistics = shipped weight.|-
T.Wt|Tare weight|Weighbridge.|-
L.Wt|Less weight|Jewellery (stones/beads deducted).|-
Pcs|Pieces|UQC PCS.|unit.piece
Nos|Numbers|UQC NOS.|unit.piece
Bdl|Bundle|UQC BDL.|unit.bundle
Ctn|Carton|UQC CTN.|unit.carton
Bx|Box|UQC BOX.|unit.box
Pkt|Packet|UQC PAC.|unit.pack
Doz|Dozen|UQC DOZ.|unit.dozen
Prs|Pairs|UQC PRS.|unit.pair
Kgs|Kilograms|UQC KGS.|unit.kilogram
Gms|Grams|UQC GMS.|unit.gram
Mtr|Metre|UQC MTR.|unit.metre
Ltr|Litre|UQC LTR.|unit.litre
Qtl|Quintal|UQC QTL = 100 kg.|unit.quintal
MT|Metric tonne;Mail transfer|Weight = metric tonne (UQC MTS).|unit.metric_ton
Sqft|Square feet|Area.|unit.sq_foot
Rft|Running feet|Length.|unit.running_foot
Rmt|Running metre|Length.|unit.running_metre
Cft|Cubic feet|Volume (sand, timber).|unit.cubic_foot
Cum|Cubic metre|Volume (RMC, earthwork).|unit.cubic_metre
CBM|Cubic metre|Shipping volume.|unit.cubic_metre
MC|Making charges;Mixed cargo|Jewellery = making charges.|chg.jewellery_bullion.making_charge
VA|Value addition (wastage + making)|Jewellery (South India).|chg.jewellery_bullion.wastage
HUID|Hallmark unique identification|6-digit alphanumeric hallmark ID.|doc.hallmark_certificate
BIS|Bureau of Indian Standards|Hallmarking/ISI certification.|doc.hallmark_certificate
KDM|Cadmium-soldered gold (legacy '916 KDM')|Old marketing term for 22K jewellery; not a purity standard.|-
KT|Karat|Gold purity (24 = pure).|unit.karat
RA|Running account (bill)|Works contracts.|doc.running_account_bill
BOQ|Bill of quantities|Contract schedule of items and rates.|-
MB|Measurement book|Record of measured work.|doc.measurement_book
EMD|Earnest money deposit|Tender bid security.|chg.security_deposit_deduction
PBG|Performance bank guarantee|Contract performance security.|-
BG|Bank guarantee|Security instrument.|-
LD|Liquidated damages|Delay penalty.|chg.liquidated_damages
LC|Letter of credit|Trade finance.|doc.letter_of_credit
LOA|Letter of award / acceptance|Contract award.|doc.work_order
LOI|Letter of intent|Pre-contract.|-
PO|Purchase order|Buyer's order.|doc.purchase_order
WO|Work order|Contract order.|doc.work_order
SO|Sales order|Seller's order confirmation.|doc.sales_order
DC|Delivery challan|Rule 55 movement document.|doc.delivery_challan
GRN|Goods receipt note|Buyer's inward record.|doc.goods_receipt_note
MRN|Material receipt note|Same as GRN.|doc.goods_receipt_note
ASN|Advance shipping notice|Dispatch advice.|doc.dispatch_advice
TDS|Tax deducted at source;Total dissolved solids|Income-tax/GST TDS on bills; water reports = total dissolved solids.|chg.tds_income_tax
TCS|Tax collected at source|Income-tax 206C/394 or GST sec 52 — check section.|chg.tcs_income_tax
RCM|Reverse charge mechanism|Recipient pays GST.|tax.gst.rcm
ITC|Input tax credit|GST credit.|-
ISD|Input service distributor|GST registration type.|gstreg.isd
LUT|Letter of undertaking|Export/SEZ supply without IGST.|doc.export_invoice
IRN|Invoice reference number|E-invoice hash from IRP.|doc.e_invoice_irn
EWB|E-way bill|Movement document.|doc.e_way_bill
HSN|Harmonised System of Nomenclature code|Goods classification (4/6/8 digits).|-
SAC|Services accounting code|Service classification (99xxxx).|-
UQC|Unique quantity code|GST unit codes (NOS, KGS...).|-
POS|Place of supply;Point of sale|Tax invoice header = place of supply (decides IGST vs CGST+SGST); retail receipts/terminals = point of sale.|-
GSTIN|GST identification number|15 chars: state code (2) + PAN (10) + entity (1) + Z + checksum.|-
UIN|Unique identity number|Embassies/UN bodies.|gstreg.uin
PAN|Permanent account number|Income-tax ID; needed for sale > ₹2 lakh.|-
TAN|Tax deduction account number|TDS deductor ID.|-
CIN|Corporate identity number|Company registration.|-
LLPIN|LLP identification number|LLP registration.|const.llp
URN|Udyam registration number|MSME registration (UDYAM-XX-00-0000000).|-
MSME|Micro, small & medium enterprise|MSMED Act sec 15 payment within 45 days.|-
FSSAI|Food Safety and Standards Authority of India (licence no.)|14-digit licence on food bills.|-
DL No.|Drug licence number|Pharma bills (Form 20/21).|vert.pharma_medical_distribution
Sch H|Schedule H drug|Prescription drug.|doc.prescription
Exp|Expiry date;Expenses|Pharma line = expiry; accounts = expenses.|-
Mfg|Manufacturing date|Pharma/FMCG line.|-
B.No.|Batch number|Pharma/FMCG line.|-
E.&O.E.|Errors and omissions excepted|Footer disclaimer.|kind.informational
M/s|Messrs|Party name prefix.|-
S/o|Son of|Individual party identification.|-
C/o|Care of|Address.|-
Prop.|Proprietor|Signature block / firm constitution.|const.proprietorship
Auth. Sign.|Authorised signatory|Signature block.|-
Rs.|Rupees|Currency; also ₹, INR, रु., ரூ., రూ., ರೂ., രൂ., રૂ., টাকা.|-
/-|Rupees only (no paise)|'₹ 1,250/-' means exactly ₹1,250.00.|-
INR|Indian rupee|Currency code.|-
p.a.|Per annum|Interest rate period.|chg.late_payment_interest
p.m.|Per month|Interest/rent period ('2% p.m.').|chg.late_payment_interest
w.e.f.|With effect from|Rate/term effective date.|-
Inv|Invoice|'Inv No.'.|doc.tax_invoice
Ch No.|Challan number|Delivery or tax challan.|doc.delivery_challan
Ref|Reference|PO/order reference.|-
Sl. No.|Serial number|Line numbering.|-
Desc|Description|Line field.|-
Amt|Amount|Line/total field.|-
Disc|Discount|Line field.|chg.trade_discount
Txbl|Taxable (value)|Tax table.|chg.base_price
G.Total|Grand total|Invoice total after round off.|-
R/O|Round off|±₹0.50 adjustment.|chg.round_off
Adj|Adjustment|Round off or settlement adjustment.|chg.round_off
Excl.|Exclusive (of tax)|Rate excludes GST.|-
Incl.|Inclusive (of tax)|Rate includes GST.|chg.tax_inclusive_adjustment
NIL|Nil-rated / zero|Tax column for nil-rated goods.|-
B2B|Business to business|Registered recipient (GSTR-1 table 4).|cust.b2b_registered
B2C|Business to consumer|Unregistered recipient.|cust.b2c_consumer
B2CL|B2C large|Inter-state B2C invoice > ₹1 lakh (GSTR-1).|cust.b2c_consumer
B2CS|B2C small|Other B2C supplies.|cust.b2c_consumer
CDNR|Credit/debit notes (registered)|GSTR-1 table.|doc.credit_note
GSTR-1|Outward supply return|Monthly/quarterly return.|-
GSTR-3B|Summary return with tax payment|Monthly/quarterly.|-
IGST|Integrated GST|Inter-state tax.|chg.igst
CGST|Central GST|Intra-state central share.|chg.cgst
SGST|State GST|Intra-state state share.|chg.sgst
UTGST|Union territory GST|UT share in UTs without legislature.|chg.utgst
KFC|Kerala flood cess|Kerala B2C cess 2019–21 (not the restaurant brand).|chg.kerala_flood_cess_legacy
VAT|Value added tax|State VAT (pre-GST; still on fuel/liquor) or foreign VAT.|chg.pre_gst_tax_legacy
CST|Central sales tax|Pre-GST inter-state tax.|chg.pre_gst_tax_legacy
TIN|Taxpayer identification number (VAT)|Pre-GST state VAT ID (11 digits).|chg.pre_gst_tax_legacy
ST|Service tax;Sales tax|Pre-GST.|chg.pre_gst_tax_legacy
SBC|Swachh Bharat cess|Service tax add-on 0.5% (2015–17).|chg.pre_gst_tax_legacy
KKC|Krishi Kalyan cess|Service tax add-on 0.5% (2016–17).|chg.pre_gst_tax_legacy
ED|Excise duty|Pre-GST central excise; today on petroleum/tobacco.|tax.excise.central_petroleum
LBT|Local body tax|Maharashtra municipal levy (pre-GST).|chg.octroi_lbt_legacy
BCD|Basic customs duty|Import duty.|tax.customs.bcd
SWS|Social welfare surcharge|10% of BCD.|tax.customs.sws
AIDC|Agriculture infrastructure & development cess|Customs cess.|tax.customs.aidc
CVD|Countervailing duty|Customs.|tax.customs.cvd
ADD|Anti-dumping duty|Customs.|tax.customs.anti_dumping
BOE|Bill of entry|Import declaration.|doc.bill_of_entry
SB|Shipping bill|Export declaration.|doc.shipping_bill
IEC|Importer-exporter code|DGFT registration.|-
EPCG|Export promotion capital goods (scheme)|DGFT scheme.|-
AA|Advance authorisation|Duty-free import for exports (deemed exports).|cust.deemed_export
RoDTEP|Remission of duties and taxes on exported products|Export incentive.|-
DBK|Duty drawback|Export incentive.|-
eBRC|Electronic bank realisation certificate|Export proceeds realisation.|doc.ebrc
FIRC|Foreign inward remittance certificate|Service export proceeds.|-
IFSC|Indian Financial System Code|Bank branch code (11 chars).|-
MICR|Magnetic ink character recognition (code)|Cheque bank code.|-
KYC|Know your customer|Compliance docs.|-
NACH|National Automated Clearing House|Mandate/auto-debit.|chg.payment_received
ECS|Electronic clearing service|Auto-debit (legacy).|chg.payment_received
EMI|Equated monthly instalment|Consumer finance.|chg.emi_processing_fee
PF|Provident fund;Processing fee;Packing & forwarding|Manpower invoices = provident fund; loan = processing fee; some quotations 'P/F' = packing & forwarding.|-
ESI|Employees' State Insurance|Manpower invoices (employer contribution).|-
PT|Professional tax|State levy on salaries/professions.|tax.state.professional_tax
LWF|Labour welfare fund|State levy on wages.|-
GTA|Goods transport agency|Road transport issuing consignment note.|vert.road_transport_gta
FTL|Full truck load|Transport mode.|-
PTL|Part truck load|Transport mode.|-
LTL|Less than truck load|Transport mode.|-
TEU|Twenty-foot equivalent unit|Container unit.|unit.teu
FEU|Forty-foot equivalent unit|Container unit.|unit.container_40
HC|High cube (container)|40' HC container.|unit.container_40
GP|Gate pass;General purpose (container)|Factory exit document vs 20' GP container.|doc.gate_pass
JV|Journal voucher|Accounting entry.|-
BRS|Bank reconciliation statement|Accounting.|-
ARN|Application reference number|GST/LUT acknowledgement number.|-
Ack|Acknowledgement|E-invoice 'Ack No.'.|doc.e_invoice_irn
D/A|Documents against acceptance|Export collection terms.|-
D/P|Documents against payment|Export collection terms.|-
CAD|Cash against documents|Payment term.|-
PI|Proforma invoice|Pre-sale document.|doc.proforma_invoice
CI|Commercial invoice|Export/import.|doc.commercial_invoice
PL|Packing list|Export/import.|doc.packing_list
COO|Certificate of origin|Export.|doc.certificate_of_origin
COA|Certificate of analysis|Chemicals/pharma test certificate.|doc.test_certificate
MTC|Mill test certificate|Steel/metals.|doc.test_certificate
TPI|Third-party inspection|Testing charge.|chg.testing_inspection
AMC|Annual maintenance contract;Asset management company;Municipal corporation|Service bills = AMC; MF statements = asset management company; civic bills = municipal corporation.|chg.amc
CMC|Comprehensive maintenance contract;City municipal council|Service vs civic.|chg.amc
EW|Extended warranty|Retail.|chg.extended_warranty
P&F|Packing and forwarding|Charge line.|chg.packing_forwarding
Frt|Freight|Charge line.|chg.freight_outward
Ins|Insurance|Charge line.|chg.insurance_transit
Ldg|Loading|Charge line.|chg.loading
Hml|Hamali|Charge line (mandi/wholesale).|chg.hamali_labour
Brkg|Brokerage;Breakage|Broker bills = brokerage; FMCG returns = breakage.|chg.brokerage_commission
Comm|Commission|Agent bills.|chg.brokerage_commission
Int|Interest|Overdue interest.|chg.late_payment_interest
LPC|Late payment charges|Utilities/services.|chg.late_payment_interest
DPS|Delayed payment surcharge|Electricity/utility bills.|chg.late_payment_interest
SC|Service charge;Scheduled caste;Supreme Court|Restaurant bills = service charge.|chg.service_charge
S/C|Service charge;Surcharge|Context decides.|chg.service_charge
Conv|Convenience fee|Online booking.|chg.convenience_fee
GV|Gift voucher|Payment instrument.|chg.voucher_redemption
CN Adj|Credit note adjusted|Settlement.|chg.credit_note_adjusted
SR|Sales return;Serial|Distribution bills = sales return.|chg.sales_return_adjusted
PR|Purchase return;Purchase requisition|Accounting = purchase return.|-
URD|Unregistered dealer|GST status of supplier/buyer.|gstreg.unregistered
GSTN|Goods and Services Tax Network|Portal operator; often misused for GSTIN.|-
HO|Head office|Address block.|-
BO|Branch office|Address block.|-
Regd. Off.|Registered office|Company address.|-
Kg|Kilogram|Weight.|unit.kilogram
Mtrs|Metres|Fabric length.|unit.metre
Yds|Yards|Fabric length.|unit.yard
Bags|Bags|Cement/grain bags.|unit.bag
Bori|Sack|Mandi unit.|unit.katta
रु.|Rupees (Hindi/Marathi)|Currency abbreviation.|-
क्र.|Kramank (number)|'बिल क्र.' = bill number.|-
दि.|Dinank (date)|Date abbreviation.|-
कि.ग्रा.|Kilogram (Hindi)|Unit.|unit.kilogram
क्विं.|Quintal (Hindi)|Unit.|unit.quintal
मे.|Messrs (Hindi)|Party prefix.|-
श्री|Shri / Mr.|Name prefix or auspicious header ('॥ श्री ॥').|-
ता.|Tarikh (date, Gujarati તા.)|Date.|-
નં.|Number (Gujarati)|'બિલ નં.'.|-
રૂ.|Rupees (Gujarati)|Currency.|-
ரூ.|Rupees (Tamil)|Currency.|-
எண்|Number (Tamil)|'பில் எண்'.|-
రూ.|Rupees (Telugu)|Currency.|-
నెం.|Number (Telugu)|'బిల్లు నెం.'.|-
ರೂ.|Rupees (Kannada)|Currency.|-
ಸಂ.|Sankhye (number, Kannada)|Number.|-
രൂ.|Rupees (Malayalam)|Currency.|-
നം.|Number (Malayalam)|Number.|-
নং|Number (Bengali)|'বিল নং'.|-
৳|Taka sign|Bangladesh taka — on Indian Bengali bills 'টাকা' means rupee; ৳ suggests a Bangladeshi document.|-
"""
