# Module 3 — Zepto Support Assistant (RAG Chatbot)

## Overview

A production-ready Retrieval-Augmented Generation (RAG) chatbot that answers customer support questions by:

1. **Classifying Intent** — Determine if query is about policies or a general question
2. **Retrieving Context** — Search embedded policy documents for top 3 relevant chunks
3. **Generating Answers** — Synthesize response with citations and confidence scoring
4. **Dual Execution Modes** — Mock mode (keyword-based, no LLM cost) and live mode (Groq LLM)

**Tech Stack**: FastAPI + LangGraph + ChromaDB + Sentence-Transformers + Groq

## Quick Start

### Installation

```bash
pip install -r requirements.txt
```

### Run (Mock Mode — Default)

```bash
# Mock mode: deterministic keyword-based classification, no LLM calls
MOCK_LLM=1 python app.py
```

Server starts at `http://127.0.0.1:8000`

### Test the API

```bash
# Query the /ask endpoint
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"query": "What is the delivery fee?"}'

# Response
{
  "answer": "The delivery fee varies based on order value and location. Refer to your nearest Zepto center for exact pricing.",
  "sources": ["doc_1.txt", "doc_3.txt"],
  "confidence": 0.85
}
```

### Run (Live Mode — Requires Groq API Key)

```bash
# Live mode: uses Groq LLM for intent classification and answer generation
export GROQ_API_KEY=your_api_key_here
MOCK_LLM=0 python app.py
```

