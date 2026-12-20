# Independent exact-fixture receipt validator; stdin JSON has source_text, source_digest,
# raw (receipt JSON string), digest and domain. No network or third-party packages.
import json,sys,hashlib,math
q=json.load(sys.stdin)
sha=lambda b:hashlib.sha256(b.encode()).hexdigest()
assert sha(q["source_text"].rstrip()+"\n")==q["source_digest"] and sha(q["raw"])==q["digest"]
r=json.loads(q["raw"]); d=q["domain"];assert r["domain"]==d and r["schema"]==1
expected={
"chart":{"linear":([[20,10],[55,30],[90,50]],["linear",[[80,0],[20,60]],[50,30]]),"log":([[20,10**.5],[55,10**1.5],[90,10**2.5]],["log10",[[80,1],[20,1000]],[50,10**1.5]]),"unknown-axis":(None,["unknown",[[80,0],[20,60]],[50,30]]),"missing-check":(None,["linear",[[80,0],[20,60]],None]),"wrong-check":(None,["linear",[[80,0],[20,60]],[50,31]]),"degenerate":(None,["linear",[[80,0],[80,60]],[50,30]])},
"map":{"affine":([[260,280],[270,165],[280,50]],[[[0,0,10,20],[100,0,210,-80],[0,100,310,420]],[50,50,260,170],"local-arbitrary"]),"reflect":([[-20,140],[-55,100],[-90,60]],[[[0,0,0,0],[100,0,-100,0],[0,100,0,200]],[50,50,-50,100],"local-arbitrary"]),"unknown-frame":(None,[[[0,0,10,20],[100,0,210,-80],[0,100,310,420]],[50,50,260,170],"unknown"]),"missing-check":(None,[[[0,0,10,20],[100,0,210,-80],[0,100,310,420]],None,"local-arbitrary"]),"wrong-check":(None,[[[0,0,10,20],[100,0,210,-80],[0,100,310,420]],[50,50,261,170],"local-arbitrary"]),"degenerate":(None,[[[0,0,0,0],[50,50,50,50],[100,100,100,100]],[50,0,50,0],"local-arbitrary"])}
}[d]
p=[(20,70),(55,50),(90,30)]
independent=b"P6\n120 100\n255\n"+b"".join(b"\x00\x80\x00" if any(abs(x-a)<=1 and abs(y-b)<=1 for a,b in p) else b"\xff\xff\xff" for y in range(100) for x in range(120))
image=hashlib.sha256(independent).hexdigest()
seen=set()
for row in r["rows"]:
 ident=row["id"];assert ident.startswith(d+"-");key=ident[len(d)+1:];assert key in expected and key not in seen;seen.add(key)
 val,anchors=expected[key];assert row["calibration"]==anchors
 assert row["image_sha256"]==image and row["pixels"]==[list(v) for v in p] and row["crs"] is None
 assert row["frame"]==("pixel-x/calibrated-y" if d=="chart" else "local-only")
 if val is None:assert row["status"]=="REVIEW" and row["values"] is None and isinstance(row["reason"],str) and row["reason"]
 else:
  assert row["status"]=="OBSERVED" and row["reason"] is None and len(row["values"])==3
  for a,b in zip(row["values"],val):
   assert len(a)==2 and all(math.isclose(x,y,abs_tol=1e-8,rel_tol=1e-8) for x,y in zip(a,b))
assert seen==set(expected)
print(json.dumps(dict(domain=d,cases=len(seen),observed=2,review=4,receipt=q["digest"],source=q["source_digest"],raster_sha256=image)))
