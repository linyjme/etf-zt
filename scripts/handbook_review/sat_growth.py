from lib import *
def run(ix,e,mk,S,E):
    s0=min(i for i,d in enumerate(ix.dates) if d>=S)
    return [simulate(ix,e,mk(ix,s0),S,E,m) for m in ("close","open","nclose")]
def show(n,rs): print(f"  {n:34s} "+" | ".join(f"{r['ret']*100:+6.1f}/{r['mdd']*100:4.1f}" for r in rs)+f"  n={len(rs[0]['trades'])}")
s=Index("980018"); se=Etf("159206",s)
print("卫星 159206", se.dates[0], se.dates[-1])
S,E=se.dates[0],"2026-12-29"
for n,mk in [("周10/20/7+MA60 仅退出(主)",lambda ix,s0: comm(ix,None,start_idx=s0)),
             ("周10/20/7+MA60+周KDJ",lambda ix,s0: comm(ix,None,use_kdj=True,start_idx=s0)),
             ("日12/26/9+MA20 进出(备选)",lambda ix,s0: cross_ma(ix,"D",(12,26,9),(20,),"inout",start_idx=s0)),
             ("日12/26/9+MA20 仅退出",lambda ix,s0: cross_ma(ix,"D",(12,26,9),(20,),"exit",start_idx=s0))]:
    show(n,run(s,se,mk,S,E))
b=buy_hold(se,S,E); print("  持有",b)
g=Index("980080"); ge=Etf("159259",g)
print("成长100 159259", ge.dates[0], ge.dates[-1])
S,E=ge.dates[0],"2026-12-29"
for n,mk in [("周10/20/7+MA30 仅退出(主)",lambda ix,s0: cross_ma(ix,"W",(10,20,7),(30,),"exit",start_idx=s0)),
             ("周10/20/7+MA60+周KDJ",lambda ix,s0: comm(ix,None,use_kdj=True,start_idx=s0)),
             ("周10/20/7+MA60 仅退出",lambda ix,s0: comm(ix,None,start_idx=s0))]:
    show(n,run(g,ge,mk,S,E))
b=buy_hold(ge,S,E); print("  持有",b)