**Get Groq API Key**: Visit [console.groq.com](https://console.groq.com)

## Architecture

### System Design

```
┌─────────────────────┐
│   User Query        │
│  "Delivery fee?"    │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────────────────────┐
│  Intent Classification              │
│  ├─ Mock: keyword matching          │
│  └─ Live: Groq LLM                  │
└──────────┬──────────────────────────┘
           │
      ┌────┴────┐
      │          │
      ▼          ▼
┌──────────┐  ┌────────────────────┐
│ Policy   │  │ General Question   │
│ Question │  │                    │
└────┬─────┘  └────────┬───────────┘
     │                  │
     ▼                  ▼
┌──────────────┐  ┌─────────────┐
│ Retrieve top │  │ Direct      │
│ 3 chunks     │  │ Answer (no  │
│ from ChromaDB│  │ retrieval)  │
└────┬─────────┘  └────┬────────┘
     │                 │
     └────────┬────────┘
              │
              ▼
    ┌─────────────────────┐
    │ Generate Answer     │
    │ ├─ Mock: template   │
    │ └─ Live: Groq LLM   │
    └────────┬────────────┘
             │
             ▼
    ┌──────────────────────┐
    │ AnswerResponse       │
    │ ├─ answer: str       │
    │ ├─ sources: list     │
    │ └─ confidence: float │
    └──────────────────────┘
```

### Components

**1. `app.py` — FastAPI Server**
- Exposes `POST /ask` endpoint
- Accepts `AskRequest` with query string
- Returns `AnswerResponse` with answer, sources, confidence
- Error handling with HTTP 500 on exceptions

**2. `agent_graph.py` — LangGraph Orchestration**
- `Agentstate`: TypedDict holding query, intent, retrieved chunks, answer, confidence
- `classify_intent()`: Routes to policy or general question
- `retrieve_and_answer()`: Queries ChromaDB, generates answer with context
- `direct_answer()`: Generates answer without retrieval
- `build_graph()`: Assembles StateGraph with routing logic

**3. `ingest.py` — Document Ingestion & Embedding**
- Reads `.txt` files from `docs/` folder
- Chunks text into logical segments
- Embeds chunks with `SentenceTransformer` (`all-MiniLM-L6-v2`, 384-dim vectors)
- Stores embeddings + metadata in ChromaDB persistent collection

**4. `chroma_db/` — Vector Database**
- Persistent storage on disk
- Collection: `zepto_policy_docs`
- Contains ~8 policy documents (doc_1.txt — doc_8.txt)
- Supports cosine similarity search for retrieval

### Data Flow

**Ingestion Phase** (`python ingest.py`):
```
docs/doc_*.txt → Chunk → Embed (384-dim) → ChromaDB (persistent)
```

**Query Phase** (user → POST /ask):
```
User Query → Intent Classification → [Policy: Retrieve + Generate] or [General: Generate]
           → Answer (text) + Sources (doc IDs) + Confidence (0.0–1.0)
```

## API Documentation

### Endpoint: POST /ask

**Request**:

```json
{
  "query": "What is the delivery fee for an order worth INR 100?"
}
```

**Response**:

```json
{
  "answer": "Delivery fees for Zepto orders under INR 200 typically start from INR 15–30, depending on location and demand. Premium membership (Zepto Pass) offers free deliveries on eligible orders.",
  "sources": ["doc_1.txt", "doc_2.txt"],
  "confidence": 0.87
}
```

**Response Schema** (`AnswerResponse`):

| Field | Type | Range | Description |
|---|---|---|---|
| `answer` | string | — | Generated answer or response message |
| `sources` | list[str] | — | List of source document IDs used for retrieval (empty if general question) |
| `confidence` | float | 0.0–1.0 | Confidence score: 1.0 = high confidence, 0.0 = low/no context |

### Example Queries

**Policy Question (Triggers Retrieval)**:
```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"query": "Can I cancel my order after placing it?"}'
```

**General Question (No Retrieval)**:
```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"query": "What is the capital of France?"}'
```

## Execution Modes

### Mock Mode (`MOCK_LLM=1`) — Default

**Used for**: Development, testing, demo, cost-free operation

**Behavior**:

| Stage | Logic |
|---|---|
| **Intent Classification** | Keyword matching: if any `policy_KEYWORDS` ("delivery", "refund", "return", etc.) in query, → `policy_question`; else → `general_question` |
| **Retrieval** | Query ChromaDB for top 3 chunks (if policy question) |
| **Answer Generation** | Template-based: deterministic response using retrieved chunks as context |
| **Confidence** | Fixed (0.9 for high confidence, 0.5 for low) |

**Advantages**:
- ✅ No API calls → instant responses
- ✅ No GROQ_API_KEY required
- ✅ Predictable, reproducible behavior
- ✅ Perfect for testing and CI/CD

**Limitations**:
- ❌ Intent classification limited to keyword matching
- ❌ Answers are templated, not dynamically generated
- ❌ No semantic understanding of nuanced queries

### Live Mode (`MOCK_LLM=0`) — Production

**Used for**: Production deployments, semantic understanding, high-quality responses

**Behavior**:

| Stage | Logic |
|---|---|
| **Intent Classification** | Groq LLM (`llama-3.1-8b-instant`): "Classify this query as 'policy_question' or 'general_question'" |
| **Retrieval** | Query ChromaDB for top 3 chunks (if policy question) |
| **Answer Generation** | Groq LLM with JSON schema: synthesize answer using retrieved context, output as valid JSON |
| **Confidence** | LLM-generated score based on context relevance |
| **Retry Logic** | Up to 2 retries if Pydantic validation fails (malformed JSON) |

**Advantages**:
- ✅ Semantic intent classification (handles synonyms, rephrases)
- ✅ Natural language answers (contextual, fluent)
- ✅ Handles edge cases and complex queries
- ✅ Production-grade quality

**Limitations**:
- ❌ Requires GROQ_API_KEY
- ❌ Latency: ~500ms–2s per request (API overhead)
- ❌ Cost: ~$0.0005 per request (Groq usage)
- ❌ Depends on Groq API availability

**Switching Modes at Runtime**:
```bash
# Mock mode
MOCK_LLM=1 python app.py

# Live mode
export GROQ_API_KEY=gsk_...
MOCK_LLM=0 python app.py
```

## Document Management

### Adding New Policy Documents

1. **Create `.txt` file**:
   ```bash
   echo "Your policy text here..." > docs/doc_9.txt
   ```

2. **Ingest into ChromaDB**:
   ```bash
   python ingest.py
   ```
   This reads all `.txt` files in `docs/`, embeds them, and stores in ChromaDB.

3. **Verify**:
   ```python
   import chromadb
   client = chromadb.PersistentClient(path="chroma_db")
   collection = client.get_collection("zepto_policy_docs")
   print(f"Total chunks: {collection.count()}")
   ```

### Updating Existing Documents

1. Edit the `.txt` file in `docs/`
2. Re-run `python ingest.py` — it **overwrites** the collection
3. Restart the FastAPI server

### Embedding Details

- **Model**: `all-MiniLM-L6-v2` (384-dimensional dense vectors)
- **Collection**: `zepto_policy_docs` in ChromaDB
- **Distance Metric**: Cosine similarity
- **Top-K Retrieval**: 3 most relevant chunks per query
- **Storage**: Persistent disk-based (`chroma_db/` folder)

## Docker Deployment

### Build Image

```bash
docker build -t zepto-support-assistant .
```

### Run Container (Mock Mode)

```bash
docker run -p 8000:8000 \
  -e MOCK_LLM=1 \
  zepto-support-assistant
```

### Run Container (Live Mode)

```bash
docker run -p 8000:8000 \
  -e MOCK_LLM=0 \
  -e GROQ_API_KEY=your_api_key \
  -v $(pwd)/chroma_db:/app/chroma_db \
  zepto-support-assistant
```

### Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["python", "app.py"]
```

**Environment Variables for Container**:
- `MOCK_LLM=1` (default) or `0` (live)
- `GROQ_API_KEY` (required if MOCK_LLM=0)

## Troubleshooting

| Issue | Cause | Solution |
|---|---|---|
| `ModuleNotFoundError: No module named 'fastapi'` | Missing dependencies | `pip install -r requirements.txt` |
| ChromaDB collection not found | `ingest.py` not run | Run `python ingest.py` to populate `chroma_db/` |
| Groq API errors in live mode | Missing/invalid GROQ_API_KEY | Set env var: `export GROQ_API_KEY=gsk_...` |
| Slow responses (~5s) | Network latency to Groq | Normal for live mode; use mock mode for testing |
| Empty answer in live mode | LLM returning invalid JSON | Check GROQ_API_KEY; retry logic should handle once |
| Port 8000 already in use | Another process on that port | Kill the process or use different port: `uvicorn app:app --port 8001` |

## Common Workflows

### Test with Mock Data

```bash
MOCK_LLM=1 python app.py &
sleep 2
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"query": "What is the refund policy?"}'
```

### Deploy to Production

```bash
# Build and push Docker image
docker build -t zepto-support-assistant .
docker tag zepto-support-assistant:latest myregistry.azurecr.io/zepto:latest
docker push myregistry.azurecr.io/zepto:latest

