import json, re, sys
sys.path.insert(0, '.')
import docs_gst, docs_transport, docs_trade
ROOT=str(__import__("pathlib").Path(__file__).resolve().parents[3])
reg=json.load(open(ROOT+'/modules/_registry.json'))
regdocs=set(reg['documents'].keys())
docs=docs_gst.DOCS+docs_transport.DOCS+docs_trade.DOCS
ids=[d['id'] for d in docs]
dups={i for i in ids if ids.count(i)>1}
print('count',len(docs),'dups',dups)
print('missing from registry coverage', sorted(regdocs-set(ids)))
added=sorted(set(ids)-regdocs)
print('added',added)
# regex compile
for d in docs:
    for r in d['detection_signals']['regex']:
        re.compile(r)
    for l in d['linked_documents']:
        if l not in regdocs and l not in ids: print('bad link',d['id'],l)
order={i:n for n,i in enumerate(reg['documents'].keys())}
docs.sort(key=lambda d: order.get(d['id'], 1000+ids.index(d['id'])))
out={"module":"documents","version":"1.0.0","as_of":"2026-12-16",
 "note":"One object per document type. mandatory_fields[].field names correspond to canonical fields fld.<name> in 04_units_and_fields where one exists; GST particulars follow CGST Rules 46-55 as amended to 16 Dec 2026. Facts marked confidence 'verify' must be checked before relying on them.",
 "added_ids":added,"documents":docs}
open(ROOT+'/modules/03_documents.json','w',encoding='utf-8').write(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
