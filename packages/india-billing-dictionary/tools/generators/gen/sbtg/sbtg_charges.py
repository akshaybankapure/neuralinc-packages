import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[4] / "tools/generators/gen/sbtg"))
from sbtg_lib import *
V = 'stationery_books_toys_gifts'
f = lambda k: f'fld.{V}.{k}'
R_ALL = ['role.retailer', 'role.wholesaler', 'role.distributor']
CH = []
a = CH.append

a(C(V, 'mrp_gross_value', 'Gross value at printed MRP / list price', 'base_value',
    'Books, branded notebooks, pens and toys are invoiced off the printed MRP (books: printed price, often in foreign currency for imported titles). Line gross = MRP x qty before any discount.',
    {'en': ['MRP', 'printed price', 'list price', 'cover price', 'P.P.', 'catalogue price', 'published price'],
     'hi': ['मूल्य', 'छपी कीमत', 'एमआरपी'], 'hi_latn': ['chhapi keemat', 'mulya', 'kimat', 'em ar pi'],
     'bn': ['মূল্য', 'দাম'], 'bn_latn': ['mulyo', 'dam', 'chhapa dam'], 'mr_latn': ['kimmat', 'chhapil kimmat'],
     'ta_latn': ['vilai', 'achchu vilai'], 'gu_latn': ['kimat', 'chhapeli kimat']},
    ['mrp', 'printed price', 'list price', 'cover price', 'p.p.', 'price rs'],
    ['calc.per_unit', 'calc.per_piece'], 'qty * mrp_per_unit  (imported books: qty * foreign_price * conversion_rate)',
    'follows_principal', regex=['(?i)\\bm\\.?r\\.?p\\.?\\b', '(?i)\\bp\\.?\\s?p\\.?\\b', '(?i)cover\\s*price'],
    basis=f('mrp_printed'), co=[f('isbn'), f('discount_pct')],
    notes='Value bucket depends on HSN: 4901/4903 nil, 4820 exercise books nil (GST 2.0, verify), toys 5% (verify), pens/diaries 18% (verify). MRP is tax-inclusive for taxable goods.',
    conf='common_practice', roles=R_ALL + ['role.manufacturer', 'role.brand_owner'], scales=ALL_SCALES,
    printed=['MRP column + Disc% + Net', 'only net rate (kacha bills)'], ledger='Sales'))

a(C(V, 'publisher_trade_discount', 'Publisher / distributor trade discount off MRP', 'discount',
    'Discount a publisher or distributor gives a bookseller off the printed price. Trade books 25-40%, textbooks 15-25%, academic/STM 10-20%, remainder/bargain stock 50-70%. Printed per line or as a flat % below the subtotal.',
    {'en': ['trade discount', 'TD', 'disc %', 'less discount', 'bookseller discount', 'trade terms', 'commission'],
     'hi': ['छूट', 'कमीशन', 'कटौती'], 'hi_latn': ['chhoot', 'chhut', 'kamishan', 'commision', 'katauti'],
     'bn': ['ছাড়', 'কমিশন'], 'bn_latn': ['chhar', 'kamishon', 'commission'], 'mr': ['सूट'], 'mr_latn': ['sut', 'soot', 'kami'],
     'gu': ['વટાવ'], 'gu_latn': ['vatav', 'vataav'], 'ta': ['தள்ளுபடி'], 'ta_latn': ['thallupadi', 'tallupadi'],
     'ml_latn': ['kizhivu', 'discount'], 'te_latn': ['taggimpu', 'discount'], 'kn_latn': ['riyayati', 'kadita']},
    ['trade discount', 'disc', 'less', 'commission', 'td %', 'discount @'],
    ['calc.percent_of_line', 'calc.percent_of_subtotal'], 'line_gross * td_pct/100',
    'not_applicable', in_tv=False, basis=f('mrp_printed'), rng={'pct_trade_books': [25, 40], 'pct_textbooks': [15, 25], 'pct_academic_imported': [10, 20], 'pct_remainders': [50, 70]},
    regex=['(?i)(less|disc(ount)?)\\s*@?\\s*\\d{1,2}(\\.\\d+)?\\s*%', '(?i)\\bt\\.?d\\.?\\b'],
    notes='Shown on invoice before supply = deducted from value (sec 15(3)(a)). On nil-rated books it only changes the exempt value. Bengali/Hindi trade calls it "commission" but it is a price discount, not a commission service.',
    conf='common_practice', roles=['role.distributor', 'role.wholesaler', 'role.brand_owner'], printed=['Disc % column', 'flat % below subtotal'],
    edge=['"Commission 35%" on a publisher bill is a trade discount, not a 194H commission payment - do not deduct TDS.']))

a(C(V, 'retail_counter_discount', 'Counter discount to consumer on books / notebooks', 'discount',
    'Bookshops in school season give 5-15% off MRP on textbooks/notebooks (private publisher titles); state-board textbooks usually sold at printed price with no discount.',
    {'en': ['discount', 'less', 'off', 'special price'], 'hi_latn': ['chhoot', 'kam kiya', 'discount'],
     'mr_latn': ['sut'], 'ta_latn': ['thallupadi'], 'bn_latn': ['chhar'], 'gu_latn': ['vatav']},
    ['discount', 'off', 'less', '% off'], ['calc.percent_of_line', 'calc.flat'], 'line_gross * disc_pct/100  |  flat amount',
    'not_applicable', in_tv=False, rng={'pct': [5, 20]}, roles=['role.retailer'], scales=['scale.nano', 'scale.micro', 'scale.small', 'scale.medium'],
    notes='Reduces taxable value for taxable items when shown on the bill; for MRP-inclusive items re-back-calculate tax on discounted price.'))

