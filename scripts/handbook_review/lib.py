"""Independent re-implementation of the ETF handbook rules, used only to review docs/*-macd*.md."""
from __future__ import annotations

import json
from bisect import bisect_right
from datetime import date
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
FEE = 0.001


def _d(s):
    return date.fromisoformat(s)


_REF_DATES = None


def ref_dates():
    global _REF_DATES
    if _REF_DATES is None:
        _REF_DATES = {r["date"] for r in json.loads((DATA / "idx_000300.json").read_text())}
    return _REF_DATES


class Index:
    def __init__(self, code, clean_csi=False):
        rows = json.loads((DATA / f"idx_{code}.json").read_text())
        if clean_csi:
            ref = ref_dates()
            rows = [r for r in rows if r["date"] in ref]
        rows = [r for r in rows if r["close"]]
        self.code = code
        self.dates = [r["date"] for r in rows]
        self.pos = {d: i for i, d in enumerate(self.dates)}
        self.close = [float(r["close"]) for r in rows]
        self.open = [float(r["open"] or r["close"]) for r in rows]
        self.high = [float(r["high"] or r["close"]) for r in rows]
        self.low = [float(r["low"] or r["close"]) for r in rows]
        self.vol = [r.get("vol") for r in rows]
        self.pe = [r.get("pe") for r in rows]
        n = len(rows)
        # week bookkeeping
        keys = [_d(d).isocalendar()[:2] for d in self.dates]
        self.week_end = [i == n - 1 or keys[i + 1] != keys[i] for i in range(n)]
        last = _d(self.dates[-1])
        if last.weekday() != 4:
            self.week_end[-1] = False  # trailing partial week is not complete
        self.wk_idx = [i for i in range(n) if self.week_end[i]]  # day index of each complete week
        self.wk_close = [self.close[i] for i in self.wk_idx]
        wh, wl = [], []
        start = 0
        for i in self.wk_idx:
            j = i
            while j > 0 and keys[j - 1] == keys[i]:
                j -= 1
            wh.append(max(self.high[j:i + 1]))
            wl.append(min(self.low[j:i + 1]))
        self.wk_high, self.wk_low = wh, wl
        # for each day: index of the latest complete week (or -1)
        self.wk_of_day = []
        k = -1
        for i in range(n):
            if self.week_end[i]:
                k += 1
            self.wk_of_day.append(k)
        self._cache = {}

    # ---- indicators
    def ma(self, n):
        key = ("ma", n)
        if key not in self._cache:
            out, s = [], 0.0
            for i, c in enumerate(self.close):
                s += c
                if i >= n:
                    s -= self.close[i - n]
                out.append(s / n if i >= n - 1 else None)
            self._cache[key] = out
        return self._cache[key]

    def dhist(self, p):
        key = ("dh", p)
        if key not in self._cache:
            self._cache[key] = macd_hist(self.close, *p)
        return self._cache[key]

    def ddif(self, p):
        key = ("dd", p)
        if key not in self._cache:
            self._cache[key] = macd_full(self.close, *p)
        return self._cache[key]

    def whist(self, p):
        """weekly hist per complete week"""
        key = ("wh", p)
        if key not in self._cache:
            self._cache[key] = macd_hist(self.wk_close, *p)
        return self._cache[key]

    def wkdj(self, n=9):
        key = ("kdj", n)
        if key not in self._cache:
            K, D = [], []
            k = d = 50.0
            for i in range(len(self.wk_close)):
                lo = min(self.wk_low[max(0, i - n + 1):i + 1])
                hi = max(self.wk_high[max(0, i - n + 1):i + 1])
                rsv = 50.0 if hi == lo else (self.wk_close[i] - lo) / (hi - lo) * 100
                k = 2 / 3 * k + rsv / 3
                d = 2 / 3 * d + k / 3
                K.append(k)
                D.append(d)
            self._cache[key] = (K, D)
        return self._cache[key]

    def wk_red(self, i, p):
        w = self.wk_of_day[i]
        return w >= 0 and self.whist(p)[w] > 0

    def wk_prev_red(self, i, p):
        w = self.wk_of_day[i] - 1
        return w >= 0 and self.whist(p)[w] > 0

    def wk_kd_ok(self, i, n=9):
        w = self.wk_of_day[i]
        if w < 0:
            return True
        K, D = self.wkdj(n)
        return K[w] >= D[w]

    def pct_series(self, start, window=None, lag=1, pe=None):
        """expanding percentile of PE as of `lag` trading days earlier; None if unavailable"""
        key = ("pct", start, window, lag, id(pe))
        if key in self._cache:
            return self._cache[key]
        pe = pe or self.pe
        out = [None] * len(self.dates)
        hist = []  # (idx, pe)
        valid_idx = [i for i, d in enumerate(self.dates) if d >= start and pe[i] is not None]
        vals = [pe[i] for i in valid_idx]
        pcts = {}
        for j, i in enumerate(valid_idx):
            lo = 0 if window is None else max(0, j - window + 1)
            seg = vals[lo:j + 1]
            pcts[i] = sum(1 for v in seg if v <= vals[j]) / len(seg) * 100
        for i in range(len(self.dates)):
            j = i - lag
            if j >= 0 and j in pcts:
                out[i] = pcts[j]
        self._cache[key] = out
        return out


