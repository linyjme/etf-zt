from lib import *
import sys
RULES = {
 "D12/26/9+MA20x":  lambda ix,s: cross_ma(ix,"D",(12,26,9),(20,),"exit",start_idx=s),
 "D12/26/9+MA20io": lambda ix,s: cross_ma(ix,"D",(12,26,9),(20,),"inout",start_idx=s),
 "D10/20/7+MA5io":  lambda ix,s: cross_ma(ix,"D",(10,20,7),(5,),"inout",start_idx=s),
 "D6/13/5+MA5x":    lambda ix,s: cross_ma(ix,"D",(6,13,5),(5,),"exit",start_idx=s),
 "W10/20/7+MA60x":  lambda ix,s: cross_ma(ix,"W",(10,20,7),(60,),"exit",start_idx=s),
 "W10/20/7+MA30x":  lambda ix,s: cross_ma(ix,"W",(10,20,7),(30,),"exit",start_idx=s),
 "W6/13/5+MA20,60x":lambda ix,s: cross_ma(ix,"W",(6,13,5),(20,60),"exit",start_idx=s),
 "W12/26/9+MA20x":  lambda ix,s: cross_ma(ix,"W",(12,26,9),(20,),"exit",start_idx=s),
 "W10/20/7+MA60+KDJ":lambda ix,s: comm(ix,None,use_kdj=True,start_idx=s),
 "TK 6/13/5 1g":    lambda ix,s: takeover(ix,None,n_green=1,start_idx=s),
 "TK 6/13/5 2g":    lambda ix,s: takeover(ix,None,n_green=2,start_idx=s),
 "TK 1g +KDJ":      lambda ix,s: takeover(ix,None,n_green=1,use_kdj=True,start_idx=s),
 "TK 2g +KDJ":      lambda ix,s: takeover(ix,None,n_green=2,use_kdj=True,start_idx=s),
}
IDX = {"半设950125":("950125",True,"2020-07-01"), "芯片000685":("000685",True,"2020-07-01"), "通信931160":("931160",True,"2020-01-02"),
       "机器人980022":("980022",False,"2015-07-01"), "中证1000":("000852",True,"2015-07-01"), "中证2000":("932000",True,"2015-07-01"),
       "卫星980018":("980018",False,"2015-07-01"), "成长100":("980080",False,"2015-07-01")}
E="2026-12-29"
mode = sys.argv[1] if len(sys.argv)>1 else "open"
print("mode", mode, " cells: total return % / maxDD %  [ret/mdd]   (index price fills, 0.1% per side)")
hdr = f"{'rule':20s}" + "".join(f"{k:>18s}" for k in IDX) + "   avg(ret/mdd)  #pos"
print(hdr)
idxs = {k: Index(c, clean_csi=cl) for k,(c,cl,_) in IDX.items()}
bh = []
for k,(c,cl,S) in IDX.items():
    ix=idxs[k]; r=simulate(ix,None,lambda i:1,S,E,"close",price_index=True); bh.append(f"{r['ret']*100:+7.0f}/{r['mdd']*100:3.0f}      ")
print(f"{'buy&hold':20s}" + "".join(f"{x:>18s}" for x in bh))
for name, mk in RULES.items():
    cells=[]; ratios=[]; npos=0
    for k,(c,cl,S) in IDX.items():
        ix=idxs[k]; s0=ix.pos[S] if S in ix.pos else min(i for i,d in enumerate(ix.dates) if d>=S)
        r=simulate(ix,None,mk(ix,s0),S,E,mode,price_index=True)
        ratio = r['ret']/r['mdd'] if r['mdd']>0 else 0
        ratios.append(ratio); npos += r['ret']>0
        cells.append(f"{r['ret']*100:+7.0f}/{r['mdd']*100:3.0f} [{ratio:+5.1f}]")
    print(f"{name:20s}" + "".join(f"{x:>18s}" for x in cells) + f"   {sum(ratios)/len(ratios):+6.2f}      {npos}/8")
