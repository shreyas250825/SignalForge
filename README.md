# SignalForge PRO 7.1 — Financial Intelligence Platform

**Seventh-semester ECE Machine Learning open-house project · 19 December 2026**

Offline-ready **React frontend + FastAPI backend + SQLite database + trained ML artifacts + optional local Ollama**. Version 7.1 is a complete professional redesign with Bloomberg-style UI, female presenter introduction, interactive human-vs-machine simulation, technical evaluation dashboard, and AI research assistant.

## Quick Start on Windows

1. Extract the **entire** ZIP into a folder.
2. Install Python 3.11+ if needed (tick *Add Python to PATH*).
3. Double-click `INSTALL_WINDOWS.bat` **once while online**.
4. Close any old SignalForge application using **port 4280**.
5. Double-click `START_WINDOWS.bat`.
6. Open Chrome:
   - **Interactive Platform (7.1):** http://127.0.0.1:4280/game.html ← **Start here for open house**
   - **Professional Trading Terminal:** http://127.0.0.1:4280/

No Node.js, npm, cloud API, or internet required after installation.

**Keyboard shortcuts (game page):**
- `Escape` / `F5` — Stop narration
- `F11` — Toggle Presentation Mode (larger text for projector)

## What's in Version 7.1

| Feature | Description |
|---------|-------------|
| **Professional UI** | Bloomberg-inspired dark navy design. Lucide SVG icons. No emojis. No cartoon elements. |
| **Female Presenter Intro** | Real video (`Female Interviewer.mp4`) with 9-segment voice narration, subtitles, volume control, skip/replay. |
| **Mode Selector** | Learning Experience (students) or Technical Evaluation (judges). |
| **Architecture Walkthrough** | 7-stage clickable pipeline with actual implementation details. |
| **Human vs Machine Simulation** | 5-stage simulation: company → event → prediction → AI analysis → historical outcome. |
| **Technical Evaluation Dashboard** | Real model metrics (MAE, RMSE, accuracy, F1), chronological validation, limitations table. |
| **Performance Analytics** | Session scores, comparative accuracy, official research metric context. |
| **AI Research Assistant** | Ollama (llama3:latest) with offline fallback. Voice input. Thinking-monologue stripped. |
| **Presentation Mode** | F11 toggle — larger text and controls for projector display. |

## Actual Research Results

| Model | Val MAE | Test MAE | Test RMSE | Dir. Accuracy |
|-------|---------|----------|-----------|---------------|
| **Mean Baseline** *(selected)* | **2.86 pp** | **3.48 pp** | **5.31 pp** | 36.8% |
| Ridge Regression | 3.69 pp | 3.82 pp | 5.52 pp | 60.5% |
| Random Forest | 3.81 pp | 3.59 pp | 5.53 pp | 57.9% |
| Gradient Boosting | 3.73 pp | 4.02 pp | 5.88 pp | 44.7% |

**Classification:** Random Forest Classifier — 50.0% accuracy, macro-F1: 0.365 (38 test events)



| Feature | Description |
|---|---|
| **Mode Selector** | Student Experience or Judge/Research Mode on first load |
| **Professor Profit** | Animated SVG AI guide with voice narration, blinking, expressions, floating panel |
| **60-Second Explainer** | 6-scene animated stock market walkthrough with speech and skip option |
| **Beat the AI Game** | Pick a real company → historical event → predict → see AI's prediction → dramatic reveal |
| **Voice System** | Browser SpeechSynthesis narration, subtitles, mute, repeat, speed control |
| **Ollama Chat** | Grounded Q&A via local Ollama (qwen3:4b) with offline fallback; thinking-monologue stripped |
| **Voice Input** | Microphone button using browser SpeechRecognition → Ollama answer |
| **Judge Mode** | ML methodology panel: metrics, splits, architecture, Transformer benchmark |
| **Scoreboard** | Session-level Human vs AI score, streak tracker, leaderboard |
| **Presentation Mode** | Larger text/controls for projector display |



## Start on Windows (recommended)

1. Extract the **entire** ZIP into a folder. Do not run a `.bat` file inside the ZIP preview.
2. Install Python 3.11+ if needed (tick *Add Python to PATH*).
3. Double-click `INSTALL_WINDOWS.bat` **once while online**. Installs FastAPI/Uvicorn/Pydantic.
4. Close any old SignalForge application using **port 4280**.
5. Double-click `START_WINDOWS.bat`. Keep its black command window open.
6. In Chrome open **http://127.0.0.1:4280/**. No Node.js, npm, cloud API, or internet required for ordinary demo use.

To run the offline self-test (no internet), double-click `VERIFY_WINDOWS.bat`.

### On macOS / Linux

```bash
python3 -m pip install -r backend/requirements.txt
sh START_MAC_LINUX.sh
```

## What is different from the old version?

| Professional module | Live functionality | Evidence |
|---|---|---|
| **Trading Desk** | Candlesticks/line, 1M–ALL ranges, SMA20/SMA50, RSI14, volume, historical earnings markers, hover OHLC, watchlist | 16,091 daily OHLCV observations for 19 stocks (2023–2026) |
| **YoY Intelligence** | Actual yearly comparison of revenue and PAT; quarterly revenue chart; 252-session observed-price growth | 48 sourced financial records covering four Set 11 companies; 19 observed price series |
| **Earnings Replay** | Student/judge predicts return before observing the reaction candle; frozen ML forecast versus historical outcome | 38 held-out market-reaction events |
| **Model Arena** | Regression/3-class classification metrics, MAE graphs, prediction scatter, per-event error plot; Transformer benchmark | Chronological 107/19/38 event-model split and separate Transformer holdout |
| **Scenario Studio** | Slider-controlled Ridge, RF, Logistic and RF classification predictions; backend verification and SQLite storage | Exported real fitted parameters from 24 Set 2 companies |
| **Company Universe** | Search/filter 48 companies, inspect actual coverage, open available price charts | Combined Set 2 + Set 11 rosters |
| **Ask the Analyst** | Natural-language finance explanations, with optional Ollama or offline knowledge fallback | LLM only explains; never generates numeric return forecasts |
| **Research & Evidence** | Inspect model selection, source levels, source CSVs, and leakage prevention | Saved research notebooks, datasets and Python training code |

