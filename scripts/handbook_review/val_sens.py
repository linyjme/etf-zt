from lib import *
def tri(name, idx, etf, mk, S, E, **kw):
    out=[]
    for m in ("close","open","nclose"):
        r = simulate(idx, etf, mk(), S, E, m, **kw); out.append(f"{r['ret']*100:+8.1f}%/{r['mdd']*100:4.1f}%")
    print(f"{name:44s} close {out[0]} | nopen {out[1]} | nclose {out[2]} | n={len(r['trades'])}")

ALL = [100.0]*100000; NONE=[0.0]*100000
print("##### CHIP 588200 2023-01-03..2026-12-23  (doc xushilu: +340.2/20.5, open +312.2); B&H +138/54")
ci = Index("000685", clean_csi=True); ce = Etf("588200", ci); S,E="2023-01-03","2026-12-23"; s0=ci.pos[S]
for lab, pct in [("csPE expanding 2022-06-13", ci.pct_series("2022-06-13")), ("csPE rolling250", ci.pct_series("2022-05-25", window=250)), ("csPE rolling500", ci.pct_series("2022-05-25", window=500))]:
    for thr in (60,70,80):
        tri(f"{lab} thr{thr}", ci, ce, lambda: chip_switch(ci, pct, thr=thr, start_idx=s0), S,E)
pct = ci.pct_series("2022-06-13")
tri("hysteresis 70 in / 60 out", ci, ce, lambda: chip_switch(ci, pct, thr=70, thr_low=60, start_idx=s0), S,E)
tri("hysteresis 70 in / 50 out", ci, ce, lambda: chip_switch(ci, pct, thr=70, thr_low=50, start_idx=s0), S,E)
tri("min dwell 5d", ci, ce, lambda: chip_switch(ci, pct, thr=70, min_dwell=5, start_idx=s0), S,E)
tri("ALWAYS daily12/26/9 + MA20 exit", ci, ce, lambda: chip_switch(ci, ALL, start_idx=s0), S,E)
tri("ALWAYS daily12/26/9 no MA", ci, ce, lambda: chip_switch(ci, ALL, ma_n=None, start_idx=s0), S,E)
tri("ALWAYS weekly12/26/9", ci, ce, lambda: chip_switch(ci, NONE, start_idx=s0), S,E)
tri("D12/26/9 + MA20 inout (new cross only)", ci, ce, lambda: cross_ma(ci,"D",(12,26,9),(20,),"inout",start_idx=s0), S,E)
tri("D12/26/9 + MA20 exit (new cross only)", ci, ce, lambda: cross_ma(ci,"D",(12,26,9),(20,),"exit",start_idx=s0), S,E)
tri("W10/20/7 + MA60 exit", ci, ce, lambda: cross_ma(ci,"W",(10,20,7),(60,),"exit",start_idx=s0), S,E)
tri("W10/20/7 + MA20,60 exit", ci, ce, lambda: cross_ma(ci,"W",(10,20,7),(20,60),"exit",start_idx=s0), S,E)
print("  -- chip index price, 2020-07-01..2022-12-30 (pre-sample, index fills)")
S2,E2="2020-07-01","2022-12-30"; s2=ci.pos[S2]
tri("ALWAYS daily12/26/9 + MA20 exit", ci, None, lambda: chip_switch(ci, ALL, start_idx=s2), S2,E2, price_index=True)
tri("ALWAYS weekly12/26/9", ci, None, lambda: chip_switch(ci, NONE, start_idx=s2), S2,E2, price_index=True)
tri("W10/20/7 + MA60 exit", ci, None, lambda: cross_ma(ci,"W",(10,20,7),(60,),"exit",start_idx=s2), S2,E2, price_index=True)
r=simulate(ci,None,lambda i:1,S2,E2,"close",price_index=True); print("   index B&H", f"{r['ret']*100:+.1f}%/{r['mdd']*100:.1f}%")

print("##### SEMI 588170 2025-04-08..2026-12-23 (doc xushilu: +330.0/17.6, open +299.3); B&H +134.5/58.6")
si = Index("950125", clean_csi=True); se = Etf("588170", si); S,E="2025-04-08","2026-12-23"; s0=si.pos[S]
for lab, pct in [("csPE expanding 2025-03-26", si.pct_series("2025-03-26")), ("csPE expanding 2024-07-16", si.pct_series("2024-07-16")), ("csPE rolling250", si.pct_series("2024-07-16", window=250))]:
    for thr in (60,70,80):
        tri(f"{lab} thr{thr}", si, se, lambda: takeover(si, pct, thr=thr, start_idx=s0), S,E)
tri("ALWAYS high: D6/13/5 red + MA5 exit", si, se, lambda: takeover(si, ALL, start_idx=s0), S,E)
tri("ALWAYS non-high: takeover 2-green", si, se, lambda: takeover(si, NONE, start_idx=s0), S,E)
tri("ALWAYS non-high + KDJ", si, se, lambda: takeover(si, NONE, use_kdj=True, start_idx=s0), S,E)
tri("D6/13/5 + MA5 inout (new cross)", si, se, lambda: cross_ma(si,"D",(6,13,5),(5,),"inout",start_idx=s0), S,E)
tri("D10/20/7 + MA5 inout", si, se, lambda: cross_ma(si,"D",(10,20,7),(5,),"inout",start_idx=s0), S,E)
tri("D12/26/9 + MA20 exit", si, se, lambda: cross_ma(si,"D",(12,26,9),(20,),"exit",start_idx=s0), S,E)
tri("W10/20/7 + MA60 exit", si, se, lambda: cross_ma(si,"W",(10,20,7),(60,),"exit",start_idx=s0), S,E)
print("  -- semi index price 2020-07-01..2025-04-07 (pre-ETF, index fills)")
S2,E2="2020-07-01","2025-04-07"; s2=si.pos[S2]
tri("ALWAYS high: D6/13/5 red + MA5 exit", si, None, lambda: takeover(si, ALL, start_idx=s2), S2,E2, price_index=True)
tri("ALWAYS non-high: takeover 2-green", si, None, lambda: takeover(si, NONE, start_idx=s2), S2,E2, price_index=True)
tri("D12/26/9 + MA20 exit", si, None, lambda: cross_ma(si,"D",(12,26,9),(20,),"exit",start_idx=s2), S2,E2, price_index=True)
tri("W10/20/7 + MA60 exit", si, None, lambda: cross_ma(si,"W",(10,20,7),(60,),"exit",start_idx=s2), S2,E2, price_index=True)
r=simulate(si,None,lambda i:1,S2,E2,"close",price_index=True); print("   index B&H", f"{r['ret']*100:+.1f}%/{r['mdd']*100:.1f}%")
