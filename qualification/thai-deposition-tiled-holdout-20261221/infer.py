"""Independent PP candidate; source visual labels never loaded by inference."""
import argparse, sys, json, hashlib, math
from pathlib import Path
EXPECTED='44795f12a8768c3925a49ca85588d15ad154b155c1044344385fb357130e893e'
DET='81369d51ba38733779a6539738c5bcc65295ca9f64598b48c030da3fa17818ec'
REC='44502ed4b24e468ad6fd51dc1128fa630a520d660e402299b76ebb156264480c'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def put(p,obj):p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
def merge(rows):
 from shapely.geometry import Polygon
 # Deterministic NMS with containment test for partially overlapping tile observations; prefer larger non-clipped shape.
 chosen=[]
 for r in sorted(rows,key=lambda x:(-Polygon(x['quad']).area,-x['score'],x['origin'],x['quad'])):
  a=Polygon(r['quad'])
  if not a.is_valid or a.area<=0:continue
  matches=[z for z in chosen if (lambda b: a.intersection(b).area / min(a.area,b.area)>=.75 or a.intersection(b).area/a.union(b).area>=.45)(Polygon(z['quad']))]
  if matches:matches[0]['merged_origins'].append(r['origin'])
  else:chosen.append(r|{'merged_origins':[r['origin']]})
 return sorted(chosen,key=lambda r:(sum(p[1] for p in r['quad'])/4,sum(p[0] for p in r['quad'])/4))
def detect(root,out):
 sys.path.insert(0,str(root/'ppdet-offline-20261221'));assert sha(root/'ppdet-offline-20261221/ppdet.py')==DET
 from ppdet import hydrate,ort,cv2,Image,np,run_model,boxes,crop
 out.mkdir(parents=True,exist_ok=False);source=root/'multilingual-intake/th-deposition.png';assert sha(source)==EXPECTED
 rgba=Image.open(source).convert('RGBA');im=Image.alpha_composite(Image.new('RGBA',rgba.size,'white'),rgba).convert('RGB');assert im.size==(1230,777)
 snap,auth=hydrate(root/'maf-ppocr-intake');assert ort.__version__=='1.22.1' and cv2.__version__=='4.10.0';ort.disable_telemetry_events();opts=ort.SessionOptions();opts.intra_op_num_threads=2;opts.inter_op_num_threads=1;sess=ort.InferenceSession(str(snap/'inference.onnx'),sess_options=opts,providers=['CPUExecutionProvider']);assert sess.get_providers()==['CPUExecutionProvider']
 # fixed tiles, 170px horizontal overlap, 183px vertical overlap; reject an internal-edge clipping proposal.
 views=[('full',(0,0,1230,777)),('t00',(0,0,700,480)),('t10',(530,0,1230,480)),('t01',(0,297,700,777)),('t11',(530,297,1230,777))];runs=[];full=[];tiles=[]
 for name,b in views:
  tile=im.crop(b);prob,ms,shape=run_model(sess,tile);rs=boxes(prob,*tile.size);clipped=0
  for r in rs:
   q=np.array(r['quad']);w,h=tile.size
   # text touching any internal seam held; full view remains available.
   if name!='full' and ((b[0]>0 and q[:,0].min()<4) or (b[1]>0 and q[:,1].min()<4) or (b[2]<1230 and q[:,0].max()>w-5) or (b[3]<777 and q[:,1].max()>h-5)):
    clipped+=1;continue
   r['quad']=(q+[b[0],b[1]]).round(3).tolist();r['origin']=name
   (full if name=='full' else tiles).append(r)
  runs.append(dict(name=name,view=b,shape=shape,regions=len(rs),clipped=clipped,seconds=round(ms,5)))
 cohorts={'full':merge(full),'fullplus_tiles':merge(full+tiles)}
 for k,rs in cohorts.items():
  directory=out/k;directory.mkdir();
  for i,r in enumerate(rs):
   p=directory/f'{i}.png';c=crop(im,r['quad']);c.save(p);r['file']=f'{k}/{i}.png';r['crop_sha']=sha(p);r['id']=i
 put(out/'detect.json',dict(source=EXPECTED,detector_module=DET,hydration=auth,runtime=dict(ort=ort.__version__,cv2=cv2.__version__,numpy=np.__version__),passes=runs,cohorts=cohorts,scope='actual source-only inference; no labels/oracle read'))
 print([(x['name'],x['regions'],x['clipped']) for x in runs],{k:len(v) for k,v in cohorts.items()})
def recognize(root,out):
 sys.path.insert(0,str(root/'pprec-offline-20261221'));assert sha(root/'pprec-offline-20261221/recognizer.py')==REC
 from recognizer import Recognizer,offline_guard
 from PIL import Image
 guard=offline_guard();models={k:Recognizer(root/'maf-ppocr-intake',k) for k in ['th','en']};d=json.loads((out/'detect.json').read_bytes());assert d['source']==EXPECTED
 cohorts={}
 for mode,rs in d['cohorts'].items():
  rows=[]
  for r in rs:
   p=(out/r['file']).resolve();assert p.is_relative_to(out.resolve()) and sha(p)==r['crop_sha'];im=Image.open(p).convert('RGB');angles=[0] if im.width>=im.height else [90,270];pred=[]
   for ang in angles:
    crop=im.rotate(ang,expand=True,fillcolor='white')
    for key,m in models.items():pred.append(dict(model=key,angle=ang,**m.predict(crop)))
   th=[x for x in pred if x['model']=='th' and any('\u0e00'<=s<='\u0e7f' for s in x['text'])];agree=[x for x in pred if x['model']=='en' and x['text'] and any(y['model']=='th' and x['angle']==y['angle'] and x['text']==y['text'] for y in pred)];pool=th or agree;best=max(pool,key=lambda x:x['mean_ctc_score'] or 0,default=None)
   rows.append(dict(id=r['id'],quad=r['quad'],crop_sha=r['crop_sha'],state='REVIEW_TEXT' if best else 'HOLD_NO_SCRIPT_OR_AGREEMENT',candidate=best,orientations=pred,origins=r['merged_origins'],role='ABSTAIN_LEADER_ENDPOINT_OR_GEOMETRY'))
  cohorts[mode]=rows
 assert not guard;put(out/'rec.json',dict(source=EXPECTED,detector_receipt=sha(out/'detect.json'),recognizer_module=REC,hydration={k:m.hydration for k,m in models.items()},calls={k:m.calls for k,m in models.items()},cohorts=cohorts,network_attempts=guard,scope='declared Thai chart; no source labels or roles inferred; REVIEW not autoaccept'))
 print('calls',{k:m.calls for k,m in models.items()}, {k:sum(r['state']=='REVIEW_TEXT' for r in v) for k,v in cohorts.items()})
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('stage',choices=['detect','recognize']);p.add_argument('workspace',type=Path);p.add_argument('out',type=Path);a=p.parse_args();globals()[a.stage](a.workspace.resolve(),a.out.resolve())
