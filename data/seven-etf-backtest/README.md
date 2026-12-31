# 七只 ETF 回测数据分档

本目录只放七对「指数 + ETF」的回测输入。手册正文仍在 `docs/`，这里不放手册、不改手册。

观察台配置继续用 `data/monitor/` 和 `data/swing/`。回测序列不要写进那两处。

## 来源标签

Wind PE、手册 xushilu PE、中证 PE 是三套不同序列。

- 手册估值来源是 xushilu（Balanced Portfolio）PE-TTM 整体法，文件在 `valuation/xushilu/`，`source=xushilu`，`series=pe_ttm_aggregate`。
- 已保存的对照估值是 Wind PE，文件在 `valuation/wind/`，`source=wind`，`series=wind_pe`。
- 中证 PE 若以后要留敏感性账，另开 `valuation/csindex/`，标签写中证。

不得把 Wind 或中证改名为 xushilu，也不得互相覆盖。Wind 不是 xushilu。

## 缺日

缺日只登记在 `missing-days.csv`，不插值，不拿相邻日价格或 PE 填。

`label` 只允许：

| 标签 | 含义 |
| --- | --- |
| `CLOSED` | 交易所休市，本来不应有行情或估值 |
| `WIND_GAP` | 该交易日 Wind 未给出 PE |
| `XUSHILU_GAP` | 该交易日 xushilu 未给出 PE |
| `XUSHILU_UNAVAILABLE` | 取数时源不可用，整段未取得 |
| `INDEX_GAP` | 指数交易日缺 bar |
| `ETF_GAP` | ETF 交易日缺 bar |
| `NOT_FETCHED` | 尚未重取 |
| `WIND_CREDIT_EXHAUSTED` | 因 Wind 积分不足未取到 |

`calendar/sse-szse-closed.csv` 目前只收录仓库 `data/monitor/market_calendar.json` 已有的休市日，覆盖 2023-01-02 至 2026-10-07。更早年份的休市日本步不补造。

本步已写入的 Wind 缺日来自计划第 3.1 节，包括用户点名的 000685 窗口，以及计划另列的 000685 缺日：2024-07-29 至 07-31、2024-12-30 至 12-31、2025-10-29 至 10-31。000685 这 33 个交易日因 Wind 积分不足未补到，标签为 `WIND_CREDIT_EXHAUSTED`。000685 在这些缺日补齐前保持不完整。

指数与 ETF 已取日线后登记的缺口：

- `980018` 缺 2026-12-31，标签 `INDEX_GAP`。国证官网日线截至 2026-12-30。未另写 Wind 文件，未补造。
- `512100` 缺 2022-09-02，标签 `ETF_GAP`。手册写明当日无 ETF 成交。未补造。

四条手册 xushilu 序列取数时源不可用，整段未取得，标签 `XUSHILU_UNAVAILABLE`。未创建假 PE 文件，也未用 Wind PE 顶替。

## 列约定

指数日线 `index/*.daily.csv`：

```text
date,open,high,low,close,volume,amount,source,source_symbol,retrieved_at
```

- `date` 为 `YYYY-MM-DD`
- 价格保持来源原值，不复权、不四舍五入后再存
- `volume`：950125 必须有，对应手册 `tradingVol`；其他指数有则写，无则空
- `source`：`csindex` / `cnindex` / `wind`，与文件名一致
- `retrieved_at`：北京时间 ISO 时间

ETF 日线 `etf/*.daily.csv` 列名相同。存新浪原始价。拆份、分红只写 `corporate-actions.csv`，不改日线历史价。

估值：

```text
date,pe,source,series,retrieved_at
```

不在估值文件里预计算分位。分位仍按各手册窗口、用前一交易日、不四舍五入。

四份 Wind PE 从项目库已保存 CSV 复制而来。源文件只有 `date,pe`，没有原取数时间，因此 `retrieved_at` 写本次归档时间，四份文件共用同一时间戳。`source=wind`，`series=wind_pe`。缺日不插入假行。

