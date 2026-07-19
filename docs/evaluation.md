# Evaluation

## Test question set

Use these questions to manually evaluate the chatbot after running `build_index.py`.
For each question, check: (1) the answer is factually grounded, (2) a source link is provided, (3) no information is made up.

### Admissions
- What is the admission process at NSCET?
- What are the eligibility criteria for B.E. admission?
- Does NSCET accept TNEA rank for admission?
- What is the fee structure for engineering courses?

### Placements
- What companies visit NSCET for campus placements?
- What is the highest placement package offered?
- Is there a training program for placement preparation?

### Departments
- Which departments are available at NSCET?
- Tell me about the Computer Science department.
- What courses are offered in Electronics and Communication Engineering?

### Accreditation / Affiliation
- Is NSCET approved by AICTE?
- Is NSCET affiliated to Anna University?
- Does NSCET have NAAC accreditation?

### General
- Where is NSCET located?
- How do I contact NSCET?
- Does NSCET have a hostel facility?
- What clubs and chapters are active at NSCET?

### Fallback (should NOT answer)
- Who is the Prime Minister of India? (out of scope)
- What are the best Python libraries for machine learning? (out of scope)
- How much does it cost to study in IIT? (about a different college)

## What to check

| Criterion | Pass |
|-----------|------|
| In-scope question gets a grounded answer | Source URL present in response |
| In-scope question with no matching content | Bot politely says it doesn't know |
| Out-of-scope question | Bot says it can't help with that |
| Follow-up question (e.g. "what about its fees?" after a department question) | Uses previous context correctly |
| Typing speed | Response in < 30 seconds on CPU-only |

## Notes on tuning

- If the bot answers out-of-scope questions: raise `RETRIEVAL_MIN_SCORE` slightly (e.g. 0.40).
- If the bot refuses to answer questions it should know: lower `RETRIEVAL_MIN_SCORE` (e.g. 0.30) or increase `RETRIEVAL_TOP_K`.
- If answers are too long: adjust the prompt in `rag/prompt.py`.
- If important pages are missing from the index: check `data/raw/manifest.json` and compare against `scraper/priority_pages.py` keywords.
