"""Drain pending immutable inbox requests; expose outcomes without blocking unrelated games."""
import hashlib
import os
import re
import sys
from pathlib import Path

from analytics import refresh
from records import KEYS, Ledger, encode, read, require

ORDER = {name:i for i,name in enumerate(("prediction","result","review","knowledge","candidate","study","decision","quote","audit"))}


def run():
    name = os.environ.get("REQUEST_FILE")
    if name:
        require(re.fullmatch(r"[a-zA-Z0-9_-]+\.json",name),"Invalid request filename")
    files = [Path("inbox")/name] if name else sorted(Path("inbox").glob("*.json"))
    ledger = Ledger()
    jobs,errors = [],[]
    reports = ledger.root/"reports/imports"
    reports.mkdir(parents=True,exist_ok=True)
    for path in files:
        require(path.is_file() and not path.is_symlink(),"Invalid inbox file")
        target = reports/(path.stem+".json")
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        old = read(target) if target.is_file() else {}
        if old.get("digest")==digest:
            if old.get("status")=="success":continue
            if not name:
                from reliability import classify
                if classify(old.get("error"))!="retryable" or old.get("attempt_count",1)>=3:continue
        row = {"request":path.name,"digest":digest,"run_id":os.environ.get("GITHUB_RUN_ID"),"attempt_count":old.get("attempt_count",1)+1 if old.get("digest")==digest else 1}
        try:
            request = read(path)
            require(set(request)=={"kind","data"} and request["kind"] in KEYS,"Invalid request envelope")
            jobs.append((ORDER[request["kind"]],path.name,request,row,target))
        except (KeyError,ValueError,TypeError) as exc:
            row.update(status="failed",error=str(exc))
            target.write_bytes(encode(row))
            errors.append(path.name)
    for _,filename,request,row,target in sorted(jobs,key=lambda j:j[:2]):
        try:
            bundle = ledger.put(request["kind"],request["data"])
            row.update(status="success",bundle=bundle.relative_to(ledger.root).as_posix(),
                       receipt=read(bundle/"receipt.json"))
        except (ValueError,OSError,KeyError,TypeError) as exc:
            row.update(status="failed",error=str(exc))
            errors.append(filename)
        target.write_bytes(encode(row))
        print(filename,row["status"],row.get("error",""))
    refresh(ledger)
    return errors


if __name__=="__main__":
    sys.exit(1 if run() else 0)
