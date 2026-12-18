PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS companies (
  symbol TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  cap TEXT NOT NULL CHECK(cap IN ('Large Cap','Mid Cap','Small Cap','Micro Cap'))
);
CREATE TABLE IF NOT EXISTS financial_quarters (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  symbol TEXT NOT NULL REFERENCES companies(symbol),
  quarter TEXT NOT NULL,
  revenue REAL,
  growth REAL,
  margin REAL,
  eps REAL,
  financial_source TEXT,
  announcement_date TEXT,
  source_payload_json TEXT NOT NULL,
  UNIQUE(symbol,quarter)
);
CREATE TABLE IF NOT EXISTS segment_models (
  cap TEXT PRIMARY KEY,
  payload_json TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS holdout_cases (
  symbol TEXT PRIMARY KEY REFERENCES companies(symbol),
  payload_json TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS future_forecasts (
  symbol TEXT PRIMARY KEY REFERENCES companies(symbol),
  payload_json TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS experiments (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  symbol TEXT NOT NULL REFERENCES companies(symbol),
  cap TEXT NOT NULL,
  feature_vector_json TEXT NOT NULL,
  predictions_json TEXT NOT NULL,
  reliability_json TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_quarters_symbol ON financial_quarters(symbol,quarter);
CREATE INDEX IF NOT EXISTS idx_company_cap ON companies(cap);
CREATE INDEX IF NOT EXISTS idx_experiments_latest ON experiments(created_at DESC);

-- Educational extension: 48 companies and 38 observed held-out earnings events.
CREATE TABLE IF NOT EXISTS company_roster (
 symbol TEXT NOT NULL,
 dataset TEXT NOT NULL,
 name TEXT NOT NULL,
 cap TEXT NOT NULL,
 sector TEXT,
 track TEXT,
 payload_json TEXT NOT NULL,
 PRIMARY KEY(symbol,dataset)
);
CREATE TABLE IF NOT EXISTS earnings_events (
 event_id TEXT PRIMARY KEY,
 symbol TEXT,
 reaction_date TEXT,
 actual_return_pct REAL,
 evidence_status TEXT,
 payload_json TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS audience_rounds (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 created_at TEXT DEFAULT CURRENT_TIMESTAMP,
 track TEXT NOT NULL,
 winner TEXT NOT NULL,
 human_error REAL,
 ai_error REAL
);