# Deploy to Kubernetes or cloud platform
kubectl apply -f deployment.yaml  # (you'll need to create this)
```

### Monitor Live Mode Performance

```bash
# Log all requests
MOCK_LLM=0 GROQ_API_KEY=... python -u app.py 2>&1 | tee server.log

# Tail logs
tail -f server.log
```

### Add Custom Metrics

```python
# In app.py, track response times
import time

@app.post("/ask", response_model=AnswerResponse)
def ask_question(request: AskRequest):
    start = time.time()
    result = graph_app.invoke(initial_state)
    elapsed = time.time() - start
    print(f"Query took {elapsed:.2f}s")  # Log to stdout/CloudWatch
    return response_model
```

## Next Steps

1. **Add More Documents**: Ingest 50+ policy docs for production coverage
2. **Fine-tune Embeddings**: Use domain-specific embedding model (e.g., trained on Zepto FAQs)
3. **Add Authentication**: JWT tokens for `/ask` endpoint (prevent abuse)
4. **Analytics Dashboard**: Track query volume, intent distribution, answer quality
5. **Feedback Loop**: Users rate answers ("helpful", "not helpful") → improve retrieval
6. **Semantic Caching**: Cache embeddings and answers for frequent queries
7. **A/B Testing**: Compare mock vs. live mode response quality
8. **Multilingual Support**: Translate queries and answers (e.g., Hindi, Marathi)