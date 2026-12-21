"""Post-inference native oracle. No source derivative/text written to durable summary."""
import argparse,xml.etree.ElementTree as ET,subprocess,csv,io,json,re,unicodedata,hashlib,math
from pathlib import Path
from collections import Counter
SVG='62becd6eadf0f507605f53cfa508aa9bd6a0fd0b3c2ab77403390f964a6eef88';PNG='c1d83fc7a91ddee525c6a33583d343dc348a816b0e25927756aa3b50c2c4b737'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def norm(s):return re.sub(r'\s+',' ',unicodedata.normalize('NFC',s).casefold()).strip()
def area(b):return max(0,b[2]-b[0])*max(0,b[3]-b[1])
def intersection(a,b):return max(0,min(a[2],b[2])-max(a[0],b[0]))*max(0,min(a[3],b[3])-max(a[1],b[1]))
def bbox(q):return [min(x for x,y in q),min(y for x,y in q),max(x for x,y in q),max(y for x,y in q)]
def main():
 p=argparse.ArgumentParser();p.add_argument('workspace',type=Path);p.add_argument('run',type=Path);a=p.parse_args();source=a.workspace/'multilingual-intake/en-engprocess.svg';assert sha(source)==SVG and hashlib.sha1(source.read_bytes()).hexdigest()=='26bb37dead073398d5d6b0ad6d35eae4d978324c'
 d=json.loads((a.run/'recognition-private.json').read_text());assert d['source_sha256']==PNG;ns='{http://www.w3.org/2000/svg}';tree=ET.parse(source).getroot()
 nativeq=subprocess.check_output(['inkscape','--query-all',str(source)],stderr=subprocess.DEVNULL,text=True);q={row[0]:list(map(float,row[1:])) for row in csv.reader(io.StringIO(nativeq)) if len(row)==5};w,h=5656,723;sx=w/(4525*4/3);sy=h/(578*4/3)
 def reference(t):
  raw=norm(''.join(t.itertext()));a,b,c,e=q[t.get('id')];box=[max(0,a*sx),max(0,b*sy),min(w,(a+c)*sx),min(h,(b+e)*sy)];return {'id':t.get('id'),'text':raw,'box':box} if raw and area(box)>0 else None
 texts=[reference(t) for t in tree.iter(ns+'text')];spans=[reference(x) for t in tree.iter(ns+'text') for x in t.iter(ns+'tspan') if ''.join(x.itertext()).strip() and not list(x)];nodes=[t for t in texts if t];leaves=[t for t in spans if t];assert len(texts)==118 and len(spans)==398
 out={'scope':'native SVG tspan/current-Inkscape approximate bbox, case-folded whitespace-normalized text; fragments are not full independent labels; no topology or production qualification','source_svg_sha256':SVG,'source_raster_sha256':PNG,'native_text_nodes':len(texts),'native_visible_text_nodes':len(nodes),'native_leaf_tspans':len(spans),'native_visible_leaf_tspans':len(leaves),'native_query_bbox_sha256':hashlib.sha256(nativeq.encode()).hexdigest(),'prior_tesseract_scale1_exact_node_phrase_overlap':2,'prior_tesseract_scale2_exact_node_phrase_overlap':7,'recognition_private_sha256':sha(a.run/'recognition-private.json'),'detection_sha256':sha(a.run/'detection.json'),'calls':d['calls'],'hydration':d['model_hydration'],'replicas':{}}
 for mode,rp in d['replicas'].items():
  labels=rp['labels'];rs=[r|{'box':bbox(r['quad']),'raw_en':norm(r['prediction']['en']['text']),'raw_de':norm(r['prediction']['de']['text'])} for r in labels];
  rows=[];hit=set();hit_node=set();line_exact=set();node_exact=set();review_exact=set()
  for t in leaves:
   matched=[r for r in rs if intersection(t['box'],r['box'])>=.5*area(t['box'])];hit.update(r['id'] for r in matched);e=any(t['text']==r['raw_en'] for r in matched);contains=any(t['text'] and t['text'] in r['raw_en'] for r in matched);con=any(t['text']==r['raw_en'] and r['state']=='REVIEW_TEXT' for r in matched)
   rows.append({'id':t['id'],'localized':bool(matched),'exact_single_EN':e,'contains_single_EN':contains,'strict_review_exact':con})
  node_rows=[]
  for t in nodes:
   matched=[r for r in rs if intersection(t['box'],r['box'])>=.5*area(r['box'])];hit_node.update(r['id'] for r in matched);matched.sort(key=lambda r:((r['box'][1]+r['box'][3])/2,(r['box'][0]+r['box'][2])/2));j=' '.join(r['raw_en'] for r in matched if r['raw_en']);jj=' '.join(r['raw_en'] for r in matched if r['state']=='REVIEW_TEXT');node_rows.append({'id':t['id'],'localized':bool(matched),'exact_joined_EN':t['text']==j,'exact_joined_review':t['text']==jj})
  phrase=' '.join(r['raw_en'] for r in rs);node_counts=Counter(t['text'] for t in nodes);overlap=sum(min(n,phrase.count(t)) for t,n in node_counts.items());out['replicas'][mode]={'regions':len(rs),'review_text':sum(r['state']=='REVIEW_TEXT' for r in rs),'nonempty_en':sum(bool(r['raw_en']) for r in rs),'seam_touched':sum(r['seam_touched'] for r in rs),'source_crop_mae_max':max((r['crop_mae'] for r in rs),default=0),'localized_leaf_tspans':sum(r['localized'] for r in rows),'exact_single_EN_leaf_tspans':sum(r['exact_single_EN'] for r in rows),'contains_single_EN_leaf_tspans':sum(r['contains_single_EN'] for r in rows),'strict_review_exact_leaf_tspans':sum(r['strict_review_exact'] for r in rows),'unmatched_candidates_leaf_proxy':len(rs)-len(hit),'localized_nodes':sum(r['localized'] for r in node_rows),'exact_joined_EN_nodes':sum(r['exact_joined_EN'] for r in node_rows),'exact_joined_review_nodes':sum(r['exact_joined_review'] for r in node_rows),'exact_node_phrase_overlap_diagnostic':overlap,'calls':rp['calls'],'candidate_role':'REVIEW/HOLD; no semantic edges','per_leaf_without_source_text':rows,'per_node_without_source_text':node_rows}
  print(mode,{k:v for k,v in out['replicas'][mode].items() if not k.startswith('per_')})
 (a.run/'summary.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
