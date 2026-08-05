# Zepto Analytics Take-Home Project

Three independent modules in one repository:

| Module | Path | What it does |
|---|---|---|
| 1 — Data Pipeline | [`/data_pipeline`](./data_pipeline/README.md) | Scrapes books.toscrape.com, cleans/converts pricing data, loads it into a normalized SQLite DB, queries it with SQL and pandas. |
| 2 — Analytics Pipeline | [`/analytics`](./analytics/README.md) | Profiles and cleans the Titanic dataset, builds an EDA "data story", then trains/tunes/evaluates a full classification + regression modeling pipeline. |

See each module's own README for install/run instructions and design notes.

## Repo workflow

This repo was built on a feature branch (`feature/pipeline-fixes`) with multiple commits, then merged back into `main` — see `git log --graph --oneline --all`.
