# Independent literal oracle for self-authored static transport probe.
# stdin JSON: {raw,receipt_sha256,probe,source_sha256}; exit nonzero on mismatch.
import hashlib,json,sys,copy
def sha(x):return hashlib.sha256(x.encode()).hexdigest()
expected_src="d2e675a1863f9874ed3fff8f97aa77f75eb50aaa8f5521754c654d7cf82c1bd9"
expected_off="dc344d3b362405491f53faa0d303c49940bcd2c27cf94b5ab72152e95024d2c2"
def check(d):
    assert sha(d["raw"])==d["receipt_sha256"]
    assert sha(d["probe"].rstrip()+"\n")==d["source_sha256"]
    o=json.loads(d["raw"])
    assert o["scope"]=="loopback static toy HTTP/browser/offline reopen, not production hosted or authentication"
    assert o["source_sha256"]==o["delivered_sha256"]==o["after_sha256"]==expected_src
    assert o["offline_sha256"]==expected_off
    assert o["version"]=={"revision":"fixture-1","sha256":expected_src}
    assert o["headers"]==["private, no-store"]*3 and o["status"]==[200]*3
    assert o["browser"].startswith("Google Chrome ")
    expected={"model":{"id":"obj-17","x":15,"label":"Größe กข"},"renderedX":15}
    assert o["live"]==dict(expected,mode="hosted") and o["offline"]==dict(expected,mode="offline")
    assert o["control"]=={"exact":True,"wrong_revision":False,"wrong_bytes":False}
    assert o["hosted_requests"]>=3 and o["version_requests"]==1 and o["server_stopped_before_reopen"] is True
d=json.load(sys.stdin);check(d)
controls=[("after_sha256","0"*64),("offline_sha256","1"*64),("version",{"revision":"stale","sha256":expected_src}),("headers",["public"]*3),("status",[200,404,200]),("offline",{}),("control",{"exact":True,"wrong_revision":True,"wrong_bytes":False}),("server_stopped_before_reopen",False)]
for k,v in controls:
    m=copy.deepcopy(d);o=json.loads(m["raw"]);o[k]=v;m["raw"]=json.dumps(o,ensure_ascii=False,sort_keys=True,separators=(",",":"));m["receipt_sha256"]=sha(m["raw"])
    try:check(m)
    except AssertionError:continue
    raise AssertionError("altered receipt accepted: "+k)
print(json.dumps({"literal_oracle":"PASS","negative_controls":len(controls),"scope":"toy HTTP/browser only"}))