a(C(V, 'library_supply_discount', 'Library / institutional supply discount', 'discount',
    'Discount to libraries (public, university, Raja Rammohun Roy Library Foundation bulk buys) and institutions; typically 10-15% on Indian titles, foreign titles at agreed conversion rate less 5-10%. Govt libraries follow GFR/purchase committee norms.',
    {'en': ['library discount', 'institutional discount', 'library rate'], 'hi_latn': ['pustakalaya chhoot', 'library chhoot'], 'bn_latn': ['granthagar chhar']},
    ['library discount', 'institutional', 'library rate'], ['calc.percent_of_line'], 'line_gross * lib_disc_pct/100',
    'not_applicable', in_tv=False, rng={'pct': [10, 20]}, roles=['role.institutional_supplier', 'role.distributor', 'role.govt_supplier'],
    conf='regional_practice'))

a(C(V, 'foreign_price_conversion', 'Foreign-priced book conversion rate', 'adjustment',
    'Imported books carry USD/GBP/EUR prices. Distributors bill at a "conversion rate" (agreed rupee rate per currency unit, often above the RBI reference rate, e.g. GBP 1 = INR 115-125) fixed by the Goodwill Committee/importer price list; line = foreign_price x conversion_rate x qty, then trade discount.',
    {'en': ['conversion rate', 'conv rate', 'exchange rate', 'GBP rate', 'USD rate', 'goodwill rate', 'Rs equivalent'], 'hi_latn': ['conversion rate', 'pound rate', 'dollar rate']},
    ['conversion rate', 'conv. rate', '£', 'us$', 'gbp', 'usd', 'goodwill'], ['calc.formula'], 'foreign_price * conversion_rate * qty',
    'not_applicable', in_tv=False, regex=['(?i)(gbp|usd|eur|£|\\$)\\s*\\d+(\\.\\d{1,2})?', '(?i)conv(ersion)?\\.?\\s*rate'],
    basis=f('foreign_price'), co=[f('currency_of_price'), f('conversion_rate')], conf='regional_practice', roles=['role.importer', 'role.distributor', 'role.institutional_supplier'],
    notes='Books are nil-rated so no GST; conversion only changes the value. Library tenders may cap the conversion rate.', edge='Conversion rate printed in the header applies to every foreign-priced line; Indian-priced lines on the same bill ignore it.'))

a(C(V, 'sale_or_return_credit', 'Sale-or-return (SOR) unsold copies credit', 'adjustment',
    'Publishers/distributors send books on sale-or-return; after 3-6 months the bookshop returns unsold copies and gets credit. Either the dispatch is on delivery challan and only sold copies are invoiced at settlement, or full invoice with credit note for returns.',
    {'en': ['sale or return', 'SOR', 'returns credit', 'unsold return', 'books returned', 'return credit note'],
     'hi_latn': ['wapsi', 'vapasi', 'maal wapas', 'return'], 'bn_latn': ['ferot', 'return'], 'mr_latn': ['parat', 'maal parat'],
     'ta_latn': ['thirumbal'], 'gu_latn': ['parat', 'maal parat']},
    ['sale or return', 's.o.r', 'returned', 'unsold', 'return credit'], ['calc.per_unit', 'calc.actuals'],
    'returned_qty * (mrp * (1 - td_pct/100))', 'follows_principal', in_tv=True, regex=['(?i)\\bs\\.?o\\.?r\\.?\\b', '(?i)sale\\s*or\\s*return'],
    co=[f('return_qty'), f('order_basis')], roles=['role.brand_owner', 'role.distributor', 'role.retailer'],
    notes='Goods sent on approval/SOR: invoice due on supply or 6 months from removal, whichever earlier (sec 31(7) CGST; rule 55 challan). Nil-rated books -> bill of supply, credit note has no tax. For taxable stationery/toys returns, credit note under sec 34 by 30 Nov of next FY.',
    conf='statutory', edge=['Returned copies with price stickers/stamps defaced are often refused or credited at 50%.']))

a(C(V, 'return_handling_deduction', 'Return handling / restocking deduction', 'deduction',
    'Distributor deducts 5-10% of credit value on returned stock (handling, re-jacketing) or refuses returns beyond the window.',
    {'en': ['return handling', 'restocking charge', 'return deduction'], 'hi_latn': ['wapsi katauti', 'return kharcha']},
    ['return handling', 'restocking', 'handling on returns'], ['calc.percent_of_base', 'calc.flat'], 'return_credit_value * pct/100',
    'follows_principal', in_tv=True, rng={'pct': [5, 10]}, roles=['role.distributor', 'role.brand_owner'], conf='regional_practice',
    notes='Reduces the credit; on taxable goods it is a reduction of the credit note value, not a separate service, if part of terms.'))

a(C(V, 'damaged_copies_deduction', 'Damaged / soiled copy deduction', 'deduction',
    'Copies returned torn, water-damaged, stamped or with stickers are credited partly or not at all; transit-damaged copies (bundle burst) claimed from transporter.',
    {'en': ['damaged copies', 'soiled', 'defective copies', 'torn'], 'hi_latn': ['kharab maal', 'fata hua', 'damage'], 'bn_latn': ['nosto boi', 'chhera']},
    ['damaged', 'soiled', 'torn', 'defective'], ['calc.per_unit', 'calc.actuals'], 'damaged_qty * net_rate * (1 - salvage_pct)',
    'follows_principal', in_tv=True, roles=['role.distributor', 'role.retailer'], conf='common_practice'))