def ema(xs, n):
    a = 2 / (n + 1)
    out = []
    e = None
    for x in xs:
        e = x if e is None else a * x + (1 - a) * e
        out.append(e)
    return out


def macd_full(xs, f, s, g):
    ef, es = ema(xs, f), ema(xs, s)
    dif = [a - b for a, b in zip(ef, es)]
    dea = ema(dif, g)
    return dif, dea


def macd_hist(xs, f, s, g):
    dif, dea = macd_full(xs, f, s, g)
    return [a - b for a, b in zip(dif, dea)]


class Etf:
    def __init__(self, code, idx: Index | None = None, splits=None, dividends=None):
        rows = json.loads((DATA / f"etf_{code}.json").read_text())
        self.code = code
        self.dates = [r["date"] for r in rows]
        o = [r["open"] for r in rows]
        c = [r["close"] for r in rows]
        # detect splits vs index move
        self.detected = []
        factor = [1.0] * len(rows)
        splits = dict(splits or {})
        for i in range(1, len(rows)):
            ratio = c[i] / c[i - 1]
            if self.dates[i] in splits:
                self.detected.append((self.dates[i], splits[self.dates[i]]))
                continue
            if ratio < 0.6 or ratio > 1.6:
                ir = 1.0
                if idx and self.dates[i] in idx.pos and self.dates[i - 1] in idx.pos:
                    ir = idx.close[idx.pos[self.dates[i]]] / idx.close[idx.pos[self.dates[i - 1]]]
                k = ir / ratio
                splits[self.dates[i]] = round(k) if k > 1.5 else k
                self.detected.append((self.dates[i], splits[self.dates[i]]))
        # back-adjust: prices before split date divided by k
        f = 1.0
        adj = [1.0] * len(rows)
        for i in range(len(rows) - 1, -1, -1):
            adj[i] = f
            if self.dates[i] in splits:
                f /= splits[self.dates[i]]
        # dividends -> total return factor (reinvest at ex-date close)
        if dividends:
            g = 1.0
            for i in range(len(rows) - 1, -1, -1):
                adj[i] *= g
                if self.dates[i] in dividends:
                    g *= 1 - dividends[self.dates[i]] / (c[i] + dividends[self.dates[i]])
        self.open = [o[i] * adj[i] for i in range(len(rows))]
        self.close = [c[i] * adj[i] for i in range(len(rows))]
        self.raw_close = c
        self.pos = {d: i for i, d in enumerate(self.dates)}


def simulate(idx: Index, etf, target_fn, start, end, mode="close", fee=FEE, price_index=False):
    """target_fn(i) -> desired position 0/1 after close of index day i (called sequentially).
    Returns dict with total return, max drawdown, trades list, equity curve."""
    if price_index:
        days = [d for d in idx.dates if start <= d <= end]
        px_close = {d: idx.close[idx.pos[d]] for d in days}
        px_open = {d: idx.open[idx.pos[d]] for d in days}
        raw = px_close
    else:
        days = [d for d in etf.dates if start <= d <= end and d in idx.pos]
        px_close = {d: etf.close[etf.pos[d]] for d in days}
        px_open = {d: etf.open[etf.pos[d]] for d in days}
        raw = {d: etf.raw_close[etf.pos[d]] for d in days}
    cash, sh = 1.0, 0.0
    pos = 0
    pending = None
    eq, trades = [], []
    peak, mdd = 1.0, 0.0
    cur = None
    for n, d in enumerate(days):
        i = idx.pos[d]
        if mode in ("open", "nclose") and pending is not None:
            px = px_open[d] if mode == "open" else px_close[d]
            if pending == 1 and sh == 0:
                sh = cash / (px * (1 + fee)); cash = 0.0
                cur = dict(buy=d, bp=px, sig_buy=cur_sig)
            elif pending == 0 and sh > 0:
                cash = sh * px * (1 - fee); sh = 0.0
                cur.update(sell=d, sp=px, ret=px * (1 - fee) / (cur["bp"] * (1 + fee)) - 1)
                trades.append(cur); cur = None
            pending = None
        tgt = target_fn(i)
        if tgt != pos:
            pos = tgt
            if mode == "close":
                px = px_close[d]
                if tgt == 1:
                    sh = cash / (px * (1 + fee)); cash = 0.0
                    cur = dict(buy=d, bp=px, raw_bp=raw[d])
                else:
                    cash = sh * px * (1 - fee); sh = 0.0
                    cur.update(sell=d, sp=px, raw_sp=raw[d], ret=px * (1 - fee) / (cur["bp"] * (1 + fee)) - 1)
                    trades.append(cur); cur = None
            else:
                pending = tgt
                cur_sig = d
        v = cash + sh * px_close[d]
        eq.append(v)
        peak = max(peak, v)
        mdd = max(mdd, 1 - v / peak)
    return dict(ret=eq[-1] - 1, mdd=mdd, trades=trades, open_trade=cur, eq=eq, days=days)


