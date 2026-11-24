"""Import immutable inbox requests on the default branch, using the runner clock."""
import os
import re
import subprocess
from pathlib import Path
from analytics import refresh
from records import KEYS, Ledger, read, require


def run():
    name = os.environ.get("REQUEST_FILE")
    event = read(os.environ["GITHUB_EVENT_PATH"])
    if name:
        files = ["inbox/"+name]
    else:
        before = event["before"]
        if not before.strip("0"):
            # First push can include many seed files; process only inbox JSON.
            files = subprocess.check_output(["git","ls-tree","-r","--name-only",event["after"],"inbox/"]).decode().splitlines()
        else:
            files = subprocess.check_output(["git","diff","--diff-filter=AM","--name-only",before,event["after"],"--","inbox/"]).decode().splitlines()
        files = [f for f in files if f.endswith(".json")]
    ledger = Ledger()
    for file in sorted(files):
        require(re.fullmatch(r"inbox/[a-zA-Z0-9_-]+\.json",file), "Expected inbox/<name>.json")
        path = Path(file)
        require(path.is_file() and not path.is_symlink(), "Missing request file")
        request = read(path)
        require(set(request)=={"kind","data"} and request["kind"] in KEYS,"Invalid request envelope")
        print(ledger.put(request["kind"],request["data"]))
    refresh(ledger)


if __name__ == "__main__":
    run()