a(C(V, 'consignment_commission', 'Consignment commission to bookshop/stockist', 'charge',
    'When a publisher keeps stock with a bookshop on consignment (title remains with publisher), the bookshop sells to consumers in the publisher name? No - in practice the shop buys at settlement. Where a true commission agent model is used (book fair stalls, exhibition agents), agent earns 20-30% commission on sales.',
    {'en': ['consignment commission', 'agency commission', 'agent commission', 'stall commission'], 'hi_latn': ['dalali', 'kamishan', 'adat'], 'bn_latn': ['kamishon']},
    ['consignment commission', 'agency commission', 'commission on sales'], ['calc.percent_of_base'], 'net_sales_value * comm_pct/100',
    'own_rate', rate=18, hsn='9961', in_tv=True, itc='available', rng={'pct': [15, 30]},
    roles=['role.consignment_agent', 'role.commission_agent'], conf='verify',
    notes='Commission agent service 18% (SAC 9961/9962 verify). Income-tax TDS it_1961: 194H 2% above Rs 20,000; it_2025: 393(1) Table - commission or brokerage (verify sl. no.). Agent is a deemed supplier of goods only if invoicing in own name.'))

a(C(V, 'school_commission', 'School / teacher commission on book-set sales', 'charge',
    'Common (and frowned upon) practice: vendor pays the school or trust 10-30% of book-set sales for exclusive tie-up. Shows up as "development fee", "donation" or a credit note to the school, rarely on the parent bill.',
    {'en': ['school commission', 'development fee', 'school share', 'tie-up commission', 'donation'], 'hi_latn': ['school ka hissa', 'kamishan', 'cut'], 'mr_latn': ['shala kamishan']},
    ['school commission', 'development fee', 'school share'], ['calc.percent_of_base'], 'school_set_sales * pct/100',
    'own_rate', rate=18, hsn='9961', in_tv=False, rng={'pct': [10, 30]}, roles=['role.retailer', 'role.distributor'], conf='verify',
    notes='If the school/trust receives commission it is a taxable supply by the school (not an education service), 18% (verify); TDS 194H it_1961 / 393 it_2025 (verify sl. no.). CBSE affiliation bye-laws and several state fee-regulation orders bar forcing parents to buy from a particular vendor (verify).',
    edge='Never on the parent invoice; appears in the vendor\'s purchase/expense ledger or as credit notes to the school.'))

a(C(V, 'author_royalty', 'Author royalty (publisher side)', 'charge',
    'Publisher pays authors 7.5-15% of MRP (or net receipts) on copies sold, half-yearly/annual royalty statements. Supply of copyright of original literary work by author to publisher is under reverse charge unless the author registers and opts for forward charge.',
    {'en': ['royalty', 'author royalty', 'royalty statement'], 'hi': ['रॉयल्टी', 'मानदेय'], 'hi_latn': ['royalty', 'mandey'], 'bn_latn': ['royalty', 'sammanik']},
    ['royalty', 'royalty statement', 'copies sold'], ['calc.percent_of_base', 'calc.per_unit'], 'copies_sold * mrp * royalty_pct/100',
    'rcm', rate=18, hsn='9973', in_tv=True, itc='available', rng={'pct_of_mrp': [7.5, 15]}, roles=['role.brand_owner'],
    conf='verify', ledger='Direct expenses - royalty', side='dr',
    notes='RCM entry for author/composer copyright services (notification 13/2017-CT(R) as amended); rate on copyright licensing post GST 2.0 verify (was 12%). Publisher issues self-invoice. TDS it_1961: 194J 10% royalty (threshold Rs 50,000 from FY 2025-26, verify); it_2025: 393(1) Table - fees for professional services / royalty (verify sl. no.).',
    edge='Advance against royalty paid on signing is adjusted against future statements; GST/RCM on advance for services is due on payment.'))

a(C(V, 'printing_job_work', 'Book printing job work (publisher\'s paper)', 'charge',
    'Printer prints and binds books using paper owned by the publisher (job work). Billed per forme / per 1000 impressions / per copy, plus binding per copy.',
    {'en': ['printing charges', 'job work printing', 'per forme', 'impression charges', 'press charges'], 'hi_latn': ['chhapai', 'chapai', 'chhapaai majduri'], 'ta_latn': ['achchu kooli'], 'mr_latn': ['chhapai']},
    ['printing', 'per forme', 'impressions', 'job work', 'chhapai'], ['calc.per_unit', 'calc.per_piece', 'calc.slab'],
    'formes * impressions/1000 * rate_per_1000 + copies * binding_rate', 'own_rate', rate=5, hsn='998912', in_tv=True, itc='available',
    roles=['role.job_worker', 'role.manufacturer'], conf='verify', ledger='Printing job work income',
    notes='Job work printing of books (4901) on publisher-owned paper: 5% (verify after GST 2.0); printing on own paper of books is a supply of goods (books, nil); other printing services 18%. TDS 194C (it_1961) / 393(1) contractor (it_2025) 1%/2%.',
    edge='Printer supplying own paper and printing the content of a publisher = supply of printed books (goods, 4901, nil) per CBIC circular on printing (verify).'))

a(C(V, 'binding_charge', 'Binding / spiral / lamination charge (stationery counter)', 'charge',
    'Stationery and xerox shops charge for spiral binding (Rs 20-60), hard binding (Rs 80-250 thesis binding), lamination (Rs 10-40 per sheet), book covering.',
    {'en': ['binding', 'spiral binding', 'hard binding', 'lamination', 'thesis binding'], 'hi_latn': ['binding', 'spiral', 'lamination', 'jild'], 'bn_latn': ['bandhai'], 'ta_latn': ['binding'], 'mr_latn': ['bandhani']},
    ['binding', 'spiral', 'lamination', 'laminate'], ['calc.per_piece', 'calc.per_unit'], 'qty * rate', 'own_rate', rate=18, hsn='9989',
    in_tv=True, roles=['role.service_provider', 'role.retailer'], scales=['scale.nano', 'scale.micro', 'scale.small'], conf='verify',
    notes='Service; 18% if registered (most xerox shops are under threshold).'))

