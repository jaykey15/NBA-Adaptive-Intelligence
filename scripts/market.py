"""Read-only historical paper simulation using timestamped top-of-book observations."""
from datetime import timedelta
from records import require, utc


def validate_quote(d,stamp):
    require(utc(d["observed_at_utc"])<=utc(stamp),"Future historical quote")
    if d["period"]:
        require(d["remaining_seconds"]<=(720 if d["period"]<=4 else 300),"Invalid period clock")
    for side in ("home","away"):
        book = d["prices"][side]
        if book["bid"] is not None and book["ask"] is not None:
            require(book["bid"]<=book["ask"],"Crossed book")


def simulate(ledger,game,market,side,start,end,quantity,delay=2,max_wait=15):
    require(side in ("home","away") and quantity>0 and delay>=0 and max_wait>=0,"Invalid order assumptions")
    begin = utc(start)
    finish = utc(end) if end else None
    require(not finish or finish>begin,"Exit must follow entry")
    quotes = sorted((utc(q["observed_at_utc"]),qid,q) for qid,(q,_) in ledger.rows["quote"].items()
                    if q["game_id"]==game and q["market_id"]==market and q["quote_type"]=="book")
    result = ledger.rows["result"].get(game)
    final = utc(result[0]["final_at_utc"]) if result else None
    def first_fill(when,action):
        due = when+timedelta(seconds=delay)
        for t,qid,q in quotes:
            if not due<=t<=due+timedelta(seconds=max_wait) or (final and t>=final):
                continue
            book = q["prices"][side]
            price,depth = book[action],book[action+"_size"]
            fee,slip = q["fee_per_contract"],q["slippage_per_contract"]
            if None in (price,depth,fee,slip) or depth<quantity:
                continue
            executable = price+(slip if action=="ask" else -slip)
            if 0<=executable<=1:
                return t,qid,executable,fee
        return None
    entry = first_fill(begin,"ask")
    if not entry:
        return {"status":"entry_unfilled","pnl":None}
    out = {"entry_quote":entry[1],"quantity":quantity,"currency":"contract payout units"}
    if finish:
        if finish<=entry[0]:
            return dict(out,status="exit_before_entry_fill",pnl=None)
        exit_fill = first_fill(finish,"bid")
        if not exit_fill:
            return dict(out,status="exit_unfilled_position_open",pnl=None)
        proceeds = exit_fill[2]-exit_fill[3]
        out["exit_quote"] = exit_fill[1]
    elif result:
        score = result[0]["final_score"]
        proceeds = float(score[side]>score["away" if side=="home" else "home"])
    else:
        return dict(out,status="awaiting_settlement",pnl=None)
    return dict(out,status="paper_closed",pnl=quantity*(proceeds-entry[2]-entry[3]))
