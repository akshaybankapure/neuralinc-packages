import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[4] / "tools/generators/gen/sbtg"))
from sbtg_lib import *
from sbtg_charges import CH
from sbtg_fields import HEADER, LINES
V = 'stationery_books_toys_gifts'
f = lambda k: f'fld.{V}.{k}'
c = lambda k: f'chg.{V}.{k}'

def r2(x): return round(x + 1e-9, 2)
def incl(price, rate):
    tv = r2(price / (1 + rate / 100)); return tv, r2(price - tv)

SUB = [
 ('book_retail','Bookshops (trade, academic, regional language)','General and academic bookshops; nil-rated books, often mixed with stationery and gifts.',
  ['Books 4901 nil -> bill of supply if nothing else on the bill', 'Discount off printed price 5-20%; foreign titles at conversion rate', 'Mixed basket with pens/gifts -> invoice-cum-bill of supply (registered dealer, unregistered buyer)', 'ISBN scanned at POS in chains; title + qty handwritten in small shops']),
 ('textbook_school_supply','School textbook dealers and class-set suppliers','April-June season; class-wise sets for CBSE/ICSE/state board, often tied to a school.',
  ['Class set billed per student with component list', 'Single-price kit = mixed supply at highest rate; itemise to keep books/notebooks nil', 'State-board books at printed price, no discount', 'Advance booking in March, delivery at school or shop', 'Old-book buyback adjusted on same bill']),
 ('publishing','Publishers and book distributors','Trade, educational, STM and regional publishers; distributors/stockists; sale-or-return to bookshops.',
  ['Trade discount 25-40% off MRP on invoice', 'SOR: challan then settlement bill of supply / credit notes for returns', 'Royalty to authors under RCM with self-invoice', 'Printing job work purchased from printers at 5% (verify)', 'Specimen copies on zero-value challan']),
 ('book_printing','Book and notebook printers (job work and own paper)','Sivakasi, Delhi-Noida, Kolkata, Chennai presses; notebook converters.',
  ['Publisher paper -> job work printing 5% (verify)', 'Own paper + content of publisher -> supply of printed books (goods, nil)', 'Per forme/per 1000 impressions + binding per copy', 'Job work challan for paper received']),
 ('stationery_retail','School/college-gate and neighbourhood stationery shops','Notebooks, pens, art material, xerox, binding, lamination, gifts.',
  ['Mostly kacha slips or Vyapar bills; many under Rs 40 L threshold', 'Post GST 2.0: notebooks, pencils, erasers, sharpeners, crayons nil; pens 18% (verify)', 'Xerox/print per page and binding as services', 'Book covering service in June']),
 ('stationery_wholesale','Stationery wholesalers and brand distributors','Nai Sarak, Princess Street, Aminabad, Parrys, Avenue Road.',
  ['Billing at PTR / MRP less margin, dozen/gross/box units', 'Free-qty schemes (12+1)', 'Mixed nil/5/18% buckets on one tax invoice', 'Bundle (gaddi) packing and transport parcel charges', 'E-way bill value excludes exempt lines']),
 ('notebook_manufacturing','Exercise book / notebook / register manufacturers','Branded (Classmate, Navneet, Sundaram) and local converters; paper reels -> notebooks.',
  ['Exercise books nil from 22 Sep 2025 (verify) -> inverted duty: paper input 18%/5% with nil output, ITC lapses/reversal under rule 42', 'Registers/diaries/account books 18% (verify) - classify carefully', 'Sale by dozen/bundle, pages and GSM on invoice']),
 ('office_stationery_b2b','Office stationery suppliers (corporate, govt/GeM)','Monthly supply to offices: paper reams, files, pens, toner.',
  ['Tax invoice with PO reference, monthly consolidated billing', 'GeM orders: contract no on invoice, GST TDS 2% if govt contract > Rs 2.5 L', '194Q 0.1% TDS by large buyers above Rs 50 L', 'Rate contract for 12 months']),
 ('toy_retail','Toy shops and chains','Neighbourhood toy shops, mall chains, marketplaces.',
  ['Toys 5% (verify; old 12%), video game consoles 18% (verify)', 'BIS ISI mark + CM/L no mandatory on toys (QCO 2020)', 'Batteries billed separately at 18% (verify)', 'MRP-inclusive POS back-calculation', 'Gift wrap and assembly add-ons']),
 ('toy_manufacturing_import','Toy manufacturers and importers','NCR (Noida/YEIDA toy park), Mumbai, Chennai, Koppal (KA) clusters; importers from China/Vietnam.',
  ['BIS licence per product type; batch testing', 'Import: BCD 70% (verify), mandatory sample testing before clearance', 'Distributor margin 15-25%, retailer 30-40%', 'EPR for electric toys under E-Waste Rules 2022 (verify)']),
 ('handmade_traditional_toys','Handicraft and GI toys/dolls','Channapatna, Kondapalli, Etikoppaka, Varanasi, Thanjavur, Krishnanagar artisans and co-operatives.',
  ['Handicraft toys 5% (verify)', 'Artisans registered with DC (Handicrafts) and GI authorised users exempt from toy QCO (verify)', 'Piece rate; sold via co-operatives, Cauvery/Lepakshi/Poompuhar emporia', 'Navaratri Golu/Dasara doll season sales']),
 ('gift_shops','Gift and novelty shops','Archies-type card & gift stores, local gift centres, photo frames, showpieces.',
  ['Each article at own HSN rate: handicraft 5%, plastic/glass/ceramic articles 18%, imitation jewellery 3%', 'Gift wrap charge, greeting cards 5% (verify)', 'Gift vouchers redeemed as payment']),
 ('corporate_gifting','Corporate and festival gifting suppliers','Diwali/Onam/New Year hampers, branded merchandise, employee kits.',
  ['Hamper at one price = mixed supply at highest rate', 'Logo branding setup + per piece', 'Inter-state B2B -> IGST, e-way bill above Rs 50,000', 'Buyer cannot take ITC on gifts (17(5)(h))']),
 ('party_festive_supplies','Party, festive and seasonal decor','Balloons, Diwali lights/rangoli, Christmas decor, rakhi, return gifts; Sadar Bazar, Masjid Bunder.',
  ['Seasonal wholesale on cash/short credit', 'Festive articles 9505 rate verify', 'Rakhi (non-precious) nil (verify)']),
 ('second_hand_books','Second-hand and footpath book trade','Daryaganj, College Street, Moore Market, Koti, Abids, Ashok Rajpath.',
  ['Unregistered, cash, no bills or kacha slips', 'Buy at 25-40% of MRP, sell at 40-60%', 'Books nil so GST rarely relevant']),
]
subsegments = [{'id': f'vert.{V}.{k}', 'name': n, 'notes': nt, 'billing_specifics': b} for k, n, nt, b in SUB]

