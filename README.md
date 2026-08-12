# Multi-Module Data Suite

[![GitHub Repository](https://img.shields.io/badge/GitHub-multi--module--data--suite-blue?logo=github)](https://github.com/BNavya1995/multi-module-data-suite)

A comprehensive data engineering and machine learning project showcasing three independent, production-ready modules: web scraping with data cleaning, advanced ML analytics, and RAG-based support automation.

## Project Overview

This repository demonstrates end-to-end data workflows from raw ingestion through model deployment. Each module is self-contained, documented, and executable independently.

### Modules at a Glance

| Module | Path | Purpose | Key Technologies |
|---|---|---|---|
| **1 — Data Pipeline** | [`/data_pipeline`](./data_pipeline/README.md) | Web scraping → cleaning → normalized database | BeautifulSoup, Pandas, SQLite |
| **2 — Analytics Pipeline** | [`/analytics`](./analytics/README.md) | EDA + classification + regression modeling | Scikit-learn, Seaborn, Imbalanced-learn |
| **3 — Support Assistant** | [`/support_assistant`](./support_assistant/README.md) | RAG chatbot with LLM integration & mock mode | FastAPI, LangGraph, ChromaDB, Groq |

## Quick Start

### Setup Environment

```bash
# Create virtual environment
python -m venv .venv
.venv\Scripts\activate

# Install project dependencies
pip install -r requirements.txt  # if at root level
```

### Run Each Module

**Data Pipeline (Notebook-based)**
```bash
cd data_pipeline
pip install requests beautifulsoup4 pandas
jupyter notebook data_pipeline.ipynb
```

**Analytics Pipeline (Notebook-based)**
```bash
cd analytics
pip install pandas seaborn scikit-learn imbalanced-learn joblib matplotlib
jupyter notebook 01_eda.ipynb
jupyter notebook 02_modeling.ipynb
```

**Support Assistant (API-based)**
```bash
cd support_assistant
pip install -r requirements.txt

# Mock mode (default, no LLM key needed)
MOCK_LLM=1 python app.py

# Live mode (requires GROQ_API_KEY)
MOCK_LLM=0 GROQ_API_KEY=your_key python app.py
```

## Architecture Overview

```
Cap_prj/
├── data_pipeline/          # ETL: Scrape → Clean → SQLite
│   ├── data_pipeline.ipynb
│   ├── bookstore.db
│   └── README.md
├── analytics/              # EDA + ML: Titanic classification & regression
│   ├── 01_eda.ipynb
│   ├── 02_modeling.ipynb
│   ├── titanic.csv
│   ├── titanic_*_pipeline.joblib
│   └── README.md
├── support_assistant/      # RAG Agent: FastAPI + LangGraph + ChromaDB
│   ├── app.py              # FastAPI server
│   ├── agent_graph.py      # LangGraph orchestration + intent routing
│   ├── ingest.py           # Document embedding & storage
│   ├── chroma_db/          # Persistent ChromaDB storage
│   ├── docs/               # Policy documents for RAG
│   ├── requirements.txt
│   └── README.md
└── README.md               # This file
```

## Module Details

For in-depth documentation on each module, see:

- **[Data Pipeline README](./data_pipeline/README.md)** — Scraping strategy, schema design, data cleaning decisions
- **[Analytics README](./analytics/README.md)** — EDA insights, model comparison, deployment artifacts
- **[Support Assistant README](./support_assistant/README.md)** — RAG architecture, API usage, Docker deployment

## Key Features

✅ **End-to-End Data Pipeline** — From web scraping to normalized database
✅ **Production ML Models** — Trained, tuned, and serialized classifiers + regressors  
✅ **RAG-Based Intelligence** — Context-aware chatbot with document retrieval  
✅ **Mock & Live LLM Modes** — Test without API keys, deploy with real LLMs  
✅ **Docker Support** — Containerized deployment for the support assistant  
✅ **Reproducible Outputs** — All results committed, notebooks fully executed  

## Technology Stack

- **Data Processing:** Pandas, NumPy, Scikit-learn
- **Web Scraping:** BeautifulSoup, Requests
- **Database:** SQLite
- **Machine Learning:** Scikit-learn, Imbalanced-learn (SMOTE), Seaborn
- **API & Orchestration:** FastAPI, Uvicorn, LangGraph
- **Retrieval:** ChromaDB, Sentence-Transformers
- **LLM Integration:** Groq API
- **Containerization:** Docker
- **Notebooks:** Jupyter

## How to Use This Repository

1. **Explore the pipeline flow**: Start with this README, then visit each module's README
2. **Run the notebooks**: Execute data_pipeline.ipynb and analytics notebooks to see real outputs
3. **Launch the API**: Start the support assistant and test the /ask endpoint
4. **Deploy in Docker**: Build and run the support assistant container for production
5. **Extend**: Each module is modular — swap components (models, retrievers, LLMs) as needed

## API Example

The Support Assistant exposes a simple REST endpoint:

```bash
# Query the assistant
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"query": "What is the delivery fee?"}'

# Response
{
  "answer": "The delivery fee...",
  "sources": ["doc_1.txt"],
  "confidence": 0.92
}
```

## Project Highlights

### Data Pipeline
- Handles real-world messy data (missing prices, malformed ratings)
- Demonstrates median imputation, type coercion, and validation
- 6 SQL queries showcase SELECT, WHERE, JOIN, DISTINCT, IN, BETWEEN, ORDER BY
- Pandas equivalence validation (SQL vs. in-memory operations)

### Analytics
- Comprehensive EDA with profiling and multivariate analysis
- Leakage fix: explicitly drops target-correlated columns before modeling
- Model comparison: LR vs. LR-balanced vs. SMOTE vs. DT vs. Random Forest
- GridSearchCV hyperparameter tuning with OOB scoring
- Both classification and regression pipelines serialized and reloaded

### Support Assistant
- Intent routing (policy vs. general questions)
- Context-aware retrieval (top 3 relevant docs)
- Deterministic mock mode (keyword-based) vs. live Groq LLM
- Pydantic schema enforcement with retry logic
- Persistent ChromaDB storage with metadata tracking

## Common Workflows

### Regenerate data from live source
```bash
cd data_pipeline
jupyter notebook data_pipeline.ipynb
# Connect to books.toscrape.com and rebuild bookstore.db
```

### Retrain the Titanic models
```bash
cd analytics
jupyter notebook 02_modeling.ipynb
# New classification and regression pipelines serialized to .joblib files
```

### Ingest new documents into ChromaDB
```bash
cd support_assistant
# Add your .txt files to docs/
python ingest.py
# Embeddings stored in chroma_db/
```

### Test the API with live LLM
```bash
cd support_assistant
export GROQ_API_KEY=your_api_key
MOCK_LLM=0 python app.py
curl -X POST http://127.0.0.1:8000/ask -H "Content-Type: application/json" -d '{"query": "Your question here"}'
```

## Requirements & Dependencies

Each module has independent requirements. See the individual README files for specifics:

- **data_pipeline**: requests, beautifulsoup4, pandas
- **analytics**: pandas, seaborn, scikit-learn, imbalanced-learn, joblib, matplotlib
- **support_assistant**: fastapi, uvicorn, pydantic, chromadb, sentence-transformers, langgraph, groq

## Environment Variables

| Variable | Module | Purpose | Example |
|---|---|---|---|
| `MOCK_LLM` | support_assistant | Toggle mock (1) vs. live (0) LLM mode | `MOCK_LLM=1` (default) |
| `GROQ_API_KEY` | support_assistant | Groq API authentication | `GROQ_API_KEY=gsk_...` |

## Troubleshooting

**"No module named 'X'"** → Install module-specific requirements: `pip install -r requirements.txt` in each folder

**ChromaDB collection not found** → Run `python ingest.py` in support_assistant to populate the database

**Groq API errors** → Ensure GROQ_API_KEY is set and use live mode: `MOCK_LLM=0`

**Network errors in data_pipeline** → Works offline with committed synthetic data, but requires internet to scrape live site

## Contributing

Feel free to:
- Extend each module with new features
- Swap models, retrievers, or embeddings
- Add more policy documents to the support assistant
- Adapt the pipeline to other datasets

## License

This project is provided as-is for educational and demonstration purposes.

---

**Last Updated:** 2026-08-13  
**Status:** All modules functional and tested end-to-end


