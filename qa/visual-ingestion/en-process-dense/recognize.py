"""Actual crop recognition, no native SVG or oracle input; private derivatives."""
import argparse,sys,hashlib,json
from pathlib import Path
import cv2,numpy as np
from PIL import Image
PNG='c1d83fc7a91ddee525c6a33583d343dc348a816b0e25927756aa3b50c2c4b737'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def warp(src,quad):
 p=np.asarray(quad,np.float32);ww=max(1,int(round(max(np.linalg.norm(p[1]-p[0]),np.linalg.norm(p[2]-p[3])))));hh=max(1,int(round(max(np.linalg.norm(p[3]-p[0]),np.linalg.norm(p[2]-p[1])))));transform=cv2.getPerspectiveTransform(p,np.float32([[0,0],[ww-1,0],[ww-1,hh-1],[0,hh-1]]));return cv2.warpPerspective(src,transform,(ww,hh),borderMode=cv2.BORDER_REPLICATE)
def main():
 p=argparse.ArgumentParser();p.add_argument('workspace',type=Path);p.add_argument('run',type=Path);a=p.parse_args();root=a.workspace;run=a.run
 sys.path.insert(0,str(root/'pprec-offline-20261221'));from recognizer import Recognizer,offline_guard
 guard=offline_guard();models={k:Recognizer(root/'maf-ppocr-intake',k) for k in ('en','de')}
 source=root/'multilingual-intake/en-engprocess.png';assert digest(source)==PNG;rgba=Image.open(source).convert('RGBA');src=np.asarray(Image.alpha_composite(Image.new('RGBA',rgba.size,'white'),rgba).convert('RGB'))
 d=json.loads((run/'detection.json').read_text());assert d['source_sha256']==PNG;output={'source_sha256':PNG,'detector_receipt_sha256':digest(run/'detection.json'),'recognizer_sha256':digest(root/'pprec-offline-20261221/recognizer.py'),'model_hydration':{k:m.hydration for k,m in models.items()},'replicas':{}}
 for mode,rp in d['replicas'].items():
  labels=[]
  for i,r in enumerate(rp['regions']):
   path=run/r['crop'];assert path.resolve().is_relative_to(run.resolve()) and digest(path)==r['sha256'];im=Image.open(path).convert('RGB');mae=float(np.abs(np.asarray(im,dtype=np.int16)-warp(src,r['quad']).astype(np.int16)).mean());assert mae==0,(mode,i,mae)
   pred={k:m.predict(im) for k,m in models.items()};text=pred['en']['text'];consensus=bool(text) and text==pred['de']['text'];state='REVIEW_TEXT' if consensus and not r['seam_touched'] and im.width>=im.height else 'HOLD';labels.append(r|{'prediction':pred,'state':state,'crop_mae':mae,'size':im.size})
   if (i+1)%100==0:print(mode,i+1,flush=True)
  output['replicas'][mode]={'labels':labels,'calls':len(labels)*2};print(mode,len(labels),sum(r['state']=='REVIEW_TEXT' for r in labels),flush=True)
 assert not guard;output['calls']={k:m.calls for k,m in models.items()};output['python_socket_attempts']=guard;(run/'recognition-private.json').write_text(json.dumps(output,indent=2,ensure_ascii=False)+'\n')
if __name__=='__main__':main()
