# System Architecture

## Overview

The chatbot is built on a Retrieval-Augmented Generation (RAG) architecture. RAG combines a search/retrieval step (finding relevant text from a knowledge base) with a generation step (an LLM forming a coherent answer) instead of relying on the LLM's training memory alone.

## Components

### Frontend (browser)
- **Widget**: A floating chat panel (`script.js` + `style.css`) embedded in any HTML page.
- Communicates with the backend via a single REST endpoint.
- Stores the session ID in `localStorage` so multi-turn context persists across page reloads within the same session window.

### Backend (Python / Flask)
- **Scraper** (`app/scraper/`): Crawls `nscet.org`, restricted to priority sections (admissions, placements, departments, contact, accreditation). Downloads HTML and PDFs.
- **Ingestion** (`app/ingestion/`): Cleans HTML (removes nav/script/style noise), structures text by heading hierarchy, chunks into segments ≤ 800 characters with 100-character overlap.
- **RAG core** (`app/rag/`):
  - *Embeddings*: `sentence-transformers` (`all-MiniLM-L6-v2`) converts text → 384-dimensional vectors.
  - *Vector store*: ChromaDB stores chunk vectors on disk with cosine similarity index.
  - *Retriever*: Embeds the user's query, finds top-K closest chunks, filters by similarity threshold.
  - *Prompt builder*: Injects retrieved chunks + heading breadcrumbs + system rules into the LLM prompt.
  - *LLM*: Local Ollama (`llama3.2:3b`) generates the final answer.
- **Session** (`app/session/`): In-memory per-user history (last 4 turns), used to give the LLM conversational context for follow-up questions.
- **API** (`app/api/`): Flask Blueprint exposing `POST /api/chat` and `GET /api/health`.

## Technology Choices

| Component | Technology | Reason |
|-----------|-----------|--------|
| Web framework | Flask | Lightweight, minimal boilerplate |
| Scraping | requests + BeautifulSoup | Sufficient for static HTML, no paid API |
| PDF extraction | pypdf | Free, no external service |
| Embeddings | sentence-transformers | Runs fully offline |
| Vector DB | ChromaDB | Free, persistent, no server needed |
| LLM | Ollama (llama3.2:3b) | Runs on CPU-only laptops, no API cost |
| Frontend | Vanilla JS/CSS | No build tool needed, easily embeddable |
