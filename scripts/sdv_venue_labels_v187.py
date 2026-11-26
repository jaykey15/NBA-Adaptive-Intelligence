"""Evidence-bound neutral flag corrections and all-row home-market screen."""
from collections import Counter
from records import require
from sdv_venue_archive_v187 import norm

# Geographic city screen, not a claim that every venue yields the same home advantage.
MARKETS={
 "ATL":["Atlanta"],"BOS":["Boston"],"BKN":["Brooklyn"],"CHA":["Charlotte"],
 "CHI":["Chicago"],"CLE":["Cleveland"],"DAL":["Dallas"],"DEN":["Denver"],
 "DET":["Detroit"],"GSW":["San Francisco"],"HOU":["Houston"],"IND":["Indianapolis"],
 "LAC":["Los Angeles","Inglewood"],"LAL":["Los Angeles"],"MEM":["Memphis"],
 "MIA":["Miami"],"MIL":["Milwaukee"],"MIN":["Minneapolis"],"NOP":["New Orleans"],
 "NYK":["New York","New York City"],"OKC":["Oklahoma City"],"ORL":["Orlando"],
 "PHI":["Philadelphia"],"PHX":["Phoenix"],"POR":["Portland"],"SAC":["Sacramento"],
 "SAS":["San Antonio","Austin"],"TOR":["Toronto"],"UTA":["Salt Lake City"],
 "WAS":["Washington","Washington DC"]}
OVERRIDES={
 "0022200439":"https://www.nba.com/news/nba-unveils-2022-23-regular-season-schedule",
 "0022200678":"https://www.nba.com/news/nba-unveils-2022-23-regular-season-schedule",
 "0022300172":"https://pr.nba.com/atlanta-hawks-and-orlando-magic-to-play-in-regular-season-game-in-mexico-city-on-nov-9/",
 "0022300527":"https://pr.nba.com/paris-game-2024-nets-cavaliers/",
 "0022301229":"https://www.nba.com/news/2023-nba-in-season-tournament-tracker",
 "0022301230":"https://www.nba.com/news/2023-nba-in-season-tournament-tracker"}
CITIES={"mexicocity":{"mexicocity","mexicocitymexico","ciudaddemexico","mexico","cdmx"},"paris":{"paris"},"lasvegas":{"lasvegas"},
        "berlin":{"berlin"},"london":{"london"}}
def classify(venues,inventory,audit):
    expected={x["id"]:x for x in inventory["records"]}
    refs={x["id"]:x for x in audit["reference_receipts"]+audit["diagnostic_reference_receipts"]}
    source_neutral={k for k,v in venues.items() if v["neutral"]}
    corrected=[];unknown=[];profile=Counter()
    for k,v in sorted(venues.items()):
        city=norm(v["city"])
        if k in expected:
            x=expected[k];ref=refs.get(k,{})
            checks=(x["date"]==v["day"],set(x["teams"])=={v["home"],v["away"]},
                    city in CITIES.get(norm(x["venue"]),set()),
                    ref.get("status")=="dual_extraction_match",
                    ref.get("official_order")==[v["away"],v["home"]],
                    norm(v["arena"]) in norm(ref.get("venue_header","")))
            if not all(checks):
                unknown.append({"id":k,"reason":"Neutral evidence mismatch","checks":list(checks),"city":v["city"]});continue
            if not v["neutral"]:
                if k not in OVERRIDES:
                    unknown.append({"id":k,"reason":"Unapproved missing neutral flag"});continue
                corrected.append({"id":k,"original_flag":False,"research_flag":True,"city":v["city"],
                                  "official_announcement":OVERRIDES[k],"pdf_url":ref["source_url"],"pdf_sha256":ref["pdf_sha256"]})
                v["neutral"]=True
        elif v["neutral"] or city not in {norm(s) for s in MARKETS.get(v["home"],[])}:
            unknown.append({"id":k,"reason":"Unclassified venue/market","home":v["home"],"city":v["city"],"arena":v["arena"],"archive_flag":v["neutral"]})
        profile[v["home"],v["city"],v["arena"],v["neutral"]]+=1
    final={k for k,v in venues.items() if v["neutral"]}
    passed=(len(venues)==6150 and not unknown and final==set(expected) and set(OVERRIDES)=={x["id"] for x in corrected})
    return {"passed":passed,"venue_rows_screened":len(venues),"archive_neutral_count":len(source_neutral),
            "corrected_neutral_count":len(final),"label_overrides":corrected,"unclassified":unknown,
            "missing_expected":sorted(set(expected)-final),"additional_neutral":sorted(final-set(expected)),
            "arena_market_counts":[{"designated_home":k[0],"city":k[1],"arena":k[2],"neutral":k[3],"n":n} for k,n in sorted(profile.items())],
            "regional_home_policy":"San Antonio Austin home series is designated regional home, not international/league-event neutral; no claim that its home effect equals ordinary arena.",
            "regional_home_evidence":["https://www.nba.com/spurs/news/san-antonio-spurs-to-host-home-games-in-mexico-city-at-the-alamodome-and-in-austin","https://www.nba.com/news/spurs-victor-wembanyama-austin-community","https://pr.nba.com/2024-25-nba-regular-season-schedule/","https://www.nba.com/spurs/news/san-antonio-spurs-announce-2025-26-season-schedule"]}
