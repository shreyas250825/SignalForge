# SignalForge PRO — Four-minute judge demonstration

**00:00–00:30 — Hook**

"Every day's price is a story. These candlesticks are actual historical opens, highs, lows and closes — not drawing exercises. Can we use financial data and machine learning to make sense of earnings moves?"

Open *Trading Desk* and hover an IndiGo candle. Show open/high/low/close and the volume bar. Click 1Y, then toggle SMA20/SMA50.

**00:30–01:10 — Introduce YoY**

Switch to *YoY Intelligence*. Select Britannia or IndiGo. Show that year-over-year compares a quarter with the **same quarter last year**. Say "Stock returns and sales growth measure different things; we don't mix their labels."

**01:10–02:20 — Judge participates**

Switch to *Earnings Replay*. Select a mystery historical event, ask the judge to move the return slider, and click **REVEAL**. The reaction-session candle is withheld until the answer. Compare their absolute error against the frozen model's error. Scoreboard stores anonymous round results in SQLite.

**02:20–03:20 — Real Machine Learning**

Open *Model Arena*. Explain chronological train/validate/test (107 / 19 / 38). Show held-out scatter and model error bars. Be prepared for the fact the **mean baseline** is the validation-selected regression model; it is a strength that the research does not hide weaker models. Mention Ridge, Random Forest, Gradient Boosting and the experimental Transformer on a **separate revenue-growth task**.

**03:20–04:00 — Technical proof**

Open *Scenario Studio*. Change a financial indicator and let fitted-model numerical outputs move. Verify with Python API and save one experiment. Open `http://127.0.0.1:4280/docs` or show `database/signalforge.sqlite3`. Conclude: "SignalForge is a research workstation: source data, explainable models, honest holdout results and a hands-on learning experience."

## If an examiner challenges data integrity

- Price chart is a 16,091-row historical downloaded OHLCV dataset for 19 NSE stocks.
- Quarterly financial YoY displays only four companies with enough sourced history. The other roster companies are not assigned fake values.
- Source equities' price history ends December 16, 2026; there are no live prices.
- Earnings PDF metadata is available, but original filings have not all been individually audited.
- Model comparisons use real saved holdout results; a negative R²/weak accuracy should be presented as a measured limitation, not hidden.
