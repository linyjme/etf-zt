"""Replicate the handbooks' 66-set screening grid; extend with pre-ETF index segments."""
from lib import *
import math, sys
PARAMS=[(6,13,5),(10,20,7),(12,26,9)]
MAS=[(5,),(20,),(30,),(60,),(20,60)]
def grid():
    out=[]
    for tf in "DW":
        for p in PARAMS:
            out.append((f"{tf}{p[0]}/{p[1]}/{p[2]} 纯交叉",(tf,p,(),"none")))
            for m in MAS:
                ml="MA"+"、".join(str(x) for x in m)
                out.append((f"{tf}{p[0]}/{p[1]}/{p[2]}+{ml} 仅退出",(tf,p,m,"exit")))
                out.append((f"{tf}{p[0]}/{p[1]}/{p[2]}+{ml} 进出",(tf,p,m,"inout")))
    return out
def run(ix, etf, args, S, E, mode, price_index=False):
    s0=min(i for i,d in enumerate(ix.dates) if d>=S)
    return simulate(ix, etf, cross_ma(ix,*args,start_idx=s0), S, E, mode, price_index=price_index)
def ex_max(r):
    t=r["trades"]
    if not t: return r["ret"]
    mx=max(x["ret"] for x in t)
    return (1+r["ret"])/(1+mx)-1

if __name__=="__main__":
    c = Index("000852", clean_csi=True); e = Etf("512100", c, dividends={"2025-01-15": 0.037, "2026-01-19": 0.041})
    FULL=("2016-11-04","2026-12-25"); SEG=[("2016-11-04","2023-09-13"),("2023-09-14","2026-12-25")]
    PRE=[("2005-02-01","2010-12-31"),("2011-01-04","2016-11-03")]
    rows=[]
    for name,args in grid():
        full={m:run(c,e,args,*FULL,m) for m in ("close","open")}
        seg_ok=all(run(c,e,args,S,E,m)["ret"]>0 for S,E in SEG for m in ("close","open"))
        exok=all(ex_max(full[m])>0 for m in full)
        score=min(full[m]["ret"]/full[m]["mdd"] for m in full)
        pre={ (S,m): run(c,None,args,S,E,m,price_index=True) for S,E in PRE for m in ("close","open")}
        pre_ok=all(v["ret"]>0 for v in pre.values())
        nclose=run(c,e,args,*FULL,"nclose")
        rows.append(dict(name=name,seg_ok=seg_ok,exok=exok,score=score,full=full,pre=pre,pre_ok=pre_ok,nclose=nclose))
    surv=[r for r in rows if r["seg_ok"] and r["exok"]]
    print("doc criterion survivors:",len(surv),"(doc says 7 incl. non-MACD sets)")
    def line(r):
        f=r["full"]; p=r["pre"]
        return (f"  {r['name']:26s} score {r['score']:5.2f} | ETF close {f['close']['ret']*100:+6.1f}/{f['close']['mdd']*100:4.1f} open {f['open']['ret']*100:+6.1f}/{f['open']['mdd']*100:4.1f} nclose {r['nclose']['ret']*100:+6.1f}/{r['nclose']['mdd']*100:4.1f}"
                f" | idx05-10 close {p[('2005-02-01','close')]['ret']*100:+6.0f} open {p[('2005-02-01','open')]['ret']*100:+6.0f} | idx11-16 close {p[('2011-01-04','close')]['ret']*100:+6.0f} open {p[('2011-01-04','open')]['ret']*100:+6.0f} | pre_ok {r['pre_ok']}")
    for r in sorted(surv,key=lambda r:-r["score"]): print(line(r))
    surv2=[r for r in surv if r["pre_ok"]]
    print("survivors also profitable in both pre-ETF index segments (close & open):",len(surv2))
    for r in sorted(surv2,key=lambda r:-r["score"]): print(line(r))
    print("all sets profitable in all 4 segments both modes (ignoring ex-max):")
    al=[r for r in rows if r["seg_ok"] and r["pre_ok"]]
    for r in sorted(al,key=lambda r:-r["score"]): print(line(r))
    print("top 8 by ETF next-open ret/mdd:")
    for r in sorted(rows,key=lambda r:-(r["full"]["open"]["ret"]/r["full"]["open"]["mdd"]))[:8]: print(line(r))