a(C(V, 'photocopy_print_charge', 'Xerox / print-out charge per page', 'charge',
    'Per-page charge for photocopy (Rs 1-2 B/W, Rs 5-15 colour) and computer print-outs; common in school/college-gate stationery shops.',
    {'en': ['xerox', 'photocopy', 'print out', 'printout', 'copy charges'], 'hi_latn': ['xerox', 'photocopy', 'print'], 'ta_latn': ['xerox'], 'bn_latn': ['xerox', 'photocopy']},
    ['xerox', 'photocopy', 'print out', 'per page'], ['calc.per_unit'], 'pages * rate_per_page', 'own_rate', rate=18, hsn='9989',
    in_tv=True, rng={'INR_per_page_bw': [1, 3], 'INR_per_page_colour': [5, 20]}, scales=['scale.nano', 'scale.micro', 'scale.small'], conf='verify',
    neg=['xerox machine', 'photocopier sale']))

a(C(V, 'book_covering_charge', 'Book covering / name slip labour (school season)', 'charge',
    'June-season service: covering notebooks/textbooks with brown paper or plastic, sticking name slips. Rs 3-10 per book plus material.',
    {'en': ['covering', 'book cover charges', 'name slip', 'labelling'], 'hi_latn': ['cover chadhana', 'kavar', 'gatta chadhana', 'naam parchi'],
     'mr_latn': ['kavhar', 'cover ghalne'], 'bn_latn': ['malat', 'cover'], 'ta_latn': ['attai podudhal']},
    ['covering', 'cover', 'name slip', 'brown cover', 'labels'], ['calc.per_piece'], 'books * rate_per_book', 'follows_principal',
    in_tv=True, rng={'INR_per_book': [3, 10]}, scales=['scale.nano', 'scale.micro'], conf='regional_practice',
    notes='Usually unregistered shops; if registered it is a service (18%, verify) unless naturally bundled with the cover material sale.'))

a(C(V, 'school_kit_bundle_price', 'School kit / book-set single price', 'base_value',
    'Class-wise set (textbooks + notebooks + stationery + bag) sold for one price. If one price is charged, it is a mixed supply (sec 8(b)) taxed at the highest rate of any item in the kit; nil-rated books inside get taxed too. Itemising each component at its own price keeps each at its own rate.',
    {'en': ['school set', 'book set', 'class set', 'kit', 'combo', 'school kit'], 'hi_latn': ['set', 'class ka set', 'copy kitab set', 'kit'], 'mr_latn': ['sanch', 'set'], 'bn_latn': ['set', 'boi set'], 'ta_latn': ['set', 'puthaga set']},
    ['school set', 'class set', 'kit', 'combo', 'set price', 'std', 'class'], ['calc.per_piece', 'calc.flat'],
    'single_price_incl_tax / (1 + max_component_rate/100)  (if single price)  |  sum(component_price) (if itemised)',
    'own_rate', in_tv=True, regex=['(?i)(class|std\\.?|grade)\\s*[-:]?\\s*([1-9]|1[0-2]|lkg|ukg|nursery)\\s*(book\\s*)?set'],
    co=[f('kit_id'), f('class_standard')], roles=['role.retailer', 'role.institutional_supplier'], conf='statutory',
    notes='Mixed supply = highest rate (sec 8(b) CGST Act). Not a composite supply: books, bag and pens are not naturally bundled. Show component lines with HSN and price to avoid taxing books.',
    edge=['Kit containing only nil-rated items (textbooks + notebooks + pencils post GST 2.0) stays nil even at a single price.', 'Retailer prints component list but no component prices: treat as single-price mixed supply.']))

a(C(V, 'kit_packing_charge', 'Kit packing / set preparation charge', 'charge',
    'Per-set charge for sorting, packing and labelling class sets for schools (Rs 20-100 per set), or built into the set price.',
    {'en': ['packing charges', 'set packing', 'kit preparation'], 'hi_latn': ['packing', 'set banai'], 'mr_latn': ['packing']},
    ['set packing', 'packing charges', 'kit packing'], ['calc.per_piece', 'calc.flat'], 'sets * rate_per_set', 'follows_principal',
    in_tv=True, notes='Ancillary to the supply -> follows the principal; for a mixed-rate invoice apportion or tax at highest rate (verify).', conf='verify'))

a(C(V, 'dozen_scheme_free', 'Dozen scheme / free piece (13 for 12, 11 for 10)', 'discount',
    'Notebook and pencil brands give "1 free per dozen" or "11 for 10" to retailers; shown as free qty line at zero value or as rate reduced.',
    {'en': ['free', 'scheme', '12+1', '10+1', 'bonus qty', 'free goods'], 'hi_latn': ['free', 'muft', 'scheme', 'ek free', 'dozen par ek'], 'gu_latn': ['free', 'scheme'], 'ta_latn': ['ilavasam']},
    ['free', '12+1', '10+1', 'scheme', 'bonus'], ['calc.per_unit', 'calc.formula'], 'free_qty * 0  (effective rate = value / (paid_qty + free_qty))',
    'not_applicable', in_tv=False, regex=['(?i)\\b\\d{1,3}\\s*\\+\\s*\\d{1,2}\\b\\s*(free|scheme)?'], roles=['role.brand_owner', 'role.distributor'],
    notes='Free qty under a pre-agreed scheme is a price reduction (no separate GST); ITC on free goods given away outside a sale is blocked 17(5)(h).', conf='common_practice'))

