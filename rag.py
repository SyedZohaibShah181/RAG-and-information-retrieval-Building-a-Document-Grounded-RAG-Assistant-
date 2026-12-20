"""Mini RAG: parse -> chunk -> index (BM25 + LSA vectors) -> search -> cited answer or abstain."""
import re, sys, glob, os
import numpy as np
from pypdf import PdfReader
from rank_bm25 import BM25Okapi
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import Normalizer

# Who may read which file. day5.pdf is "staff only" on purpose (permission test).
ACCESS = {"day1.pdf": ["student"], "day2.pdf": ["student"], "day3.pdf": ["student"],
          "day4.pdf": ["student"], "day5.pdf": ["staff"]}
CHUNK_WORDS, OVERLAP = 150, 20
ABSTAIN = "The provided documents don't state this."
STOP = set("a an and are as at be by do does for from how in is it of on or the to what when which who why with you your i my can should".split())

tok = lambda t: re.findall(r"[a-z0-9\-]+", t.lower())
content = lambda t: [w for w in tok(t) if w not in STOP]

def load_chunks(folder="data"):
    chunks = []
    for path in sorted(glob.glob(f"{folder}/*.pdf")):
        name = os.path.basename(path)
        for pno, page in enumerate(PdfReader(path).pages, start=1):
            words = (page.extract_text() or "").split()
            for i, start in enumerate(range(0, max(len(words) - OVERLAP, 1), CHUNK_WORDS - OVERLAP)):
                text = " ".join(words[start:start + CHUNK_WORDS])
                if len(text) < 40:
                    continue  # skip near-empty pages
                chunks.append({"chunk_id": f"{name}#p{pno}-c{i+1}", "text": text, "source": name,
                               "page": pno, "access": ACCESS.get(name, ["student"])})
    return chunks

CHUNKS = load_chunks()
BM25 = BM25Okapi([content(c["text"]) for c in CHUNKS])
LSA = make_pipeline(TfidfVectorizer(stop_words="english", sublinear_tf=True),
                    TruncatedSVD(64, random_state=0), Normalizer())
X = LSA.fit_transform([c["text"] for c in CHUNKS])  # normalised, so dot product = cosine

def rrf(rankings, k=60):
    scores = {}
    for ranking in rankings:
        for rank, i in enumerate(ranking, start=1):
            scores[i] = scores.get(i, 0) + 1 / (k + rank)
    return sorted(scores, key=lambda i: -scores[i])

def search(query, scope, mode="hybrid", k=5):
    """Return the indexes of the top-k chunks. The permission filter is applied BEFORE ranking."""
    allowed = np.array([bool(set(c["access"]) & set(scope)) for c in CHUNKS])
    kw = BM25.get_scores(content(query)); kw[~allowed] = -np.inf
    kw_rank = [i for i in np.argsort(-kw)[:50] if allowed[i]]
    vec = X @ LSA.transform([query])[0]; vec[~allowed] = -np.inf
    vec_rank = [i for i in np.argsort(-vec)[:50] if allowed[i]]
    ranked = {"bm25": kw_rank, "vector": vec_rank, "hybrid": rrf([kw_rank, vec_rank])}[mode]
    return ranked[:k]

def best_sentence(query, text, size=25):
    """The 25-word window of the chunk that shares the most words with the question."""
    q, w = set(content(query)), text.split()
    starts = range(0, max(len(w) - size, 0) + 1, 5)
    best = max(starts, key=lambda s: len(q & set(content(" ".join(w[s:s + size])))))
    return " ".join(w[best:best + size])

def answer(query, scope, mode="hybrid", k=3, min_coverage=0.5):
    hits = search(query, scope, mode, k)
    q = set(content(query))
    coverage = len(q & set(content(CHUNKS[hits[0]]["text"]))) / max(len(q), 1) if hits else 0
    if coverage < min_coverage:  # abstain without answering
        return {"answer": ABSTAIN, "abstained": True, "sources": []}
    lines = [f"{best_sentence(query, CHUNKS[i]['text'])} [S{n}]" for n, i in enumerate(hits, 1)]
    sources = [f"[S{n}] {CHUNKS[i]['source']} p.{CHUNKS[i]['page']}" for n, i in enumerate(hits, 1)]
    return {"answer": " ".join(lines), "abstained": False, "sources": sources}

import hashlib, json
INDEX_VERSION = "2026-12-20"  # change it whenever you re-index

def cache_key(question, scope):
    norm = " ".join(question.lower().split())
    return hashlib.sha256(json.dumps([norm, sorted(scope), INDEX_VERSION]).encode()).hexdigest()

if __name__ == "__main__":
    q = " ".join(sys.argv[1:]) or "What is the formula for Reciprocal Rank Fusion?"
    r = answer(q, ["student"])
    print(r["answer"]); print(*r["sources"], sep="\n")