HSN = [
 H('4901','Printed books, brochures, leaflets (incl. textbooks, guides)',0,'Nil-rated (notification 2/2017-CT(R) entry). Bill of supply; no ITC on inputs attributable.'),
 H('4902','Newspapers, journals and periodicals',0,'Nil-rated.'),
 H('4903','Children\'s picture, drawing or colouring books',0,'Nil-rated.'),
 H('4905','Maps, hydrographic charts, globes, atlases',0,'Moved to nil under GST 2.0 (was 12%)','verify'),
 H('4820','Exercise books, graph books, laboratory notebooks, notebooks',0,'Moved to nil under GST 2.0 (was 12%)','verify'),
 H('4820','Registers, account books, diaries, letter pads, order/receipt books, binders',18,'Not covered by the exercise-book nil entry','verify'),
 H('4817','Envelopes, letter cards, plain postcards, boxes of paper stationery',18,'','verify'),
 H('4802','Uncoated paper/paperboard (writing, printing, copier paper reams)',18,'Some exercise-book paper entries may be 5% after GST 2.0','verify'),
 H('4909','Printed greeting cards, postcards with message',5,'Was 12%; new slab assumed 5%','verify'),
 H('4911','Other printed matter: calendars, posters, trade catalogues, pictures',18,'Some sub-items (e.g. 4911 10 trade advertising material) may differ','verify'),
 H('9608','Ball-point pens, gel pens, fountain pens, markers, refills',18,'Ink refills and pens unchanged at 18% (verify)','verify'),
 H('9609','Pencils, crayons, pastels, drawing charcoal, tailor\'s chalk',0,'Pencils, crayons, pastels moved to nil (was 12%); chalk sticks may differ','verify'),
 H('4016','Erasers (rubber)',0,'Erasers moved to nil (was 5%)','verify'),
 H('8214','Pencil sharpeners and blades',0,'Sharpeners moved to nil (was 12%)','verify'),
 H('9017','Geometry boxes / mathematical instrument sets, scales, protractors',5,'Was 12%; likely 5%','verify'),
 H('9610','Slates and boards with writing surface',5,'Was 12%; likely 5%','verify'),
 H('3213','Artists\', students\' and poster colours',18,'Some students\' colours may have moved to 5%','verify'),
 H('4202','School bags, satchels, pencil pouches',18,'Rate post GST 2.0 to verify (some 4202 items moved to 5%)','verify'),
 H('3926','Plastic office/school supplies (files, folders, rulers, pencil boxes)',18,'','verify'),
 H('9503','Toys (tricycles, dolls, puzzles, models, ride-ons, construction sets)',5,'Was 12% (electronic toys 18% earlier); GST 2.0 5%','verify'),
 H('9504','Video game consoles and machines',18,'Was 28%','verify'),
 H('9504','Playing cards, chess, carrom boards, ludo, board games',5,'Was 12%','verify'),
 H('9505','Festive, carnival or other entertainment articles (Christmas decor, magic tricks)',5,'','verify'),
 H('4420','Wooden statuettes, caskets, ornamental handicraft articles',5,'Handicraft entry (5%)','verify'),
 H('6913','Ceramic statuettes / ornamental articles',5,'Handicraft entry; non-handicraft ceramics 18%','verify'),
 H('8306','Brass/metal statuettes, photo frames, ornaments',5,'Handicraft entry for handmade; machine-made 18%','verify'),
 H('7013','Glassware for decoration (gift items)',18,'','verify'),
 H('7117','Imitation jewellery (gift)',3,'','verify'),
 H('3406','Candles (gift/decor)',5,'','verify'),
 H('4823','Paper party plates/cups',5,'','verify'),
 H('998912','Printing of books/newspapers on job work (customer paper)',5,'Job work in relation to printing of 4901/4902','verify'),
 H('998912','Other printing services (job work, other than books)',18,'','verify'),
 H('9989','Photocopying, binding, lamination services',18,'Under Rs 20 L services threshold many shops unregistered','verify'),
 H('9961','Commission agent / consignment services',18,'','verify'),
 H('9973','Licensing of copyright (author royalty) - RCM when by author',18,'Rate after GST 2.0 verify (was 12%)','verify'),
]

COMP = [
 {'step':1,'name':'Line gross','formula':'qty * mrp_printed  |  qty * foreign_price * conversion_rate  |  qty * list_rate','output':'line_gross'},
 {'step':2,'name':'Line discount','formula':'line_gross * discount_pct/100 (trade / counter / library / board dealer)','output':'line_discount'},
 {'step':3,'name':'Line value','formula':'line_value = line_gross - line_discount; free-scheme lines at 0','output':'line_value'},
 {'step':4,'name':'Rate bucket','formula':'rate = rate_by_hsn(item_category, hsn) in {0, 3, 5, 18}','output':'rate_bucket'},
 {'step':5,'name':'Kit test','formula':'if kit sold at single price: kit_rate = max(rate of components); else each component keeps own rate','output':'kit_rate'},
 {'step':6,'name':'Taxable value (B2B ex-tax)','formula':'taxable_line = line_value (ex-GST rate)','output':'taxable_line'},
 {'step':7,'name':'Taxable value (B2C MRP-inclusive)','formula':'taxable_line = selling_price_incl / (1 + rate/100); tax_line = selling_price_incl - taxable_line','output':'taxable_line'},
 {'step':8,'name':'Invoice-level charges','formula':'freight/packing/branding: follows principal - apportion by value across buckets, or (conservative software practice) tax at highest rate present (verify)','output':'charges_by_bucket'},
 {'step':9,'name':'GST by bucket','formula':'intra: cgst = sgst = taxable_bucket * rate/2/100; inter: igst = taxable_bucket * rate/100; nil bucket 0','output':'gst_by_bucket'},
 {'step':10,'name':'Invoice total','formula':'sum(exempt values) + sum(taxable) + sum(gst)','output':'gross_total'},
 {'step':11,'name':'Round off','formula':'round(gross_total) - gross_total (|x| <= 0.99)','output':'round_off'},
 {'step':12,'name':'Adjustments','formula':'less advance / old-book buyback / gift voucher / returns credit; plus previous balance','output':'net_payable'},
 {'step':13,'name':'Withholding','formula':'TCS 0.5% by marketplace on net taxable (sec 52); GST TDS 2% govt (sec 51) on taxable > 2.5 L contract; IT 194Q 0.1% by buyer','output':'withholding'},
]

DOCS = [
 {'doc':'doc.bill_of_supply','when':'only nil/exempt goods (books, notebooks post GST 2.0) by a registered person; also every bill of a composition dealer','mandatory':True},
 {'doc':'doc.tax_invoice','when':'taxable goods/services (pens, toys, diaries, gifts) by a regular registered person','mandatory':True},
 {'doc':'doc.invoice_cum_bill_of_supply','when':'registered person selling both taxable and exempt goods to an unregistered buyer (rule 46A)','mandatory':False},
 {'doc':'doc.estimate_kacha_bill','when':'nano/unregistered shops and school-season counters; also pre-bill estimates of class sets','mandatory':False},
 {'doc':'doc.cash_memo','when':'unregistered retail cash sales','mandatory':False},
 {'doc':'doc.pos_receipt','when':'chains (POS with ISBN/EAN scanning)','mandatory':False},
 {'doc':'doc.delivery_challan','when':'sale-or-return / approval / consignment dispatch, specimen copies, school delivery before billing (rule 55)','mandatory':True},
 {'doc':'doc.approval_memo','when':'goods sent on approval to schools/corporates','mandatory':False},
 {'doc':'doc.statement_of_account','when':'SOR periodic settlement statement listing sold/returned copies','mandatory':False},
 {'doc':'doc.credit_note','when':'returns of unsold copies/stock; post-sale discounts; price protection','mandatory':False},
 {'doc':'doc.purchase_order','when':'school, library, corporate and govt orders','mandatory':False},
 {'doc':'doc.gem_contract','when':'govt purchase via GeM','mandatory':False},
 {'doc':'doc.receipt_voucher','when':'advance booking of class sets by registered dealer','mandatory':False},
 {'doc':'doc.e_way_bill','when':'taxable consignment > Rs 50,000 inter-state (intra-state limit per state); exempt goods (books) do not need one (rule 138(14), verify)','mandatory':False},
 {'doc':'doc.e_invoice_irn','when':'B2B invoices when AATO > Rs 5 cr','mandatory':False},
 {'doc':'doc.lorry_receipt','when':'transport parcels from wholesale markets','mandatory':False},
 {'doc':'doc.courier_docket','when':'mail orders, book post, marketplace','mandatory':False},
 {'doc':'doc.job_work_challan','when':'publisher sends paper to printer','mandatory':False},
 {'doc':'doc.self_invoice_rcm','when':'publisher paying royalty to unregistered/RCM author','mandatory':True},
 {'doc':'doc.bill_of_entry','when':'import of toys/books','mandatory':True},
 {'doc':'doc.test_certificate','when':'BIS/NABL test report for toys','mandatory':False},
 {'doc':'doc.warranty_card','when':'electronic toys, calculators, game consoles','mandatory':False},
 {'doc':'doc.marketplace_settlement','when':'sellers on marketplaces','mandatory':False},
 {'doc':'doc.ledger_khata','when':'udhaar accounts with schools/retailers; Diwali/Poila Baishakh new khata','mandatory':False},
 {'doc':'doc.packing_list','when':'school deliveries listing set components per student','mandatory':False},
]

