"""Fixed synthetic QA on a preprovisioned Node 24 Linux runner. No upload."""
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from zipfile import ZipFile

PIN = "ac208687267236f75400be582e6d3e752dce70a327a0434e4d7aa070af9b63e3"
BROWSER = "eee6647fcd39aee31cbc3e343fc9bf36193baf72d7d984bd6cbf4d131711fcf9"
def run(payload, target, verify_only=False):
    with payload.open("rb") as stream:
        raw = stream.read(65537)
    if hashlib.sha256(raw).hexdigest() != PIN:
        raise ValueError("Wrong synthetic archive")
    if target.exists():
        raise ValueError("Use a new receipt directory")
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        with ZipFile(io.BytesIO(raw)) as archive:
            archive.extractall(work)
        def node(*args):
            return subprocess.check_output(["node", *args], cwd=work, text=True, timeout=100, env=env)
        env = {k:os.environ[k] for k in ("PATH","HOME","NODE_PATH","PLAYWRIGHT_BROWSERS_PATH","LANG") if k in os.environ}
        info = json.loads(node("-p", """JSON.stringify([process.versions.node,
          require('playwright/package.json').version,require('playwright-core/package.json').version,
          require('playwright').chromium.executablePath()])"""))
        with Path(info.pop()).resolve().open("rb") as binary:
            if info[0].split('.')[0]!='24' or info[1:]!=['1.66.0','1.66.0'] or hashlib.file_digest(binary,'sha256').hexdigest()!=BROWSER:
                raise ValueError("Wrong runtime")
            env["CHROME_EXECUTABLE"] = binary.name
        node("--check","poam-visual.cjs")
        if verify_only:
            print("Inputs and runtime verified. No render attempted.")
            return
        rows = [json.loads(x) for x in node("poam-visual.cjs").splitlines()]
        expected = [(n,w,c) for n,c in [('brief',17),('dense',73)] for w in (1600,955,390)]
        if len(rows)!=6:
            raise ValueError("Expected six rows")
        files = []
        for row,(name,width,count) in zip(rows,expected):
            if (row['name'],row['width'],row['labels'],row['outside'])!=(name,width,count,0):
                raise ValueError("Bad measurements")
            path = work/f"{name}-{width}.png"
            data = path.read_bytes()
            if data[:8]!=b'\x89PNG\r\n\x1a\n' or int.from_bytes(data[16:20],'big')!=width:
                raise ValueError("Bad PNG")
            row['sha256'] = hashlib.sha256(data).hexdigest()
            files.append(path)
        target.mkdir()
        for path in files:
            shutil.copyfile(path,target/path.name)
        (target/'receipt.json').write_text(json.dumps(dict(payload=PIN,versions=info,browser=BROWSER,
            controls='passed',measurements=rows,visual_review='pending'),indent=2),encoding='utf-8')

if __name__ == '__main__':
    if len(sys.argv)!=3 and not (len(sys.argv)==4 and sys.argv[3]=='--verify-only'):
        raise SystemExit("Expected archive and new output directory [--verify-only]")
    run(Path(sys.argv[1]), Path(sys.argv[2]), len(sys.argv)==4)
