import json,pandas as pd,numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
raw=json.load(open("raw_2024.json"))
def sec(t):
    p=t.split(":"); return float(p[0])*60+float(p[1]) if len(p)==2 else float(p[0])
rows=[];pits=[]
for r in raw:
    for L in r["laps"]:
        for t in L["Timings"]:
            rows.append((r["name"],t["driverId"],int(L["number"]),sec(t["time"])))
    for p in r["pits"]: pits.append((r["name"],p["driverId"],int(p["lap"])))
df=pd.DataFrame(rows,columns=["race","drv","lap","t"]).drop_duplicates(["race","drv","lap"])
WET=["Canadian Grand Prix","British Grand Prix","São Paulo Grand Prix"]  # mixed/wet conditions in 2024: drying track + weather tire swaps confound both metrics
df=df[~df.race.isin(WET)]
pt=pd.DataFrame(pits,columns=["race","drv","lap"])
print("laps:",len(df),"pitstops:",len(pt),"races:",df.race.nunique())
# per-lap pit flags
df=df.sort_values(["race","drv","lap"])
pin=set(map(tuple,pt[["race","drv","lap"]].values))
df["in"]=[ (a,b,c) in pin for a,b,c in df[["race","drv","lap"]].values]
df["out"]=[ (a,b,c-1) in pin for a,b,c in df[["race","drv","lap"]].values]
# race-wide slow laps (SC/VSC/red) : lap median across field > 1.07x race median of medians
lm=df.groupby(["race","lap"]).t.median().rename("lapmed").reset_index()
rm=lm.groupby("race").lapmed.median().rename("racemed")
lm=lm.join(rm,on="race"); lm["neutral"]=lm.lapmed>1.07*lm.racemed
df=df.merge(lm[["race","lap","neutral","racemed"]],on=["race","lap"])
df["clean"]=(~df["in"])&(~df.out)&(~df.neutral)&(df.lap>1)&(df.t<1.07*df.racemed)
# 1) pit loss
loss=[]
for (race,drv),g in df.groupby(["race","drv"]):
    g=g.set_index("lap")
    for pl in pt[(pt.race==race)&(pt.drv==drv)].lap:
        if pl not in g.index or pl+1 not in g.index: continue
        if g.loc[pl,"neutral"] or g.loc[pl+1,"neutral"]: continue
        ref=g[g.clean & g.index.to_series().between(pl-5,pl+6)].t
        if len(ref)<4: continue
        loss.append((race,drv,g.loc[pl,"t"]+g.loc[pl+1,"t"]-2*ref.median()))
L=pd.DataFrame(loss,columns=["race","drv","loss"])
L=L[L.loss.between(5,60)]
pl=L.groupby("race").loss.agg(["median","count"]); pl=pl[pl["count"]>=10].sort_values("median")
print(pl.round(1))
# 2) in-stint trend: stints split at pits, clean laps, fit slope
sl=[]
for (race,drv),g in df.groupby(["race","drv"]):
    stops=sorted(pt[(pt.race==race)&(pt.drv==drv)].lap)
    edges=[0]+stops+[999]
    for a,b in zip(edges,edges[1:]):
        s=g[(g.lap>a+1)&(g.lap<=b-1)&g.clean]
        if len(s)<10: continue
        m=np.polyfit(s.lap,s.t,1)[0]
        sl.append((race,drv,m,len(s)))
S=pd.DataFrame(sl,columns=["race","drv","slope","n"])
S=S[S.slope.abs()<0.5]
tr=S.groupby("race").slope.median().sort_values()
print((tr*1000).round(0))
print("overall median slope ms/lap:",round(S.slope.median()*1000,1),"stints",len(S))
pl.to_csv("pit_loss.csv"); tr.to_csv("stint_trend.csv"); df.to_csv("laps_2024.csv",index=False)
# plots
fig,ax=plt.subplots(figsize=(8,8))
ax.barh(pl.index.str.replace(" Grand Prix",""),pl["median"],color="#3a6ea5")
ax.set_xlabel("Median time lost to a pit stop (s)"); ax.set_title("2024 F1: pit stop cost by track (green-flag stops, dry races)")
plt.tight_layout(); plt.savefig("pit_loss.png",dpi=130)
fig,ax=plt.subplots(figsize=(8,8))
ax.barh(tr.index.str.replace(" Grand Prix",""),tr*1000,color=["#2a9d8f" if v<0 else "#e76f51" for v in tr])
ax.axvline(0,color="k",lw=.8); ax.set_xlabel("Median lap-time change per lap within a stint (ms/lap)")
ax.set_title("2024 F1: fuel burn vs tire wear\n(negative = car gets faster as fuel burns off)")
plt.tight_layout(); plt.savefig("stint_trend.png",dpi=130)
# example stint plot: VER Bahrain
g=df[(df.race=="Bahrain Grand Prix")&(df.drv=="max_verstappen")]
fig,ax=plt.subplots(figsize=(9,4.5))
ax.scatter(g[g.clean].lap,g[g.clean].t,s=12,label="clean laps")
ax.scatter(g[g["in"]|g.out].lap,g[g["in"]|g.out].t,s=20,c="r",label="in/out laps")
ax.set_xlabel("Lap");ax.set_ylabel("Lap time (s)");ax.set_title("Verstappen, 2024 Bahrain GP");ax.legend()
plt.tight_layout();plt.savefig("example_ver_bahrain.png",dpi=130)