TAXES = [
 {'tax':'tax.gst.cgst','when':'intra-state taxable lines','notes':'Nil on books/notebooks; 5/18/3 on others'},
 {'tax':'tax.gst.sgst','when':'intra-state taxable lines','notes':''},
 {'tax':'tax.gst.utgst','when':'intra-UT supplies in UTs without legislature (Chandigarh, Ladakh, Lakshadweep, A&N, DNH&DD)','notes':''},
 {'tax':'tax.gst.igst','when':'inter-state, imports, SEZ','notes':''},
 {'tax':'tax.gst.rcm','when':'author royalty (copyright by author to publisher), legal fees, GTA under RCM option','notes':'Self-invoice by publisher'},
 {'tax':'tax.gst.tcs_sec52','when':'marketplace sales: operator collects 0.5% of net taxable value','notes':'Not on nil-rated books (no taxable value) - verify'},
 {'tax':'tax.gst.tds_sec51','when':'supplies to govt departments/PSUs where contract taxable value > Rs 2.5 L','notes':'2% (1+1 or IGST 2)'},
 {'tax':'tax.it.tds','when':'royalty to authors 194J 10% (it_1961) / 393(1) (it_2025, verify sl. no.); commission 194H 2% / 393(1); printing contract 194C 1-2% / 393(1); purchase of goods 194Q 0.1% above Rs 50 L / 393(1)','notes':'Give both section references on TDS certificates'},
 {'tax':'tax.it.tcs','when':'waste paper scrap 206C(1) 1% (it_1961) / 394 (it_2025) if treated as scrap (verify)','notes':'206C(1H) omitted from 1 Apr 2025'},
 {'tax':'tax.customs.bcd','when':'import of toys (70%, verify), printed books (nil BCD, verify), stationery','notes':''},
 {'tax':'tax.customs.sws','when':'10% of BCD on imports','notes':''},
 {'tax':'tax.customs.igst_import','when':'imports at the goods rate','notes':''},
 {'tax':'tax.local.trade_licence','when':'municipal trade licence for shops','notes':'Shops & Establishments registration separately'},
]

COMPLIANCE = [
 {'id':f'comp.{V}.toys_qco_bis','name':'Toys (Quality Control) Order 2020 - BIS ISI mark','applies_when':'manufacture, import, sale, stock or distribution of toys for children under 14','detail':'From 1 Jan 2021 toys must conform to IS 9873 (Parts 1-9, mechanical/flammability/chemical) or IS 15644 (electric toys) and bear the Standard Mark under a BIS licence (CM/L number). Exemption for toys made and sold by artisans registered with the Development Commissioner (Handicrafts) and by registered GI proprietors/authorised users (verify current exemption text).','confidence':'statutory'},
 {'id':f'comp.{V}.toy_import_testing','name':'Toy import sample testing','applies_when':'import consignments of toys','detail':'DGFT/customs require samples from each consignment tested at NABL labs and released only on conformity (DGFT policy condition, 2019-20; verify current).','confidence':'verify'},
 {'id':f'comp.{V}.legal_metrology','name':'Legal Metrology (Packaged Commodities) declarations','applies_when':'pre-packed stationery, toys, gift items for retail sale','detail':'MRP incl. taxes, net quantity/count, manufacturer/packer/importer name and address, month-year of manufacture/import, country of origin, consumer care. Selling above MRP is an offence. Books: treatment as packaged commodity unclear - publishers print price; verify exemption.','confidence':'verify'},
 {'id':f'comp.{V}.isbn','name':'ISBN allocation','applies_when':'publishers issuing books','detail':'Free ISBN from the Raja Rammohun Roy National Agency for ISBN (Ministry of Education) via online portal; voluntary but needed for distribution/libraries.','confidence':'common_practice'},
 {'id':f'comp.{V}.printer_imprint','name':'Printer\'s and publisher\'s imprint on books','applies_when':'printed books and periodicals','detail':'Press and Registration of Periodicals Act 2023 replaced PRB Act 1867; books\' declaration/imprint obligations moved/changed - verify current requirement for books.','confidence':'verify'},
 {'id':f'comp.{V}.copyright_rcm','name':'Royalty to authors under RCM','applies_when':'publisher pays royalty to individual authors','detail':'RCM notification entry on copyright services by authors/composers to publishers; author may opt forward charge if registered. Self-invoice + payment voucher; TDS 194J/393.','confidence':'statutory'},
 {'id':f'comp.{V}.mixed_supply','name':'Mixed supply rule for kits/hampers','applies_when':'single price for a set of differently-taxed items','detail':'Sec 8(b) CGST Act: mixed supply taxed at the rate of the item attracting the highest rate. Itemised prices avoid it.','confidence':'statutory'},
 {'id':f'comp.{V}.rule_42_reversal','name':'ITC reversal for exempt outputs','applies_when':'dealers/manufacturers selling both nil (books/notebooks) and taxable goods','detail':'Common ITC reversal under rule 42/43 proportionate to exempt turnover; notebook makers after GST 2.0 face ITC accumulation (no refund for nil output, verify).','confidence':'statutory'},
 {'id':f'comp.{V}.eway_exempt','name':'E-way bill exemption for nil-rated goods','applies_when':'transport of books/exempt goods','detail':'Rule 138(14)(d): no e-way bill for goods exempt under the nil-rate notification; for mixed consignments the taxable value counts (verify).','confidence':'verify'},
 {'id':f'comp.{V}.school_vendor_rules','name':'School book/uniform vendor restrictions','applies_when':'school-linked set sales','detail':'CBSE affiliation bye-laws and state fee-regulation orders (Delhi DoE, Maharashtra, UP, Gujarat etc.) restrict schools from compelling purchase from specific vendors and from commercial activity; verify per state.','confidence':'verify'},
 {'id':f'comp.{V}.epr_ewaste','name':'EPR for electric toys and batteries','applies_when':'producers/importers of battery/electric toys','detail':'E-Waste (Management) Rules 2022 cover toys, leisure and sports equipment; Battery Waste Management Rules 2022 for cells; plastic packaging EPR for brand owners (verify thresholds).','confidence':'verify'},
 {'id':f'comp.{V}.composition','name':'Composition scheme for stationery/book shops','applies_when':'turnover <= Rs 1.5 cr','detail':'1% on turnover of taxable supplies (traders, exempt turnover excluded - verify); bill of supply with composition legend; no inter-state outward supply; cannot collect tax.','confidence':'verify'},
 {'id':f'comp.{V}.msme_45_days','name':'MSME 45-day payment','applies_when':'buyer purchases from Udyam micro/small supplier','detail':'Pay within 45 days (written agreement) else interest 3x bank rate; 43B(h) disallowance.','confidence':'statutory'},
 {'id':f'comp.{V}.cash_pan','name':'Cash limit and PAN','applies_when':'large cash sales (school/corporate)','detail':'No cash receipt >= Rs 2 L from one person per day/transaction/event (269ST it_1961; corresponding section in it_2025, verify); PAN quoted for sale > Rs 2 L.','confidence':'statutory'},
 {'id':f'comp.{V}.einvoice','name':'E-invoice','applies_when':'AATO > Rs 5 cr, B2B','detail':'IRN/QR on B2B tax invoices incl. those with nil lines (nil-only bills of supply are outside e-invoice - verify).','confidence':'verify'},
]

