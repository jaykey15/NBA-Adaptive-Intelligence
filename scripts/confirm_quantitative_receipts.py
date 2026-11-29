"""Confirm exact remotely published quantitative forecasts at actual readback time."""
from pathlib import Path
from datetime import datetime,timezone
from records import read,utc
from quantitative import remote_seen,save,digest

def main():
    root=Path(__file__).resolve().parents[1]
    for path in sorted((root/"warehouse/quant_forecasts").glob("*/*.json")):
        d=read(path)
        rp=root/"warehouse/quant_receipts"/path.parent.name/path.name
        if rp.exists() or not remote_seen(root,path):continue
        at=datetime.now(timezone.utc).isoformat().replace("+00:00","Z")
        sha=digest(path.read_bytes())
        if sha!=path.stem or not utc(d["created_at_utc"])<=utc(at)<utc(d["scheduled_tipoff_utc"]):continue
        save(rp,{"forecast_sha256":sha,"remote_readback_at_utc":at,"source_path":path.relative_to(root).as_posix()},True)

if __name__=="__main__":main()
