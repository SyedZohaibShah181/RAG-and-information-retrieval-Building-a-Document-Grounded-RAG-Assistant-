# Assignment: Building a Document-Grounded RAG Assistant


---

## Part A answers and decision record

### Task 1: Chunk count
Command: `python -c "import rag; print(len(rag.CHUNKS))"`
```text
114
```
Total chunks with `day1.pdf`–`day5.pdf` at starter settings (`CHUNK_WORDS = 150`, `OVERLAP = 20`): **114** (the assignment notes the starter corpus gives 113; my run on these five PDFs produced 114).

### Task 2: Hand calculations
Formula: `n = ceil((L - o) / (s - o))` with `L = 3,000` words and overlap `o = 20` words.

1. **`s = 150`, `o = 20`:**
   - Stride: `s - o = 150 - 20 = 130`
   - Numerator: `L - o = 3000 - 20 = 2980`
   - Chunks: `n = ceil(2980 / 130) = ceil(22.923) = 23` chunks
   - Words stored: 22 full chunks hold `22 × 150 = 3,300` words; chunk 23 starts at word `22 × 130 = 2,860` and holds the remaining `3,000 - 2,860 = 140` words.
   - Exact words stored = `3,300 + 140 = 3,440` words (`L + (n - 1) × o = 3,000 + 22 × 20 = 3,440`; upper bound if all full: `23 × 150 = 3,450` words).

2. **`s = 300`, `o = 20`:**
   - Stride: `s - o = 300 - 20 = 280`
   - Numerator: `L - o = 3000 - 20 = 2980`
   - Chunks: `n = ceil(2980 / 280) = ceil(10.643) = 11` chunks
   - Words stored: 10 full chunks hold `10 × 300 = 3,000` words; chunk 11 starts at word `10 × 280 = 2,800` and holds the remaining `3,000 - 2,800 = 200` words.
   - Exact words stored = `3,000 + 200 = 3,200` words (`L + (n - 1) × o = 3,000 + 10 × 20 = 3,200`; upper bound if all full: `11 × 300 = 3,300` words).

Larger chunks produce fewer chunks with less overlap duplication but coarser matching; smaller chunks match more precisely but create more chunks and repeated text.

### Task 3: Parsed text of `day2.pdf` page 3 and two defects
Command: `python -c "from pypdf import PdfReader; print(PdfReader('data/day2.pdf').pages[2].extract_text()[:700])"`

Raw excerpt (via `repr`):
```text
'Vector indexes and ANN\nExact (brute-force) search compares the query with every vector. With 1,000,000 chunks of 768\ndimensions that is about 768 million multiply-adds per query. Approximate nearest neighbour \ue081ANN\ue082\nindexes trade a little recall for a large speed-up by searching only a promising region.\nHNSW · layered graph\nLong jumps on sparse top layers, fine steps below.\nIVF · partition into clusters\nquery\nSearch only the nearest cluster(s), not all vectors.\nFigure 2.3 \ue08b Two ANN ideas. Both skip most comparisons. The price: the true nearest neighbour is occasionally\nmissed. Tuning knobs (how many clusters or graph neighbours to visit) move you along the speed ↔ recall curve.\nKeyword search'
```

- **Defect 1 (corrupted private-use glyphs for punctuation/symbols):** `"Approximate nearest neighbour \ue081ANN\ue082"` and `"Figure 2.3 \ue08b Two ANN ideas"` — `pypdf` extracted Unicode Private Use Area characters (`\ue081`, `\ue082`, `\ue08b`) instead of `(`, `)`, and the dash separator.
- **Defect 2 (flattened diagram label injected into body text):** `"IVF · partition into clusters\nquery\nSearch only the nearest cluster(s), not all vectors."` — the diagram label `query` is extracted as a loose standalone line, losing its visual position and arrow in Figure 2.3.

### Task 4: Sample chunk record (`rag.CHUNKS[10]`)
Command: `python -c "import rag; print(rag.CHUNKS[10])"`

