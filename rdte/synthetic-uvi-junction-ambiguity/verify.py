# Independent exact-fixture receipt validation, stdin JSON: raw, digest, script, script_sha.
import json,sys,hashlib
a=json.load(sys.stdin)
sha=lambda b:hashlib.sha256(b).hexdigest()
raw=a["raw"].encode();assert sha(raw)==a["digest"]
assert sha((a["script"].rstrip()+"\n").encode())==a["script_sha"]
r=json.loads(raw)
assert r["scope"]=="synthetic monochrome generic diagram; image-only explicit mark geometry, no connectivity inference" and r["schema"]==1
spec={
"cross-dot":("marked-cross",30,32,[1,1,1,1],[30,32],[8,8,8,8],True),
"tee-dot":("marked-tee",22,24,[0,1,1,1],[22,24],[8,8,8,8],True),
"offset-noisy-dot":("marked-noise",43,42,[1,1,1,1],[43,42],[8,8,8,8],True),
"cross":("cross",33,20,[1,1,1,1],[33,20],[0,0,0,0],False),
"tee":("tee",25,40,[0,1,1,1],[25,40],[0,0,0,0],False),
"gap":("gap",33,35,[1,1,1,1],[33,35],[0,0,0,0],False),
"separate":("separate",33,33,[0,0,0,0],[48,20],[0,0,0,0],False),
"diagonal":("diagonal",31,30,None,None,None,False),
"blank":("blank",32,32,None,None,None,False),
"thick":("thick",31,33,None,None,None,False),
"single":("single",34,34,None,None,None,False)}
def independent_raster(mode,cx,cy):
 def black(x,y):
  dx=x-cx;dy=y-cy
  if mode=="blank":return False
  if mode=="diagonal":return abs(dx)==abs(dy) and abs(dx)<=18
  if mode=="separate":return (y==20 and 10<=x<=30) or (x==48 and 28<=y<=55)
  if mode=="thick":return (abs(dx)<=19 and abs(dy)<=1) or (abs(dy)<=19 and abs(dx)<=1)
  if mode=="marked-noise" and (x,y) in ((3,3),(60,58),(8,55)):return True
  dot=mode.startswith("marked-") or mode=="single"
  return (dot and dx*dx+dy*dy<=16) or (dy==0 and abs(dx)<=18) or (mode!="single" and dx==0 and abs(dy)<=18 and ("tee" not in mode or dy>=0) and (mode!="gap" or abs(dy)>4))
 return b"P5\n65 65\n255\n"+bytes(0 if black(x,y) else 255 for y in range(65) for x in range(65))
seen=set()
for row in r["rows"]:
 i=row["id"];assert i not in seen;seen.add(i)
 mode,x,y,arms,center,dot,marked=spec[i]
 assert sha(independent_raster(mode,x,y))==row["image_sha256"]
 assert row["center"]==center and row["arms"]==arms and row["dot_pixels"]==dot
 assert row["semantic_connectivity"] is None
 assert row["status"]==("OBSERVED_MARK" if marked else "REVIEW")
 assert isinstance(row["reason"],str) and row["reason"]
assert seen==set(spec)
print(json.dumps(dict(cases=len(seen),observed_marks=sum(s[-1] for s in spec.values()),review=8,receipt=a["digest"],source=a["script_sha"])))
