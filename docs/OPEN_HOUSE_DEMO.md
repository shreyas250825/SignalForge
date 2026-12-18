# SignalForge PRO 7.1 — Open House Demonstration Script
**Duration: 3 minutes** | For Class 11–12 students + Engineering faculty judges

---

## LAUNCH CHECKLIST (before visitors arrive)

1. Run `START_WINDOWS.bat` — wait for "Application startup complete"
2. Open Chrome → `http://127.0.0.1:4280/game.html`
3. Open second tab → `http://127.0.0.1:4280` (original trading terminal)
4. Set zoom to 110% for projector; press **F11** in the app for Presentation Mode
5. Click **Start Introduction** once to warm up speech synthesis voices
6. Click **Skip Introduction** to return to the Mode Selector
7. Ensure Ollama is running (`START_OLLAMA_WINDOWS.bat`) for live AI answers

**Keyboard shortcuts:**
- `F5` / `Escape` — Stop narration
- `F11` — Toggle Presentation Mode (larger text for projector)

---

## MINUTE 1 — OPENING INTRODUCTION (0:00–1:00)

### Action: Show intro screen at `http://127.0.0.1:4280/game.html`

Point to the professional intro screen:
> "This is SignalForge PRO 7.1 — an AI-powered financial analytics research platform our team built for the seventh-semester Machine Learning project."

Click **Start Introduction**.

The female presenter video plays alongside voice narration covering:
- What SignalForge is
- The research problem
- How ML enters the picture
- Why it matters

The narration is approximately 60–90 seconds. Subtitles appear at the bottom.

> "The system uses real historical data from NSE-listed companies — no fabricated prices. All results you see are from actual research outcomes."

When narration completes, click **Enter Platform**.

---

## MINUTE 2 — INTERACTIVE SIMULATION (1:00–2:00)

### Action: Select "Learning Experience" mode

The Architecture Walkthrough appears. Click **Skip Walkthrough** to go directly to the simulation, or spend 20 seconds showing one stage:

> "Here is the actual implemented pipeline — financial data, preprocessing, feature engineering, ML models, evaluation."

Click any stage to show the technical detail. Click **Begin Simulation**.

### Stage 1 — Company Selection (10 seconds)
Click **INDIGO** (IndiGo Airlines).

### Stage 2 — Event Selection (10 seconds)
Click the most recent earnings event.

### Stage 3 — Prediction (20 seconds)
> "Before seeing the ML model's prediction, make your own decision. Based on these financial indicators — did the stock go up, down, or stay flat?"

Let a visitor click one of the three options. Click **Submit Prediction**.

### Stage 4 — AI Analysis (10 seconds)
> "Now the ML model reveals its prediction — trained on 107 historical events, never having seen this particular event."

Show the comparison of human vs. model prediction.

### Stage 5 — Historical Outcome (10 seconds)
Click **Reveal Historical Outcome**.

> "The actual historical result was [read number]%. The model's error was [X] percentage points. Your error was [Y] percentage points."

---

## MINUTE 3 — TECHNICAL EVALUATION (2:00–3:00)

### Action: Click "Technical Evaluation" tab

> "Let me now show the research evidence."

Point to the **Regression Results** table:
> "The Mean Baseline achieved 2.86 percentage points validation MAE — it outperformed Ridge, Random Forest and Gradient Boosting. This is a known result with small noisy financial datasets."

Point to **Validation Strategy**:
> "Chronological split — no shuffling, no lookahead bias. Test set results reported after model selection."

### Action: Click "AI Assistant" tab

Type or say: *"Why was the Mean Baseline selected over Ridge Regression?"*

> "And this is our local AI assistant powered by Ollama — running completely offline, no cloud APIs."

The AI explains the validation-based selection criterion in real time.

---

## CLOSING STATEMENT

> "SignalForge is not a trading system — it is a research platform that demonstrates both what machine learning can and cannot do with financial data. The original trading terminal at port 4280 shows the full OHLCV charts, YoY intelligence, Scenario Studio and Model Arena."

Switch to the trading terminal tab to show professional charts if time permits.

---

## RECOVERY NOTES

| Issue | Fix |
|-------|-----|
| Speech not starting | Chrome requires user gesture — click Start Introduction first |
| Ollama answer slow | Pre-warm by asking one question before visitors arrive |
| Wrong event result | All results are real historical data — that is the honest answer |
| Browser cached old JS | Ctrl+Shift+R (hard reload) |
| Port 4280 busy | Close old server window, re-run START_WINDOWS.bat |
| Presentation mode text too large | Press F11 again to toggle back to normal |

---

## KEY TALKING POINTS FOR JUDGES

| Claim | Evidence |
|-------|---------|
| Chronological validation | 107 train / 19 val / 38 test, no shuffle |
| No data leakage | Reaction-day prices excluded from all features |
| Honest evaluation | Mean Baseline selected on validation MAE, not test |
| Real data only | 16,091 OHLCV bars from Yahoo Finance executed Colab |
| Offline operation | No internet, CDN, cloud API or npm required |
| React 16.0 | No build step — vanilla JS class components |