def buy_hold(etf, start, end, fee=FEE):
    days = [d for d in etf.dates if start <= d <= end]
    c = [etf.close[etf.pos[d]] for d in days]
    sh = 1 / (c[0] * (1 + fee))
    peak, mdd = 0, 0
    for x in c:
        v = sh * x
        peak = max(peak, v)
        mdd = max(mdd, 1 - v / peak)
    return sh * c[-1] - 1, mdd


def fmt(r):
    t = r["trades"]
    w = sum(1 for x in t if x["ret"] > 0)
    return f"ret {r['ret']*100:+8.2f}%  mdd {r['mdd']*100:5.2f}%  trades {len(t):3d} (win {w})" + ("  +open" if r["open_trade"] else "")


# ------------------------------------------------------------------ strategies
def cross_ma(idx: Index, tf, p, mas=(), mode="exit", start_idx=0, confirm=1, reentry=None, trail=None):
    """Generic: MACD new golden cross entry; dead cross exit; optional MA filter.
    mode: 'none' | 'exit' | 'inout'.  confirm: consecutive closes below MA needed to exit."""
    st = dict(pos=0, entry=-1, below=0, locked=False, peak=0.0, n_re=0)
    dh = idx.dhist(p) if tf == "D" else None
    ma = [idx.ma(n) for n in mas]

    def red(i):
        return dh[i] > 0 if tf == "D" else idx.wk_red(i, p)

    def new_cross(i):
        if tf == "D":
            return i > 0 and dh[i] > 0 and dh[i - 1] <= 0
        return idx.week_end[i] and idx.wk_red(i, p) and not idx.wk_prev_red(i, p) and idx.wk_of_day[i] >= 1

    def line(i):
        vals = [m[i] for m in ma if m[i] is not None]
        return max(vals) if vals else None

    def fn(i):
        if i < start_idx:
            return 0
        ln = line(i) if mode != "none" else None
        if st["pos"] == 0:
            if not red(i):
                st["locked"] = False
            if new_cross(i):
                st["locked"] = False
                if mode == "inout" and ln is not None and idx.close[i] < ln:
                    return 0
                st.update(pos=1, entry=i, below=0, peak=idx.close[i])
            elif st["locked"] and red(i):
                if reentry == "breakout" and idx.close[i] > st["peak"]:
                    st.update(pos=1, entry=i, below=0, peak=idx.close[i], locked=False)
                    st["n_re"] += 1
                elif reentry == "reclaim" and ln is not None and idx.close[i] >= ln:
                    st.update(pos=1, entry=i, below=0, peak=idx.close[i], locked=False)
                    st["n_re"] += 1
        else:
            st["peak"] = max(st["peak"], idx.close[i])
            if not red(i):
                st["pos"] = 0
            elif trail and idx.close[i] < st["peak"] * (1 - trail):
                st.update(pos=0, locked=True)
            elif ln is not None and i > st["entry"]:
                if idx.close[i] < ln:
                    st["below"] += 1
                    if st["below"] >= confirm:
                        st.update(pos=0, locked=True)
                else:
                    st["below"] = 0
        return st["pos"]

    fn.state = st
    return fn


