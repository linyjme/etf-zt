from lib import *
IDX = {"半设":("950125",True,"2020-07-01"), "芯片":("000685",True,"2020-07-01"), "通信":("931160",True,"2020-01-02"),
       "机器人":("980022",False,"2015-07-01"), "中证1000":("000852",True,"2015-07-01"), "中证2000":("932000",True,"2015-07-01"),
       "卫星":("980018",False,"2015-07-01"), "成长100":("980080",False,"2015-07-01"), "1000(05-16)":("000852",True,"2005-02-01","2016-11-03")}
idxs={}
BASE = {"D10/20/7+MA5io":("D",(10,20,7),(5,),"inout"), "D6/13/5+MA5x":("D",(6,13,5),(5,),"exit"), "D12/26/9+MA20x":("D",(12,26,9),(20,),"exit"),
        "W10/20/7+MA60x":("W",(10,20,7),(60,),"exit"), "W10/20/7+MA30x":("W",(10,20,7),(30,),"exit")}
for mode in ("open","nclose"):
    print("mode",mode)
    print(f"{'rule':28s}"+"".join(f"{k:>14s}" for k in IDX)+"   avg r/dd  better")
    for name,args in BASE.items():
        base=None
        for re in (None,"breakout","reclaim"):
            cells=[];rat=[]
            for k,v in IDX.items():
                c,cl,S=v[:3]; E=v[3] if len(v)>3 else "2026-12-29"
                ix=idxs.setdefault(c,Index(c,clean_csi=cl)); s0=min(i for i,d in enumerate(ix.dates) if d>=S)
                r=simulate(ix,None,cross_ma(ix,*args,start_idx=s0,reentry=re),S,E,mode,price_index=True)
                cells.append(f"{r['ret']*100:+6.0f}/{r['mdd']*100:3.0f}"); rat.append(r['ret']/r['mdd'])
            if re is None: base=rat
            better=sum(1 for a,b in zip(rat,base) if a>b+1e-9)
            print(f"{name+' '+(re or 'lock'):28s}"+"".join(f"{x:>14s}" for x in cells)+f"   {sum(rat)/len(rat):+5.2f}   {better}/{len(rat)}")