a(C(V, 'retailer_margin_off_mrp', 'Retailer / stockist margin built off MRP', 'discount',
    'Branded stationery (notebooks, pens, art material) is billed to retailers at MRP less margin: stockist 6-10%, retailer 20-35% (pens 25-35%, notebooks 15-25%). Distributor price lists show "PTR" (price to retailer) ex-GST.',
    {'en': ['margin', 'PTR', 'price to retailer', 'dealer price', 'DP', 'net rate', 'landing'], 'hi_latn': ['margin', 'dealer rate', 'net rate', 'landing'], 'gu_latn': ['margin', 'net bhav'], 'mr_latn': ['margin']},
    ['ptr', 'dealer price', 'd.p.', 'margin', 'net rate', 'landing'], ['calc.back_calculated_from_mrp', 'calc.percent_of_base'],
    'ptr_ex_gst = mrp / (1 + gst_rate/100) * (1 - margin_pct/100)', 'not_applicable', in_tv=False,
    rng={'pct_retailer': [15, 35], 'pct_stockist': [6, 10]}, roles=['role.distributor', 'role.super_stockist', 'role.wholesaler'], conf='common_practice'))

a(C(V, 'mrp_inclusive_back_calculation', 'Tax back-calculation from MRP (counter sale)', 'adjustment',
    'Retail counters sell taxable stationery/toys at MRP inclusive of GST; POS back-calculates taxable value = price / (1 + rate) per line, then rounds tax to paise.',
    {'en': ['incl. GST', 'inclusive of all taxes', 'MRP incl', 'tax included'], 'hi_latn': ['GST sahit', 'sab tax milake'], 'ta_latn': ['vari udpada']},
    ['inclusive of all taxes', 'incl gst', 'incl. of taxes', 'mrp incl'], ['calc.back_calculated_from_mrp'], 'taxable = selling_price / (1 + rate/100); tax = selling_price - taxable',
    'follows_principal', in_tv=True, conf='common_practice', notes='Different rates on one bill (nil books, 5% toys, 18% pens) each back-calculated separately.'))

a(C(V, 'old_book_buyback_credit', 'Old textbook buyback / exchange credit', 'adjustment',
    'Second-hand textbook markets (Daryaganj, College Street, Moore Market, Koti, Ashok Rajpath) buy last year\'s books at 25-40% of MRP and sell at 50-60% of MRP; the buyback is adjusted against the new purchase.',
    {'en': ['old books', 'exchange', 'buyback', 'second hand credit'], 'hi_latn': ['purani kitab', 'raddi', 'badli', 'exchange'], 'bn_latn': ['puron boi', 'second hand'], 'ta_latn': ['pazhaya puthagam'], 'mr_latn': ['juni pustake']},
    ['old books', 'exchange', 'buyback', 'second hand', 'used books'], ['calc.percent_of_base', 'calc.manual'], 'old_mrp_total * buyback_pct/100',
    'exempt', in_tv=False, rng={'pct_of_mrp_buy': [25, 40], 'pct_of_mrp_sell': [40, 60]}, roles=['role.retailer'], scales=['scale.nano', 'scale.micro', 'scale.small'],
    notes='Used books remain 4901 nil-rated; no margin-scheme question arises. Exchange is barter: value of new books unaffected (nil anyway).', conf='regional_practice'))

a(C(V, 'library_membership_fee', 'Lending library membership / reading fee', 'charge',
    'Circulating libraries and book-rental apps charge monthly/annual membership or per-book rental.',
    {'en': ['membership', 'rental', 'reading fee', 'library fee', 'subscription'], 'hi_latn': ['sadasyata shulk', 'kiraya'], 'bn_latn': ['granthagar chanda'], 'ml_latn': ['vayanashala varisankhya']},
    ['membership', 'rental fee', 'library fee', 'reading charges'], ['calc.per_time', 'calc.flat'], 'months * monthly_fee', 'own_rate', rate=18, hsn='9973',
    in_tv=True, conf='verify', notes='Renting/leasing of books is a service; rate after GST 2.0 verify (leasing of goods follows the goods rate in some entries; books nil -> possibly nil/exempt). Public libraries by govt/local authority are outside scope.'))

a(C(V, 'library_refundable_deposit', 'Library / rental refundable deposit', 'deposit',
    'Security deposit taken against books lent (Rs 200-2000) refunded on closure.',
    {'en': ['deposit', 'security deposit', 'refundable'], 'hi_latn': ['jama', 'zamanat', 'deposit'], 'bn_latn': ['jama']},
    ['deposit', 'refundable'], ['calc.flat'], 'fixed amount', 'not_applicable', in_tv=False, conf='common_practice',
    notes='Not consideration until forfeited/adjusted; forfeiture against lost book = compensation (verify treatment).'))

a(C(V, 'late_return_fine', 'Late return / lost book fine', 'charge',
    'Per-day late fee or replacement value of lost/damaged book charged by rental library or school book bank.',
    {'en': ['late fee', 'fine', 'lost book', 'overdue'], 'hi_latn': ['jurmana', 'late fine', 'dand'], 'bn_latn': ['jorimana']},
    ['late fee', 'fine', 'overdue', 'lost book'], ['calc.per_time', 'calc.actuals'], 'days_late * fine_per_day | replacement_mrp',
    'follows_principal', in_tv=True, conf='verify', notes='Ancillary to the rental service; treat as part of it.'))