def chip_switch(idx, pct, dp=(12, 26, 9), wp=(12, 26, 9), thr=70.0, ma_n=20, start_idx=0, thr_low=None,
                ma_all=False, min_dwell=0):
    """Valuation switch: weekly bar when not rich, daily bar when rich. thr_low adds hysteresis."""
    dh = idx.dhist(dp)
    ma = idx.ma(ma_n) if ma_n else None
    st = dict(orig=0, pos=0, entry=-1, high=None, since=0, log=[])

    def fn(i):
        if i < start_idx:
            return 0
        p = pct[i]
        if p is None:
            high = False
        elif thr_low is None or st["high"] is None:
            high = p >= thr
        else:
            high = (p >= thr_low) if st["high"] else (p >= thr)
        if st["high"] is not None and high != st["high"] and st["since"] < min_dwell:
            high = st["high"]
        st["since"] = st["since"] + 1 if high == st["high"] else 0
        switched = st["high"] is not None and high != st["high"]
        st["high"] = high
        sel = dh[i] > 0 if high else idx.wk_red(i, wp)
        prev = st["orig"]
        st["orig"] = 1 if sel else 0
        if not sel:
            if st["pos"]:
                st["log"].append((idx.dates[i], "switch" if switched else "dead"))
            st["pos"] = 0
        elif prev == 0:
            st.update(pos=1, entry=i)
            st["log"].append((idx.dates[i], "switch-in" if switched else "cross-in"))
        elif st["pos"] == 1 and ma and (high or ma_all) and i > st["entry"] and idx.close[i] < ma[i]:
            st["pos"] = 0
            st["log"].append((idx.dates[i], "ma"))
        return st["pos"]

    fn.state = st
    return fn


def comm(idx, pct, wp=(10, 20, 7), thr=70.0, ma_long=60, ma_high=20, use_kdj=False, kdj_n=9, start_idx=0):
    ml = idx.ma(ma_long) if ma_long else None
    mh = idx.ma(ma_high) if ma_high else None
    st = dict(pos=0, entry=-1, log=[])

    def fn(i):
        if i < start_idx:
            return 0
        wred = idx.wk_red(i, wp)
        if st["pos"] == 0:
            if idx.week_end[i] and wred and not idx.wk_prev_red(i, wp):
                st.update(pos=1, entry=i)
        else:
            high = pct is not None and pct[i] is not None and pct[i] >= thr
            why = None
            if not wred:
                why = "wdead"
            elif i > st["entry"]:
                if use_kdj and not idx.wk_kd_ok(i, kdj_n):
                    why = "kdj"
                elif ml and idx.close[i] < ml[i]:
                    why = "ma60"
                elif mh and high and idx.close[i] < mh[i]:
                    why = "ma20"
            if why:
                st["pos"] = 0
                st["log"].append((idx.dates[i], why))
        return st["pos"]

    fn.state = st
    return fn


def takeover(idx, pct, dp=(6, 13, 5), wp=(12, 26, 9), n_green=2, thr=70.0, ma_n=5, use_kdj=False, kdj_n=9,
             takeover_on=True, start_idx=0, switch_entry=True, extra_exit=None):
    """Daily entry, weekly takeover when not rich; daily + MA when rich (588170 / 159530 handbooks)."""
    dh = idx.dhist(dp)
    ma = idx.ma(ma_n) if ma_n else None
    st = dict(orig=0, pos=0, entry=-1, log=[], tk_days=0)

    def fn(i):
        if i < start_idx or i == 0:
            return 0
        high = pct is not None and pct[i] is not None and pct[i] >= thr
        dred = dh[i] > 0
        gc = dred and dh[i - 1] <= 0
        prev = st["orig"]
        why = None
        if not high:
            new_wdc = idx.week_end[i] and not idx.wk_red(i, wp) and idx.wk_prev_red(i, wp)
            if new_wdc:
                orig, why = 0, "wdead"
            elif prev == 0:
                orig = 1 if gc else 0
            elif dred:
                orig = 1
            else:
                tk = takeover_on and idx.wk_red(i, wp) and (not use_kdj or idx.wk_kd_ok(i, kdj_n))
                if tk:
                    orig = 1
                    st["tk_days"] += 1
                else:
                    cnt, j = 0, i
                    while j >= 0 and dh[j] <= 0:
                        cnt += 1
                        j -= 1
                    orig = 0 if cnt >= n_green else 1
                    why = "green"
        else:
            if prev == 0 and dred and not gc and not switch_entry:
                orig = 0
            else:
                orig = 1 if dred else 0
            why = "high-green"
        st["orig"] = orig
        if orig == 0:
            if st["pos"]:
                st["log"].append((idx.dates[i], why))
            st["pos"] = 0
        elif prev == 0:
            st.update(pos=1, entry=i)
        elif st["pos"] == 1 and i > st["entry"]:
            if ma and high and idx.close[i] < ma[i]:
                st["pos"] = 0
                st["log"].append((idx.dates[i], "ma"))
            elif extra_exit and extra_exit(i, st):
                st["pos"] = 0
                st["log"].append((idx.dates[i], "extra"))
        return st["pos"]

    fn.state = st
    return fn
