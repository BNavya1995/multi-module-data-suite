Three independent modules in one repository:

| Module | Path | What it does |
|---|---|---|
| 1 — Data Pipeline | [`/data_pipeline`](./data_pipeline/README.md) | Scrapes books.toscrape.com, cleans/converts pricing data, loads it into a normalized SQLite DB, queries it with SQL and pandas. |
| 2 — Analytics Pipeline | [`/analytics`](./analytics/README.md) | Profiles and cleans the Titanic dataset, builds an EDA "data story", then trains/tunes/evaluates a full classification + regression modeling pipeline. |
| 3 — Support Assistant | [`/support_assistant`](./support_assistant/README.md) | Builds a RAG-based support assistant with FastAPI, LangGraph orchestration, ChromaDB retrieval, and optional mock/live LLM behavior. |

See each module's own README for install/run instructions and design notes.


