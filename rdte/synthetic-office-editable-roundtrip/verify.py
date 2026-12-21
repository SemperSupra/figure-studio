# Independent expected editable shape and geometry receipt verifier. stdin JSON: raw, digest, source, probe.
import json,sys,hashlib,math,re
x=json.load(sys.stdin)
assert hashlib.sha256(x['raw'].encode()).hexdigest()==x['digest']
assert hashlib.sha256((x['probe'].rstrip()+'\n').encode()).hexdigest()==x['source']
o=json.loads(x['raw'])
assert set(o["artifact_sha256"])=={"odp","pptx","odp-back"}
assert o["artifact_sha256"]["odp"]=="679c7fe28cd7a15b85aa8875aa31938337b85750fa9120e7201fcb64def6094f"
assert all(re.fullmatch(r"[a-f0-9]{64}",v) for v in o["artifact_sha256"].values())
assert len(set(o["artifact_sha256"].values()))==3
assert o["version"].startswith("LibreOffice")
expected={"Alpha 42":[2.,3.,4.,2.],"Größe 7":[10.,6.,5.,3.]}
assert set(o["observations"])=={"odp","pptx","odp-back"}
summ=[];ds=[];max_delta=0
for fmt in ("odp","pptx","odp-back"):
 row=o["observations"][fmt];assert row["pages"]==1 and len(row["objects"])==2
 objs={r["text"]:r for r in row["objects"]}
 assert set(objs)==set(expected) and all(r["kind"] in ({"sp"} if fmt=="pptx" else {"rect","custom-shape","frame"}) for r in objs.values())
 summ.append({"format":fmt,"found":2,"exact_text_membership":list(objs)==list(expected),"pages":1,"total_objects":2})
 for text,ref in expected.items():
  values=objs[text]["cm"];assert len(values)==4 and all(isinstance(v,(int,float)) and math.isfinite(v) for v in values)
  delta=[round(abs(a-b),6) for a,b in zip(values,ref)]
  assert all(v>=0 for v in delta)
  max_delta=max(max_delta,*delta)
  ds.append({"format":fmt,"text":text,"position_extent_cm_abs":delta})
assert summ==o["editable"] and ds==o["drifts"]
assert o["status"]=="OBSERVED_EDITABLE"
print(json.dumps({"format_stages":3,"editable_text_shapes":6,"max_geometry_drift_cm":max_delta,"geometry_threshold_advisory":max_delta<=0.01,"version":o["version"],"receipt":x["digest"]},sort_keys=True))
