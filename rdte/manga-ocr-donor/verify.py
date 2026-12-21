"""Independent receipt integrity and literal-oracle scorer. Inputs are exact native log bytes."""
import copy
import hashlib
import json
import math
import pathlib
import re
import sys
import unicodedata

EXPECTED_SCRIPT="1312c3069fe7245b35c0703ec9167e270266b732829babae42a1ebdb457935dc"
EXPECTED_MODEL_REV="aa6573bd10b0d446cbf622e29c3e084914df9741"
EXPECTED_BIN="c63e0bb5b3ff798c5991de18a8e0956c7ee6d1563aca6729029815eda6f5c2eb"
ORACLE={
    "horizontal":("入力信号",[270,74]),
    "vertical":("確認作業",[76,220]),
    "multiline":("開始点終了点",[280,125]),
    "bubble":("図の説明",[270,104]),
    "blank":("",[220,100]),
    "line_only":("",[220,100]),
}
def compact(s): return "".join(unicodedata.normalize("NFKC",s).split())
def distance(a,b):
    # Independent edit distance: column-wise prefix DP.
    col=list(range(len(b)+1))
    for i,c in enumerate(a,1):
        next_col=[i]
        for j,d in enumerate(b,1):
            next_col.append(min(next_col[-1]+1,col[j]+1,col[j-1]+int(c!=d)))
        col=next_col
    return col[-1]
def sha(s): return hashlib.sha256(s).hexdigest()
def digest(s): assert isinstance(s,str) and re.fullmatch(r"[a-f0-9]{64}",s), s
def valid_time(x): assert isinstance(x,(float,int)) and not isinstance(x,bool) and math.isfinite(x) and x>=0,x
def canonical(x): return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()
def verify(raw,claimed):
    assert sha(raw)==claimed,"receipt hash mismatch"
    x=json.loads(raw)
    assert canonical(x)==raw,"receipt is not canonical"
    assert x["schema"]=="manga-ocr-cpu-v1"
    assert x["script_sha256"]==EXPECTED_SCRIPT
    assert x["model_revision"]==EXPECTED_MODEL_REV
    assert x["model_files"]["pytorch_model.bin"]==EXPECTED_BIN
    assert set(x["model_files"])=={"config.json","preprocessor_config.json","pytorch_model.bin","special_tokens_map.json","tokenizer_config.json","vocab.txt"}
    for d in x["model_files"].values(): digest(d)
    digest(x["font_sha256"])
    assert x["font_name"][0]=="Noto Sans CJK JP"
    assert x["torch"]=="2.8.0+cpu"
    assert x["dependencies"]=={"transformers":"4.57.1","huggingface-hub":"0.35.3","pillow":"11.3.0","jaconv":"0.4.0","fugashi":"1.5.1","unidic-lite":"1.0.8"}
    assert x["parameters"]>1000000 and x["peak_rss_kib"]>0
    valid_time(x["load_seconds"])
    assert [r["name"] for r in x["rows"]]==list(ORACLE)
    result=[]
    for r in x["rows"]:
        expect,size=ORACLE[r["name"]]
        assert r["size"]==size
        digest(r["input_sha256"])
        assert 0<r["tokens"]<=300
        assert type(r["tesseract_exit"]) is int
        valid_time(r["donor_s"]);valid_time(r["tesseract_s"])
        assert all(isinstance(r[k],str) and len(r[k])<1000 for k in ("raw","donor","tesseract"))
        out={"name":r["name"],"oracle":expect,"donor":r["donor"],"raw":r["raw"],"tesseract":r["tesseract"],
             "donor_literal_exact":r["donor"]==expect,"donor_normalized_exact":compact(r["donor"])==expect,
             "donor_edit_distance":distance(compact(r["donor"]),expect),
             "donor_s":r["donor_s"],"tesseract_s":r["tesseract_s"],"tesseract_exit":r["tesseract_exit"]}
        if r["tesseract_exit"]==0:
            out["tesseract_normalized_exact"]=compact(r["tesseract"])==expect
            out["tesseract_edit_distance"]=distance(compact(r["tesseract"]),expect)
        result.append(out)
    assert len(set(r["input_sha256"] for r in x["rows"]))==6
    pos=result[:4]; neg=result[4:]
    chars=sum(len(r["oracle"]) for r in pos)
    return {"rows":result,"donor_literal_exact_text_crops":sum(r["donor_literal_exact"] for r in pos),
        "donor_normalized_exact_text_crops":sum(r["donor_normalized_exact"] for r in pos),
        "donor_char_error_rate":sum(r["donor_edit_distance"] for r in pos)/chars,
        "oracle_positive_chars":chars,
        "donor_nonempty_negative_controls":sum(bool(compact(r["donor"])) for r in neg),
        "tesseract_normalized_exact_text_crops":sum(r.get("tesseract_normalized_exact",False) for r in pos),
        "tesseract_char_error_rate":sum(r["tesseract_edit_distance"] for r in pos)/chars if all(r["tesseract_exit"]==0 for r in pos) else None,
        "tesseract_nonempty_negative_controls":sum(bool(compact(r["tesseract"])) for r in neg),
        "load_seconds":x["load_seconds"],"peak_rss_kib":x["peak_rss_kib"],"parameters":x["parameters"],
        "receipt_sha256":claimed,"classification":"REVIEW; authored JP crop-only, no native or real multilingual figure claim"}
def load_log(p):
    data=pathlib.Path(p).read_text()
    raw=[s.split("MNG_RECEIPT ",1)[1].encode() for s in data.splitlines() if re.search(r"MNG_RECEIPT \{",s)]
    dig=[s.split("MNG_RECEIPT_SHA256 ",1)[1].strip() for s in data.splitlines() if re.search(r"MNG_RECEIPT_SHA256 [a-f0-9]{64}$",s)]
    assert len(raw)==len(dig)==1,(len(raw),len(dig))
    return raw[0],dig[0]
def controls(raw,claimed):
    x=json.loads(raw)
    tests=[]
    for name,change in [
        ("wrong_model",lambda x:x.update(model_revision="bad")),
        ("wrong_weight",lambda x:x["model_files"].update({"pytorch_model.bin":"0"*64})),
        ("wrong_script",lambda x:x.update(script_sha256="0"*64)),
        ("missing_row",lambda x:x["rows"].pop()),
        ("duplicate_row",lambda x:x["rows"].__setitem__(1,x["rows"][0])),
        ("bad_tokens",lambda x:x["rows"][0].update(tokens=0)),
        ("bad_size",lambda x:x["rows"][1].update(size=[1,1])),
        ("bad_time",lambda x:x["rows"][2].update(donor_s=-1)),
        ("wrong_runtime",lambda x:x.update(torch="2.5.0")),
    ]:
        alt=copy.deepcopy(x);change(alt);b=canonical(alt)
        try: verify(b,sha(b))
        except (ValueError,TypeError,KeyError,AssertionError): tests.append(name)
        else: raise AssertionError("incorrectly accepted:"+name)
    try: verify(raw,"0"*64)
    except AssertionError: tests.append("wrong_receipt_digest")
    else: raise AssertionError("incorrectly accepted digest")
    assert distance("","")==0 and distance("ab","ba")==2 and distance("確認","作業")==2 and distance("開始","開")==1
    return tests
if __name__=="__main__":
    raw,claimed=load_log(sys.argv[1])
    score=verify(raw,claimed)
    score["rejected_controls"]=controls(raw,claimed)
    print(json.dumps(score,ensure_ascii=False,indent=2,sort_keys=True))
