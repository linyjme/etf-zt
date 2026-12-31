# 七只 ETF 回测数据分档

本目录只放七对「指数 + ETF」的回测输入。手册正文仍在 `docs/`，这里不放手册、不改手册。

观察台配置继续用 `data/monitor/` 和 `data/swing/`。回测序列不要写进那两处。

## 来源标签

Wind PE、手册 xushilu PE、中证 PE 是三套不同序列。

- 手册估值来源是 xushilu（Balanced Portfolio）PE-TTM 整体法，文件在 `valuation/xushilu/`，`source=xushilu`，`series=pe_ttm_aggregate`。
- 已保存的对照估值是 Wind PE，文件在 `valuation/wind/`，`source=wind`，`series=wind_pe`。
- 中证 PE 若以后要留敏感性账，另开 `valuation/csindex/`，标签写中证。

不得把 Wind 或中证改名为 xushilu，也不得互相覆盖。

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

本步已写入的 Wind 缺日来自计划第 3.1 节，包括用户点名的 000685 窗口，以及计划另列的 000685 缺日：2024-07-29 至 07-31、2024-12-30 至 12-31、2025-10-29 至 10-31。000685 在这些缺日补齐前保持不完整。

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

950125：手册 `docs/588170-macd-v3.md` 只写「使用中证指数 `950125` 历史收盘序列预热」，未给起点日期。手册里出现的最早指数窗口是接管对照 2020-07-01 至 2026-12-29；绿柱统计自 2021 年首个交易日。不得把 2026 年 Wind 账的 `2020-01-02` 记成手册预热起点。

## 当前状态

四份 Wind PE 已落入 `valuation/wind/`，标签为 Wind。指数日线、ETF 日线、xushilu PE 尚未重取，这些序列在 `manifest.json` 里仍标 `NOT_FETCHED`。`index/`、`etf/`、`valuation/xushilu/` 目前仍为空目录。

| 文件 | 行数 | 首日 | 末日 | 缺日 |
| --- | ---: | --- | --- | ---: |
| `valuation/wind/950125.wind.pe.csv` | 432 | 2025-03-26 | 2026-12-31 | 0 |
| `valuation/wind/980022.wind.pe.csv` | 1210 | 2021-12-23 | 2026-12-31 | 8 |
| `valuation/wind/931160.wind.pe.csv` | 1209 | 2021-12-22 | 2026-12-31 | 10 |
| `valuation/wind/000685.wind.pe.csv` | 1075 | 2022-06-13 | 2026-12-31 | 33 |

`000685.wind.pe.csv` **不完整**。用户点名缺口和计划另列缺日仍在 `missing-days.csv`，补齐前不得当成完整序列。

588200 的 2026 年 Wind 回测因积分用尽未完成。000685 Wind PE 不完整。数据和积分恢复前，该回测保持未完成。

159206、512100、159259 手册不用估值。563300 / 932000 不纳入。
