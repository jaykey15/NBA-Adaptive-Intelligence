"""Command-line interface. All production imports use the current clock."""
import argparse
import sys
from analytics import context, refresh, scorecard
from records import KEYS, POLICY, Ledger, encode, read, utc, now, require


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
    ctx.add_argument("--include-archived-cases",action="store_true",help="Explicit historical review lookup; does not reactivate expired knowledge")
    sc = commands.add_parser("score")
    sc.add_argument("prediction_id")
    for name in ("audit","status","trial"):
        cmd = commands.add_parser(name)
        cmd.add_argument("id")
    paper = commands.add_parser("paper")
    for arg in ("game","market","side","start"):
        paper.add_argument(arg)
    paper.add_argument("--end")
    paper.add_argument("--quantity",type=float,default=1)
    paper.add_argument("--delay",type=float,default=2)
    paper.add_argument("--max-wait",type=float,default=15)
    commands.add_parser("evaluate")
    report = commands.add_parser("render")
    report.add_argument("file")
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
        if args.command == "render":
            from research import narrative
            print(narrative(read(args.file)))
            return
        elif args.command == "evaluate":
            from evaluation import evaluate
            value = evaluate(ledger,now())
        elif args.command == "trial":
            from governance import compare
            value = compare(ledger,ledger.rows["study"][args.id][0],now())
        elif args.command == "audit":
            from research import quality_report
            value = quality_report(ledger.rows["prediction"][args.id][0])
        elif args.command == "status":
            import re
            require(re.fullmatch(r"[a-zA-Z0-9_-]+",args.id),"Expected inbox filename stem")
            target = ledger.root/"reports/imports"/(args.id+".json")
            value = read(target) if target.is_file() else {"status":"pending_or_unknown"}
        elif args.command == "paper":
            from market import simulate
            value = simulate(ledger,args.game,args.market,args.side,args.start,args.end,args.quantity,args.delay,args.max_wait)
        elif args.command == "show":
            value = ledger.rows[args.kind][args.id][0]
        elif args.command == "context":
            value = context(ledger,args.teams,args.players,args.topics,args.limit,args.as_of,args.include_archived_cases)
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
