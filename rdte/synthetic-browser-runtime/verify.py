# Independent expected literal SVG runtime receipt verifier. stdin JSON: raw, digest, source, probe.
import hashlib,json,sys,re
d=json.load(sys.stdin);sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(d["raw"].encode())==d["digest"]
assert sha((d["probe"].rstrip()+"\n").encode())==d["source"]
o=json.loads(d["raw"])
assert o["html_sha256"]=="d82a6aaf8103357356cf4aa072b3765de642d7b78bf749db21e732dbeaf8d261"
expected={"model":{"id":"synthetic","x":25,"y":18,"w":40,"h":20,"label":"Test Größe"},"bbox":[25,18,40,20],"export_x":25,"export_text":"Test Größe","child_count":2,"negative_control":True,"saved_equal":True}
assert o["observed"]==expected
wins=[a for a in o["attempts"] if a.get("observed")==expected and a.get("launch_exit")==0]
assert len(wins)==1 and re.fullmatch(r"[a-f0-9]{64}",wins[0]["dom_sha256"]) and wins[0]["version"]
print(json.dumps({"scope":o["scope"],"browser_version":wins[0]["version"],"literal_model_and_svg":True,"negative_control":True,"receipt":d["digest"]},sort_keys=True))