a(C(V, 'bis_testing_charge', 'Toy testing / BIS lab charges recovered', 'charge',
    'Importers and small toy makers pay NABL/BIS-recognised labs for testing to IS 9873/IS 15644; some distributors recover a per-SKU testing charge from brand partners.',
    {'en': ['testing charges', 'lab testing', 'BIS testing', 'sample testing'], 'hi_latn': ['jaanch shulk', 'testing'], 'ta_latn': ['testing']},
    ['testing charges', 'bis', 'lab test', 'is 9873'], ['calc.per_unit', 'calc.actuals'], 'skus * test_fee | actuals', 'own_rate', rate=18, hsn='998346',
    in_tv=True, itc='available', roles=['role.importer', 'role.manufacturer', 'role.distributor'], conf='verify'))

a(C(V, 'battery_cells_line', 'Batteries sold with toys / remotes', 'charge',
    'Battery-operated toys sold "batteries not included"; cells billed as a separate line at their own rate.',
    {'en': ['battery', 'cells', 'AA', 'AAA', 'batteries'], 'hi_latn': ['cell', 'battery'], 'ta_latn': ['battery', 'cell']},
    ['battery', 'cells', 'aa', 'aaa', 'lr44'], ['calc.per_piece'], 'qty * rate', 'own_rate', rate=18, hsn='8506',
    in_tv=True, notes='Primary cells 8506 18% (verify); if packed inside the toy box at one price -> part of toy (composite, principal = toy).', conf='verify'))

a(C(V, 'toy_assembly_demo', 'Ride-on / large toy assembly and delivery', 'charge',
    'Assembly of cycles, ride-on cars, play-houses, swings at home; Rs 150-800.',
    {'en': ['assembly', 'fitting', 'installation', 'demo'], 'hi_latn': ['fitting', 'jodna', 'assembly']},
    ['assembly', 'fitting charges', 'installation'], ['calc.flat', 'calc.per_piece'], 'flat per item', 'follows_principal', in_tv=True,
    notes='Composite with toy when supplied together (principal = toy 5%, verify); separate contract -> 18%.', conf='verify'))

a(C(V, 'engraving_personalisation', 'Engraving / name printing / personalisation', 'charge',
    'Name engraving on pens, mementos, trophies, photo frames; name printing on diaries, mugs, T-shirts; charged per letter (Rs 1-5), per line, or per piece (Rs 30-300).',
    {'en': ['engraving', 'name printing', 'personalisation', 'customisation', 'laser marking'], 'hi_latn': ['naam likhwai', 'khudai', 'engraving'], 'gu_latn': ['naam lakhavu'], 'ta_latn': ['peyar podudhal']},
    ['engraving', 'name printing', 'personalised', 'customised', 'per letter'], ['calc.per_unit', 'calc.per_piece'], 'letters * rate_per_letter | pieces * rate',
    'follows_principal', in_tv=True, notes='If done on the item being sold, naturally bundled -> principal item rate; standalone on customer\'s item -> 18% service.', conf='verify'))

a(C(V, 'logo_branding_charge', 'Corporate logo printing / branding on gifts', 'charge',
    'Screen/pad/UV/laser logo printing on corporate gifts (pens, diaries, mugs, bags); setup/screen charge per colour plus per-piece printing.',
    {'en': ['branding', 'logo printing', 'screen charges', 'pad printing', 'setup charges'], 'hi_latn': ['branding', 'logo chhapai'], 'ta_latn': ['branding']},
    ['branding', 'logo printing', 'screen charge', 'pad print', 'uv print', 'laser'], ['calc.per_piece', 'calc.flat'], 'setup_per_colour * colours + pieces * print_rate',
    'follows_principal', in_tv=True, rng={'INR_setup_per_colour': [500, 2000], 'INR_per_piece': [5, 60]}, roles=['role.wholesaler', 'role.service_provider'],
    notes='Printing on supplier\'s own goods = part of supply of goods (principal rate); printing on client-supplied goods = service 18%.', conf='verify'))

a(C(V, 'hamper_assembly_charge', 'Gift hamper basket and assembly', 'charge',
    'Basket/box, shrink-wrap, ribbon, card and assembly labour for festival/corporate hampers (Rs 80-500 per hamper).',
    {'en': ['hamper packing', 'basket', 'assembly', 'hamper charges'], 'hi_latn': ['tokri', 'hamper packing', 'sajawat'], 'bn_latn': ['tattwa sajano'], 'ml_latn': ['onakkit packing']},
    ['hamper', 'basket', 'hamper packing', 'assembly'], ['calc.per_piece'], 'hampers * rate', 'follows_principal', in_tv=True,
    notes='Hamper at one price = mixed supply at highest rate of contents (sec 8(b)); separately priced basket = own HSN.', conf='statutory',
    edge='Bengali "tattwa" (wedding gift trays) decoration is a similar charge.'))

a(C(V, 'specimen_copies_free', 'Specimen / inspection copies to teachers', 'informational',
    'Publishers send free specimen copies to teachers/schools to get titles prescribed; recorded on delivery challan at zero value.',
    {'en': ['specimen', 'inspection copy', 'free copy', 'gratis'], 'hi_latn': ['namuna', 'specimen', 'muft prati'], 'bn_latn': ['namuna kopi'], 'mr_latn': ['namuna prat']},
    ['specimen', 'inspection copy', 'gratis', 'not for sale'], ['calc.per_unit'], 'qty * 0', 'nil', in_tv=False, roles=['role.brand_owner', 'role.distributor'],
    notes='Books nil-rated so no GST; specimen of taxable items (workbooks with stationery kits) -> ITC reversal 17(5)(h). Copies stamped "Specimen - not for sale".', conf='common_practice'))

