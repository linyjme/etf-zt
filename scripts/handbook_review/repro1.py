from lib import *
# ---- CSI1000
idx = Index("000852", clean_csi=True)
print(idx.dates[0], idx.dates[-1], "2018-06-18" in idx.pos)
etf = Etf("512100", idx, dividends={"2025-01-15": 0.037, "2026-01-19": 0.041})
print("splits", etf.detected)
S, E = "2016-11-04", "2026-12-25"
for name, args in [
    ("D 6/13/5 + MA5 inout", ("D", (6,13,5), (5,), "inout")),
    ("D 10/20/7 + MA5 inout", ("D", (10,20,7), (5,), "inout")),
    ("D 10/20/7 + MA5 exit", ("D", (10,20,7), (5,), "exit")),
    ("D 12/26/9 + MA5 inout", ("D", (12,26,9), (5,), "inout")),
    ("D 10/20/7 cross only", ("D", (10,20,7), (), "none")),
    ("W 10/20/7 + MA20,60 exit", ("W", (10,20,7), (20,60), "exit")),
    ("W 6/13/5 + MA20,60 exit", ("W", (6,13,5), (20,60), "exit")),
]:
    for m in ("close", "open"):
        r = simulate(idx, etf, cross_ma(idx, *args), S, E, m)
        print(f"{name:28s} {m:5s}", fmt(r))
print("B&H", buy_hold(etf, S, E))
