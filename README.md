# NSCET RAG-Based College Website Chatbot

A free, local, RAG (Retrieval-Augmented Generation) chatbot for the NSCET website. Answers student questions using only the official NSCET website content, with source links on every answer.

---

## What is Ollama and why is it used here?

**Ollama** is a free, open-source tool that lets you download and run large language models (LLMs) directly on your own computer — no internet connection needed after download, no API key, no cost per message.

In this project, Ollama plays the role of the "brain" that generates answers. After the RAG pipeline retrieves the relevant chunks from the NSCET website, it sends those chunks + the user's question to Ollama, which reads them and writes a clear, grounded answer in natural language.

Without Ollama, the system can still retrieve relevant content from the website, but it cannot turn that content into a readable answer — it would just be raw text chunks with no coherent response.

**Why Ollama specifically (and not ChatGPT or Gemini)?**
- Completely free — no subscription, no API billing
- Runs offline on your laptop after the model is downloaded
- Your questions never leave your machine (privacy)
- Works with multiple open-source models (`llama3.2:3b`, `mistral`, `phi3`, etc.)

---

## What happens if Ollama is not installed or not running?

If Ollama is missing or `ollama serve` has not been started, the chatbot will still load but every question will return this message in the widget:

> *"The assistant is temporarily unavailable right now. Please try again in a moment."*

The backend logs will show a more specific error, for example:

```
OllamaError: Could not reach Ollama at http://localhost:11434.
Make sure `ollama serve` is running and `llama3.2:3b` is pulled.
```

### How to fix it

