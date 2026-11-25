"""V1.8.6.9: strict dual-extractor official FINAL BOX comparison.
Only bounded approved files and frozen reference set; no raw stats persisted.
"""
import hashlib, io, re
from datetime import date
from records import require, now
from sdv_advanced_audit_v1868 import get_pdf

NICKS=dict(zip("ATL BOS BKN CHA CHI CLE DAL DEN DET GSW HOU IND LAC LAL MEM MIA MIL MIN NOP NYK OKC ORL PHI PHX POR SAC SAS TOR UTA WAS".split(),
"hawks celtics nets hornets bulls cavaliers mavericks nuggets pistons warriors rockets pacers clippers lakers grizzlies heat bucks timberwolves pelicans knicks thunder magic 76ers suns trail_blasers kings spurs raptors jazz wizards".split()))
NICKS["POR"]="trail blazers"

def normalize(s):
    return re.sub(r"\s+"," ",s).strip().lower()

def parse(txt, day, expected_teams, require_period=True):
    require("FINAL BOX" in normalize(txt).upper() and "OFFICIAL SCORER" in normalize(txt).upper(),"Not official final box")
    d=date.fromisoformat(day)
    # NBA date and header venue, no dependence on source numeric values.
    m=re.search(r"\b"+d.strftime("%B")+r"\s+0?"+str(d.day)+r",?\s+"+str(d.year)+r"\b([^\n]*)",txt,re.I)
    require(m is not None,"Exact date missing")
    venue=m.group(1).strip()
    # Independent of optional HOME/VISITOR labels. Match actual team heading near record.
    headings=list(re.finditer(r"(?im)^([^\n]*?)\s*\(\d+\s*-\s*\d+\)\s*$",txt))
    teams=[]
    for h in headings:
        name=normalize(h.group(1))
        found=[t for t in expected_teams if re.search(r"\b"+re.escape(NICKS[t])+r"$",name)]
        if found: teams.append((found[0],h.end()))
    require(len(teams)==2 and len({t for t,_ in teams})==2,"Two team headings not found")
    rows=list(re.finditer(r"(?m)^\s*(\d{3}):00[ \t]+((?:-?\d+[ \t]+){15}-?\d+)[ \t]*$",txt))
    require(len(rows)==2,"Expected exactly two team total lines")
    require(teams[0][1]<rows[0].start()<teams[1][1]<rows[1].start(),"Team block order mismatch")
    out={}
    for i,(t,_) in enumerate(teams):
        row=rows[i];n=list(map(int,row.group(2).split()))
        require(len(n)==16,"Unexpected numeric columns")
        end=teams[i+1][1] if i==0 else len(txt)
        section=txt[row.end():end]
        tos=re.findall(r"\bTOT\s+TO\s*:\s*(\d+)",section,re.I)
        require(len(tos)==1,"Total turnovers missing or ambiguous")
        b=dict(zip(("fgm","fga","fg3m","fg3a","ftm","fta","orb","drb"),n[:8]))
        b.update(tov=int(tos[0]),pts=n[-1],min=int(row.group(1)))
        require(b["pts"]==2*b["fgm"]+b["fg3m"]+b["ftm"],"Official score arithmetic mismatch")
        require(n[8]==b["orb"]+b["drb"],"Official rebound arithmetic mismatch")
        require(b["tov"]>=n[12],"Total turnovers smaller than player total")
        out[t]=b
    tail=txt[rows[1].end():]
    base={"teams":out,"team_order":[x[0] for x in teams],"venue_header":venue}
    if not require_period:return base
    # The header can be split across columns. Two unique named score rows with
    # independently matching sums and final totals establish the period count.
    # The FINAL header is not used as a positional delimiter.
    counts=[]
    for t,b in out.items():
        nick=re.escape(NICKS[t])
        # Common shortened score-table label, including Blazers instead of Trail Blazers.
        if t=="POR":nick=r"(?:Trail\s+)?Blazers"
        hits=re.findall(r"(?im)^\s*"+nick+r"[ \t]+((?:\d+[ \t]+){4,10}\d+)(?:[ \t]*$|[ \t]+(?=[A-Za-z]))",tail)
        require(len(hits)==1,"Ambiguous period score row for "+t)
        nums=list(map(int,hits[0].split()))
        require(sum(nums[:-1])==nums[-1]==b["pts"],"Period final sum mismatch")
        ot=len(nums)-5
        require(0<=ot<=6 and b["min"]==240+25*ot,"Official periods vs minutes mismatch")
        counts.append(ot)
    require(counts[0]==counts[1],"Period length mismatch")
    return dict(base,overtime=counts[0])