```python
{'chunk_id': 'day1.pdf#p5-c1', 'text': "INDEXING · offline · repeated when documents change Load PDF, DOCX, HTML Parse text, tables, OCR Clean headers, footers Chunk size, overlap Attach metadata source, page, date Represent \ue1d7 Phase 2 The index stores each chunk's text, its searchable representation and its metadata. Where parsing silently breaks Two columns read across, lines interleave Tables flattened, cells lose headers Scanned pages no text layer \ue1d7 OCR needed Headers / footers repeat on every chunk as noise Figure 1.2 \ue08b The ingestion pipeline and its failure points. “Representˮ (embeddings, keyword index) is opened in Phase 2. EXERCISE · 1 0 MIN Run plain text extraction on the scanned page and the two-column page from the practice corpus. Students read the raw output and list every defect they see. Rule for the weekend: always read your parsed text before you chunk it. Chunking (keeps the current plan) Chunks are smaller pieces that let", 'source': 'day1.pdf', 'page': 5, 'access': ['student']}
```

- `chunk_id` (`'day1.pdf#p5-c1'`): unique identifier combining filename, page number, and chunk index within that page, used to trace the chunk back to its source location.
- `text`: the parsed ~150-word window that is indexed and searched (also showing corrupted private-use characters `\ue1d7` for `→`, `\ue08b` for the dash, and `“Representˮ`, plus broken spacing in `1 0 MIN`).
- `source` (`'day1.pdf'`): PDF filename, used for citations and looking up document permissions in `ACCESS`.
- `page` (`5`): 1-based PDF page number, printed in citations (`[S1] day1.pdf p.5`).
- `access` (`['student']`): list of roles permitted to retrieve this chunk (`day5.pdf` is `['staff']`).

### Task 5: Decision record

| Field | Your entry |
|---|---|
| Decision | Chunk size `150` words, overlap `20` words (stride `130` words). |
| Context | Week 6 slide decks (47 pages total, 12,411 words): short slides, bullet lists, technical text, tables/figures, and some formulas. |
| Options | `(150, 20)` vs `(300, 20)` vs `(80, 20)`. |
| Evidence | On the 20-question golden set (hybrid mode): `150, 20` gave Recall@5 `0.967`, MRR `0.922`, abstained `4/5`; reducing `CHUNK_WORDS` to `80` dropped Recall@5 to `0.900` and MRR to `0.847` (abstention stayed `4/5`). |
| Trade-off | Smaller chunks give sharper matching in theory but create more chunks, more overlap duplication, and split slide context across boundaries; larger chunks retain more context per hit at the cost of noisier retrieval. |
| Revisit if | Recall@5 falls below ~`0.6` or abstention accuracy drops significantly on newly added documents. |
| Acceptance criteria | Chunk count recorded (`114`), both hand calculations shown, two real defects quoted, one chunk record labelled. |

### Bonus challenge (+2): `CHUNK_WORDS = 60`
- Total words across all 5 PDFs: `L = 12,411` words across 47 pages.
- Continuous-document formula prediction: `ceil((12411 - 20) / (60 - 20)) = ceil(12391 / 40) = 310` chunks.
- Actual count returned by `load_chunks()` with `CHUNK_WORDS = 60`: **313** chunks (`0` chunks skipped for `len(text) < 40`).
- Why they differ (one sentence): The formula treats all 12,411 words as one continuous document (`310`), whereas `load_chunks()` chunks each of the 47 pages separately and rounds up on every page boundary (`sum(ceil(max(L_p - 20, 1) / 40)) = 313`), adding 3 chunks.

---

## Part B results table and three checked questions

### Task 1: Starter 13-question evaluation
```text
{'mode': 'bm25', 'recall@5': 0.95, 'mrr': 0.92, 'abstained_correctly': '3/3'}
{'mode': 'vector', 'recall@5': 1.0, 'mrr': 1.0, 'abstained_correctly': '3/3'}
{'mode': 'hybrid', 'recall@5': 0.95, 'mrr': 0.95, 'abstained_correctly': '3/3'}
```

### Task 2: Expanded 18-question evaluation (`q14`–`q18`, 4 unanswerable)
Added `q14` (`day2.pdf` p.3), `q15` (`day3.pdf` p.3), `q16` (`day4.pdf` p.3), `q17` (`day4.pdf` p.5), and `q18` (unanswerable: SLA uptime percentage):
```text
{'mode': 'bm25', 'recall@5': 0.964, 'mrr': 0.943, 'abstained_correctly': '4/4'}
{'mode': 'vector', 'recall@5': 1.0, 'mrr': 1.0, 'abstained_correctly': '4/4'}
{'mode': 'hybrid', 'recall@5': 0.964, 'mrr': 0.964, 'abstained_correctly': '4/4'}
```