a(C(V, 'display_shelf_rental', 'Display / shelf space / promotion fee charged by stores', 'charge',
    'Chains and modern-trade stores charge publishers and brands for end-cap display, window, catalogue listing, "listing fee".',
    {'en': ['display charges', 'listing fee', 'visibility', 'shelf rental', 'promotion fee', 'end cap'], 'hi_latn': ['display', 'visibility kharcha']},
    ['display', 'listing fee', 'visibility', 'promotion'], ['calc.flat', 'calc.per_time'], 'agreed lumpsum per period', 'own_rate', rate=18, hsn='9983',
    in_tv=True, itc='available', roles=['role.retailer'], scales=['scale.large', 'scale.enterprise_listed'], conf='common_practice'))

a(C(V, 'book_post_postage', 'Book post / registered book packet postage', 'reimbursement',
    'India Post "Book Post"/"Registered Book Packet" or courier recovered from customer on mail orders, library supplies, VPP (value payable post).',
    {'en': ['postage', 'book post', 'VPP', 'regd. book packet', 'courier charges'], 'hi_latn': ['dak kharch', 'daak kharcha', 'VPP'], 'bn_latn': ['dak kharach'], 'mr_latn': ['tapal kharch']},
    ['postage', 'book post', 'v.p.p', 'regd', 'courier'], ['calc.actuals', 'calc.flat'], 'actual postage', 'follows_principal', in_tv=True,
    notes='Delivery charged by the seller is part of the value of supply (sec 15); for nil-rated books it stays exempt (follows principal). Pure-agent treatment only if rule 33 conditions met.', conf='verify',
    edge='VPP/COD: postal money order commission deducted by post office from remittance.'))

a(C(V, 'bundle_packing_gaddi', 'Bundle / gaddi packing and transport to bus/rail', 'charge',
    'Wholesalers in Nai Sarak, Aminabad, Ashok Rajpath pack books in gunny/plastic bundles ("gaddi", "bori") and send by bus parcel/transport; charge per bundle plus cartage to transport office.',
    {'en': ['bundle charges', 'packing', 'cartage', 'parcel'], 'hi_latn': ['gaddi', 'bori', 'palledari', 'rickshaw bhada', 'parcel kharcha'], 'bn_latn': ['bostha', 'mute bhara'], 'ta_latn': ['moottai']},
    ['bundle', 'gaddi', 'bori', 'cartage', 'parcel', 'packing'], ['calc.per_unit', 'calc.flat'], 'bundles * rate_per_bundle + cartage', 'follows_principal', in_tv=True,
    rng={'INR_per_bundle': [30, 150]}, roles=['role.wholesaler', 'role.distributor'], scales=['scale.micro', 'scale.small', 'scale.medium'], conf='regional_practice'))

a(C(V, 'book_agent_commission', 'Publisher field-rep / school agent commission', 'charge',
    'Freelance agents who get titles adopted in schools earn 5-15% of sales of those titles.',
    {'en': ['agent commission', 'rep commission', 'adoption commission'], 'hi_latn': ['agent kamishan', 'dalali'], 'mr_latn': ['dalali']},
    ['agent commission', 'adoption', 'rep commission'], ['calc.percent_of_base'], 'adopted_title_sales * pct/100', 'own_rate', rate=18, hsn='9961',
    in_tv=True, itc='available', rng={'pct': [5, 15]}, roles=['role.brand_owner', 'role.commission_agent'], conf='verify',
    notes='TDS it_1961 194H 2% (threshold Rs 20,000); it_2025 393(1) Table commission (verify sl. no.). Agent unregistered below Rs 20 L -> no GST.'))

a(C(V, 'advance_booking_textbooks', 'Advance booking for textbooks / sets', 'advance',
    'Parents pay advance in March-April to book class sets before stock arrives; adjusted at delivery.',
    {'en': ['advance', 'booking amount', 'token'], 'hi_latn': ['advance', 'bayana', 'peshgi', 'booking'], 'mr_latn': ['agau'], 'gu_latn': ['advance', 'bana'], 'bn_latn': ['agrim']},
    ['advance', 'booking', 'token amount'], ['calc.flat'], 'amount received', 'not_applicable', in_tv=False,
    notes='GST on advances for goods not payable (notification 66/2017-CT); receipt voucher still issued by registered dealer.', conf='statutory'))

a(C(V, 'gift_voucher_redemption', 'Gift voucher / gift card redemption', 'payment',
    'Gift shops and book chains sell gift vouchers; redemption is a mode of payment. Since voucher amendments (2024), GST arises on the underlying supply at redemption, not on voucher issue.',
    {'en': ['gift voucher', 'gift card', 'GV', 'voucher redeemed'], 'hi_latn': ['gift voucher', 'coupon'], 'bn_latn': ['gift voucher']},
    ['gift voucher', 'gift card', 'gv redeemed'], ['calc.flat'], 'voucher face value applied', 'not_applicable', in_tv=False,
    notes='Voucher is neither goods nor services after the 2024 amendment (verify); taxable value of the item is not reduced by voucher payment.', conf='verify'))

a(C(V, 'corporate_gift_bulk_discount', 'Corporate bulk-order slab discount', 'discount',
    'Slab discount for corporate gift orders: 100+ pcs 5%, 500+ 10%, 1000+ 15%.',
    {'en': ['bulk discount', 'volume discount', 'slab discount', 'corporate rate'], 'hi_latn': ['thok chhoot', 'bulk discount']},
    ['bulk discount', 'volume', 'slab', 'corporate rate'], ['calc.slab', 'calc.percent_of_subtotal'], 'subtotal * slab_pct(qty)/100', 'not_applicable', in_tv=False,
    roles=['role.wholesaler', 'role.institutional_supplier'], conf='common_practice'))

