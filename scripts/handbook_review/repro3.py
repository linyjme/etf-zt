from lib import *
from collections import Counter
def both(name, idx, etf, mk, S, E, **kw):
    out=[]
    for m in ("close","open"):
        fn = mk()
        r = simulate(idx, etf, fn, S, E, m, **kw); out.append(fmt(r))
    print(f"{name:40s} | {out[0]} | {out[1]}")
    return fn

print("== semi index, all non-high, 2020-07-01..2026-12-29 (doc: 136.68/46.67 ; 169.43/45.68 ; 167.51/42.26)")
idx = Index("950125", clean_csi=True)
S,E="2020-07-01","2026-12-29"
both("ctrl takeover", idx, None, lambda: takeover(idx, None, n_green=2), S,E, price_index=True)
both("cand KDJ", idx, None, lambda: takeover(idx, None, n_green=2, use_kdj=True), S,E, price_index=True)
both("no takeover", idx, None, lambda: takeover(idx, None, n_green=2, takeover_on=False), S,E, price_index=True)

print("== robot index, all non-high, 2015-07-01..2026-12-29 (doc: 55.51/45.73 ; 221.95/37.17)")
ridx = Index("980022")
S,E="2015-07-01","2026-12-29"
both("ctrl takeover", ridx, None, lambda: takeover(ridx, None, n_green=1), S,E, price_index=True)
both("cand KDJ", ridx, None, lambda: takeover(ridx, None, n_green=1, use_kdj=True), S,E, price_index=True)
both("no takeover", ridx, None, lambda: takeover(ridx, None, n_green=1, takeover_on=False), S,E, price_index=True)

print("== semi ETF with csindex PE proxy (doc xushilu: V3.1 +329.96/17.57 23tr; open +299.32)")
etf = Etf("588170", idx); print(etf.detected)
S,E="2025-04-08","2026-12-23"
for start in ("2025-03-26","2024-07-16"):
    pct = idx.pct_series(start)
    fn = both(f"V3.1 pe from {start}", idx, etf, lambda: takeover(idx, pct, n_green=2), S,E)
    print("   exits", Counter(w for _,w in fn.state["log"]), "takeover days", fn.state["tk_days"])
    both(f"1-green pe from {start}", idx, etf, lambda: takeover(idx, pct, n_green=1), S,E)
print("B&H", buy_hold(etf,S,E))

print("== chip ETF with csindex PE proxy (doc: +340.19/20.49 38tr; open +312.24)")
cidx = Index("000685", clean_csi=True); cetf = Etf("588200", cidx); print(cetf.detected)
S,E="2023-01-03","2026-12-23"
for start in ("2022-06-13","2022-05-25"):
    pct = cidx.pct_series(start)
    s0 = cidx.pos[S]
    fn = both(f"switch pe from {start}", cidx, cetf, lambda: chip_switch(cidx, pct, start_idx=s0), S,E)
    print("   log", Counter(w for _,w in fn.state["log"]))
    days=[i for i in range(cidx.pos[S], cidx.pos[E]+1)]
    print("   high days", sum(1 for i in days if pct[i] is not None and pct[i]>=70), "of", len(days))
print("B&H", buy_hold(cetf,S,E))

print("== comm ETF with csindex PE proxy (doc: orig +261.40/17.48 ; +MA60 +297.82/13.24 ; +KDJ +332.87/13.10)")
midx = Index("931160", clean_csi=True); metf = Etf("515880", midx)
S,E="2022-01-04","2026-12-23"
for start in ("2021-12-22","2019-06-06"):
    pct = midx.pct_series(start)
    both(f"orig (W + high MA20) {start}", midx, metf, lambda: comm(midx, pct, ma_long=None), S,E)
    both(f"+MA60 {start}", midx, metf, lambda: comm(midx, pct), S,E)
    fn=both(f"+MA60+KDJ {start}", midx, metf, lambda: comm(midx, pct, use_kdj=True), S,E)
    print("   exits", Counter(w for _,w in fn.state["log"]))
print("B&H", buy_hold(metf,S,E))
