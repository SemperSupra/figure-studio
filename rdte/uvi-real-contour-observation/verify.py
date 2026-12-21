# Independent exact synthetic and real geometry sanity receipt validation, stdin JSON: raw, digest, script, script_sha.
import json,sys,hashlib,re
a=json.load(sys.stdin)
sha=lambda b:hashlib.sha256(b).hexdigest()
raw=a["raw"].encode();assert sha(raw)==a["digest"]
assert sha((a["script"].rstrip()+"\n").encode())==a["script_sha"]
r=json.loads(raw);assert r["schema"]==1 and r["scope"]=="one public source bounded acquisition and synthetic contour masks; geometry only, semantics unqualified"
spec={
"blank":(lambda x,y:False,[],[]),
"outline":(lambda x,y:2<=x<=8 and 3<=y<=9 and (x in (2,8) or y in (3,9)),[[2,3,9,10,24]],[[2,3,9,10,24]]),
"separated":(lambda x,y:y==10 and (3<=x<=6 or 8<=x<=11),[[3,10,7,11,4],[8,10,12,11,4]],[[3,10,7,11,4],[8,10,12,11,4]]),
"diagonal-contact":(lambda x,y:x==y and 2<=x<=5,[[2,2,3,3,1],[3,3,4,4,1],[4,4,5,5,1],[5,5,6,6,1]],[[2,2,6,6,4]]),
"edge":(lambda x,y:(x==0 and 0<=y<=3) or (x==31 and y==31),[[0,0,1,4,4],[31,31,32,32,1]],[[0,0,1,4,4],[31,31,32,32,1]]),
"bridged":(lambda x,y:4<=x<=7 and y in (3,5) or x==6 and y==4,[[4,3,8,6,9]],[[4,3,8,6,9]])}
def check_boxes(row):
 w,h=row["width"],row["height"]
 assert row["status"]=="REVIEW" and row["semantic_labels"] is None and row["semantic_relations"] is None
 assert re.fullmatch("[0-9a-f]{64}",row["gray_sha256"])
 for k in ("components4","components8"):
  boxes=row[k]; assert boxes==sorted(boxes)
  assert len(boxes)<w*h
  assert sum(b[4] for b in boxes)==row["ink"]
  for x0,y0,x1,y1,size in boxes:assert 0<=x0<x1<=w and 0<=y0<y1<=h and 0<size<=(x1-x0)*(y1-y0)
 assert len(row["components4"])>=len(row["components8"])
seen=set()
for row in r["synthetic"]:
 i=row["id"];assert i not in seen;seen.add(i)
 pred,c4,c8=spec[i]
 pix=bytes(0 if pred(x,y) else 255 for y in range(32) for x in range(32))
 assert sha(pix)==row["gray_sha256"] and row["ink"]==pix.count(0)
 assert (row["width"],row["height"])==(32,32) and row["components4"]==c4 and row["components8"]==c8
 check_boxes(row)
assert seen==set(spec)
real=r["real"]
assert real["source_url"]=="https://upload.wikimedia.org/wikipedia/commons/3/39/Sierpinski_triangle_with_tree_diagram_addresses.png" and real["revision"]=="2019-10-15T06:32Z" and real["page_revision"]==632991277 and real["creator"]=="Hyacinth"
if real["status"]=="REVIEW":
 assert real["format"]=="PNG" and real["width"]==805 and real["height"]==877
 assert re.fullmatch("[0-9a-f]{64}",real["source_sha256"]) and 0<real["source_bytes"]<=100000 and real["ink"]>0
 check_boxes(real)
else:
 assert real["status"]=="NOT_EXECUTED_RESOURCE_GATE" and real["reason"].endswith("no retry")
 assert "components4" not in real and "components8" not in real
print(json.dumps(dict(synthetic_cases=len(seen),real_status=real["status"],real_reason=real.get("reason"),real_source_sha256=real.get("source_sha256"),real_ink=real.get("ink"),real_components4=len(real.get("components4",[])),real_components8=len(real.get("components8",[])),receipt=a["digest"],source=a["script_sha"])))
