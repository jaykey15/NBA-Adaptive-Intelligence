"""Read-only submission preflight; production import remains authoritative."""
import argparse
import json
import sys
from pathlib import Path
from records import KEYS, Ledger, encode, common, now, require, read

def check(request, stamp=None):
    require(isinstance(request, dict) and set(request)=={"kind","data"} and request["kind"] in KEYS, "Invalid request envelope")
    common(request["kind"], request["data"], stamp or now(), False)

def existing_record(request, ledger):
    kind=request["kind"]
    key=request["data"][KEYS[kind]]
    old=ledger.rows[kind].get(key)
    if old is None:
        return "new"
    return "already_archived" if encode(old[0])==encode(request["data"]) else "conflict"

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", type=Path)
    args=parser.parse_args()
    failed=False
    for path in args.files:
        try:
            request=read(path)
            ledger=Ledger()
            ledger.load()
            state=existing_record(request,ledger)
            require(state!="conflict","Frozen ID conflict: existing formal record differs; reconcile before submission")
            if state=="already_archived":
                print(json.dumps({"file":str(path),"status":state,"action":"do not submit"}))
                continue
            check(request)
            row={"file":str(path),"status":"passed","scope":"common validation only; not a freeze or import receipt"}
        except (ValueError, KeyError, TypeError, OSError) as exc:
            failed=True
            error=str(exc)
            prefix="Missing source mapping for "
            row={"file":str(path),"status":"failed","error":error}
            if error.startswith(prefix):
                row["field_path"]="/data/"+error[len(prefix):]
                row["repair"]="Verify supporting sources and map their covers to the field; do not invent evidence."
        print(json.dumps(row,ensure_ascii=False))
    return int(failed)

if __name__=="__main__":
    sys.exit(main())
