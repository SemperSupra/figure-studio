# Independent toy page-link fixture receipt verifier. stdin JSON: raw, digest, source, probe.
import json,hashlib,sys
x=json.load(sys.stdin)
assert hashlib.sha256(x["raw"].encode()).hexdigest()==x["digest"]
assert hashlib.sha256((x["probe"].rstrip()+"\n").encode()).hexdigest()==x["source"]
obj=json.loads(x["raw"])
oracle={
"same":("MATCH",[],None),"reordered":("MATCH",[],None),"rename":("MATCH",[],None),
"swapped":("REVIEW",["p1","p2"],None),"edited":("REVIEW",["p2"],None),
"missing-link":("INVALID",None,"missing-or-shared-link"),"missing-target":("INVALID",None,"missing-target"),
"duplicate-page":("INVALID",None,"duplicate-page"),"duplicate-link":("INVALID",None,"duplicate-link"),
"orphan-link":("INVALID",None,"orphan-or-shared-target"),"orphan-part":("INVALID",None,"orphan-part"),
"duplicate-part":("INVALID",None,"duplicate-part"),"shared-target":("INVALID",None,"orphan-or-shared-target"),"bad-body":("INVALID",None,"body-shape")}
assert len(obj["rows"])==len(oracle)
assert set(r["id"] for r in obj["rows"])==set(oracle)
for r in obj["rows"]: assert (r["status"],r["changed"],r["reason"])==oracle[r["id"]],r
assert obj["base_sha256"]==obj["rows"][0]["package_sha256"]
assert len(set(r["package_sha256"] for r in obj["rows"]))==14
assert x["digest"]=="af09a4b499ddb7996ca73dc491d66c83476d57f5e04e15bc08783af3ae58a194"
print(json.dumps({"verified":14,"match":3,"review":2,"invalid":9,"receipt":x["digest"]}))
