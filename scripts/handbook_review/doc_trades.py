from pathlib import Path
"""Parse the handbook trade tables and rebuild daily position series."""
import re
from lib import *

def parse(path, ncol_min=5):
    rows=[]
    for line in open(path, encoding="utf-8"):
        if not line.startswith("| 20"): continue
        cells=[c.strip() for c in line.strip().strip("|").split("|")]
        ds=re.findall(r"20\d\d-\d\d-\d\d", line)
        if len(ds)>=2 and len(cells)>=ncol_min:
            rows.append((ds[0], ds[1], cells))
    return rows

def table_after(path, heading_kw):
    txt=open(path,encoding="utf-8").read()
    i=txt.index(heading_kw)
    seg=txt[i:]
    j=seg.find("\n## ",10)
    seg=seg[:j] if j>0 else seg
    out=[]
    for line in seg.splitlines():
        if line.startswith("| 20"):
            ds=re.findall(r"20\d\d-\d\d-\d\d", line)
            if len(ds)>=2: out.append((ds[0],ds[1]))
    return out

D=str(Path(__file__).resolve().parents[2] / "docs") + "/"
TR = {
 "半设588170": table_after(D+"588170-macd-v3.md","### 23 轮交易明细"),
 "芯片588200": table_after(D+"588200-star-chip-macd.md","## 6. 推荐方案的 38 轮交易"),
 "通信515880": table_after(D+"515880-communication-macd.md","## 5. 候选规则逐笔复盘"),
 "机器人159530": table_after(D+"159530-robotics-macd.md","## 6. 逐笔复盘"),
}
TR["机器人159530"].append(("2026-11-27","2099-01-01"))
ETFS = {"半设588170":("588170","950125",True), "芯片588200":("588200","000685",True), "通信515880":("515880","931160",True), "机器人159530":("159530","980022",False)}

def equity(name, S, E, fee=FEE):
    code, icode, cl = ETFS[name]
    ix=Index(icode, clean_csi=cl); etf=Etf(code, ix)
    days=[d for d in etf.dates if S<=d<=E]
    buys={b:s for b,s in TR[name]}
    sells={s for b,s in TR[name]}
    pos=0; cash=1.0; sh=0.0; eq=[]; posv=[]
    for d in days:
        px=etf.close[etf.pos[d]]
        if d in sells and sh>0:
            cash=sh*px*(1-fee); sh=0; pos=0
        if d in buys and sh==0:
            sh=cash/(px*(1+fee)); cash=0; pos=1
        eq.append(cash+sh*px); posv.append(pos)
    return days, eq, posv, etf

if __name__=="__main__":
    for name,(S,E) in {"半设588170":("2025-04-08","2026-12-23"),"芯片588200":("2023-01-03","2026-12-23"),"通信515880":("2022-01-04","2026-12-23"),"机器人159530":("2024-01-18","2026-12-23")}.items():
        days,eq,posv,etf=equity(name,S,E)
        peak=0;mdd=0
        for v in eq:
            peak=max(peak,v); mdd=max(mdd,1-v/peak)
        print(name, len(TR[name]), f"ret {eq[-1]*100-100:+.2f}% mdd {mdd*100:.2f}% in-market {sum(posv)/len(posv)*100:.1f}%")