**Research source note:** The price-history charts reconstruct OHLC and volume from the originally downloaded CSVs, **not** from synthetic or randomly generated candlesticks. This is a historical data snapshot ending **16 December 2026** and **not a real-time quote service**. Daily OHLCV is from the user's executed historical Yahoo Finance/Colab outputs; dividend/split adjustment follows those source records. Earnings filing links derive from exchange archive metadata and original PDFs were not all manually inspected.

### Model tracks — do not confuse them

**Track 1: Earnings-event stock return**
- Fitted: Mean Baseline, Ridge, Random Forest Regressor, Gradient Boosting Regressor, Logistic Regression Classifier, Random Forest Classifier.
- Inputs are pre-earnings price/volume features; event day return is target.
- `107` training, `19` validation, `38` held-out test events; 233 extracted event windows before feature completeness filters.
- Validation selected **Mean Baseline**; it achieved **3.48 percentage-point test MAE**, while RF directional classification achieved **50.0%** on three classes. It is a research comparison, not evidence of profitable trading.

**Track 2: Quarterly corporate financial growth**
- Fitted cap-category models: Ridge Regression, Random Forest Regression, Logistic Regression, Random Forest Classification, 24 companies across four assigned cap classes.
- Target: **next-quarter QoQ revenue growth**, not stock price and not the YoY descriptive graph.
- Experimental shared Temporal Transformer: `8.569 pp` MAE on 24-sequence holdout, with similarly performing matched Ridge and limited sample size; reference research only, not live prediction.

**Year-over-year analyses** use observed price series and quarterly report fundamentals. Four quarterly intervals must be present before true revenue YoY can be computed. No missing financial history is invented.

## Project layout

```
frontend/
  index.html            Bundled React runtime, loads local CSS + JS
  src/app.js            Trading chart, YoY lab, replay, model arena, studio, audience tools
  src/styles.css        Responsive professional dark trading-terminal design
  public/vendor/        Offline React / ReactDOM runtime and license
backend/
  app/main.py           Existing ML/growth/Ollama APIs + local frontend server
  app/terminal.py       SQLite-backed historical prices, financials, indicators, paper trades
  app/showcase.py       Historical ML challenge, anonymous leaderboard, coach
  app/inference.py      Real exported fitted model parameter inference
  data/                 Frozen holdout results and source JSON/CSVs
database/
  signalforge.sqlite3   SQLite data, including 16k daily candles and 48 fundamentals
  ohlcv/                Original 19 per-symbol CSVs (not resampled or fabricated)
  source_set11_financials.csv
ml/
  train_event_models.py  Reproducible scikit-learn event-model trainer
  event_model_artifacts/ Serialized fitted models and challenge JSON
  reference_experiments.py, export_models.py, notebook
research/                Set11 executed notebook/workbook, Set2 research ZIP, experiment outputs
docs/                    Professional preview screenshots, demo notes and technical audit
scripts/                 Offline self-test
```

## Suggested judge path (4 minutes)

1. Open **Trading Desk** → choose IndiGo or Britannia → hover a candle and switch between 3M/1Y. Show *actual* OHLCV and volume.
2. Click **YoY Intelligence** → compare 2026 revenue with the same quarter in 2025. Clarify sales versus share price.
3. Open **Earnings Replay** → give the judge 15 seconds to guess a historical earnings-day return → reveal the actual outcome and compare errors.
4. Open **Model Arena** → show genuine test MAE, classification confusion/errors and why the simpler baseline won validation.
5. If time remains, open **Scenario Studio** and move financial sliders while the fitted numerical models recompute.

## Reproducibility / what is not claimed

- No live stock trading, no account login, no order routing, no brokerage integration.
- Trading Desk's "paper trade" uses recorded **historical closing prices**, excludes taxes, slippage and costs, and is educational only.
- A qualitative label "institutional accumulation" is a rules-based **proxy**; it does not prove actual institutional activity.
- Event timestamps are from NSE archive metadata; original PDFs have not all been audited.
- Earlier Set 2 financial numbers are user-provided with source links; do not treat all accounting measures as directly comparable across banks and nonbanks.
- An advanced-looking interface is not proof that prediction is reliable. Out-of-sample metrics and errors are visible in the model arena.

### API endpoints

- `/docs` — FastAPI interactive documentation
- `/api/terminal/overview` — 48 companies, actual source-coverage flags
- `/api/terminal/prices/{symbol}` — actual historical daily OHLCV, SMA20, SMA50, RSI14
- `/api/terminal/financials/{symbol}` — sourced quarterly financials, true YoY growth where available
- `/api/terminal/model-evidence` — real frozen holdout metrics and predictions
- `/api/terminal/paper-trades` — historical retrospective paper trade calculations
- `/api/bootstrap` and `/api/predict` — fitted category financial growth model inference
- `/api/play/overview`, `/api/play/events/{event_id}/reveal`, `/api/play/rounds` — judge challenge and scorekeeping

Built from the original uploaded SignalForge frontend/backend/database package and additional executed Set 11 historical data. Do not rename or move internal files independently of the ZIP extraction.