SCALE = {
 'scale.nano': 'School-gate khokha / pan-cum-stationery or footpath book seller. Unregistered (well under Rs 40 L). Hand-written kacha slip or no bill; prices from memory or MRP; "set" written as one total; udhaar in a diary for known parents; xerox Rs 1-2/page; covering charges in June. Never prints HSN/GST. Second-hand book sellers buy/sell by eye at % of MRP.',
 'scale.micro': 'Neighbourhood bookshop-stationery (1-3 counters). Often registered because of school-season turnover; Vyapar/Khatabook/myBillBook bills; invoice-cum-bill of supply; mixed nil books + 18% pens; composition common earlier, now regular to claim ITC on gifts. School lists pinned on wall, sets pre-packed with component list.',
 'scale.small': 'Bookshop with school tie-ups or stationery wholesaler (Nai Sarak, Aminabad, Princess Street). Tally/Busy/Marg; HSN-wise rate buckets; dozen/gross units; trade discount column; bundle packing and transport LR; school delivery challans and per-student set bills; SOR accounts with distributors.',
 'scale.medium': 'Regional distributor/publisher or toy importer. Busy/Tally Prime or ERP-lite; e-way bills for taxable consignments; credit notes for SOR returns; price-protection credit notes post GST 2.0; e-invoice once AATO > Rs 5 cr; RCM self-invoices for royalty; BIS licence and test reports.',
 'scale.large': 'Book/toy/gift chains (Crossword, Sapna Book House, Higginbothams, Starmark, Hamleys India, Archies) and large distributors. POS with ISBN/EAN scan, loyalty, gift vouchers; SAP/Oracle/LS Retail back-end; marketplace TCS reconciliation; display-fee income from publishers.',
 'scale.enterprise_listed': 'Listed manufacturers/publishers (Navneet Education, S Chand, DOMS Industries, Kokuyo Camlin, Linc, Flair Writing, Archies Ltd). SAP; e-invoice for all B2B; distributor DMS with schemes/claims; 6-digit HSN; returns provisioning; inverted-duty ITC planning after notebooks went nil.',
}

ROLES = {
 'role.brand_owner': 'Publisher/brand: bills distributors at MRP less 35-50% (books) or PTR; SOR terms; specimen challans; RCM royalty; credit notes for returns.',
 'role.manufacturer': 'Notebook/toy/pen maker: tax invoice to distributors; exercise books nil vs registers 18%; BIS licence on toys; job work challans for printing/binding.',
 'role.job_worker': 'Printer/binder on publisher paper: job work invoice 5% (verify) per forme/per copy; returns printed books on challan.',
 'role.distributor': 'Bills retailers at MRP less retailer margin; schemes 12+1; bundles/transport charges; handles SOR returns; e-way bill for taxable consignments.',
 'role.wholesaler': 'Cash-and-carry in wholesale markets; dozen/gross pricing; mixed buckets; low documentation for walk-in retailers.',
 'role.retailer': 'Counter/MRP-inclusive pricing; invoice-cum-bill of supply for mixed baskets; class sets; gift wrap/covering add-ons.',
 'role.institutional_supplier': 'Supplies schools/libraries/offices against PO/rate contract; library discount, conversion rates, GeM; GST TDS for govt.',
 'role.importer': 'Imports toys/books; BCD/SWS/IGST on bill of entry; mandatory toy testing; sells to distributors at landed cost + margin.',
 'role.consignment_agent': 'Book-fair stall/agency on commission: commission invoice 18% to publisher; sales may be in principal\'s name.',
 'role.ecommerce_seller': 'Marketplace books/toys: TCS 0.5% on taxable, 194O 0.1%; settlement report reconciles commission, shipping, returns.',
 'role.retailer+role.wholesaler': 'Combo shop (common in school markets): retail counter bills MRP-inclusive invoice-cum-bill of supply; wholesale counter bills ex-tax with trade discount to small shops; same SKU, two price lists.',
}

def SV(st, d, t, conf='regional_practice'): return {'state': st, 'detail': d, 'terms': t, 'confidence': conf}
STATES = [
 SV('state.DL','Nai Sarak (Chandni Chowk) - textbook and stationery wholesale; Chawri Bazar - paper and wedding cards; Sadar Bazar - toys, gifts, Diwali decor and party supplies wholesale; Daryaganj Sunday book market (now Mahila Haat) for second-hand books. Delhi DoE orders restrict schools from forcing book/uniform vendors (verify).',['copy','kitab','set','gaddi','kami','chhoot']),
 SV('state.WB','College Street (Boi Para) - publishers, new and second-hand books; Kolkata International Book Fair (Jan-Feb) stall sales and commission; Poila Baishakh haal khata (new ledger, dues settled, sweets); Burrabazar stationery/toys wholesale; Krishnanagar clay dolls; Bankura terracotta horse gifts.',['boi','khata','chhar','kamishon','haal khata','ferot']),
 SV('state.MH','Mumbai Princess Street/Kalbadevi stationery wholesale, Girgaon and Fort footpath books, Masjid Bunder toys/party goods; Pune Appa Balwant Chowk (ABC) textbook and guide hub (Navneet/Target digests); Balbharati textbooks sold at printed price through authorised dealers; Diwali ank (special issue magazines); chopda/vahi pujan on Diwali.',['vahya','pustak','sut','vahi','sanch','parat']),
 SV('state.TN','Chennai Moore Market (second-hand) and Parrys/Broadway stationery wholesale, Higginbothams; TN Textbook and Educational Services Corporation; Sivakasi - notebooks, diaries, calendars, labels printing hub (calendar/diary season Oct-Dec); Thanjavur dolls and Navaratri Golu doll sales.',['nottu puthagam','puthagam','thallupadi','golu bommai','kazhivu']),
 SV('state.KA','Channapatna lacquered wooden toys (GI); Bengaluru Avenue Road/Balepet books & stationery wholesale; Sapna Book House; Karnataka Textbook Society; Mysuru Dasara gombe habba doll season; Kinnal craft toys; Koppal toy cluster.',['pustaka','riyayati','gombe','channapatna gombe']),
 SV('state.AP','Kondapalli toys (GI, tella poniki wood) and Etikoppaka lacquer toys (GI) sold via Lepakshi emporia and co-operatives; Vijayawada stationery and textbook wholesale; AP govt textbooks.',['pustakam','taggimpu','bommalu','kondapalli bommalu']),
 SV('state.TS','Hyderabad Koti and Sultan Bazar textbook/stationery market, Abids Sunday book market; Telangana Govt Textbook Press.',['pustakam','taggimpu','Koti books']),
 SV('state.UP','Lucknow Aminabad books & stationery wholesale; Prayagraj Katra competitive-exam books; Varanasi wooden lacquerware and toys (GI); Noida/YEIDA toy manufacturing cluster; school-season "copy-kitab" sets; UP fee regulation on school-vendor tie-ups (verify).',['copy','kitab','kunji','set','kami']),
 SV('state.BR','Patna Ashok Rajpath book market (school, college, competitive exam books, guides/kunji), kacha slips dominant, udhaar.',['copy-kitab','kunji','guide','chhoot']),
 SV('state.RJ','Jaipur gifts and handicrafts (blue pottery, brass, marble idols, lac bangles), Johari Bazaar imitation jewellery; Kota coaching study material; red cloth bahi-khata on Diwali (Marwari bahi pujan).',['bahi','tohfa','vatav','lal bahi']),
 SV('state.KL','Onam and Vishu gifting; Kottayam publishing hub (DC Books etc.); KBPS prints state textbooks (free distribution in govt schools); Malayalam book fairs.',['pusthakam','kizhivu','onakkodi','sammanam']),
 SV('state.GJ','Ahmedabad Relief Road/Gandhi Road stationery wholesale; Diwali chopda pujan - red bound chopda with firm name in gold foil, bought Dhanteras to Labh Pancham; Gujarati "nondhpothi" notebooks.',['chopdi','chopda','nondhpothi','vatav','bhet']),
 SV('state.PB','Punjabi-medium textbooks (PSEB); Jalandhar/Ludhiana school markets; Gurmukhi titles on bills.',['kitaab','copy','chhoot']),
 SV('state.OD','Cuttack Binod Bihari book market; Odia textbook bureau; Raghurajpur pattachitra gifts.',['bahi','khata','rihati']),
 SV('state.AS','Guwahati Panbazar book market; Assamese publishers; Bihu gifting (gamosa crossover - textiles).',['kitap','rehai']),
 SV('state.JK','Kashmir papier-mache and walnut-wood gift articles (handicraft 5%, GI); Srinagar book markets.',['tohfa','kar-e-kalamdani']),
 SV('state.MP','Indore and Bhopal school markets; Chhindwara/Gwalior; bahi-khata Diwali purchase.',['bahi','copy','set']),
 SV('state.HR','Gurugram corporate gifting buyers (inter-state IGST purchases from Jaipur/Delhi); school-vendor restrictions under Haryana School Education Rules (verify).',['tohfa','gift hamper']),
 SV('state.CH','UT: CGST + UTGST on taxable intra-UT supplies; Sector 17/22 book markets.',['kitaab','copy'],'statutory'),
 SV('state.GA','Panaji book shops; Konkani/Marathi titles; Christmas decor and gift season.',['pustak','bhet']),
]

