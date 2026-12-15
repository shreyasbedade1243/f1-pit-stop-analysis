import requests,time,json,sys
B="https://api.jolpi.ca/ergast/f1"
def get(u):
    for i in range(5):
        r=requests.get(u,timeout=30)
        if r.status_code==429: time.sleep(5);continue
        r.raise_for_status(); return r.json()["MRData"]
    raise SystemExit("rate limited")
yr=2024
races=get(f"{B}/{yr}.json?limit=100")["RaceTable"]["Races"]
out=[]
for rc in races:
    rnd=rc["round"]; laps=[];off=0
    while True:
        m=get(f"{B}/{yr}/{rnd}/laps.json?limit=100&offset={off}")
        L=m["RaceTable"]["Races"]
        if not L: break
        laps+=L[0]["Laps"]; off+=100
        if off>=int(m["total"]): break
        time.sleep(0.3)
    ps=get(f"{B}/{yr}/{rnd}/pitstops.json?limit=100")["RaceTable"]["Races"]
    out.append({"round":rnd,"name":rc["raceName"],"laps":laps,"pits":ps[0]["PitStops"] if ps else []})
    print(rnd,rc["raceName"],len(laps),file=sys.stderr)
json.dump(out,open(f"raw_{yr}.json","w"))
