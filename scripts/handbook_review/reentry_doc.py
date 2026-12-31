from pathlib import Path
import re
from lib import *
D=str(Path(__file__).resolve().parents[2] / "docs") + "/"
def rows(path, kw):
    txt=open(path,encoding="utf-8").read(); seg=txt[txt.index(kw):]; j=seg.find("\n## ",10); seg=seg[:j] if j>0 else seg
    out=[]
    for line in seg.splitlines():
        if line.startswith("| 20"):
            ds=re.findall(r"20\d\d-\d\d-\d\d", line)
            if len(ds)>=2: out.append((ds[0],ds[1],line))
    return out
def stats(eq):
    peak=0;mdd=0
    for v in eq:
        peak=max(peak,v); mdd=max(mdd,1-v/peak)
    return eq[-1]-1, mdd
def sim(etf, days, trades, mode="close", fee=FEE):
    buys={b for b,s in trades}; sells={s for b,s in trades}
    cash=1.0; sh=0.0; eq=[]; pend=None
    for d in days:
        o=etf.open[etf.pos[d]]; c=etf.close[etf.pos[d]]
        if mode=="open" and pend:
            if pend=="B" and sh==0: sh=cash/(o*(1+fee)); cash=0
            if pend=="S" and sh>0: cash=sh*o*(1-fee); sh=0
            pend=None
        act = "S" if (d in sells and (sh>0 or pend=="B")) else ("B" if d in buys else None)
        if d in sells and d in buys: act="SB"
        if act:
            if mode=="close":
                if "S" in act and sh>0: cash=sh*c*(1-fee); sh=0
                if "B" in act and sh==0: sh=cash/(c*(1+fee)); cash=0
            else: pend=act[-1]
        eq.append(cash+sh*c)
    return eq
def overlay(ix, trades, dp, ma_n, tag):
    dh=ix.dhist(dp); ma=ix.ma(ma_n); extra=[]
    for b,s,line in trades:
        cells=[c.strip() for c in line.strip().strip("|").split("|")]
        if not any(tag==c or c.startswith(tag) for c in cells): continue
        if "周K<D" in line or "死叉" in line and tag not in line: continue
        i0=ix.pos[b]; i=ix.pos[s]; peak=max(ix.close[i0:i+1]); inpos=False; bj=None
        j=i+1
        while j<len(ix.dates) and dh[j]>0:
            if not inpos:
                if ix.close[j]>peak: inpos=True; bj=j; peak=ix.close[j]
            else:
                peak=max(peak,ix.close[j])
                if ix.close[j]<ma[j]: extra.append((ix.dates[bj],ix.dates[j])); inpos=False
            j+=1
        if inpos and j<len(ix.dates): extra.append((ix.dates[bj],ix.dates[j]))
    return extra
CFG=[("半设588170","588170","950125",True,"588170-macd-v3.md","### 23 轮交易明细",(6,13,5),5,"MA5","2025-04-08","2026-12-23"),
     ("芯片588200","588200","000685",True,"588200-star-chip-macd.md","## 6. 推荐方案的 38 轮交易",(12,26,9),20,"MA20","2023-01-03","2026-12-23"),
     ("机器人159530","159530","980022",False,"159530-robotics-macd.md","## 6. 逐笔复盘",(6,13,5),5,"MA5","2024-01-18","2026-12-23")]
for name,code,icode,cl,doc,kw,dp,man,tag,S,E in CFG:
    ix=Index(icode,clean_csi=cl); etf=Etf(code,ix); tr=rows(D+doc,kw)
    base=[(b,s) for b,s,_ in tr]
    if "159530" in name: base.append(("2026-11-27","2099-01-01"))
    ex=overlay(ix,tr,dp,man,tag)
    days=[d for d in etf.dates if S<=d<=E]
    ex=[(b,s) for b,s in ex if b<=E]
    print(name, "MA exits:", sum(1 for _,_,l in tr if tag in l), "re-entries:", len(ex))
    for m in ("close","open"):
        a=stats(sim(etf,days,base,m)); b=stats(sim(etf,days,base+ex,m))
        print(f"   {m:5s} base {a[0]*100:+.1f}%/{a[1]*100:.1f}%  -> with breakout re-entry {b[0]*100:+.1f}%/{b[1]*100:.1f}%")
    for b,s in ex:
        if s in etf.pos and b in etf.pos:
            r=etf.close[etf.pos[s]]*0.999/(etf.close[etf.pos[b]]*1.001)-1
            print(f"      {b} -> {s}  {r*100:+.2f}%")