TERMS = [
 ('copy','hi_latn','fld.stationery_books_toys_gifts.item_category'),('kitab','hi_latn','fld.stationery_books_toys_gifts.title'),
 ('kunji','hi_latn','fld.stationery_books_toys_gifts.item_category'),('chhoot','hi_latn','chg.stationery_books_toys_gifts.retail_counter_discount'),
 ('kamishan','hi_latn','chg.stationery_books_toys_gifts.publisher_trade_discount'),('chhar','bn_latn','chg.stationery_books_toys_gifts.publisher_trade_discount'),
 ('sut','mr_latn','chg.stationery_books_toys_gifts.publisher_trade_discount'),('vatav','gu_latn','chg.stationery_books_toys_gifts.publisher_trade_discount'),
 ('thallupadi','ta_latn','chg.stationery_books_toys_gifts.publisher_trade_discount'),('kizhivu','ml_latn','chg.stationery_books_toys_gifts.retail_counter_discount'),
 ('riyayati','kn_latn','chg.stationery_books_toys_gifts.retail_counter_discount'),('taggimpu','te_latn','chg.stationery_books_toys_gifts.retail_counter_discount'),
 ('ferot','bn_latn','chg.stationery_books_toys_gifts.sale_or_return_credit'),('wapsi','hi_latn','chg.stationery_books_toys_gifts.sale_or_return_credit'),
 ('parat','mr_latn','chg.stationery_books_toys_gifts.sale_or_return_credit'),('gaddi','hi_latn','chg.stationery_books_toys_gifts.bundle_packing_gaddi'),
 ('palledari','hi_latn','chg.stationery_books_toys_gifts.bundle_packing_gaddi'),('cover chadhana','hi_latn','chg.stationery_books_toys_gifts.book_covering_charge'),
 ('kavhar','mr_latn','chg.stationery_books_toys_gifts.book_covering_charge'),('sanch','mr_latn','chg.stationery_books_toys_gifts.school_kit_bundle_price'),
 ('set','hi_latn','chg.stationery_books_toys_gifts.school_kit_bundle_price'),('vahya','mr_latn','fld.stationery_books_toys_gifts.item_category'),
 ('nottu puthagam','ta_latn','fld.stationery_books_toys_gifts.item_category'),('chopda','gu_latn','chg.stationery_books_toys_gifts.chopda_pujan_binding'),
 ('bahi','hi_latn','chg.stationery_books_toys_gifts.chopda_pujan_binding'),('haal khata','bn_latn','doc.ledger_khata'),
 ('raddi','hi_latn','chg.stationery_books_toys_gifts.raddi_scrap_paper_sale'),('namuna','hi_latn','chg.stationery_books_toys_gifts.specimen_copies_free'),
 ('dak kharch','hi_latn','chg.stationery_books_toys_gifts.book_post_postage'),('VPP','en','chg.stationery_books_toys_gifts.book_post_postage'),
 ('purani kitab','hi_latn','chg.stationery_books_toys_gifts.old_book_buyback_credit'),('bayana','hi_latn','chg.stationery_books_toys_gifts.advance_booking_textbooks'),
 ('khilona','hi_latn','fld.stationery_books_toys_gifts.item_category'),('gombe','kn_latn','fld.stationery_books_toys_gifts.gi_tag'),
 ('bommalu','te_latn','fld.stationery_books_toys_gifts.gi_tag'),('golu bommai','ta_latn','fld.stationery_books_toys_gifts.gi_tag'),
 ('tohfa','ur_latn','fld.stationery_books_toys_gifts.item_category'),('upahar','hi_latn','fld.stationery_books_toys_gifts.item_category'),
 ('dasta','hi_latn','fld.stationery_books_toys_gifts.uom'),('rim','hi_latn','fld.stationery_books_toys_gifts.uom'),
 ('PTR','en','chg.stationery_books_toys_gifts.retailer_margin_off_mrp'),('12+1','en','chg.stationery_books_toys_gifts.dozen_scheme_free'),
 ('SOR','en','chg.stationery_books_toys_gifts.sale_or_return_credit'),('conv rate','en','chg.stationery_books_toys_gifts.foreign_price_conversion'),
]
regional_terms = [{'term': t, 'lang': l, 'means': m} for t, l, m in TERMS]

DET = {
 'strong': ['ISBN', '978-81', '978-93', 'bill of supply + books', 'class set / std set', 'textbook', 'notebook 172 pages', 'long book', 'four line', 'CM/L', 'IS 9873', 'BIS ISI toy', 'sale or return', 'specimen copy', 'trade discount 35%', 'Balbharati', 'NCERT', 'Navneet', 'Classmate', 'DOMS', 'Camlin', 'Natraj', 'Apsara', 'Reynolds', 'Funskool', 'gift hamper', 'gift wrap'],
 'medium': ['pages', 'ruled', 'dozen', 'gross', 'ream', 'MRP', 'publisher', 'author', 'edition', 'geometry box', 'school bag', 'puzzle', 'board game', 'greeting card', 'engraving', 'lamination', 'xerox', 'binding'],
 'weak': ['set', 'pcs', 'nos', 'box', 'pack', 'card'],
 'hsn_prefixes': ['4901','4902','4903','4905','4820','4817','4802','4909','4911','9608','9609','4016','8214','9017','9610','3213','4202','3926','9503','9504','9505','4420','6913','8306','7013','7117','3406','4823','998912'],
 'units': ['unit.piece','unit.dozen','unit.gross','unit.set','unit.pack','unit.box','unit.ream','unit.bundle','unit.sheet','unit.pair'],
 'negative': ['gross wt + net wt + purity (jewellery)', 'metre/fabric', 'batch no + expiry (pharma)', 'printing job work for labels/cartons only (printing_publishing)', 'kWh', 'per bag cement', 'fireworks/crackers (Sivakasi, other vertical)'],
}

def VR(i, ch, sev): return {'id': f'rule.{V}.{i}', 'check': ch, 'severity': sev}
RULES = [
 VR('nil_books_no_tax','HSN 4901/4902/4903 lines must carry 0% GST and no tax amount','error'),
 VR('bill_of_supply_no_tax','Document type bill of supply must show no CGST/SGST/IGST','error'),
 VR('no_old_slabs','gst_rate in {12, 28} invalid for invoice date >= 22 Sep 2025','error'),
 VR('exercise_book_rate','HSN 4820 described as exercise book/notebook/graph/lab book with gst_rate > 0 on/after 22 Sep 2025 -> warn (nil, verify); register/diary at 0% -> warn','warn'),
 VR('line_arith','line_amount = qty * net_rate (+-0.50) and net_rate = price * (1 - discount_pct/100) (+-0.01)','error'),
 VR('foreign_conv','for foreign-priced lines: line_gross = qty * foreign_price * conversion_rate (+-1.00)','error'),
 VR('mrp_ceiling','selling price incl. GST per unit <= MRP printed (Legal Metrology)','error'),
 VR('mrp_back_calc','B2C MRP-inclusive: taxable = price/(1+rate) and tax = price - taxable, rounded to paise (+-0.01 per line)','error'),
 VR('gst_bucket_sum','sum of GST per rate bucket = bucket taxable * rate (+-1.00 per bucket); CGST = SGST (+-0.01)','error'),
 VR('kit_highest_rate','kit_id lines with no individual prices and a single kit price -> tax rate must equal max component rate','error'),
 VR('isbn_checksum','ISBN-13: sum(digit_i * (1 if i even else 3)) mod 10 == 0; ISBN-10 mod 11 check','warn'),
 VR('toy_bis','item_category toy with no bis_licence_no and gi_tag none -> warn (QCO 2020)','warn'),
 VR('discount_range','trade discount > 45% on current titles or > 70% on any -> warn (remainder stock / data entry)','warn'),
 VR('sor_qty','settlement: billed_qty = dispatched_qty - returned_qty (exact) for SOR challans; invoice within 6 months of dispatch','error'),
 VR('mixed_doc_type','registered seller with both nil and taxable lines: document must be tax invoice or invoice-cum-bill of supply','warn'),
 VR('round_off','|round_off| <= 0.99','error'),
 VR('ewb_value','e-way bill needed when taxable consignment value (excluding exempt lines) > Rs 50,000 inter-state / state limit intra-state','warn'),
 VR('cash_limit','cash received from one person >= Rs 2,00,000 -> error (269ST / it_2025 equivalent)','error'),
 VR('b2cl','inter-state B2C invoice > Rs 1,00,000 -> report as B2CL','info'),
 VR('composition_legend','composition dealer: bill of supply with legend, no tax, no inter-state sale','error'),
]

