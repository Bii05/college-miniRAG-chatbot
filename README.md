# NSCET RAG-Based College Website Mini-Chatbot

A free, local RAG (Retrieval-Augmented Generation) chatbot for the NSCET website. It answers questions using only the official NSCET website content, and links back to the source page on every answer.

---

## Why this exists

College websites hold the answer to almost every question a student or parent has, but finding it means digging through the right page, PDF, or FAQ — and Ctrl+F fails the moment your wording doesn't match the page's wording ("how do I join CSE?" won't find a page that says "apply" and "enroll").

This project fixes that by letting people just ask, in plain English, and get a direct answer with a link to where it came from.

It's built as RAG rather than "just use ChatGPT" for three practical reasons:
- **Accuracy** — general AI models don't know NSCET's actual fees, cutoffs, or contacts and will guess. This bot only answers from the real, crawled website, and says "I don't know" when nothing relevant is found.
- **Cost & privacy** — it runs fully on a local machine via [Ollama](https://ollama.com/), so there's no API bill and no student question ever leaves the network.
- **Freshness** — updating it is just re-running the crawler and re-indexing, not retraining a model.

---

## How it works

1. The website is crawled and saved as raw HTML/PDF.
2. Pages are cleaned and split into small chunks, then embedded and stored in a vector database (Chroma).
3. A user's question is embedded the same way, and the most similar chunks are retrieved.
4. If nothing scores above the similarity threshold, the bot admits it doesn't know — no LLM call, no guessing.
5. Otherwise, the matched chunks are handed to Ollama (a local LLM) with a strict "answer only from this context" prompt, which writes the final answer.
6. The answer and its source links are returned to the chat widget.

Ollama is what turns retrieved paragraphs into a real sentence — without it, retrieval alone would just return raw text fragments, not an answer.

---

## Prerequisites

| Tool | Notes |
|------|-------|
| Python 3.11+ | [python.org](https://www.python.org/) |
| Ollama | [ollama.com](https://ollama.com/) — runs the local LLM |
| Git | optional, for version control |

---

## Setup

```bash
cd nscet-minirag-chatbot/backend
python -m venv venv

# Windows
venv\Scripts\activate
# Mac / Linux
source venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
```

The defaults work as-is (uses the lightweight `llama3.2:3b` model). Pull it:

```bash
ollama pull llama3.2:3b
```

For better quality (needs ~8 GB RAM), pull `mistral:7b-instruct-q4_K_M` instead and set `OLLAMA_MODEL` in `.env` to match.

---

## Building the knowledge base (one-time)

Run from the **project root**:

```bash
python scripts/crawl_site.py     # saves site HTML/PDFs to data/raw/
python scripts/build_index.py    # cleans, chunks, embeds, indexes into data/vectorstore/
```

Takes about 5–10 minutes on first run.

---

## Running the chatbot

```bash
ollama serve                     # if not already running
bash scripts/run_local.sh        # or: python -m app.main (from backend/, venv active)
```

Backend runs at `http://127.0.0.1:5000`. Open `frontend/index.html` in a browser — the chat widget appears bottom-right.

---

## Project structure

```
nscet-minirag-chatbot/
├── backend/app/
│   ├── api/          # Flask endpoints (/api/chat, /api/health)
│   ├── core/         # Config, shared utilities
│   ├── ingestion/    # Clean + chunk pipeline
│   ├── rag/          # Embeddings, Chroma, retriever, LLM, pipeline
│   ├── scraper/      # Site crawler
│   ├── session/      # Per-user session memory
│   └── main.py
├── frontend/         # index.html, style.css, script.js — embeddable widget
├── data/
│   ├── raw/          # Crawled HTML + PDFs
│   ├── cleaned/      # Heading-structured JSON
│   ├── chunks/       # Chunked JSON per page
│   └── vectorstore/  # Chroma persistent store
├── scripts/          # crawl_site.py, build_index.py, run_local.sh
└── docs/             # architecture.md, flow.md, evaluation.md
```

---

## Key settings (`backend/.env`)

| Setting | Default | What it does |
|---------|---------|-------------|
| `OLLAMA_MODEL` | `llama3.2:3b` | Swap to `mistral:7b-instruct-q4_K_M` for better quality |
| `RETRIEVAL_TOP_K` | `4` | Chunks retrieved per query |
| `RETRIEVAL_MIN_SCORE` | `0.35` | Similarity threshold below which the bot says "I don't know" |
| `CHUNK_MAX_CHARS` | `800` | Max characters per chunk |
| `SESSION_MAX_TURNS` | `4` | Turns of conversation kept for follow-ups |

---

## If Ollama isn't running

The widget shows "The assistant is temporarily unavailable right now" and the backend logs the real cause.

| Problem | Fix |
|---------|-----|
| Not installed | Install from [ollama.com](https://ollama.com/) |
| Installed but not running | Run `ollama serve` |
| Model not pulled | Run `ollama pull llama3.2:3b` |
| Wrong model name | Check `OLLAMA_MODEL` in `.env` matches the pulled model |

Check `http://localhost:11434` in a browser — it should say "Ollama is running."

---

## Conclusion

This project turns a large, scattered college website into something you can just talk to — grounded in real content, honest when it doesn't know something, and free to run with no cloud dependency. It's a small but complete demonstration of a real RAG pipeline: crawl, clean, chunk, embed, retrieve, generate.

## Screenshots

<img width="1917" height="870" alt="Screenshot 2026-07-01 032758" src="https://github.com/user-attachments/assets/06aa9953-2a3e-429f-8396-5603c26d3fe2" />
<img width="426" height="706" alt="Screenshot 2026-07-01 032924" src="https://github.com/user-attachments/assets/d051baff-6c98-4a90-9890-6893cfbe1520" />
<img width="510" height="802" alt="Screenshot 2026-07-01 032956" src="https://github.com/user-attachments/assets/85a157cb-0668-486b-b240-ee1f8b32706f" />
<img width="536" height="807" alt="Screenshot 2026-07-01 032738" src="https://github.com/user-attachments/assets/01ef1dd3-6394-4ef7-9153-2ef3c8466ff4" />
<img width="511" height="795" alt="Screenshot 2026-07-01 032621" src="https://github.com/user-attachments/assets/892c7631-feb7-49a8-93e5-1225cdeec263" />
<img width="535" height="802" alt="Screenshot 2026-07-01 032446" src="https://github.com/user-attachments/assets/e2f7e047-3f85-424d-8be9-c21d198c31d9" />
<img width="540" height="807" alt="Screenshot 2026-07-01 032251" src="https://github.com/user-attachments/assets/1c8e47a2-4fa9-4bb7-86dd-e54e5ae2ae13" />
<img width="540" height="795" alt="Screenshot 2026-07-01 032131" src="https://github.com/user-attachments/assets/f00c2f4a-97c8-4ab9-b360-722e6cfec998" />




