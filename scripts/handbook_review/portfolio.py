from doc_trades import *
import math, random, statistics
def stats(eq):
    peak=0;mdd=0
    for v in eq:
        peak=max(peak,v); mdd=max(mdd,1-v/peak)
    return eq[-1]-1, mdd
def run_pos(etf, days, posv, fee=FEE, delay=0, use_open=False):
    """posv[t]=target after close of day t. delay=0: fill at close t. delay=1 & use_open: next open; delay=1: next close."""
    cash=1.0; sh=0.0; eq=[]
    for n,d in enumerate(days):
        j=n-delay
        tgt = posv[j] if j>=0 else 0
        prev = posv[j-1] if j>=1 else 0
        px = etf.open[etf.pos[d]] if use_open else etf.close[etf.pos[d]]
        if tgt!=prev:
            if tgt==1 and sh==0: sh=cash/(px*(1+fee)); cash=0
            elif tgt==0 and sh>0: cash=sh*px*(1-fee); sh=0
        eq.append(cash+sh*etf.close[etf.pos[d]])
    return eq

SPAN={"半设588170":("2025-04-08","2026-12-23"),"芯片588200":("2023-01-03","2026-12-23"),"通信515880":("2022-01-04","2026-12-23"),"机器人159530":("2024-01-18","2026-12-23")}
series={}
print("== doc-faithful positions: execution delay stress & circular-shift placebo")
for name,(S,E) in SPAN.items():
    days,eq,posv,etf=equity(name,S,E)
    series[name]=(days,posv,etf)
    a=stats(run_pos(etf,days,posv)); b=stats(run_pos(etf,days,posv,delay=1,use_open=True)); c=stats(run_pos(etf,days,posv,delay=1))
    # placebo: circular shifts
    N=len(days); act=a[0]; rets=[]
    for k in range(5,N-5):
        pv=posv[-k:]+posv[:-k]
        rets.append(stats(run_pos(etf,days,pv))[0])
    rets.sort(); p=sum(1 for r in rets if r>=act)/len(rets)
    bh=etf.close[etf.pos[days[-1]]]/etf.close[etf.pos[days[0]]]-1
    print(f"{name}: close {a[0]*100:+.1f}%/{a[1]*100:.1f}% | nopen {b[0]*100:+.1f}%/{b[1]*100:.1f}% | nclose {c[0]*100:+.1f}%/{c[1]*100:.1f}% | B&H {bh*100:+.0f}% | placebo median {rets[len(rets)//2]*100:+.0f}%, 90pct {rets[int(len(rets)*0.9)]*100:+.0f}%, p={p:.3f}")

# csi1000 from replication
c = Index("000852", clean_csi=True); e = Etf("512100", c, dividends={"2025-01-15": 0.037, "2026-01-19": 0.041})
fn=cross_ma(c,"D",(10,20,7),(5,),"inout"); S,E="2016-11-04","2026-12-25"
days=[d for d in e.dates if S<=d<=E]; posv=[fn(c.pos[d]) for d in days]
series["中证1000 512100"]=(days,posv,e)
act=stats(run_pos(e,days,posv))[0]; N=len(days); rets=[]
for k in range(5,N-5,3):
    pv=posv[-k:]+posv[:-k]; rets.append(stats(run_pos(e,days,pv))[0])
rets.sort(); print(f"中证1000: close {act*100:+.1f}% placebo median {rets[len(rets)//2]*100:+.0f}%, 90pct {rets[int(len(rets)*0.9)]*100:+.0f}%, p={sum(1 for r in rets if r>=act)/len(rets):.3f}")

print("== portfolio of the five, equal sub-accounts, common window")
S,E="2025-04-08","2026-12-23"
names=list(series)
common=[d for d in series["半设588170"][0] if S<=d<=E]
eqs={}; rts={}; poss={}; raw={}
for n in names:
    days,posv,etf=series[n]
    i0=days.index(common[0])
    # restart sub-account at common start: position carried only if a new buy occurs (approx: keep doc positions)
    pv=[posv[days.index(d)] for d in common]
    eq=run_pos(etf,common,pv)
    eqs[n]=eq; poss[n]=pv
    rts[n]=[0]+[eq[i]/eq[i-1]-1 for i in range(1,len(eq))]
    raw[n]=[0]+[etf.close[etf.pos[common[i]]]/etf.close[etf.pos[common[i-1]]]-1 for i in range(1,len(common))]
    print(f"  {n}: {stats(eq)[0]*100:+.1f}% / {stats(eq)[1]*100:.1f}%  in-mkt {sum(pv)/len(pv)*100:.0f}%")
port=[sum(eqs[n][i] for n in names)/len(names) for i in range(len(common))]
print("  equal-weight 5 sub-accounts:", f"{stats(port)[0]*100:+.1f}% / mdd {stats(port)[1]*100:.1f}%")
four=[n for n in names if "1000" not in n]
port4=[sum(eqs[n][i] for n in four)/4 for i in range(len(common))]
print("  4 tech only:", f"{stats(port4)[0]*100:+.1f}% / mdd {stats(port4)[1]*100:.1f}%")
def corr(a,b):
    ma,mb=statistics.mean(a),statistics.mean(b)
    cov=sum((x-ma)*(y-mb) for x,y in zip(a,b)); va=sum((x-ma)**2 for x in a); vb=sum((y-mb)**2 for y in b)
    return cov/math.sqrt(va*vb) if va and vb else float('nan')
print("  ETF daily return correlation (underlying):")
for i,a in enumerate(names):
    print("   ", f"{a:16s}", " ".join(f"{corr(raw[a],raw[b]):5.2f}" for b in names))
print("  strategy daily return correlation:")
for i,a in enumerate(names):
    print("   ", f"{a:16s}", " ".join(f"{corr(rts[a],rts[b]):5.2f}" for b in names))
from collections import Counter
cnt=Counter(sum(poss[n][i] for n in four) for i in range(len(common)))
print("  # of 4 tech strategies in market simultaneously:", {k:f"{v/len(common)*100:.0f}%" for k,v in sorted(cnt.items())})
# annualized vol of each ETF
for n in names:
    sd=statistics.pstdev(raw[n][1:])*math.sqrt(244); print(f"   {n} ETF ann.vol {sd*100:.0f}%  worst day {min(raw[n])*100:.1f}%")
pr=[0]+[port[i]/port[i-1]-1 for i in range(1,len(port))]
print("  portfolio worst day", f"{min(pr)*100:.2f}%", "worst 5d", f"{min(port[i]/port[i-5]-1 for i in range(5,len(port)))*100:.2f}%")
# days when all four are in and ETF avg falls