# ---------------- examples (computed) ----------------
EX = []
# 1. Nano kacha bill, Patna
l1 = [('Copy (long, 172 pg) Natraj-type', 6, 40), ('Pencil box (10 pencils)', 1, 50), ('Rubber + kater (eraser+sharpener)', 1, 10),
      ('Geometry box', 1, 120), ('Brown cover sheet', 10, 3), ('Name slip packet', 1, 10), ('Cover chadhai (8 kitab x Rs 5)', 8, 5)]
lines1 = [{'item': n, 'qty': q, 'rate': r, 'amount': q * r} for n, q, r in l1]
tot1 = sum(x['amount'] for x in lines1)
EX.append({'title': 'Class 3 copy-kitab set on kacha parchi, school-gate stationery khokha, Patna (June school opening)', 'scale': 'scale.nano', 'state': 'state.BR',
  'header': {'document_type': 'estimate/kacha slip', 'seller': 'Sharma Stationery & Xerox, Ashok Rajpath (unregistered)', 'date': '2026-06-22', 'customer': 'Ramesh ji (beta Class 3, DPS)', 'gstin': None},
  'lines': lines1,
  'totals': {'gross': tot1, 'chhoot (discount)': -20, 'net': tot1 - 20, 'paid_cash': 300, 'baaki (udhaar in diary)': tot1 - 20 - 300},
  'notes': 'No GST, no HSN; unregistered (< Rs 40 L). Textbooks bought separately from school. Covering labour Rs 40 is a service but irrelevant below threshold. If this shop were registered post GST 2.0: copies, pencils, eraser, sharpener nil; geometry box 5% (verify); covering 18% (verify).'})

# 2. Pune micro/small invoice-cum-bill of supply
pen_tv, pen_t = incl(100, 18); geo_tv, geo_t = incl(150, 5); bag_tv, bag_t = incl(1180, 18)
ex_lines = [
 {'item': 'Balbharati Std 7 textbook set (Marathi medium)', 'hsn': '4901', 'qty': 1, 'mrp': 520, 'disc_pct': 0, 'value': 520.00, 'gst_pct': 0},
 {'item': 'Navneet Std 7 digest (all subjects)', 'hsn': '4901', 'qty': 1, 'mrp': 380, 'disc_pct': 10, 'value': 342.00, 'gst_pct': 0},
 {'item': 'Notebook long 200 pg, single line', 'hsn': '4820', 'qty': 12, 'mrp': 45, 'disc_pct': 10, 'value': 486.00, 'gst_pct': 0},
]
tx_lines = [
 {'item': 'Ball pen pack of 10 (MRP 100 incl.)', 'hsn': '9608', 'qty': 1, 'price_incl': 100, 'taxable': pen_tv, 'gst_pct': 18, 'cgst': r2(pen_t/2), 'sgst': r2(pen_t - r2(pen_t/2))},
 {'item': 'Geometry box (MRP 150 incl.)', 'hsn': '9017', 'qty': 1, 'price_incl': 150, 'taxable': geo_tv, 'gst_pct': 5, 'cgst': r2(geo_t/2), 'sgst': r2(geo_t - r2(geo_t/2))},
 {'item': 'School bag (MRP 1,180 incl.)', 'hsn': '4202', 'qty': 1, 'price_incl': 1180, 'taxable': bag_tv, 'gst_pct': 18, 'cgst': r2(bag_t/2), 'sgst': r2(bag_t - r2(bag_t/2))},
]
exempt2 = sum(x['value'] for x in ex_lines); taxable2 = r2(sum(x['taxable'] for x in tx_lines)); gst2 = r2(pen_t + geo_t + bag_t)
gross2 = r2(exempt2 + taxable2 + gst2)
EX.append({'title': 'Std 7 school purchase, invoice-cum-bill of supply, bookshop at Appa Balwant Chowk, Pune', 'scale': 'scale.micro', 'state': 'state.MH',
  'header': {'document_type': 'invoice-cum-bill of supply', 'seller_gstin': '27ABCPD1234E1Z5', 'invoice_no': 'ABC/26-27/01482', 'date': '2026-06-08', 'buyer': 'Parent (unregistered)', 'place_of_supply': '27-Maharashtra', 'software': 'Vyapar'},
  'lines': ex_lines + tx_lines,
  'totals': {'exempt_nil_value': exempt2, 'taxable_value': taxable2, 'cgst': r2(sum(x['cgst'] for x in tx_lines)), 'sgst': r2(sum(x['sgst'] for x in tx_lines)), 'total_gst': gst2, 'grand_total': gross2, 'round_off': r2(round(gross2) - gross2), 'payable': round(gross2)},
  'notes': 'Rule 46A invoice-cum-bill of supply. Balbharati books at printed price (no discount). Notebooks nil from 22 Sep 2025 (verify). Geometry box 5% and school bag 18% are assumptions marked verify. HSN 4-digit (AATO < Rs 5 cr).'})

# 3. Delhi Nai Sarak wholesaler -> UP retailer, inter-state tax invoice
nb = 600 * 42.00; pen = r2(100 * 61.02); dia_g = 50 * 150; dia = dia_g * 0.8; geo = 24 * 90.0; frt = 590.0
t18 = r2(pen + dia + frt); t5 = geo; i18 = r2(t18 * 0.18); i5 = r2(t5 * 0.05)
tot3 = r2(nb + t18 + t5 + i18 + i5)
EX.append({'title': 'Stationery wholesale, Nai Sarak Delhi to retailer in Meerut (UP), inter-state tax invoice (Busy)', 'scale': 'scale.small', 'state': 'state.DL',
  'header': {'document_type': 'tax invoice', 'seller_gstin': '07AAKFG5678L1Z2', 'buyer_gstin': '09ABDPS4321K1Z9', 'invoice_no': 'NS/2627/3317', 'date': '2026-04-04', 'place_of_supply': '09-Uttar Pradesh', 'credit_days': 30, 'transport': 'Bus parcel, LR 55821'},
  'lines': [
   {'item': 'Notebook 172 pg long, MRP 60 (50 dozen)', 'hsn': '4820', 'qty': 600, 'uom': 'PCS', 'rate': 42.00, 'note': 'MRP less 30%', 'value': nb, 'gst_pct': 0, 'igst': 0},
   {'item': 'Ball pen box of 10 (MRP 100)', 'hsn': '9608', 'qty': 100, 'uom': 'BOX', 'rate': 61.02, 'note': 'PTR ex-GST = 100/1.18 x (1-28%)', 'value': pen, 'gst_pct': 18, 'igst': r2(pen * 0.18)},
   {'item': 'Diary 2027 executive', 'hsn': '4820', 'qty': 50, 'uom': 'PCS', 'rate': 150, 'disc_pct': 20, 'value': dia, 'gst_pct': 18, 'igst': r2(dia * 0.18)},
   {'item': 'Geometry box', 'hsn': '9017', 'qty': 24, 'uom': 'PCS', 'rate': 90, 'value': geo, 'gst_pct': 5, 'igst': i5},
   {'item': 'Freight & gaddi packing (2 bundles + bus parcel)', 'hsn': '9965', 'qty': 1, 'rate': frt, 'value': frt, 'gst_pct': 18, 'igst': r2(frt * 0.18)},
  ],
  'totals': {'nil_value': nb, 'taxable_18': t18, 'igst_18': i18, 'taxable_5': t5, 'igst_5': i5, 'total_igst': r2(i18 + i5), 'grand_total': tot3, 'round_off': r2(round(tot3) - tot3), 'payable': round(tot3)},
  'notes': 'Freight taxed at highest rate present (conservative software practice; pro-rata apportionment across buckets is the alternative - verify). E-way bill: taxable consignment value = Rs %.2f (< Rs 50,000) because exempt notebooks are excluded -> not required (verify). Pen 18%%, diary 18%%, geometry box 5%% marked verify.' % r2(t18 + t5 + i18 + i5)})

