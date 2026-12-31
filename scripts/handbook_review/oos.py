from lib import *
from screen import grid
import statistics
def sim(ix, mk, S, E, mode):
    s0=min(i for i,d in enumerate(ix.dates) if d>=S)
    return simulate(ix,None,mk(ix,s0),S,E,mode,price_index=True)
G=[(n,(lambda ix,s,a=a: cross_ma(ix,*a,start_idx=s))) for n,a in grid()]
CASES=[
 ("半设 950125","950125",True,"2020-07-01","2025-04-07",[("日6/13/5+MA5 仅退出(高估分支)",lambda ix,s: cross_ma(ix,"D",(6,13,5),(5,),"exit",start_idx=s)),("接管·两绿(非高估分支)",lambda ix,s: takeover(ix,None,n_green=2,start_idx=s)),("接管·两绿+周KDJ",lambda ix,s: takeover(ix,None,n_green=2,use_kdj=True,start_idx=s))]),
 ("机器人 980022","980022",False,"2015-07-01","2024-01-17",[("接管·首绿(非高估分支)",lambda ix,s: takeover(ix,None,n_green=1,start_idx=s)),("接管·首绿+周KDJ",lambda ix,s: takeover(ix,None,n_green=1,use_kdj=True,start_idx=s)),("日6/13/5+MA5 仅退出(高估分支)",lambda ix,s: cross_ma(ix,"D",(6,13,5),(5,),"exit",start_idx=s))]),
 ("科创芯片 000685","000685",True,"2020-07-01","2022-12-30",[("日12/26/9+MA20 仅退出(高估分支)",lambda ix,s: cross_ma(ix,"D",(12,26,9),(20,),"exit",start_idx=s)),("周12/26/9 纯交叉(非高估分支)",lambda ix,s: cross_ma(ix,"W",(12,26,9),(),"none",start_idx=s))]),
 ("通信设备 931160","931160",True,"2020-01-02","2021-12-31",[("周10/20/7+MA60 仅退出",lambda ix,s: comm(ix,None,start_idx=s)),("周10/20/7+MA60+周KDJ",lambda ix,s: comm(ix,None,use_kdj=True,start_idx=s))]),
 ("卫星通信 980018","980018",False,"2015-07-01","2025-03-13",[("周10/20/7+MA60 仅退出",lambda ix,s: comm(ix,None,start_idx=s)),("周10/20/7+MA60+周KDJ",lambda ix,s: comm(ix,None,use_kdj=True,start_idx=s)),("日12/26/9+MA20 进出(手册备选)",lambda ix,s: cross_ma(ix,"D",(12,26,9),(20,),"inout",start_idx=s))]),
 ("成长100 980080","980080",False,"2015-07-01","2024-10-28",[("周10/20/7+MA30 仅退出",lambda ix,s: cross_ma(ix,"W",(10,20,7),(30,),"exit",start_idx=s))]),
 ("中证1000 000852","000852",True,"2005-02-01","2016-11-03",[("日10/20/7+MA5 进出",lambda ix,s: cross_ma(ix,"D",(10,20,7),(5,),"inout",start_idx=s)),("日12/26/9+MA5 进出",lambda ix,s: cross_ma(ix,"D",(12,26,9),(5,),"inout",start_idx=s)),("周10/20/7+MA20、60 仅退出",lambda ix,s: cross_ma(ix,"W",(10,20,7),(20,60),"exit",start_idx=s))]),
]
for title,code,cl,S,E,rules in CASES:
    ix=Index(code,clean_csi=cl)
    bh=sim(ix,lambda ix,s:(lambda i:1),S,E,"close")
    print(f"## {title}  {S}..{E}  持有 {bh['ret']*100:+.0f}%/{bh['mdd']*100:.0f}%")
    for mode in ("open","nclose"):
        gs=[]
        for n,mk in G:
            r=sim(ix,mk,S,E,mode); gs.append((r['ret']/r['mdd'] if r['mdd'] else 0, r['ret'], r['mdd'], n))
        gs.sort(reverse=True)
        med=statistics.median(g[1] for g in gs); pos=sum(1 for g in gs if g[1]>0)
        print(f"  [{mode}] 66套网格: 收益中位数 {med*100:+.0f}%, 盈利 {pos}/66, 最好 {gs[0][3]} {gs[0][1]*100:+.0f}%/{gs[0][2]*100:.0f}%")
        for n,mk in rules:
            r=sim(ix,mk,S,E,mode); ratio=r['ret']/r['mdd'] if r['mdd'] else 0
            rank=1+sum(1 for g in gs if g[0]>ratio)
            print(f"      {n:34s} {r['ret']*100:+7.0f}%/{r['mdd']*100:3.0f}%  收益回撤比排名 {rank}/67  交易 {len(r['trades'])}")