def fitz_layout(page):
    # Independent coordinate-based word grouping, rather than pypdf layout engine.
    words=sorted(page.get_text("words"),key=lambda w:(w[1],w[0]))
    groups=[]
    for w in words:
        if not groups or abs(w[1]-groups[-1][0])>2.5: groups.append((w[1],[w]))
        else:groups[-1][1].append(w)
    return "\n".join(" ".join(w[4] for w in sorted(items,key=lambda v:v[0])) for _,items in groups)

def dual(raw,day,teams):
    from pypdf import PdfReader
    import fitz
    a=PdfReader(io.BytesIO(raw)); b=fitz.open(stream=raw,filetype="pdf")
    failures=[]
    for i in range(min(len(a.pages),len(b),3)):
        try:
            texts={"pypdf":a.pages[i].extract_text(extraction_mode="layout"),
                   "pymupdf":fitz_layout(b[i])}
            boxes={k:parse(t,day,teams,require_period=False) for k,t in texts.items()}
            x,y=boxes["pypdf"],boxes["pymupdf"]
            require(all(x[k]==y[k] for k in ("teams","team_order")),"Independent box extractors disagree")
            periods={};period_errors={}
            for k,t in texts.items():
                try:periods[k]=parse(t,day,teams)["overtime"]
                except Exception as e:period_errors[k]=str(e)[:120]
            require(periods,"No independently verified score rows: "+str(period_errors))
            require(len(set(periods.values()))==1,"Period extractors disagree")
            return dict(y,overtime=next(iter(periods.values())),period_extractors=sorted(periods),
                        period_extraction_errors=period_errors),i+1
        except Exception as e:failures.append(str(e)[:250])
    raise ValueError("; ".join(failures))

def approx(b):return b["fga"]+.44*b["fta"]-b["orb"]+b["tov"]

def compare(g, diagnostic=False):
    d=g["day"].replace("-","")
    pair=[(g["away"],g["home"])]
    if g["source_orientation"]=="unresolved":pair.append(tuple(reversed(pair[0])))
    out={"id":g["id"],"status":"reference_unavailable","attempts":[]}
    for away,home in pair:
        for suffix in ("","_book"):
            url=f"https://statsdmz.nba.com/pdfs/{d}/{d}_{away}{home}{suffix}.pdf"
            try:
                raw=get_pdf(url)
                ref,page=dual(raw,g["day"],{g["away"],g["home"]})
                require(ref["team_order"]==[away,home],"PDF headings differ from URL team order")
                diff=[]
                for side in ("home","away"):
                    t=g[side]; b=ref["teams"][t]
                    for k,v in g[side+"_box"].items():
                        if b[k]!=v:diff.append(t+"."+k)
                    if b["min"]!=g["duration_minutes"]*5:diff.append(t+".min")
                if ref["overtime"]*5+48!=g["duration_minutes"]:diff.append("overtime")
                out.update(status="dual_extraction_match" if not diff else "mismatch",
                           source_url=url,pdf_sha256=hashlib.sha256(raw).hexdigest(),retrieved_at_utc=now(),
                           page=page,fields_checked=22,fields_matched=22-sum(x!="overtime" for x in diff),
                           mismatched_fields=diff,official_order=ref["team_order"],venue_header=ref["venue_header"],
                           period_check="both named period rows summed to final points; team counts checked by both extractors",
                           period_extractors=ref["period_extractors"],period_extraction_errors=ref["period_extraction_errors"],
                           overtime_periods=ref["overtime"])
                if diagnostic:
                    out["official_possession_gap"]=round(abs(approx(ref["teams"][away])-approx(ref["teams"][home])),4)
                    out["source_possession_gap"]=round(abs(approx(g["home_box"])-approx(g["away_box"])),4)
                    out["gap_above_12_in_official_reference"]=out["official_possession_gap"]>12
                return out
            except Exception as e:out["attempts"].append({"url":url,"error":type(e).__name__,"detail":str(e)[:240]})
    return out
