from lib import *
ix=Index("980022"); etf=Etf("159530",ix); S,E="2024-01-18","2026-12-23"; s0=ix.pos[S]
ALL=[100.0]*len(ix.dates)
def tri(name, mk):
    out=[]
    for m in ("close","open","nclose"):
        r=simulate(ix,etf,mk(),S,E,m); out.append(f"{r['ret']*100:+7.1f}%/{r['mdd']*100:4.1f}%")
    print(f"  {name:52s}"," | ".join(out)," n=",len(r['trades']),"+open" if r['open_trade'] else "")
print("robot ETF 2024-01-18..2026-12-23; doc: ctrl(80%) +121.56/17.54 open +111.66 ; cand +142.11/17.54 open +130.98; thr70 +95.06/22.00; thr60 +79.33/18.59; 仅日线 6/13/5 thr70 +65.97")
tri("never high: takeover 1-green (ctrl, no MA5)", lambda: takeover(ix,None,n_green=1,start_idx=s0))
tri("never high: takeover 1-green + KDJ", lambda: takeover(ix,None,n_green=1,use_kdj=True,start_idx=s0))
tri("never high: takeover 2-green", lambda: takeover(ix,None,n_green=2,start_idx=s0))
tri("never high: daily only 1-green (no takeover)", lambda: takeover(ix,None,n_green=1,takeover_on=False,start_idx=s0))
tri("always high: D6/13/5 red + MA5 exit", lambda: takeover(ix,ALL,n_green=1,start_idx=s0))
print("B&H",buy_hold(etf,S,E))
# yearly for never-high KDJ vs doc candidate (from trade table)
