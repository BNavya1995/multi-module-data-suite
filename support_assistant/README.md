---
title: Zepto Support Assistant
emoji: ⚡
colorFrom: blue
colorTo: indigo
sdk: docker
app_port: 7860
pinned: false
---





## API Documentation & Example Calls

The application exposes a `POST /ask` endpoint via FastAPI and Uvicorn (`MOCK_LLM=1`).

### Example 1: Policy Question (Triggers Context Retrieval)

**Request:**
`POST http://127.0.0.1:8000/ask`
```json
{
  "query": "What is the delivery fee for an order worth INR 100?"
}

## Containerization (Docker)

### Build and Run

1. Build image:
   ```bash
   docker build -t zepto-support-assistant .


   ## System Architecture & RAG Pipeline Flow

The system implements a Retrieval-Augmented Generation (RAG) framework orchestrated via LangGraph, ChromaDB, and FastAPI.

---

### Pipeline Stages Walkthrough
1. **Ingestion & Chunking (`ingest.py`):**
   - **Component:** `ingest.py`
   - Raw policy document files stored under the `docs/` folder are read into memory.
   - Text documents are split into chunks using small paragraph/sentence delimiters to ensure clean contextual boundaries.

2. **Embedding & Storage (`ingest.py`):**
   - **Components:** `SentenceTransformerEmbeddingFunction` (`all-MiniLM-L6-v2`) and ChromaDB Persistent Client.
   - **Collection:** Stores document chunk vectors in the persistent ChromaDB collection named **`zepto_policy_docs`**.
   - Text chunks are mapped to 384-dimensional dense vectors alongside document source metadata (`source: "doc_X.txt"`) and stored on disk inside `chroma_db/`.

3. **Routing & Retrieval (`agent_graph.py`):**
   - **Components:** `classify_intent` and `retrieve_and_answer` nodes within LangGraph.
   - An incoming query is first processed by `classify_intent` to determine whether it is a `policy_question` or a `general_question`.
   - If classified as a `policy_question`, the graph routes to `retrieve_and_answer`, which queries the ChromaDB **`zepto_policy_docs`** collection via cosine distance matching to pull the top 3 relevant text chunks and their source document IDs.
   - If classified as `general_question`, the graph routes to `direct_answer` and bypasses vector retrieval.

4. **Generation & Schema Enforcement (`agent_graph.py`):**
   - **Components:** `retrieve_and_answer` / `direct_answer` nodes and `generate_llm_json_with_retry()`.
   - The retrieved context and user query are constructed into a prompt.
   - Outputs are formatted and validated using the `AnswerResponse` Pydantic model (`answer`, `sources`, `confidence`).

---

### `MOCK_LLM` Environmental Toggle Behavior

The pipeline branches at two stages based on the `MOCK_LLM` environment variable (`1` by default, `0` for live execution):

| Pipeline Stage | Default (`MOCK_LLM=1` / Mock Mode) | Live Mode (`MOCK_LLM=0`) |
| :--- | :--- | :--- |
| **Intent Classification** (`classify_intent`) | Deterministic keyword matching over `policy_KEYWORDS` string array. Bypasses external API calls. | Calls Groq API (`llama-3.1-8b-instant`) to classify user intent into `policy_question` or `general_question`. |
| **Answer Generation** (`retrieve_and_answer` / `direct_answer`) | Constructs deterministic `AnswerResponse` objects using top retrieved ChromaDB text slices without invoking an LLM. | Calls Groq API (`llama-3.1-8b-instant`) with `json_object` enforcement. Retries up to 2 times upon Pydantic schema validation failures. |