### Bonus challenge (+2): 20-question capstone set (`q19`–`q20`, 5 unanswerable)
Added `q19` (`"What three things does the index store for each chunk?"`, `day1.pdf` p.5) and `q20` (plausible-but-unanswerable: `"What is the retry limit and rate-limit quota per minute for the embedding API?"`, `[]`):
```text
{'mode': 'bm25', 'recall@5': 0.9, 'mrr': 0.88, 'abstained_correctly': '4/5'}
{'mode': 'vector', 'recall@5': 1.0, 'mrr': 0.947, 'abstained_correctly': '4/5'}
{'mode': 'hybrid', 'recall@5': 0.967, 'mrr': 0.922, 'abstained_correctly': '4/5'}
```
- **Did the assistant abstain on `q20`?** **No** at starter `min_coverage = 0.5`. Four of `q20`'s eight content tokens (`api`, `limit`, `per`, `retry`) appear in `day4.pdf` p.2, giving exact coverage `4/8 = 0.50`, so it returned a spurious extract citing `day4.pdf p.2` and `day4.pdf p.4` instead of abstaining.

### Tasks 3 & 4: Results table (20-question `golden.json`)

| Change (one at a time) | Recall@5 | MRR | Abstained correctly | Kept? |
|---|---|---|---|---|
| Baseline: BM25 only (`150, 20`, SVD `64`) | 0.900 | 0.880 | 4/5 | — (baseline) |
| Hybrid (BM25 + vector, RRF) | 0.967 | 0.922 | 4/5 | yes (+0.067 Recall@5 and +0.042 MRR over BM25) |
| Change 1: `CHUNK_WORDS` 150 → 80 (hybrid) | 0.900 | 0.847 | 4/5 | no (Recall@5 dropped −0.067 and MRR dropped −0.075) |
| Change 2: `TruncatedSVD` 64 → 32 (hybrid) | 1.000 | 0.967 | 3/5 | no (Recall@5 and MRR rose, but abstention dropped from 4/5 to 3/5) |

Raw `eval.py` output for both single changes (each run alone, then undone):
- **`CHUNK_WORDS = 80`:**
  ```text
  {'mode': 'bm25', 'recall@5': 0.833, 'mrr': 0.833, 'abstained_correctly': '4/5'}
  {'mode': 'vector', 'recall@5': 0.9, 'mrr': 0.85, 'abstained_correctly': '5/5'}
  {'mode': 'hybrid', 'recall@5': 0.9, 'mrr': 0.847, 'abstained_correctly': '4/5'}
  ```
- **`TruncatedSVD(32, random_state=0)`:**
  ```text
  {'mode': 'bm25', 'recall@5': 0.9, 'mrr': 0.88, 'abstained_correctly': '4/5'}
  {'mode': 'vector', 'recall@5': 1.0, 'mrr': 0.906, 'abstained_correctly': '5/5'}
  {'mode': 'hybrid', 'recall@5': 1.0, 'mrr': 0.967, 'abstained_correctly': '3/5'}
  ```

### Task 5: Three checked questions

1. `python rag.py "What is HNSW?"`
   ```text
   and filters. What to study, in order # TOPIC SOURCE IN THIS PDF 1 Phase 2: embeddings and vector mxes trade a little recall for a large speed-up by searching only a promising region. HNSW · layered graph [S2] Graph-paper embedding space; define embedding; same model, same space. Cosine by hand on three vectors; normalisation → dot product. 768M operations per query; HNSW and [S3]
   [S1] day2.pdf p.1
   [S2] day2.pdf p.3
   [S3] day2.pdf p.4
   ```
   - **Citation correct:** **No for `[S1]` (Yes at `[S2]`).** `[S1]` `day2.pdf` p.1 is only the table of contents mentioning `ANN (HNSW, IVF)` and `[S3]` p.4 is the run of show; the actual definition (`HNSW · layered graph — Long jumps on sparse top layers, fine steps below.`) is on `day2.pdf` p.3 (`[S2]`).

