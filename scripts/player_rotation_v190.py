"""Prior-only rotation prototype for V1.9.0; no roster/injury claims.
Input must be separately admitted player rows. No deployment or data downloads."""
from collections import defaultdict
from records import require

def allocate(weights,total=240.,cap=48.):
    require(len(weights)*cap>=total and all(v>=0 for v in weights.values()),"Insufficient eligible capacity or negative weight")
    active=set(weights);out={};remaining=total
    while active:
        s=sum(weights[p] for p in active)
        proposal={p:remaining*(weights[p]/s if s else 1/len(active)) for p in active}
        saturated={p for p in active if proposal[p]>cap}
        if not saturated:
            out.update(proposal);break
        for p in sorted(saturated):out[p]=cap;remaining-=cap;active.remove(p)
    require(abs(sum(out.values())-total)<1e-8 and all(0<=m<=cap+1e-8 for m in out.values()),"Minute allocation identity failed")
    return out

class PriorRotation:
    """Predictions use only earlier completed game days, not target participants."""
    def __init__(self):
        self.team_games=defaultdict(list);self.latest_team={};self.last_day=None
    def predict(self,team,day,season):
        require(self.last_day is None or self.last_day<day,"No same-day or future roster features")
        past=self.team_games[season,team][-10:]
        if len(past)<5:return None
        w=defaultdict(float);den=sum(.9**i for i in range(len(past)))
        for i,game in enumerate(reversed(past)):
            for p,m in game.items():
                if self.latest_team.get(p)==team:w[p]+=.9**i*m/den
        if len(w)<5:return None
        # A candidate is historically observed, not confirmed available.
        return allocate(dict(w))
    def update_day(self,day,fixtures):
        require(self.last_day is None or self.last_day<day,"Update days must be strictly increasing")
        observed={}
        for season,team,minutes in fixtures:
            require(all(m>=0 for m in minutes.values()),"Negative minutes")
            for p,m in minutes.items():
                if m>0:
                    require(p not in observed or observed[p]==team,"Player observed with two teams on same day")
                    observed[p]=team
        for season,team,minutes in fixtures:
            self.team_games[season,team].append(dict(minutes))
        self.latest_team.update(observed);self.last_day=day

def rotation_error(expected,observed):
    """Compare inferred regulation-equivalent minutes to actual only after prediction."""
    keys=expected.keys()|observed.keys()
    return {"absolute_minute_error":sum(abs(expected.get(p,0)-observed.get(p,0)) for p in keys),
            "unseen_actual_minutes":sum(m for p,m in observed.items() if p not in expected),
            "expected_minutes_for_nonparticipants":sum(m for p,m in expected.items() if observed.get(p,0)==0)}
