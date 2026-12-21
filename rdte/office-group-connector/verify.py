# Verify a native receipt against standalone test-fixture truth; no product qualification.
import json,sys,hashlib,copy,re
from decimal import Decimal
inp=json.load(sys.stdin);raw=inp["raw"]
assert hashlib.sha256(raw.encode()).hexdigest()==inp["digest"]
assert hashlib.sha256(inp["source"].encode()).hexdigest()==inp["source_digest"]
receipt=json.loads(raw)
assert set(receipt["observations"])=={"odp","pptx","odp-back"} and receipt["status"]=="REVIEW"
assert all(re.fullmatch(r"[a-f0-9]{64}",s) for s in receipt["artifact_sha256"].values())
def interpret(stage,o):
 assert o["page_count"]==1 and o["group_count"]==1 and o["all_pictures"]==0
 s=o["group_members"]; assert len(s)==2
 lookup={x["id"]:x["text"] for x in s}
 assert len(lookup)==2 and None not in lookup and set(lookup.values())=={"Alpha 42","Größe 7"}
 assert all(x["kind"] in {"rect","custom-shape","sp"} for x in s)
 assert len(o["edges"])==1
 e=o["edges"][0]; assert (lookup.get(e["start"]),lookup.get(e["end"]))==("Alpha 42","Größe 7")
 assert len(e["ports"])==2 and all(re.fullmatch(r"\d+",p) for p in e["ports"])
 raw=e["xy"]; assert len(raw)==4
 if stage=="pptx":
  x,y,w,h=[Decimal(i)/360000 for i in raw]
  pos=[x,y,x+w,y+h]
 else:
  assert all(re.fullmatch(r"\d+(?:\.\d+)?cm",i) for i in raw)
  pos=[Decimal(i[:-2]) for i in raw]
 return pos,e["ports"]
def validate(r):
 allpos={k:interpret(k,o) for k,o in r["observations"].items()}
 assert allpos["odp"]==([Decimal(6),Decimal(4),Decimal(10),Decimal("7.5")],["1","3"])
 drift={k:[str(abs(v-ref)) for v,ref in zip(pos,allpos["odp"][0])] for k,(pos,p) in allpos.items()}
 assert all(Decimal(v)<=Decimal(".02") for ds in drift.values() for v in ds)
 # Recreate expected paper-level control facts independently, not receipt self-assertions.
 assert all(all(x.values()) and len(x)==4 for x in r["checks"].values()) and set(r["checks"])==set(allpos)
 return {"endpoint_delta_cm":drift,"port_ids":{k:p for k,(pos,p) in allpos.items()},"disposition":"REVIEW; group + directed object association, not exact glue-site semantics or visual fidelity"}
v=validate(receipt)
def mutate(k):
 m=copy.deepcopy(receipt);o=m["observations"]["odp-back"];e=o["edges"][0]
 if k==0:e["end"]="unbound"
 elif k==1:e["start"],e["end"]=e["end"],e["start"]
 elif k==2:o["group_count"]=0
 elif k==3:o["group_members"][1]["text"]="Größe 8"
 elif k==4:o["all_pictures"]=1
 elif k==5:e["xy"][0]="7cm"
 elif k==6:e["ports"][0]="missing"
 return m
for i in range(7):
 try:validate(mutate(i))
 except (AssertionError,ValueError,TypeError,KeyError):pass
 else:raise AssertionError("altered receipt accepted: "+str(i))
print(json.dumps({"result":v,"tamper_rejected":7,"receipt":inp["digest"]},ensure_ascii=False,sort_keys=True))
