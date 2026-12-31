from lib import *
c = Index("000852", clean_csi=True); e = Etf("512100", c, dividends={"2025-01-15": 0.037, "2026-01-19": 0.041})
def tri(name, mk, S, E, etf=None):
    out=[]
    for m in ("close","open","nclose"):
        r = simulate(c, etf, mk(), S, E, m, price_index=etf is None); out.append(f"{r['ret']*100:+8.1f}%/{r['mdd']*100:4.1f}%")
    t=r['trades']; inmkt=0
    print(f"{name:40s} close {out[0]} | nopen {out[1]} | nclose {out[2]} | n={len(t)}")
for S,E,lab in [("2005-02-01","2016-11-03","index pre-ETF OOS"),("2005-02-01","2010-12-31","index 2005-2010"),("2011-01-04","2016-11-03","index 2011-2016"),("2016-11-04","2026-12-25","index same period as ETF")]:
    print("==",lab,S,E)
    s0=c.pos[S]
    tri("D10/20/7+MA5 inout (handbook)", lambda: cross_ma(c,"D",(10,20,7),(5,),"inout",start_idx=s0), S,E)
    tri("D6/13/5+MA5 inout", lambda: cross_ma(c,"D",(6,13,5),(5,),"inout",start_idx=s0), S,E)
    tri("D12/26/9+MA5 inout", lambda: cross_ma(c,"D",(12,26,9),(5,),"inout",start_idx=s0), S,E)
    tri("D10/20/7 cross only", lambda: cross_ma(c,"D",(10,20,7),(),"none",start_idx=s0), S,E)
    tri("D12/26/9+MA20 exit", lambda: cross_ma(c,"D",(12,26,9),(20,),"exit",start_idx=s0), S,E)
    tri("W10/20/7+MA60 exit", lambda: cross_ma(c,"W",(10,20,7),(60,),"exit",start_idx=s0), S,E)
    r=simulate(c,None,lambda i:1,S,E,"close",price_index=True); print("   B&H", f"{r['ret']*100:+.1f}%/{r['mdd']*100:.1f}%")
# ETF stats
S,E="2016-11-04","2026-12-25"
r=simulate(c,e,cross_ma(c,"D",(10,20,7),(5,),"inout"),S,E,"open")
t=r['trades']; import statistics
held=sum((c.pos[x['sell']]-c.pos[x['buy']]) for x in t)
print("ETF open-model trades",len(t),"days held",held,"of",len(r['days']), f"{held/len(r['days'])*100:.1f}% in market")
wins=[x['ret'] for x in t if x['ret']>0]; los=[x['ret'] for x in t if x['ret']<=0]
print("avg win %.2f%% avg loss %.2f%% payoff %.2f  avg trade %.3f%%" % (statistics.mean(wins)*100, statistics.mean(los)*100, statistics.mean(wins)/abs(statistics.mean(los)), statistics.mean([x['ret'] for x in t])*100))
# yearly
eq=r['eq']; days=r['days']; last=1.0; yr=days[0][:4]
for i,d in enumerate(days):
    if d[:4]!=yr:
        print(yr, f"{(eq[i-1]/last-1)*100:+.1f}%", end="; "); last=eq[i-1]; yr=d[:4]
print(yr, f"{(eq[-1]/last-1)*100:+.1f}%")
# sorted trade returns: top contributions
tr=sorted(t,key=lambda x:-x['ret'])[:5]; print("top5", [(x['buy'],round(x['ret']*100,1)) for x in tr])
import math
tot=math.prod(1+x['ret'] for x in t); top3=math.prod(1+x['ret'] for x in tr[:3])
print("all trades compound %.1f%%, excluding top3 %.1f%%" % ((tot-1)*100,(tot/top3-1)*100))
