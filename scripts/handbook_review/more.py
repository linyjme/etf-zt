from lib import *
c = Index("000852", clean_csi=True); e = Etf("512100", c, dividends={"2025-01-15": 0.037, "2026-01-19": 0.041})
S,E="2016-11-04","2026-12-25"
print("== CSI1000 ETF: lockout vs re-entry")
for re_ in (None,"breakout","reclaim"):
    out=[]
    for m in ("close","open","nclose"):
        r=simulate(c,e,cross_ma(c,"D",(10,20,7),(5,),"inout",reentry=re_),S,E,m); out.append(f"{r['ret']*100:+7.1f}%/{r['mdd']*100:4.1f}%")
    print(f"  {str(re_):9s}", " | ".join(out), "n=",len(r['trades']))
IDX = {"半设":("950125",True,"2020-07-01"), "芯片":("000685",True,"2020-07-01"), "通信":("931160",True,"2020-01-02"),
       "机器人":("980022",False,"2015-07-01"), "中证1000":("000852",True,"2015-07-01"), "中证2000":("932000",True,"2015-07-01"),
       "卫星":("980018",False,"2015-07-01"), "成长100":("980080",False,"2015-07-01")}
idxs={k:Index(v[0],clean_csi=v[1]) for k,v in IDX.items()}
def row(name, mk, mode):
    cells=[];rat=[]
    for k,(code,cl,S0) in IDX.items():
        ix=idxs[k]; s0=min(i for i,d in enumerate(ix.dates) if d>=S0)
        r=simulate(ix,None,mk(ix,s0),S0,"2026-12-29",mode,price_index=True)
        cells.append(f"{r['ret']*100:+6.0f}/{r['mdd']*100:3.0f}"); rat.append(r['ret']/r['mdd'])
    print(f"  {name:30s}"+"".join(f"{x:>13s}" for x in cells)+f"  avg {sum(rat)/len(rat):+5.2f}")
    return rat
def trail(x):
    def f(i, st, _peak={}):
        return False
    return f
for mode in ("open","nclose"):
    print("== KDJ period sensitivity, weekly trend W10/20/7+MA60, mode",mode)
    print(" "*32+"".join(f"{k:>13s}" for k in IDX))
    row("no KDJ", lambda ix,s: comm(ix,None,start_idx=s), mode)
    for n in (6,8,9,10,12,14,18):
        row(f"KDJ n={n}", lambda ix,s,n=n: comm(ix,None,use_kdj=True,kdj_n=n,start_idx=s), mode)
    print("== KDJ period sensitivity, takeover 1-green, mode",mode)
    row("no KDJ", lambda ix,s: takeover(ix,None,n_green=1,start_idx=s), mode)
    for n in (6,8,9,10,12,14,18):
        row(f"KDJ n={n}", lambda ix,s,n=n: takeover(ix,None,n_green=1,use_kdj=True,kdj_n=n,start_idx=s), mode)
    row("no takeover (daily only)", lambda ix,s: takeover(ix,None,n_green=1,takeover_on=False,start_idx=s), mode)
