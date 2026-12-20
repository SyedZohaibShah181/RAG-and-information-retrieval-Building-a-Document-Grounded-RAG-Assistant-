import json, sys
import rag

GOLDEN = json.load(open("golden.json"))

def evaluate(mode, k=5):
    recalls, rrs, abst_ok, abst_n = [], [], 0, 0
    for g in GOLDEN:
        if not g["pages"]:  # unanswerable: must abstain
            abst_n += 1
            abst_ok += rag.answer(g["question"], g["scope"], mode)["abstained"]
            continue
        want = {tuple(p) for p in g["pages"]}
        hits = rag.search(g["question"], g["scope"], mode, k)
        got = [(rag.CHUNKS[i]["source"], rag.CHUNKS[i]["page"]) for i in hits]
        recalls.append(len(want & set(got)) / len(want))
        rrs.append(next((1 / r for r, p in enumerate(got, 1) if p in want), 0.0))
    return {"mode": mode, "recall@5": round(sum(recalls) / len(recalls), 3),
            "mrr": round(sum(rrs) / len(rrs), 3), "abstained_correctly": f"{abst_ok}/{abst_n}"}

if __name__ == "__main__":
    for mode in ["bm25", "vector", "hybrid"]:
        print(evaluate(mode))
