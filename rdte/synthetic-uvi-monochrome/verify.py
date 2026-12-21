# Independent fixed-case verifier; stdin JSON source_text,source_digest,raw,digest,lang.
import json,sys,hashlib,unicodedata,re,xml.etree.ElementTree as ET,itertools
q=json.load(sys.stdin)
sha=lambda b:hashlib.sha256(b.encode()).hexdigest()
canon=lambda v:json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":"))
assert sha(q["source_text"].rstrip()+"\n")==q["source_digest"] and sha(q["raw"])==q["digest"]
r=json.loads(q["raw"]);l=q["lang"];assert r["lang"]==l and r["schema"]==1
labels={"eng":["Input","Review","Output"],"deu":["Eingang","Prüfung","Ausgabe"],"tha":["รับเข้า","ตรวจสอบ","ส่งออก"]}[l]
h=[[25,125,205,185],[275,125,455,185],[525,125,705,185]]
v=[[240,15,480,75],[240,125,480,185],[240,235,480,295]]
expected={"h-reverse":(h,[["1","0"],["2","1"]],labels),"v-broken":(v,[["0","1"]],labels),"h-faded-jpeg":(h,[["0","1"],["1","2"]],labels),"blank":([],[],[])}
seen=set();images=set();outputs=[]
ns="{http://www.w3.org/2000/svg}"
def box(b):return len(b)==4 and 0<=b[0]<b[2]<=720 and 0<=b[1]<b[3]<=320
def iou(a,b):
 z=max(0,min(a[2],b[2])-max(a[0],b[0]))*max(0,min(a[3],b[3])-max(a[1],b[1]))
 return z/((a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-z)
for k in ["font_sha256","model_sha256"]:assert re.fullmatch("[0-9a-f]{64}",r[k])
for row in r["rows"]:
 id=row["id"];variant=row["variant"];assert variant in expected and id==f"{l}-{variant}" and variant not in seen;seen.add(variant)
 hsh=row["image_sha256"];assert re.fullmatch("[0-9a-f]{64}",hsh) and hsh not in images;images.add(hsh)
 boxes,et,lt=expected[variant];assert row["truth"]==dict(boxes=boxes,edges=et,labels=lt)
 p=row["prediction"];assert p["state"]=="REVIEW" and sha(canon(p))==row["prediction_sha256"] and sha(row["svg"])==row["svg_sha256"]
 nodes={n["id"]:n for n in p["nodes"]};assert len(nodes)==len(p["nodes"])
 for n in nodes.values():assert box(n["box"]) and isinstance(n["text"],str) and re.fullmatch("[0-9a-f]{64}",n["crop_sha256"])
 edges={(e["source"],e["target"]) for e in p["edges"]};assert len(edges)==len(p["edges"])
 for e in p["edges"]:assert e["source"] in nodes and e["target"] in nodes and e["source"]!=e["target"] and box(e["box"])
 assert all(box(b) for b in p["rejected"])
 tree=ET.fromstring(row["svg"]);assert tree.tag==ns+"svg" and not tree.findall(".//"+ns+"image")
 groups={g.attrib["data-node"]:g for g in tree.findall(ns+"g")};assert set(groups)==set(nodes) and len(groups)==len(tree.findall(ns+"g"))
 for k,g in groups.items():
  rr=g.findall(ns+"rect");tt=g.findall(ns+"text");assert len(rr)==len(tt)==1
  x,y,a,b=nodes[k]["box"];z=rr[0].attrib;assert [float(z["x"]),float(z["y"]),float(z["width"]),float(z["height"])]==[x,y,a-x,b-y]
  assert (tt[0].text or "")==nodes[k]["text"]
 lines=tree.findall(ns+"line");assert {(e.attrib["data-source"],e.attrib["data-target"]) for e in lines}==edges and len(lines)==len(edges)
 for line in lines:
  assert line.attrib["marker-end"]=="url(#arr)"
  for n,b in [(1,nodes[line.attrib["data-source"]]["box"]),(2,nodes[line.attrib["data-target"]]["box"])]:
   x,y=float(line.attrib[f"x{n}"]),float(line.attrib[f"y{n}"]);assert b[0]<=x<=b[2] and b[1]<=y<=b[3] and (x in (b[0],b[2]) or y in (b[1],b[3]))
 eligible=[[None]+[k for k,n in nodes.items() if iou(b,n["box"])>=.9] for b in boxes]
 options=[]
 for a in itertools.product(*eligible):
  used=[x for x in a if x is not None]
  if len(set(used))!=len(used):continue
  options.append((len(used),round(sum(iou(boxes[i],nodes[k]["box"]) for i,k in enumerate(a) if k is not None),12),a))
 best=max((x[0],x[1]) for x in options);winners=[x[2] for x in options if x[:2]==best]
 result=dict(id=id,node_tp=best[0],node_fp=len(nodes)-best[0],node_fn=len(boxes)-best[0],ambiguous=len(winners)!=1,rejected=len(p["rejected"]),svg_objects=len(nodes)*2+len(edges))
 if len(winners)==1:
  by={k:str(i) for i,k in enumerate(winners[0]) if k is not None};truth={tuple(e) for e in et}
  translated={(by.get(a,"unmatched:"+a),by.get(b,"unmatched:"+b)) for a,b in edges}
  result.update(labels_exact=sum(unicodedata.normalize("NFC",nodes[k]["text"].strip())==unicodedata.normalize("NFC",lt[i]) for i,k in enumerate(winners[0]) if k is not None),edge_tp=len(translated&truth),edge_fp=len(translated-truth),edge_fn=len(truth-translated))
 else:result.update(labels_exact=None,edge_tp=None,edge_fp=None,edge_fn=None)
 outputs.append(result)
assert seen==set(expected)
print(json.dumps(dict(lang=l,rows=outputs,receipt=q["digest"],source=q["source_digest"])))