# 4. Kolkata publisher SOR settlement
net = 350 * 0.65; sold = 350 * net; dmg = 30 * r2(net * 0.5); tot4 = r2(sold + dmg)
EX.append({'title': 'Bengali publisher (College Street) sale-or-return settlement with Kolkata bookshop, bill of supply', 'scale': 'scale.small', 'state': 'state.WB',
  'header': {'document_type': 'bill of supply', 'seller_gstin': '19AABFM2468P1ZX', 'buyer_gstin': '19ACQPB1357R1Z4', 'bill_no': 'SOR/26-27/0091', 'date': '2026-10-15', 'order_basis': 'sale or return', 'challan_ref': 'DC/26-27/0412 dated 2026-06-10 (500 copies)', 'credit_days': 60},
  'lines': [
   {'item': 'Novel (Bengali), MRP 350', 'hsn': '4901', 'dispatched': 500, 'returned_good': 120, 'returned_damaged': 30, 'billed_qty': 350, 'disc_pct': 35, 'net_rate': net, 'value': sold, 'gst_pct': 0},
   {'item': 'Damaged copies - shop bears 50% of net', 'hsn': '4901', 'qty': 30, 'rate': r2(net * 0.5), 'value': dmg, 'gst_pct': 0},
  ],
  'totals': {'nil_value': tot4, 'gst': 0, 'round_off': r2(round(tot4 + 0.001) - tot4), 'payable': round(tot4 + 0.001)},
  'notes': 'Dispatch on delivery challan (rule 55); bill of supply raised at settlement within 6 months (sec 31(7)). No GST (nil-rated), no credit note needed because only sold copies are billed. Bengali trade calls the 35% "kamishon" - it is a trade discount, no 194H TDS.'})

# 5. Bengaluru toy chain POS
rc = r2(2999 * 0.9)
items5 = [('RC car (imported, BIS CM/L-7600012345), coupon 10%', '9503', rc, 5), ('Channapatna wooden toy set (GI, handicraft)', '9503', 850, 5),
          ('Board game (family)', '9504', 699, 5), ('AA batteries pack of 4', '8506', 120, 18), ('Gift wrap', '9503', 50, 18)]
lines5 = []
for n, h, p_, rt in items5:
    tv, t = incl(p_, rt); lines5.append({'item': n, 'hsn': h, 'price_incl': p_, 'gst_pct': rt, 'taxable': tv, 'gst': t, 'cgst': r2(t/2), 'sgst': r2(t - r2(t/2))})
lines5[4]['hsn'] = '4823'
tv5 = r2(sum(x['taxable'] for x in lines5))
g5 = r2(sum(x['gst'] for x in lines5)); gross5 = r2(sum(x['price_incl'] for x in lines5))
EX.append({'title': 'Toy chain POS receipt-cum-tax invoice, Bengaluru mall store', 'scale': 'scale.large', 'state': 'state.KA',
  'header': {'document_type': 'tax invoice (POS)', 'seller_gstin': '29AAECT9876Q1ZM', 'invoice_no': 'BLR07-2627-018842', 'date': '2026-10-18', 'occasion': 'Navaratri/Dasara', 'payment': 'card'},
  'lines': lines5,
  'totals': {'taxable_5': r2(sum(x['taxable'] for x in lines5 if x['gst_pct'] == 5)), 'gst_5': r2(sum(x['gst'] for x in lines5 if x['gst_pct'] == 5)),
             'taxable_18': r2(sum(x['taxable'] for x in lines5 if x['gst_pct'] == 18)), 'gst_18': r2(sum(x['gst'] for x in lines5 if x['gst_pct'] == 18)),
             'total_taxable': tv5, 'total_gst': g5, 'gross': gross5, 'round_off': r2(round(gross5) - gross5), 'payable': round(gross5)},
  'notes': 'MRP-inclusive back-calculation per line. Toys/board games 5% (verify), batteries 18% (verify), gift wrap billed separately at 18% (some chains treat as follows-principal; verify). Coupon reduces the transaction value of the RC car line. Channapatna toy may rely on GI/artisan exemption from BIS mark.'})

# 6. Jaipur corporate hampers
h_rate = 1500; n = 200; base6 = h_rate * n; brand = 40 * n; frt6 = 6000; tv6 = base6 + brand + frt6; ig6 = r2(tv6 * 0.18)
alt = {'brass diya set (handicraft 5%)': 600, 'pen set (18%)': 500, 'diary (18%)': 400}
alt_gst = r2(600 * 0.05 + 500 * 0.18 + 400 * 0.18)
EX.append({'title': 'Diwali corporate gift hampers, Jaipur supplier to Gurugram company (inter-state, single hamper price = mixed supply)', 'scale': 'scale.medium', 'state': 'state.RJ',
  'header': {'document_type': 'tax invoice', 'seller_gstin': '08AAGFJ1122H1Z6', 'buyer_gstin': '06AAACX3344B1ZQ', 'invoice_no': 'JG/26-27/0207', 'date': '2026-10-28', 'place_of_supply': '06-Haryana', 'po_reference': 'PO-HR-55120', 'irn': 'required if seller AATO > Rs 5 cr', 'e_way_bill': 'required (> Rs 50,000 inter-state)'},
  'lines': [
   {'item': 'Diwali hamper (brass diya set + pen set + diary, basket packed) - single price', 'hsn': '8306', 'qty': n, 'rate': h_rate, 'value': base6, 'gst_pct': 18, 'igst': r2(base6 * 0.18), 'note': 'mixed supply -> highest rate 18%; HSN of highest-rated item may be used instead (verify practice)'},
   {'item': 'Logo branding on pen and diary (setup included)', 'hsn': '9608', 'qty': n, 'rate': 40, 'value': brand, 'gst_pct': 18, 'igst': r2(brand * 0.18)},
   {'item': 'Freight Jaipur-Gurugram', 'hsn': '9965', 'qty': 1, 'rate': frt6, 'value': frt6, 'gst_pct': 18, 'igst': r2(frt6 * 0.18)},
  ],
  'totals': {'taxable': tv6, 'igst_18': ig6, 'grand_total': r2(tv6 + ig6), 'round_off': 0.0, 'payable': round(tv6 + ig6)},
  'notes': 'If priced per component (diya 600 @5%%, pen set 500 @18%%, diary 400 @18%%) GST per hamper = Rs %.2f instead of Rs %.2f, saving Rs %.2f x 200 = Rs %.2f. Buyer cannot claim ITC on gifts (17(5)(h)); employee gifts above Rs 50,000/yr are perquisites. Handicraft 5%% rate for brass diya: verify.' % (alt_gst, h_rate * 0.18, h_rate * 0.18 - alt_gst, (h_rate * 0.18 - alt_gst) * 200)})

