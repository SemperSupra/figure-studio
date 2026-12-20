# Independent exact-fixture receipt validation, stdin JSON: raw, digest, script, script_sha, local_raw.
import json,sys,hashlib,xml.dom.minidom as dom
a=json.load(sys.stdin)
sha=lambda b:hashlib.sha256(b).hexdigest()
raw=a["raw"].encode();assert sha(raw)==a["digest"]
assert sha((a["script"].rstrip()+"\n").encode())==a["script_sha"]
r=json.loads(raw)
assert r["scope"]=="native synthetic MathML subset structural roundtrip; no OCR or equation solving" and r["schema"]==1
expected={
"fraction":["math",["mfrac",["mi","a"],["mi","b"]]],
"superscript":["math",["msup",["mi","x"],["mn","2"]]],
"subscript":["math",["msub",["mi","x"],["mn","2"]]],
"root":["math",["mroot",["mi","z"],["mn","3"]]],
"signed":["math",["mrow",["mo","−"],["mn","0.50"],["mo","+"],["mi","π"]]],
"literal":["math",["mrow",["mtext"," Größe "],["mo","="],["mtext","พื้นที่ 42"]]]}
neg={"unsupported","bad-arity","foreign","mixed","attrs","malformed","dtd","empty-token"}
sources={x["id"]:x["source"] for x in json.loads(a["local_raw"])["rows"]}
def dom_tree(e):
 assert e.namespaceURI=="http://www.w3.org/1998/Math/MathML"
 tag=e.localName
 children=[c for c in e.childNodes if c.nodeType==c.ELEMENT_NODE]
 if children:
  assert not "".join(c.data for c in e.childNodes if c.nodeType==c.TEXT_NODE).strip()
  return [tag,*map(dom_tree,children)]
 return [tag,"".join(c.data for c in e.childNodes if c.nodeType==c.TEXT_NODE)]
seen=set()
for row in r["rows"]:
 i=row["id"];assert i not in seen;seen.add(i)
 assert row["source"]==sources[i]
 if i in expected:
  assert row["tree"]==expected[i] and row["status"]=="OBSERVED"
  assert sha(row["rendered"].encode())==row["rendered_sha"]
  assert dom_tree(dom.parseString(row["rendered"]).documentElement)==expected[i]
 else:
  assert i in neg and row["status"]=="REVIEW" and row["tree"] is None and isinstance(row["reason"],str) and row["reason"] and "rendered" not in row
assert seen==set(expected)|neg
print(json.dumps(dict(cases=len(seen),observed=len(expected),review=len(neg),receipt=a["digest"],source=a["script_sha"])))
