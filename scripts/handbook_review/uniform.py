from lib import *
CFG=[("半设588170","588170","950125",True,"2025-04-08","2026-12-23",None,"手册 +330/17.6 (open +299)"),
     ("芯片588200","588200","000685",True,"2023-01-03","2026-12-23",None,"手册 +340/20.5 (open +312)"),
     ("通信515880","515880","931160",True,"2022-01-04","2026-12-23",None,"手册候选 +333/13.1 (open +321)"),
     ("机器人159530","159530","980022",False,"2024-01-18","2026-12-23",None,"手册候选 +142/17.5 (open +131)"),
     ("中证1000 512100","512100","000852",True,"2016-11-04","2026-12-25",{"2025-01-15": 0.037, "2026-01-19": 0.041},"手册 +60.6/15.4 (open +58.3)"),
     ("中证2000 563300","563300","932000",True,"2023-09-14","2026-12-25",None,"手册 +12.1/7.2 (open +14.1)"),
     ("卫星159206","159206","980018",False,"2025-03-14","2026-12-25",None,"手册 +65.6/19.8 (open +59.6)"),
     ("成长159259","159259","980080",False,"2025-08-28","2026-12-25",None,"手册 +30.8/11.8 (open +31.8)")]
U={"U1 D12/26/9+MA20x lock": lambda ix,s: cross_ma(ix,"D",(12,26,9),(20,),"exit",start_idx=s),
   "U2 D12/26/9+MA20x breakout": lambda ix,s: cross_ma(ix,"D",(12,26,9),(20,),"exit",start_idx=s,reentry="breakout"),
   "U3 W10/20/7+MA60+KDJ": lambda ix,s: comm(ix,None,use_kdj=True,start_idx=s)}
for name,code,icode,cl,S,E,div,doc in CFG:
    ix=Index(icode,clean_csi=cl); etf=Etf(code,ix,dividends=div); s0=ix.pos[S]
    bh=buy_hold(etf,S,E)
    print(f"{name}  [{doc}]  B&H {bh[0]*100:+.0f}%/{bh[1]*100:.0f}%")
    for un,mk in U.items():
        out=[]
        for m in ("close","open","nclose"):
            r=simulate(ix,etf,mk(ix,s0),S,E,m); out.append(f"{r['ret']*100:+7.1f}%/{r['mdd']*100:4.1f}%")
        print(f"    {un:28s}"," | ".join(out)," n=",len(r['trades']))