EDGE = [
 'Single-price school kit with textbooks + notebooks + bag: mixed supply at 18% (bag rate) taxes even the nil books; itemise prices to keep books nil.',
 'Kit of only textbooks + notebooks + pencils/erasers/sharpeners is wholly nil after GST 2.0 (verify) even at a single price.',
 'Exercise book vs register/diary: same HSN 4820 but exercise/graph/lab notebooks nil (verify) and registers/diaries/account books 18% (verify); "long book" and "practical book" count as exercise books.',
 'Inverted duty for notebook makers after GST 2.0: inputs (paper, board, ink) taxed, output nil -> ITC cannot be used and is not refundable for nil output; affects pricing (verify relief).',
 'Bill dated before vs after 22 Sep 2025: notebooks 12% -> nil, toys 12% -> 5%; credit notes for pre-change invoices keep the original rate.',
 'Sale-or-return dispatch older than 6 months without return or invoice is deemed supplied (sec 31(7)); for nil books only a bill of supply is due.',
 '"Commission 35%" on publisher bills is a trade discount; real commission (book-fair agent) is a taxable service with TDS 194H/393.',
 'Foreign-priced books: conversion rate printed in header; libraries often cap it; Indian-priced reprints on same bill ignore it.',
 'Toy without ISI mark/CM/L: sale is an offence under QCO 2020 unless handicraft/GI artisan exemption; flag for compliance, not tax.',
 'Battery inside toy box at one price = part of toy (composite, toy rate); batteries sold separately = 18% (verify).',
 'Gift hamper containing food (dry fruits, chocolates) plus decor: still mixed supply at highest rate; food items belong to food verticals.',
 'Gift voucher redemption is payment, not discount; coupon/discount shown on bill reduces taxable value.',
 'Second-hand books: nil-rated, so margin scheme question does not arise; second-hand toys/gifts sold as-is may use rule 32(5) margin valuation (verify eligibility).',
 'Printer using own paper to print a publisher\'s book supplies goods (4901, nil); using publisher\'s paper supplies job work service (5%, verify).',
 'Author royalty: RCM on publisher unless author registered and opted forward charge; advance royalty triggers RCM on payment.',
 'Composition stationery shop selling books + pens: cannot collect tax, prints bill of supply with legend; composition tax on taxable turnover only (verify).',
 'E-way bill: mixed consignment value counts only taxable lines (verify); a lorry of textbooks alone needs no EWB but needs invoice/challan copy.',
 'School collects money for books on its own receipt and pays vendor: GST position of school (pure agent vs supplier) is disputed; vendor bills parents or school depending on contract (verify).',
 'Chopda/bahi bought for Diwali pujan is an account book (18%, verify), not an exercise book.',
 'Rakhi (non-precious thread) nil (verify) but rakhi gift sets with chocolates or silver coins are mixed supplies.',
]

data = {
 'id': f'vert.{V}', 'name': 'Stationery, books, toys and gifts', 'sector': 'mixed',
 'summary': 'Publishers, printers, book distributors, bookshops, school-set suppliers, stationery makers/wholesalers/retailers, xerox counters, toy makers/importers/shops, handicraft and GI toys, gift and corporate-gifting suppliers. Defining billing traits: nil-rated books (bill of supply) mixed with 5/18% stationery and toys on one bill; trade discount off printed MRP; sale-or-return with challans and settlement; class-wise school kits where a single price makes a mixed supply taxed at the highest rate; GST 2.0 moved exercise books, pencils, erasers, sharpeners, maps to nil and toys to 5% (verify); BIS ISI mark mandatory on toys; strong school-season (Apr-Jun) and festival (Diwali, Onam, Navaratri, Christmas) seasonality.',
 'subsegments': subsegments,
 'typical_roles': ['role.brand_owner', 'role.manufacturer', 'role.job_worker', 'role.importer', 'role.distributor', 'role.super_stockist', 'role.wholesaler', 'role.retailer', 'role.institutional_supplier', 'role.consignment_agent', 'role.commission_agent', 'role.ecommerce_seller', 'role.service_provider', 'role.govt_supplier'],
 'typical_channels': ['chan.walk_in_counter', 'chan.b2c_retail', 'chan.b2b_credit', 'chan.b2b_cash', 'chan.institutional', 'chan.consignment', 'chan.approval_sale', 'chan.gem_portal', 'chan.marketplace', 'chan.d2c_website', 'chan.exhibition_fair', 'chan.general_trade', 'chan.modern_trade', 'chan.dealer_network', 'chan.import'],
 'hsn_sac': HSN,
 'billing_models': ['bm.mrp_based', 'bm.per_piece', 'bm.consignment_sale', 'bm.approval_sale', 'bm.package', 'bm.job_work_conversion', 'bm.commission', 'bm.contract_rate', 'bm.subscription', 'bm.running_account', 'bm.barter_exchange', 'bm.weight_based'],
 'header_fields': HEADER, 'line_item_fields': LINES, 'charge_elements': CH,
 'uses_universal_charges': ['chg.mrp', 'chg.base_price', 'chg.trade_discount', 'chg.cash_discount', 'chg.quantity_discount', 'chg.scheme_discount', 'chg.special_discount', 'chg.festive_offer_discount', 'chg.coupon_discount', 'chg.loyalty_redemption', 'chg.free_goods', 'chg.rate_difference', 'chg.turnover_discount', 'chg.freight_outward', 'chg.freight_inward', 'chg.packing_forwarding', 'chg.delivery_charge', 'chg.hamali_labour', 'chg.gift_wrapping', 'chg.carry_bag', 'chg.installation', 'chg.card_surcharge', 'chg.cod_fee', 'chg.platform_fee', 'chg.sample_free', 'chg.damage_deduction', 'chg.shortage_deduction', 'chg.late_payment_interest', 'chg.advance_adjusted', 'chg.previous_balance', 'chg.credit_note_adjusted', 'chg.brokerage_commission', 'chg.testing_inspection', 'chg.certification_fee', 'chg.round_off', 'chg.tax_inclusive_adjustment', 'chg.cgst', 'chg.sgst', 'chg.utgst', 'chg.igst', 'chg.gst_tcs', 'chg.gst_tds', 'chg.tds_income_tax', 'chg.tcs_income_tax'],
 'computation_order': COMP, 'documents': DOCS, 'taxes': TAXES, 'compliance': COMPLIANCE,
 'scale_variations': SCALE, 'role_variations': ROLES, 'state_variations': STATES, 'regional_terms': regional_terms,
 'detection_signals': DET, 'validation_rules': RULES, 'example_invoices': EX, 'edge_cases': EDGE,
 'related_verticals': ['vert.printing_publishing', 'vert.textiles_apparel', 'vert.kirana_general_retail', 'vert.ecommerce_marketplace_seller', 'vert.education_training', 'vert.import_export_trade', 'vert.government_supply_b2g', 'vert.chemicals_plastics_packaging', 'vert.jewellery_bullion', 'vert.consumer_electronics_mobile', 'vert.food_beverage_restaurants'],
 'sources_to_verify': [
  'CBIC GST rate notifications of Sep 2025 (GST 2.0) - entries for 4820 exercise books, 9609 pencils/crayons, 4016 erasers, 8214 sharpeners, 4905 maps/globes, 9503 toys, 9504 games, 4909 cards, 9017 geometry boxes, 4202 school bags',
  'Notification 2/2017-CT(R) (nil goods) as amended - 4901/4902/4903',
  'RCM services notification 13/2017-CT(R) as amended - author copyright entry',
  'Rule 46A, rule 55 and sec 31(7) CGST Act (invoice-cum-bill of supply; goods on approval)',
  'Rule 138(14) CGST Rules - e-way bill exemptions for exempt goods',
  'Toys (Quality Control) Order 2020 (DPIIT) and amendments; BIS IS 9873 / IS 15644',
  'DGFT notification on sample testing of imported toys; Customs Tariff for 9503 BCD',
  'Legal Metrology (Packaged Commodities) Rules 2011 - applicability to books; GST 2.0 MRP re-sticker circular',
  'Press and Registration of Periodicals Act 2023 - book imprint requirements',
  'Income-tax Act 2025 section 393 table serial numbers for 194J/194H/194C/194Q equivalents; section for 269ST equivalent',
  'State fee-regulation / school vendor orders (Delhi DoE, Maharashtra, UP, Gujarat, Haryana)',
 ],
}
sys.exit(write(data, V))
