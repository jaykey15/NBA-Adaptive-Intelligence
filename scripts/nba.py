"""Command-line interface. All production imports use the current clock."""
import argparse
import sys
from analytics import context, refresh, scorecard
from records import KEYS, POLICY, Ledger, encode, read, utc


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command",required=True)
    imp = commands.add_parser("import")
    imp.add_argument("kind",choices=KEYS)
    imp.add_argument("file")
    show = commands.add_parser("show")
    show.add_argument("kind",choices=KEYS)
    show.add_argument("id")
    ctx = commands.add_parser("context")
    ctx.add_argument("teams",nargs=2,choices=POLICY["teams"])
    ctx.add_argument("--players",nargs="*",default=[])
    ctx.add_argument("--topics",nargs="*",default=[])
    ctx.add_argument("--limit",type=int,default=5)
    ctx.add_argument("--as-of")
    sc = commands.add_parser("score")
    sc.add_argument("prediction_id")
    for name in ("check","refresh"):
        commands.add_parser(name)
    args = parser.parse_args()
    ledger = Ledger()
    if args.command == "import":
        print(ledger.put(args.kind,read(args.file)))
        refresh(ledger)
    elif args.command in ("check","refresh"):
        refresh(ledger,check=args.command=="check")
        print("OK")
    else:
        ledger.load()
        if args.command == "show":
            value = ledger.rows[args.kind][args.id][0]
        elif args.command == "context":
            value = context(ledger,args.teams,args.players,args.topics,args.limit,args.as_of)
        else:
            p = ledger.rows["prediction"][args.prediction_id][0]
            r = ledger.rows["result"][p["game_id"]][0]
            value = scorecard(p,r)
            value["eligible_pregame"] = utc(ledger.rows["prediction"][args.prediction_id][1]) < utc(r["actual_tipoff_utc"])
        print(encode(value).decode(),end="")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError) as exc:
        print(f"ERROR: {exc}",file=sys.stderr)
        sys.exit(2)
