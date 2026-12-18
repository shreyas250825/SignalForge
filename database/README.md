# Database layer — SQLite

`signalforge.sqlite3` contains the **24 assigned companies, 96 financial quarter rows**, category-specific model exports, historical challenge predictions, next-quarter forecast snapshots and experiment history. This is a local database and works offline.

## Tables

| Table | Purpose |
|---|---|
| `companies` | Symbol, company name and assigned cap category |
| `financial_quarters` | Four source-documented financial records per company |
| `segment_models` | Fitted Ridge, logistic and Random Forest export parameters and holdout metrics per cap |
| `holdout_cases` | Frozen June → September predictions and actual outcomes (not displayed until reveal) |
| `future_forecasts` | Experimental September → December model forecasts |
| `experiments` | User-run Python ML scenario checks with feature vectors, predictions and reliability diagnostics |

The backend initializes the schema from `schema.sql` and seeds an empty database from `backend/data/models_export.json`. It does **not** fabricate new observations or automatically download prices.

To reset all saved experiments, stop the server, remove `signalforge.sqlite3`, then restart it. This reimports the bundled source dataset. If the source data is corrected, retrain and re-export models before reseeding.

## Integrity

Original 24-company group labels were supplied for the assignment. Financial figures remain **not fully independently audited**. Do not present stored records as exchange-verified merely because they exist in SQLite.
