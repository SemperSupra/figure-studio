"""Score only after independent model inference. Prior visual, non-human oracle; no source text exported."""
import argparse,json,hashlib,unicodedata
from pathlib import Path
from shapely.geometry import Polygon,box
EXPECTED='44795f12a8768c3925a49ca85588d15ad154b155c1044344385fb357130e893e'
SVG='c245b6bf115532057a6f754e88e77272a1eac5fa60af1acfa970ddfbbb644685'
GOLD='70d61bf31fbcd35dde0db1138bb59f1dce5432939ab221b0288d00422feb53bc'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def norm(s):return unicodedata.normalize('NFC',s.strip())
def edit(a,b):
 d=list(range(len(b)+1))
 for i,x in enumerate(a,1):
  e=[i]
  for j,y in enumerate(b,1):e.append(min(e[-1]+1,d[j]+1,d[j-1]+(x!=y)))
  d=e
 return d[-1]
def score(rows,truth):
 pairs=[]
 for r in rows:
  a=Polygon(r['quad'])
  if not a.is_valid or a.area<=0:continue
  for t in truth:
   b=box(*t['box']);p=a.intersection(b).area/a.union(b).area;pairs.append((p,r['id'],t['id']))
 assigned={}; used=set()
 for q,r,t in sorted(pairs,reverse=True):
  if q<.30:break
  if r not in used and t not in assigned:assigned[t]=(r,q);used.add(r)
 lookup={r['id']:r for r in rows};detail=[]
 for t in truth:
  rid,q=assigned.get(t['id'],(None,0));r=lookup.get(rid);selected=norm(r['candidate']['text']) if r and r['candidate'] and r['state']=='REVIEW_TEXT' else '';literal=norm(t['text']);raw=[norm(x['text']) for x in r['orientations']] if r else []
  detail.append(dict(id=t['id'],certain=t['certain'],region=rid,iou=round(q,4),localized=rid is not None,selected_exact=selected==literal,raw_any_exact=literal in raw,edits=edit(literal,selected),chars=len(literal),state=r['state'] if r else 'MISSED'))
 scored=[r for r in detail if r['certain']]
 return dict(proposals=len(rows),certain_labels=len(scored),certain_localized=sum(r['localized'] for r in scored),certain_exact=sum(r['selected_exact'] for r in scored),certain_any_raw_exact=sum(r['raw_any_exact'] for r in scored),certain_edits=sum(r['edits'] for r in scored),certain_chars=sum(r['chars'] for r in scored),uncertain_labels=len(detail)-len(scored),all_approx_labels_localized=sum(r['localized'] for r in detail),unmatched_proposals=len(rows)-len(assigned),review=sum(r['state']=='REVIEW_TEXT' for r in rows),hold=sum(r['state']!='REVIEW_TEXT' for r in rows),detail=detail,scope='approx prior visual boxes IoU≥0.30; exact NFC stripped text; no human gold; unmatched proposals not asserted false positives; leader graph abstain')
def main(root,out):
 assert sha(root/'multilingual-intake/th-deposition.png')==EXPECTED and sha(root/'multilingual-intake/th-deposition.svg')==SVG
 g=root/'outline-qa/coordinator-gold.json';assert sha(g)==GOLD;gold=json.loads(g.read_bytes());assert gold['png_sha256']==EXPECTED and gold['svg_sha256']==SVG and len(gold['labels'])==17
 d=json.loads((out/'detect.json').read_bytes());r=json.loads((out/'rec.json').read_bytes());assert d['source']==r['source']==EXPECTED and r['detector_receipt']==sha(out/'detect.json')
 cohorts={k:score(rows,gold['labels']) for k,rows in r['cohorts'].items()};obj=dict(source=EXPECTED,source_svg=SVG,oracle_sha256=GOLD,detector_receipt=sha(out/'detect.json'),recognizer_receipt=sha(out/'rec.json'),calls=r['calls'],detection_passes=d['passes'],cohorts=cohorts,source_license='CC BY-SA 3.0; PePeEfe and EZBELLA, Commons source revision 1131020059; no source or derivative imagery redistributed',scope='real PP-detector holdout; previous Tesseract source and oracle development; candidate comparison same-image, not unseen corpus')
 (out/'score.json').write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n');print({k:{a:b for a,b in v.items() if a!='detail'} for k,v in cohorts.items()})
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('workspace',type=Path);p.add_argument('out',type=Path);a=p.parse_args();main(a.workspace,a.out)
