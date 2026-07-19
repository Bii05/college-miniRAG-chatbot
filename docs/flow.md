# System Flow

## A. One-time setup: building the knowledge base

```
nscet.org
    |
    v
[Crawler] - crawl_site.py
    - BFS starting from homepage
    - Follows only priority-keyword links
    - Saves .html + .pdf to data/raw/
    - Writes data/raw/manifest.json
    |
    v
[Cleaner] - ingestion/clean.py
    - Strips nav/script/style/footer
    - Walks DOM in document order
    - Groups text under heading h1–h6 path
    - For PDFs: extracts plain text via pypdf
    - Saves structured JSON to data/cleaned/
    |
    v
[Chunker] - ingestion/chunk.py
    - Each heading section becomes ≥1 chunk
    - Sections > 800 chars are split recursively
    - Splits prefer sentence boundaries (". ")
    - 100-char overlap between adjacent splits
    - Every chunk stores a "breadcrumb prefix"
      (e.g. "Admissions > Eligibility: <text>")
    - Saves per-page and all_chunks.json to data/chunks/
    |
    v
[Embedder + Indexer] - build_index.py
    - Loads all chunks
    - Encodes embed_text (with breadcrumb) via all-MiniLM-L6-v2
    - Stores vectors + metadata in ChromaDB
    - data/vectorstore/ persisted on disk
```

## B. Per-query flow (runtime)

```
User types a question
    |
    v
[Widget] - script.js
    - Sends POST /api/chat {message, session_id}
    |
    v
[Flask API] - api/chat.py
    - Resolves session_id (creates if new)
    - Retrieves conversation history (last 4 turns)
    |
    v
[RAG Pipeline] - rag/pipeline.py
    |
    +-- [Retriever] - rag/retriever.py
    |       - Embeds the question using the same model
    |       - Queries ChromaDB: top-K chunks by cosine similarity
    |       - Returns chunks with similarity scores
    |
    +-- [Threshold check]
    |       - If best score < 0.35 (RETRIEVAL_MIN_SCORE):
    |             return fallback "not found" message directly
    |             (no LLM call, no hallucination risk)
    |
    +-- [Prompt builder] - rag/prompt.py
    |       - Formats context chunks with heading breadcrumbs
    |       - Prepends strict "answer only from context" rules
    |       - Appends conversation history for follow-up awareness
    |
    +-- [LLM] - rag/llm.py
            - POST /api/generate to Ollama (llama3.2:3b)
            - Returns generated answer text
    |
    v
[Flask API]
    - Saves (question, answer) to session store
    - Returns {answer, sources, session_id}
    |
    v
[Widget] - script.js
    - Renders bot message bubble
    - Renders source chips (clickable links to original pages)
```