`pairs.csv` 列：`etf,index,handbook,index_source,etf_source,valuation_handbook,valuation_wind_file`

`manifest.json` 记录每个文件的路径、来源、首末日、行数、缺日数、SHA-256、取数时间。不写密钥、token、账号。

## 预热起点

除 950125 外，指数预热起点按手册原文。

950125：手册 `docs/588170-macd-v3.md` 只写「使用中证指数 `950125` 历史收盘序列预热」，未给起点日期。手册里出现的最早指数窗口是接管对照 2020-07-01 至 2026-12-29；绿柱统计自 2021 年首个交易日。不得把 2026 年 Wind 账的 `2020-01-02` 记成手册预热起点。本次归档保留中证已给出的基日 bar：2019-12-31，收盘 1000.0。

`000852` 按手册剔除 2018-06-18 休市重复值。

## 当前状态

七条指数日线、七只 ETF 日线已落入 `index/` 与 `etf/`。四份 Wind PE 已落入 `valuation/wind/`，标签为 Wind。四条 xushilu PE 仍不可用，`valuation/xushilu/` 仍为空目录，未创建假 PE 文件。

指数日线：

| 文件 | 行数 | 首日 | 末日 | 缺日 |
| --- | ---: | --- | --- | ---: |
| `index/950125.csindex.daily.csv` | 1698 | 2019-12-31 | 2026-12-31 | 0 |
| `index/000685.csindex.daily.csv` | 1698 | 2019-12-31 | 2026-12-31 | 0 |
| `index/931160.csindex.daily.csv` | 1909 | 2019-02-22 | 2026-12-31 | 0 |
| `index/000852.csindex.daily.csv` | 5343 | 2005-01-04 | 2026-12-31 | 0 |
| `index/980022.cnindex.daily.csv` | 2917 | 2014-12-31 | 2026-12-31 | 0 |
| `index/980018.cnindex.daily.csv` | 5342 | 2005-01-04 | 2026-12-30 | 1 |
| `index/980080.cnindex.daily.csv` | 3400 | 2012-12-31 | 2026-12-31 | 0 |

ETF 日线：

| 文件 | 行数 | 首日 | 末日 | 缺日 |
| --- | ---: | --- | --- | ---: |
| `etf/588170.sina.daily.csv` | 424 | 2025-04-08 | 2026-12-31 | 0 |
| `etf/159530.sina.daily.csv` | 715 | 2024-01-18 | 2026-12-31 | 0 |
| `etf/588200.sina.daily.csv` | 1017 | 2022-10-26 | 2026-12-31 | 0 |
| `etf/515880.sina.daily.csv` | 1774 | 2019-09-06 | 2026-12-31 | 0 |
| `etf/159206.sina.daily.csv` | 440 | 2025-03-14 | 2026-12-31 | 0 |
| `etf/512100.sina.daily.csv` | 2468 | 2016-11-04 | 2026-12-31 | 1 |
| `etf/159259.sina.daily.csv` | 326 | 2025-08-28 | 2026-12-31 | 0 |

Wind PE：

| 文件 | 行数 | 首日 | 末日 | 缺日 |
| --- | ---: | --- | --- | ---: |
| `valuation/wind/950125.wind.pe.csv` | 432 | 2025-03-26 | 2026-12-31 | 0 |
| `valuation/wind/980022.wind.pe.csv` | 1210 | 2021-12-23 | 2026-12-31 | 8 |
| `valuation/wind/931160.wind.pe.csv` | 1209 | 2021-12-22 | 2026-12-31 | 10 |
| `valuation/wind/000685.wind.pe.csv` | 1075 | 2022-06-13 | 2026-12-31 | 33 |

`000685.wind.pe.csv` **不完整**。33 个缺日标签为 `WIND_CREDIT_EXHAUSTED`，补齐前不得当成完整序列。

588200 的 2026 年 Wind 回测因积分用尽未完成。000685 Wind PE 不完整。数据和积分恢复前，该回测保持未完成。

159206、512100、159259 手册不用估值。563300 / 932000 不纳入。
