from lib import *
def tri(name, idx, etf, mk, S, E, **kw):
    out=[]
    for m in ("close","open","nclose"):
        r = simulate(idx, etf, mk(), S, E, m, **kw); out.append(f"{r['ret']*100:+8.1f}%/{r['mdd']*100:4.1f}%")
    n=len(r['trades'])
    print(f"{name:46s} close {out[0]} | nextopen {out[1]} | nextclose {out[2]} | n={n}")

print("### index long samples (index price fills)")
idx = Index("950125", clean_csi=True); S,E="2020-07-01","2026-12-29"
tri("semi idx ctrl takeover(2g)", idx, None, lambda: takeover(idx, None, n_green=2), S,E, price_index=True)
tri("semi idx cand KDJ", idx, None, lambda: takeover(idx, None, n_green=2, use_kdj=True), S,E, price_index=True)
tri("semi idx no takeover", idx, None, lambda: takeover(idx, None, n_green=2, takeover_on=False), S,E, price_index=True)
ridx = Index("980022"); S,E="2015-07-01","2026-12-29"
tri("robot idx ctrl takeover(1g)", ridx, None, lambda: takeover(ridx, None, n_green=1), S,E, price_index=True)
tri("robot idx cand KDJ", ridx, None, lambda: takeover(ridx, None, n_green=1, use_kdj=True), S,E, price_index=True)

print("### ETF samples")
c = Index("000852", clean_csi=True); e = Etf("512100", c, dividends={"2025-01-15": 0.037, "2026-01-19": 0.041})
tri("csi1000 D10/20/7+MA5 inout", c, e, lambda: cross_ma(c,"D",(10,20,7),(5,),"inout"), "2016-11-04","2026-12-25")
tri("csi1000 D6/13/5+MA5 inout", c, e, lambda: cross_ma(c,"D",(6,13,5),(5,),"inout"), "2016-11-04","2026-12-25")
tri("csi1000 D12/26/9+MA5 inout", c, e, lambda: cross_ma(c,"D",(12,26,9),(5,),"inout"), "2016-11-04","2026-12-25")
m = Index("931160", clean_csi=True); me = Etf("515880", m); pct = m.pct_series("2021-12-22")
tri("comm +MA60 (csindex PE)", m, me, lambda: comm(m,pct), "2022-01-04","2026-12-23")
tri("comm +MA60+KDJ (csindex PE)", m, me, lambda: comm(m,pct,use_kdj=True), "2022-01-04","2026-12-23")
tri("comm W+MA60 no-val 2020-2026", m, me, lambda: comm(m,None), "2020-01-02","2026-12-23")
tri("comm W+MA60+KDJ no-val 2020-2026", m, me, lambda: comm(m,None,use_kdj=True), "2020-01-02","2026-12-23")
se = Etf("588170", idx); spct = idx.pct_series("2025-03-26")
tri("semi ETF V3.1 2-green (csindex PE)", idx, se, lambda: takeover(idx, spct, n_green=2), "2025-04-08","2026-12-23")
tri("semi ETF 1-green (csindex PE)", idx, se, lambda: takeover(idx, spct, n_green=1), "2025-04-08","2026-12-23")
ci = Index("000685", clean_csi=True); ce = Etf("588200", ci); cp = ci.pct_series("2022-06-13"); s0=ci.pos["2023-01-03"]
tri("chip switch (csindex PE)", ci, ce, lambda: chip_switch(ci, cp, start_idx=s0), "2023-01-03","2026-12-23")
