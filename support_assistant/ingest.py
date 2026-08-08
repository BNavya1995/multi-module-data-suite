import os
import chromadb
from chromadb.utils import embedding_functions


DOCS_DIR = "docs"
PERSIST_DIR = "chroma_db"
collection_name = "zepto_policy_docs"
model_name = "all-MiniLM-L6-v2"
def ingest_documents():
    # Initialize the Chroma client
    client = chromadb.PersistentClient(path=PERSIST_DIR)

    # Define the embedding function (using Sentence Transformers)
    embedding_function = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name=model_name
    )

    # Create a collection for storing documents
    collection = client.get_or_create_collection(
        name=collection_name,
        embedding_function=embedding_function,
        metadata={"hnsw:space": "cosine"},
    )
    if not os.path.exists(DOCS_DIR):
        print(f"Error: Directory '{DOCS_DIR}' not found. Please create it and add doc files.")
        return

    # Ingest documents from a directory
    doc_files = sorted([f for f in os.listdir(DOCS_DIR) if f.endswith(".txt")])

    ids, documents, metadatas = [], [], []
    for filename in doc_files:
        filepath = os.path.join(DOCS_DIR, filename)
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read().strip()

        doc_id = filename.split(".")[0]
        ids.append(doc_id)
        documents.append(content)
        metadatas.append({"source": filename, "doc_id": doc_id})

    collection.upsert(ids=ids, documents=documents, metadatas=metadatas)
    print(f"Successfully ingested {len(ids)} documents into '{collection_name}' inside '{PERSIST_DIR}'.")
if __name__ == "__main__":
        ingest_documents()