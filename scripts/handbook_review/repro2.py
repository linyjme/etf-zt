from lib import *
def run(name, idx, etf, args, S, E, **kw):
    out = []
    for m in ("close", "open"):
        r = simulate(idx, etf, cross_ma(idx, *args), S, E, m, **kw)
        out.append(fmt(r))
    print(f"{name:34s} | {out[0]} | {out[1]}")

# 通信设备 no-valuation
idx = Index("931160", clean_csi=True); etf = Etf("515880", idx); print("515880 splits", etf.detected, idx.dates[0])
run("comm W10/20/7 pure 2020-2022", idx, etf, ("W",(10,20,7),(),"none"), "2020-01-02","2022-12-30")
run("comm W10/20/7+MA60 2020-2022", idx, etf, ("W",(10,20,7),(60,),"exit"), "2020-01-02","2022-12-30")
run("comm W10/20/7 pure 2020-2026", idx, etf, ("W",(10,20,7),(),"none"), "2020-01-02","2026-12-23")
run("comm W10/20/7+MA60 2020-2026", idx, etf, ("W",(10,20,7),(60,),"exit"), "2020-01-02","2026-12-23")
# 卫星
idx = Index("980018"); etf = Etf("159206", idx); print("159206 splits", etf.detected)
S,E="2025-03-14","2026-12-25"
run("sat W10/20/7 pure", idx, etf, ("W",(10,20,7),(),"none"), S,E)
run("sat W10/20/7+MA60", idx, etf, ("W",(10,20,7),(60,),"exit"), S,E)
run("sat W10/20/7+MA30", idx, etf, ("W",(10,20,7),(30,),"exit"), S,E)
run("sat D12/26/9+MA20 inout", idx, etf, ("D",(12,26,9),(20,),"inout"), S,E)
# 成长100
idx = Index("980080"); etf = Etf("159259", idx); print("159259 splits", etf.detected)
S,E="2025-08-28","2026-12-25"
run("g100 W10/20/7+MA30", idx, etf, ("W",(10,20,7),(30,),"exit"), S,E)
run("g100 W10/20/7+MA60", idx, etf, ("W",(10,20,7),(60,),"exit"), S,E)
run("g100 W6/13/5+MA60 inout", idx, etf, ("W",(6,13,5),(60,),"inout"), S,E)
# 中证2000
idx = Index("932000", clean_csi=True); etf = Etf("563300", idx); print("563300 splits", etf.detected)
S,E="2023-09-14","2026-12-25"
run("c2000 W6/13/5+MA20,60 exit", idx, etf, ("W",(6,13,5),(20,60),"exit"), S,E)
run("c2000 W12/26/9+MA20 exit", idx, etf, ("W",(12,26,9),(20,),"exit"), S,E)
run("c2000 D10/20/7+MA5 inout", idx, etf, ("D",(10,20,7),(5,),"inout"), S,E)
