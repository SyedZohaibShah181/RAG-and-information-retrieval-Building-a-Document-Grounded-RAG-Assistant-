import json, rag

for g in json.load(open("golden.json")):
    if not g["pages"]:
        continue
    want = {tuple(p) for p in g["pages"]}
    hits = rag.search(g["question"], g["scope"], "hybrid", 5)
    got = [(rag.CHUNKS[i]["source"], rag.CHUNKS[i]["page"]) for i in hits]
    rank = next((r for r, p in enumerate(got, 1) if p in want), None)
    print(g["id"], "rank", rank if rank else "NOT in top 5", "|", g["question"][:60])
