"""Frozen full-canvas vs 960px overlapping tiles; source pixels only, no oracle input."""
import argparse,sys,hashlib,json
from pathlib import Path
PNG='c1d83fc7a91ddee525c6a33583d343dc348a816b0e25927756aa3b50c2c4b737'
def plan(w,size=960,overlap=192):
 if w<=size:return [(0,w,0,w)]
 starts=list(range(0,w-size+1,size-overlap));last=w-size
 if starts[-1]!=last:starts.append(last)
 return [(x,x+size,0 if i==0 else (starts[i-1]+size+x)/2,w if i==len(starts)-1 else (x+size+starts[i+1])/2) for i,x in enumerate(starts)]
def main():
 p=argparse.ArgumentParser();p.add_argument('workspace',type=Path);p.add_argument('out',type=Path);a=p.parse_args();root=a.workspace;a.out.mkdir(parents=True,exist_ok=True)
 sys.path.insert(0,str(root/'ppdet-offline-20261221'));from ppdet import hydrate,ort,cv2,Image,np,run_model,boxes,crop,digest
 source=root/'multilingual-intake/en-engprocess.png';assert digest(source)==PNG
 rgba=Image.open(source).convert('RGBA');im=Image.alpha_composite(Image.new('RGBA',rgba.size,'white'),rgba).convert('RGB');w,h=im.size;assert (w,h)==(5656,723)
 snapshot,auth=hydrate(root/'maf-ppocr-intake');assert ort.__version__=='1.22.1' and cv2.__version__=='4.10.0';ort.disable_telemetry_events();opts=ort.SessionOptions();opts.intra_op_num_threads=2;opts.inter_op_num_threads=1;sess=ort.InferenceSession(str(snapshot/'inference.onnx'),sess_options=opts,providers=['CPUExecutionProvider']);assert sess.get_providers()==['CPUExecutionProvider']
 output={'source_sha256':PNG,'size':[w,h],'hydration':auth,'detector_sha256':digest(root/'ppdet-offline-20261221/ppdet.py'),'runtime':{'onnxruntime':ort.__version__,'cv2':cv2.__version__},'replicas':{}}
 for mode in ('full','tiled'):
  spans=[(0,w,0,w)] if mode=='full' else plan(w);regions=[];inputs=[];discarded=0
  for x0,x1,lo,hi in spans:
   part=im.crop((x0,0,x1,h));prob,t,shape=run_model(sess,part);rs=boxes(prob,*part.size);kept=0
   for rr in rs:
    q=np.asarray(rr['quad'],np.float64)+[x0,0];cx=float(q[:,0].mean());
    if not lo<=cx<hi:discarded+=1;continue
    q=q.round(3).tolist();idx=len(regions);f=a.out/f'{mode}-{idx:04d}.png';crop(im,q).save(f);regions.append({'id':idx,'quad':q,'detection_score':rr['score'],'crop':f.name,'sha256':digest(f),'tile':[x0,x1],'seam_touched':(x0>0 and min(z[0] for z in q)<x0+2) or (x1<w and max(z[0] for z in q)>x1-3)});kept+=1
   inputs.append({'source_range':[x0,x1],'centroid_ownership':[lo,hi],'model_input':shape,'elapsed_seconds':round(t,4),'raw_regions':len(rs),'kept':kept});print(mode,x0,'raw',len(rs),'kept',kept,flush=True)
  assert all(len(r['quad'])==4 and all(0<=x<w and 0<=y<h for x,y in r['quad']) for r in regions)
  output['replicas'][mode]={'inputs':inputs,'regions':regions,'discarded_nonowner':discarded}
 (a.out/'detection.json').write_text(json.dumps(output,indent=2)+'\n');print({k:len(v['regions']) for k,v in output['replicas'].items()})
if __name__=='__main__':main()