a(C(V, 'occasion_gift_card_message', 'Greeting card / message card with gift', 'charge',
    'Cards, tags and envelopes added with gifts; billed separately at card rate or free.',
    {'en': ['greeting card', 'message card', 'gift tag', 'card'], 'hi_latn': ['card', 'shubhkamna card'], 'bn_latn': ['card']},
    ['greeting card', 'message card', 'gift tag'], ['calc.per_piece'], 'qty * rate', 'own_rate', rate=5, hsn='4909', in_tv=True, conf='verify',
    notes='Printed greeting cards 4909: old 12% slab abolished; new rate 5% assumed (verify).'))

a(C(V, 'chopda_pujan_binding', 'Bahi-khata / chopda made-to-order binding and name printing', 'charge',
    'Before Diwali (Dhanteras-Labh Pancham) traders in GJ/MH/RJ buy red cloth-bound chopda/bahi; stationers print firm name in gold foil and number pages, Rs 20-100 per book extra.',
    {'en': ['chopda printing', 'bahi binding', 'name in gold', 'foil printing'], 'gu': ['ચોપડા'], 'gu_latn': ['chopda', 'chopda pujan', 'naam chhapai'], 'hi_latn': ['bahi', 'bahi khata', 'lal bahi'], 'mwr_latn': ['bahi', 'khata bahi'], 'mr_latn': ['vahi', 'chopdi']},
    ['chopda', 'bahi', 'khata', 'foil', 'name printing'], ['calc.per_piece'], 'books * rate', 'follows_principal', in_tv=True,
    notes='Account books/registers 4820 rate (18%, verify - not part of the nil-rated exercise-book entry).', conf='regional_practice', states=['state.GJ', 'state.MH', 'state.RJ', 'state.MP']))

a(C(V, 'pre_gst2_mrp_restickering', 'MRP revision sticker / price protection credit (GST 2.0)', 'adjustment',
    'After the 22 Sep 2025 rate cuts (notebooks/pencils to nil, toys to 5% - verify), brands gave retailers price-protection credit notes and allowed revised-MRP stickers on old stock.',
    {'en': ['price protection', 'revised MRP', 'MRP sticker', 'rate cut credit'], 'hi_latn': ['naya MRP', 'rate kam', 'sticker']},
    ['revised mrp', 'price protection', 'new mrp', 'sticker'], ['calc.per_unit', 'calc.actuals'], 'stock_qty * (old_ptr - new_ptr)', 'follows_principal', in_tv=True,
    roles=['role.brand_owner', 'role.distributor'], conf='verify',
    notes='Legal Metrology allowed old packages with revised-MRP stickers for a limited window (till 31 Dec 2025, verify). Post-supply discount credit note valid under sec 15(3)(b)/34 only if agreement existed and ITC reversed by recipient.'))

a(C(V, 'customs_duty_imported_toys', 'Customs duty on imported toys (landed cost)', 'tax',
    'Importers add BCD + SWS + IGST on toys/games; landed cost drives distributor price. BCD on toys (9503) raised to 70% (Budget 2023, verify current), SWS 10% of BCD, IGST at toy rate.',
    {'en': ['customs duty', 'BCD', 'SWS', 'landed cost', 'IGST on import'], 'hi_latn': ['custom duty', 'seema shulk']},
    ['bcd', 'customs', 'sws', 'bill of entry'], ['calc.percent_of_base'], 'assessable_value * bcd_pct + bcd * 10% + (av + bcd + sws) * igst_rate',
    'own_rate', in_tv=False, roles=['role.importer'], conf='verify', notes='Not on the sales invoice; shows on bill of entry. Mandatory sample testing of toy consignments before clearance (DGFT, verify).'))

a(C(V, 'textbook_board_dealer_commission', 'State textbook board dealer commission', 'discount',
    'State textbook bureaus (Balbharati MH, TN Textbook & Educational Services Corpn, Karnataka Textbook Society, UP/MP boards) sell to authorised dealers at a fixed discount (typically 10-20%, verify) and dealers sell at printed price.',
    {'en': ['dealer commission', 'board discount', 'textbook commission'], 'mr_latn': ['vikreta kamishan', 'Balbharati sut'], 'ta_latn': ['virpanaiyalar thallupadi'], 'hi_latn': ['board kamishan']},
    ['balbharati', 'textbook corporation', 'board', 'dealer commission'], ['calc.percent_of_line'], 'printed_price * dealer_pct/100', 'not_applicable', in_tv=False,
    rng={'pct': [10, 20]}, roles=['role.dealer', 'role.retailer'], conf='verify', notes='Nil-rated goods; govt bureau may be outside GST registration need for exempt supplies.'))

a(C(V, 'raddi_scrap_paper_sale', 'Unsold/pulped book and paper waste sale (raddi)', 'base_value',
    'Publishers and shops sell pulped/unsaleable books and paper trimmings as waste paper by kg.',
    {'en': ['waste paper', 'pulping', 'raddi', 'paper scrap'], 'hi': ['रद्दी'], 'hi_latn': ['raddi', 'kabadi'], 'bn_latn': ['bajje kagoj'], 'ta_latn': ['pazhaya kagitham']},
    ['raddi', 'waste paper', 'pulping', 'scrap'], ['calc.per_weight'], 'kg * rate_per_kg', 'own_rate', rate=5, hsn='4707', in_tv=True, conf='verify',
    neg=['raddi wala app'], notes='Waste paper 4707: 5% (verify; was 5% pre-GST 2.0 too) for B2B; GST TDS 2% on B2B metal scrap does not apply to paper. Income-tax TCS on scrap 1% (206C(1) it_1961 / 394 it_2025) applies to "scrap" from manufacture (verify applicability to waste paper).'))
