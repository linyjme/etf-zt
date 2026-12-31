from lib import *
m = Index("931160", clean_csi=True); me = Etf("515880", m)
ALL=[100.0]*len(m.dates)
def tri(name, mk, S, E):
    out=[]
    for mode in ("close","open","nclose"):
        r=simulate(m,me,mk(),S,E,mode); out.append(f"{r['ret']*100:+7.1f}%/{r['mdd']*100:4.1f}%")
    print(f"  {name:44s}"," | ".join(out),"n=",len(r['trades']))
for S,E in (("2022-01-04","2026-12-23"),("2020-01-02","2026-12-23")):
    print(S,E)
    for lab,pct in (("val csPE(2021-12-22)",m.pct_series("2021-12-22")),("val csPE(2019-06-06)",m.pct_series("2019-06-06")),("val csPE rolling500",m.pct_series("2019-06-06",window=500))):
        tri(f"{lab}: W+MA60+highMA20", lambda: comm(m,pct), S,E)
        tri(f"{lab}: +KDJ", lambda: comm(m,pct,use_kdj=True), S,E)
    tri("NO val: W+MA60", lambda: comm(m,None), S,E)
    tri("NO val: W+MA60+KDJ", lambda: comm(m,None,use_kdj=True), S,E)
    tri("NO val: W+max(MA20,MA60) always", lambda: comm(m,ALL), S,E)
    tri("NO val: W+max(MA20,MA60) always +KDJ", lambda: comm(m,ALL,use_kdj=True), S,E)
    tri("NO val: W only + KDJ (no MA)", lambda: comm(m,None,ma_long=None,use_kdj=True), S,E)
    tri("NO val: W+MA30+KDJ", lambda: comm(m,None,ma_long=30,use_kdj=True), S,E)