2. `python rag.py "Why should you always read your parsed text before chunking it?"`
   ```text
   Students read the raw output and list every defect they see. Rule for the weekend: always read you Chunking (keeps the current plan) Chunks are smaller pieces that let retrieval return a focused passage. [S2] HANDS-ON NOTES 1. Read your parsed text first Plain text extraction with pypdf on PDF page 4 of the Saturday plan, which holds the ingestion [S3]
   [S1] day1.pdf p.5
   [S2] day1.pdf p.5
   [S3] day1.pdf p.8
   ```
   - **Citation correct:** **Yes.** `day1.pdf` p.5 contains the ingestion failure modes and the exact line `"Rule for the weekend: always read your parsed text before you chunk it."` (backed up by `day1.pdf` p.8 at `[S3]`).

3. `python rag.py "What does the faithfulness metric measure?"`
   ```text
   REMEMBER Grounded prompt, labelled sources, citations checked in code, abstention tested. Measure 
   retrieval (Recall@K, MRR) and generation (faithfulness, relevance) separately, on fixed questions, against a [S1] which metric, measured on which questions?' RAG Sunday plan, p. 2 p. 6 4 Phase 5: 
   evaluation and debugging P@K, R@K, MRR, nDCG, faithfulness, failure [S2] defence rubric (build continues after the weekend) 105 min PHASE 5 Measure is it actually good? PHASE 6 Harden will it survive users? PHASE 7 [S3]
   [S1] day3.pdf p.12
   [S2] day3.pdf p.1
   [S3] day3.pdf p.6
   ```
   - **Citation correct:** **No.** `[S1]` `day3.pdf` p.12 is only a summary "REMEMBER" slide, `[S2]` p.1 is the table of contents, and `[S3]` p.6 is the Sunday schedule; the actual definition of faithfulness (`every claim supported by the retrieved chunks`, Figure 5.1) is on `day3.pdf` p.8.

---

## Part C pytest output, cache-key explanation and triage row

### Task 1: Passing `pytest` run
Command: `python -m pytest -q`
```text
.....                                                                    [100%]
5 passed in 12.71s
```

### Task 2: Broken-filter `pytest` run (and recovery)
With `allowed = np.ones(len(CHUNKS), dtype=bool)` in `search()`:
```text
==================================== short test summary info ====================================
FAILED test_permission.py::test_student_cannot_retrieve_staff_file - assert False
FAILED test_permission.py::test_student_gets_abstention_for_staff_only_answer - assert False
2 failed, 3 passed in 11.88s
```
Full failing assertions (from verification run):
```text
FF...                                                                    [100%]
test_permission.py:6: AssertionError  (test_student_cannot_retrieve_staff_file)
test_permission.py:10: AssertionError (test_student_gets_abstention_for_staff_only_answer)
```
After restoring `allowed = np.array([bool(set(c["access"]) & set(scope)) for c in CHUNKS])`:
```text
.....                                                                    [100%]
5 passed in 11.77s
```
*(Final clean verification run after restoring all starter settings: `5 passed in 12.59s`.)*

### Task 3: Cache-key explanation
`cache_key(question, scope)` hashes the normalized question text, the sorted **permission scope**, and **`INDEX_VERSION`**. If the cache key contained only the question text, a manager (`["staff"]`) asking the question first would cache an answer sourced from `day5.pdf`, and an intern (`["student"]`) asking the same question later would hit that cache entry and receive the restricted staff-only answer—bypassing access control. Including `INDEX_VERSION` also prevents stale answers from being served after documents are edited and re-indexed.