| Problem | Fix |
|---------|-----|
| Ollama is not installed | Download from [ollama.com](https://ollama.com/) and install it |
| Ollama is installed but not running | Open a terminal and run `ollama serve` |
| Model is not pulled yet | Run `ollama pull llama3.2:3b` |
| Wrong model name in `.env` | Check `OLLAMA_MODEL` in `backend/.env` matches the pulled model name exactly |

You can verify Ollama is working correctly by opening `http://localhost:11434` in your browser — it should show `Ollama is running`.

---

## Prerequisites

| Tool | Notes |
|------|-------|
| Python 3.11+ | [python.org](https://www.python.org/) |
| Ollama | [ollama.com](https://ollama.com/) — runs the local LLM (see section above) |
| Git | optional, for version control |

---

## Setup

### 1. Clone / open the project folder

```
cd nscet-minirag-chatbot
```

### 2. Create and activate a virtual environment

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate

# Mac / Linux
source venv/bin/activate
```

### 3. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 4. Copy the environment file

```bash
cp .env.example .env
```

No changes needed for the defaults. If your laptop has limited RAM, the defaults already use the lightweight `llama3.2:3b` model.

### 5. Pull the Ollama model

```bash
ollama pull llama3.2:3b
```

To use the higher-quality model (needs ~8 GB RAM):
```bash
ollama pull mistral:7b-instruct-q4_K_M
# then change OLLAMA_MODEL in .env
```

---

## Building the knowledge base (one-time setup)

Run these from the **project root** (not inside `backend/`).

### Step 1 — Crawl the NSCET website

```bash
python scripts/crawl_site.py
```

This saves raw HTML + PDFs to `data/raw/`.

### Step 2 — Build the vector index

```bash
python scripts/build_index.py
```

This cleans, chunks, embeds, and indexes everything into `data/vectorstore/`.

Both steps together take about 5–10 minutes on first run (the embedding model downloads automatically on first use).

---

## Running the chatbot

### Start Ollama (if not already running)

```bash
ollama serve
```

### Start the Flask backend

```bash
# From the project root
bash scripts/run_local.sh

# Or manually from the backend/ folder (venv activated)
python -m app.main
```

Backend runs at `http://127.0.0.1:5000`.

### Open the demo page

Open `frontend/index.html` in your browser. The chatbot widget appears in the bottom-right corner.

---

## Project structure

```
nscet-minirag-chatbot/
├── backend/
│   ├── app/
│   │   ├── api/          # Flask endpoints (/api/chat, /api/health)
│   │   ├── core/         # Config, shared utilities
│   │   ├── ingestion/    # Clean + chunk pipeline
│   │   ├── rag/          # Embeddings, Chroma, retriever, LLM, pipeline
│   │   ├── scraper/      # Site crawler
│   │   ├── session/      # Per-user session memory
│   │   └── main.py       # Flask app entry point
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── index.html        # Demo host page
│   ├── style.css         # Widget + page styles
│   └── script.js         # Widget logic (embeddable)
├── data/
│   ├── raw/              # Crawled HTML + PDFs
│   ├── cleaned/          # Heading-structured JSON
│   ├── chunks/           # Chunked JSON per page
│   └── vectorstore/      # Chroma persistent store
├── scripts/
│   ├── crawl_site.py
│   ├── build_index.py
│   └── run_local.sh
└── docs/
    ├── architecture.md
    ├── flow.md
    └── evaluation.md
```

---

## Adjusting settings

All settings live in `backend/.env`. Key ones to tune:

| Setting | Default | What it does |
|---------|---------|-------------|
| `OLLAMA_MODEL` | `llama3.2:3b` | Swap to `mistral:7b-instruct-q4_K_M` for better quality |
| `RETRIEVAL_TOP_K` | `4` | How many chunks to retrieve per query |
| `RETRIEVAL_MIN_SCORE` | `0.35` | Similarity threshold; below this, bot says "I don't know" |
| `CHUNK_MAX_CHARS` | `800` | Max characters per chunk |
| `SESSION_MAX_TURNS` | `4` | Turns of conversation kept for follow-up context |

---

## Why this system? RAG vs other approaches

This section answers the common question: *"Why build this when ChatGPT already exists?"*

### vs ChatGPT or any general AI

| Problem with plain ChatGPT | How this system solves it |
|---------------------------|--------------------------|
| Answers from training data, which may be **outdated or wrong** about NSCET specifically | Answers only from the live NSCET website, crawled fresh |
| **Makes up details** (hallucination) — e.g. wrong fee amounts or department names | Retrieval threshold + "answer only from context" prompt prevents made-up answers |
| **Costs money** per API call (OpenAI, Anthropic, Google all charge) | Fully free — local LLM via Ollama, no API key, no billing |
| Sends your users' questions to a **third-party server** (data privacy concern) | Everything runs on your own machine — no data leaves the campus |
| No source links — you can't verify where the answer came from | Every answer includes clickable links back to the exact NSCET page |

### vs a simple keyword search (like Ctrl+F on the website)

Keyword search fails when the user's words don't match the page's exact words. For example, "how do I join?" won't find the Admissions page because it uses "apply" and "enroll" — not "join." RAG uses **semantic vector search**, which understands meaning rather than just matching words, so it correctly connects the two.

### vs fine-tuning a language model on NSCET data

Fine-tuning requires thousands of labeled question-answer pairs, GPU compute hours, and machine learning expertise most students don't have access to. RAG achieves similar (often better) accuracy for college-specific facts with just a website crawl and no training at all. It is also **updatable without retraining** — re-run `crawl_site.py` and `build_index.py` whenever the website changes.

### vs a static FAQ page

A FAQ page can only answer the exact questions listed on it. This chatbot:
- Handles any question phrased in any way
- Combines information from multiple pages in one answer
- Supports follow-up questions with session memory
- Can cover every page of the site, not just hand-picked questions

---

## How the RAG system works

1. User types a question in the chat widget.
2. The question is embedded into a vector (same model used during indexing).
3. Chroma finds the top-K most similar chunks from the NSCET site.
4. If the best chunk's similarity score is below `RETRIEVAL_MIN_SCORE`, the bot says it doesn't know — without calling the LLM at all, preventing hallucination.
5. Otherwise, the relevant chunks (with heading breadcrumbs) are bundled into a prompt with strict "answer only from this context" instructions.
6. Ollama (running locally) generates a grounded answer.
7. The answer and source links are sent back to the widget.

### "If we didn't choose Ollama at all in this project — what would happen? What would be different?"

Here's the honest answer:

Without Ollama (or any LLM), the RAG pipeline would only get halfway. It could retrieve the most relevant text chunks from the NSCET website — but it couldn't generate a coherent, natural answer from them. The system would either:

Show raw text chunks directly to the user — fragments like "Admission to B.E. courses is through TNEA. Candidates must..." — no flow, no proper sentence, no polite response. Basically a search result, not a chatbot.

Use a paid cloud API instead (like OpenAI GPT or Google Gemini) — it would work well, but costs money per question, requires an internet connection, sends user data to a third-party server, and needs an API key which can expire or hit rate limits.

Have no generation at all — the project wouldn't be a chatbot anymore, just a search tool.

So Ollama is what converts "here are 4 relevant paragraphs from nscet.org" into "NSCET accepts TNEA scores for admission. The cutoff varies by department. You can check the admissions page for the latest details."

### That is literally the "G" in RAG — without it, you only have the "R" (retrieval), and the project is no longer a chatbot.