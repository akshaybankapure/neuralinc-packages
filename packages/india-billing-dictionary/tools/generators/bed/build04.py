import json, re, sys
sys.path.insert(0,'.')
import units, fields, notes
ROOT=str(__import__("pathlib").Path(__file__).resolve().parents[3])
reg=json.load(open(ROOT+'/modules/_registry.json'))
regunits=list(reg['units'].keys())
U=units.UNITS
ids=[u['id'] for u in U]
print('units',len(U),'dups',{i for i in ids if ids.count(i)>1})
print('missing',[i for i in regunits if i not in ids])
added=[i for i in ids if i not in regunits]
print('added',added)
UQC=set("BAG BAL BDL BKL BOU BOX BTL BUN CAN CBM CCM CMS CTN DOZ DRM GGK GMS GRS GYD KGS KLR KME LTR MLT MTR MTS NOS OTH PAC PCS PRS QTL ROL SET SQF SQM SQY TBS TGM THD TON TUB UGS UNT YDS".split())
used=set()
for u in U:
    if u['gst_uqc'] is not None:
        assert u['gst_uqc'] in UQC,(u['id'],u['gst_uqc'])
        used.add(u['gst_uqc'])
    if u['to_base']:
        assert u['to_base']['base_unit'] in ids, u['id']
        u['to_base']['factor']=float('%.12g'%u['to_base']['factor'])
print('UQC not used as primary', UQC-used)
order={i:n for n,i in enumerate(regunits)}
U.sort(key=lambda u: order.get(u['id'],1000+ids.index(u['id'])))
for coll in (fields.HEADER, fields.LINE):
    fi=[f['id'] for f in coll]
    print('fields',len(coll),'dups',{i for i in fi if fi.count(i)>1})
    for f in coll:
        for r in f.get('regex',[]): re.compile(r)
hd={f['id'] for f in fields.HEADER}; ld={f['id'] for f in fields.LINE}
print('overlap', hd & ld)
for n in notes.NOTES:
    for r in n['regex']: re.compile(r)
out={"module":"units_and_fields","version":"1.0.0","as_of":"2026-12-16",
 "note":"Units: gst_uqc is the GST Unique Quantity Code to report under (null for purity units); to_base gives exact factors (base units: unit.kilogram, unit.litre, unit.sq_metre, unit.metre, unit.kilometre, unit.piece, unit.hour, unit.kwh, unit.kw, unit.fineness, unit.teu, unit.trip); to_base null means the factor varies (see regional_variants / item master). Fields follow SCHEMA §6 plus printed_labels and regex.",
 "added_ids":added,
 "uqc_list":{"BAG":"Bags","BAL":"Bale","BDL":"Bundles","BKL":"Buckles","BOU":"Billion of units","BOX":"Box","BTL":"Bottles","BUN":"Bunches","CAN":"Cans","CBM":"Cubic meters","CCM":"Cubic centimeters","CMS":"Centimeters","CTN":"Cartons","DOZ":"Dozens","DRM":"Drums","GGK":"Great gross","GMS":"Grammes","GRS":"Gross","GYD":"Gross yards","KGS":"Kilograms","KLR":"Kilolitre","KME":"Kilometre","LTR":"Litres","MLT":"Millilitre","MTR":"Meters","MTS":"Metric ton","NOS":"Numbers","OTH":"Others","PAC":"Packs","PCS":"Pieces","PRS":"Pairs","QTL":"Quintal","ROL":"Rolls","SET":"Sets","SQF":"Square feet","SQM":"Square meters","SQY":"Square yards","TBS":"Tablets","TGM":"Ten gross","THD":"Thousands","TON":"Tonnes","TUB":"Tubes","UGS":"US gallons","UNT":"Units","YDS":"Yards"},
 "units":U,"header_fields":fields.HEADER,"line_item_fields":fields.LINE,"unit_conversion_notes":notes.NOTES}
open(ROOT+'/modules/04_units_and_fields.json','w',encoding='utf-8').write(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