### Tasks 4 & 5: Triage table
Full `python triage.py` output:
```text
q01 rank 1 | How many input tokens does the send-everything approach need
q02 rank 1 | Which value of k is commonly used in Reciprocal Rank Fusion?
q03 rank 2 | Why is a cross-encoder reranker only used on a shortlist?
q04 rank 1 | What must the cache key include in a multi-user RAG system?
q05 rank 1 | What are the exponential backoff waits for retries?
q06 rank 1 | What is the difference between faithfulness and answer relev
q07 rank 1 | Which metric rewards graded relevance and position in the ra
q08 rank 1 | How do I calculate the maximum number of chunks that fit in 
q09 rank 1 | Which retriever finds an exact error code like E4021?
q10 rank 1 | A PDF was edited this morning and users still get the old an
q14 rank 1 | What are the two approximate nearest neighbour index ideas s
q15 rank 1 | What should you do if users complain the bot says I don't kn
q16 rank 1 | How do you prevent one customer from seeing another customer
q17 rank 1 | What should you use instead of RAG to calculate total overti
q19 rank 3 | What three things does the index store for each chunk?
```

Worst-ranked question (`q19`, rank 3 in hybrid; note `q03` is also rank 2 among the starter 13 questions):

| Question | In parsed chunks? (yes/no) | In top 5? (yes/no) | Stage | Fix to try |
|---|---|---|---|---|
| `q19` (rank 3): "What three things does the index store for each chunk?" | yes (`day1.pdf#p5-c1` contains `"The index stores each chunk's text, its searchable representation and its metadata."`) | yes (rank 3 in hybrid; not in BM25 top 5, rank 5 in vector) | retrieval (ranking; strictly `generation` under the two-yes/no flowchart, though the cause of rank 3 vs rank 1 is retrieval scoring) | Add a cross-encoder reranker over the top 20 hybrid hits (or query expansion / stronger weighting on vector matches). It worked if `MRR` rises in the results table without `Recall@5` dropping. |

*(For `q03`, rank 2 in hybrid: the answer is in `day2.pdf#p6-c2`, and it ranked #2 only because `day3.pdf#p11-c1` contains a Python golden-set dict quoting the question verbatim, pushing `day3.pdf` p.11 to #1 in BM25 and RRF.)*

---

## Part D answers

1. **Precision@5, Recall@5, and Reciprocal Rank** for `[N, R, R, N, R]` with 4 relevant chunks in total:
   - Relevant chunks retrieved in top 5: `3` (ranks 2, 3, and 5).
   - `Precision@5 = 3 / 5 = 0.60`
   - `Recall@5 = 3 / 4 = 0.75`
   - `Reciprocal Rank = 1 / 2 = 0.50` (first relevant chunk is at rank 2)

2. **Cache hit rate for 1.5 s average latency:**
   ```text
   h * 0.1 + (1 - h) * 3 = 1.5
   0.1h + 3 - 3h = 1.5
   2.9h = 1.5
   h = 1.5 / 2.9 = 15 / 29 ≈ 0.5172 (51.7%)
   ```
   Check: `0.51724 × 0.1 + 0.48276 × 3 = 0.05172 + 1.44828 = 1.500 s`.

3. **Maximum chunks in an 8,000-token context window:**
   - Reserved tokens: `600 (system prompt) + 150 (question) + 800 (answer) = 1,550` tokens.
   - Available for chunks: `8,000 - 1,550 = 6,450` tokens.
   - Largest whole number of 400-token chunks: `floor(6450 / 400) = floor(16.125) = 16` chunks (`6,400` tokens used, `50` tokens remaining).

4. **Two things required in the cache key of a multi-user system:**
   - The user's **permission scope** (so a restricted user never receives a cached answer built from documents they may not access).
   - The **index version** (so cached answers are invalidated whenever documents change and are re-indexed).

5. **Two kinds of question where standard RAG is the wrong tool (and what to use instead):**
   - **Exact aggregations or counting across structured data** (e.g., "What was total overtime paid last year?"): top-k chunk retrieval sees only a few passages and cannot sum all records accurately; use **SQL / database queries** (or LLM-generated text-to-SQL) instead.
   - **Live / real-time facts or state-changing actions** (e.g., "What is today's stock level?" or "Cancel my booking"): static indexed chunks are stale and read-only; use **live API / tool calls** instead.

---

## Assistant disclosure
I used an AI coding assistant to help set up the starter scripts, debug a JSON syntax error in `golden.json`, toggle and restore the single-change experiments and broken-filter check, verify PDF page citations against `data/day1.pdf`–`day5.pdf`, and format `notes.md`. All numbers above come from runs executed against the actual Week 6 PDFs on this machine.