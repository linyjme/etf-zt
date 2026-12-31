"""Fetch index and ETF daily bars for the handbook review. Research only."""
import json
import subprocess
import sys
import time
from pathlib import Path

OUT = Path(__file__).resolve().parent / "data"
OUT.mkdir(parents=True, exist_ok=True)
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/126.0 Safari/537.36"

CSI = ["000685", "931160", "950125", "000852", "932000", "000300", "000688"]
CNI = ["980022", "980018", "980080", "399006"]
ETF = ["sh588200", "sh515880", "sh588170", "sz159530", "sh512100", "sz159206", "sz159259", "sh563300"]


def get(url):
    for attempt in range(4):
        r = subprocess.run(["curl", "-s", "-m", "60", "-A", UA, url], capture_output=True)
        if r.returncode == 0 and r.stdout:
            return r.stdout.decode("utf-8", "replace")
        time.sleep(2 ** (attempt + 1))
    raise RuntimeError(url)


def csi(code):
    rows = {}
    for start, end in (("20040101", "20141231"), ("20150101", "20261231")):
        txt = get(f"https://www.csindex.com.cn/csindex-home/perf/index-perf?indexCode={code}&startDate={start}&endDate={end}")
        for r in json.loads(txt)["data"] or []:
            if r.get("close") is None or r.get("open") is None:
                continue
            d = r["tradeDate"]
            rows[d] = dict(date=f"{d[:4]}-{d[4:6]}-{d[6:]}", open=r["open"], high=r["high"], low=r["low"],
                           close=r["close"], vol=r.get("tradingVol"), pe=r.get("peg"))
    return [rows[k] for k in sorted(rows)]


def cni(code):
    rows = {}
    for start, end in (("2004-01-01", "2012-12-31"), ("2013-01-01", "2019-12-31"), ("2020-01-01", "2026-12-31")):
        txt = get(f"https://hq.cnindex.com.cn/market/market/getIndexDailyDataWithDataFormat?indexCode={code}&startDate={start}&endDate={end}&frequency=day")
        data = json.loads(txt)["data"]
        if not data or not data.get("data"):
            continue
        for r in data["data"]:
            rows[r[0]] = dict(date=r[0], open=r[3], high=r[2], low=r[4], close=r[5], vol=r[9], pe=None)
    return [rows[k] for k in sorted(rows)]


def etf(sym):
    txt = get(f"https://money.finance.sina.com.cn/quotes_service/api/json_v2.php/CN_MarketData.getKLineData?symbol={sym}&scale=240&ma=no&datalen=4000")
    return [dict(date=r["day"], open=float(r["open"]), high=float(r["high"]), low=float(r["low"]),
                 close=float(r["close"]), vol=float(r["volume"])) for r in json.loads(txt)]


for code in CSI:
    rows = csi(code)
    (OUT / f"idx_{code}.json").write_text(json.dumps(rows))
    print(code, len(rows), rows[0]["date"], rows[-1]["date"], file=sys.stderr)
for code in CNI:
    rows = cni(code)
    (OUT / f"idx_{code}.json").write_text(json.dumps(rows))
    print(code, len(rows), rows[0]["date"], rows[-1]["date"], file=sys.stderr)
for sym in ETF:
    rows = etf(sym)
    (OUT / f"etf_{sym[2:]}.json").write_text(json.dumps(rows))
    print(sym, len(rows), rows[0]["date"], rows[-1]["date"], file=sys.stderr)
