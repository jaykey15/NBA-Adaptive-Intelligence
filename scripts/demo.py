"""Replay a fixed fictional game in temporary storage and print its audit trail."""
import tempfile
from pathlib import Path
from unittest.mock import patch
from analytics import context, refresh, summarize
from records import Ledger, PROJECT, encode, read


def main():
    with tempfile.TemporaryDirectory(prefix="nba-synthetic-") as path:
        db = Ledger(path,synthetic=True)
        for kind,time in (("prediction","11:40"),("result","14:30"),("review","14:40"),
                          ("knowledge","14:50"),("candidate","14:50")):
            with patch("records.now",return_value=f"2024-01-01T{time}:00Z"):
                folder = db.put(kind,read(PROJECT/f"tests/fixtures/{kind}.json"))
                print(f"synthetic | {kind:10s} | {folder.relative_to(path)}")
        at = "2024-01-01T15:00:00Z"
        refresh(db)
        refresh(db,check=True)
        report = summarize(db,at)
        ctx = context(db,["BOS","WAS"],asof=at)
        print(encode({"synthetic":True,"metrics":report["metrics"],"errors":report["error_game_counts"],
                      "next_game_knowledge":ctx["knowledge"][0]["claim"],
                      "candidate":db.rows["candidate"]["SYN-R1"][0]["candidate_rule"]}).decode())


if __name__ == "__main__":
    main()
