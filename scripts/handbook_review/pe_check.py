from lib import *
for code,start,S,E,thr in [("000685","2022-06-13","2023-01-03","2026-12-23",70),("950125","2025-03-26","2025-04-08","2026-12-23",70),("950125","2024-07-16","2025-04-08","2026-12-23",70),("931160","2021-12-22","2022-01-04","2026-12-23",70)]:
    ix=Index(code,clean_csi=True); pct=ix.pct_series(start)
    a,b=ix.pos[S],ix.pos[E]
    hi=[pct[i] is not None and pct[i]>=thr for i in range(a,b+1)]
    flips=sum(1 for i in range(1,len(hi)) if hi[i]!=hi[i-1])
    # run lengths
    runs=[];cur=1
    for i in range(1,len(hi)):
        if hi[i]==hi[i-1]: cur+=1
        else: runs.append(cur);cur=1
    runs.append(cur)
    short=sum(1 for r in runs if r<=3)
    print(f"{code} pe-start {start}: high days {sum(hi)}/{len(hi)} ({sum(hi)/len(hi)*100:.0f}%), regime flips {flips}, runs<=3d {short}/{len(runs)}")
    jumps=[]
    for i in range(max(a,1),b+1):
        if ix.pe[i] and ix.pe[i-1]:
            dpe=ix.pe[i]/ix.pe[i-1]-1; dpx=ix.close[i]/ix.close[i-1]-1
            if abs(dpe-dpx)>0.05: jumps.append((ix.dates[i],round(ix.pe[i-1],1),round(ix.pe[i],1),f"{dpx*100:+.1f}%"))
    print("   PE jumps not explained by price (>5%):",len(jumps)); 
    for j in jumps: print("     ",j)
    yrs={}
    for i in range(a,b+1):
        if ix.pe[i]: yrs.setdefault(ix.dates[i][:4],[]).append(ix.pe[i])
    print("   PE range by year:", {y:(min(v),max(v)) for y,v in yrs.items()})
# first 30 days of semi percentile with 2025-03-26 start
ix=Index("950125",clean_csi=True); pct=ix.pct_series("2025-03-26")
a=ix.pos["2025-04-08"]
print("semi pct first 15 ETF days (obs count grows from ~9):",[round(pct[i]) for i in range(a,a+15)])
