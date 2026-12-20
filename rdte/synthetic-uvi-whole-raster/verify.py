# Independent receipt verifier. stdin JSON: source_text,source_digest,raw,digest,lang.
import json,sys,hashlib,unicodedata,re,xml.etree.ElementTree as ET
q=json.load(sys.stdin)
sha=lambda b:hashlib.sha256(b.encode()).hexdigest()
canonical=lambda v:json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":"))
assert sha(q["source_text"].rstrip()+"\n")==q["source_digest"] and sha(q["raw"])==q["digest"]
r=json.loads(q["raw"]);l=q["lang"];assert r["lang"]==l and r["schema"]==1
labels={"eng":["Open","Check","Close"],"deu":["Öffnen","Prüfen","Schließen"],"tha":["เริ่ม","ตรวจสอบ","เสร็จ"]}[l]
for k in ["font_sha256","model_sha256"]:assert re.fullmatch("[0-9a-f]{64}",r[k])
h=[[20,120,200,180],[270,120,450,180],[520,120,700,180]]
v=[[250,10,470,70],[250,120,470,180],[250,230,470,290]]
expected={f"{l}-h-clean":(h,[["0","1"],["1","2"]]),f"{l}-v-clean":(v,[["0","1"],["1","2"]]),f"{l}-h-broken":(h,[["0","1"]])}
seen=set();images=set();s=dict(cases=0,nodes_exact=0,nodes_expected=9,edge_tp=0,edge_fp=0,edge_fn=0,labels_exact=0,labels_expected=9,broken_fragments=0,svg_objects=0)
ns="{http://www.w3.org/2000/svg}"
for row in r["rows"]:
 id=row["id"];assert id in expected and id not in seen;seen.add(id)
 assert re.fullmatch("[0-9a-f]{64}",row["image_sha256"]) and row["image_sha256"] not in images;images.add(row["image_sha256"])
 boxes,edge_truth=expected[id];assert row["truth"]==dict(boxes=boxes,edges=edge_truth,labels=labels)
 p=row["prediction"];assert p["state"]=="REVIEW" and sha(canonical(p))==row["prediction_sha256"] and sha(row["svg"])==row["svg_sha256"]
 nodes={n["id"]:n for n in p["nodes"]};assert len(nodes)==len(p["nodes"])
 def box(b):return len(b)==4 and 0<=b[0]<b[2]<=720 and 0<=b[1]<b[3]<=320
 for n in nodes.values():
  assert box(n["box"]) and isinstance(n["text"],str) and re.fullmatch("[0-9a-f]{64}",n["crop_sha256"])
 edges={(e["source"],e["target"]) for e in p["edges"]};assert len(edges)==len(p["edges"])
 for e in p["edges"]:assert e["source"] in nodes and e["target"] in nodes and e["source"]!=e["target"] and box(e["box"])
 assert all(box(b) for b in p["rejected"])
 tree=ET.fromstring(row["svg"]);assert tree.tag==ns+"svg" and not tree.findall(".//"+ns+"image")
 groups={g.attrib["data-node"]:g for g in tree.findall(ns+"g")};assert set(groups)==set(nodes) and len(groups)==len(tree.findall(ns+"g"))
 for k,g in groups.items():
  rects=g.findall(ns+"rect");texts=g.findall(ns+"text");assert len(rects)==len(texts)==1
  x,y,a,b=nodes[k]["box"];z=rects[0].attrib;assert [float(z["x"]),float(z["y"]),float(z["width"]),float(z["height"])]==[x,y,a-x,b-y]
  assert (texts[0].text or "")==nodes[k]["text"]
 lines=tree.findall(ns+"line");assert {(e.attrib["data-source"],e.attrib["data-target"]) for e in lines}==edges and len(lines)==len(edges)
 for line in lines:
  assert line.attrib["marker-end"]=="url(#arr)"
  src=nodes[line.attrib["data-source"]]["box"];dst=nodes[line.attrib["data-target"]]["box"]
  for n,b in [(1,src),(2,dst)]:
   x,y=float(line.attrib[f"x{n}"]),float(line.attrib[f"y{n}"]);assert b[0]<=x<=b[2] and b[1]<=y<=b[3] and (x in (b[0],b[2]) or y in (b[1],b[3]))
 s["cases"]+=1;s["svg_objects"]+=len(groups)*2+len(lines)
 for i,b in enumerate(boxes):
  if str(i) in nodes and nodes[str(i)]["box"]==b:
   s["nodes_exact"]+=1
   s["labels_exact"]+=unicodedata.normalize("NFC",nodes[str(i)]["text"].strip())==unicodedata.normalize("NFC",labels[i])
 truth={tuple(e) for e in edge_truth};s["edge_tp"]+=len(edges&truth);s["edge_fp"]+=len(edges-truth);s["edge_fn"]+=len(truth-edges)
 if id.endswith("broken"):s["broken_fragments"]+=len(p["rejected"])
assert seen==set(expected)
print(json.dumps(dict(lang=l,metrics=s,receipt=q["digest"],source=q["source_digest"])))
