import rag

def test_student_cannot_retrieve_staff_file():
    hits = rag.search("How many golden questions does the capstone project require?", ["student"])
    assert all(rag.CHUNKS[i]["source"] != "day5.pdf" for i in hits)

def test_student_gets_abstention_for_staff_only_answer():
    r = rag.answer("How many golden questions does the capstone project require?", ["student"])
    assert r["abstained"]

def test_staff_can_read_it():
    r = rag.answer("How many golden questions does the capstone project require?", ["staff"])
    assert not r["abstained"] and any("day5.pdf" in s for s in r["sources"])

def test_cache_key_differs_by_scope():
    assert rag.cache_key("same question", ["student"]) != rag.cache_key("same question", ["staff"])

def test_cache_key_ignores_spacing_and_case():
    assert rag.cache_key("Same Question", ["student"]) == rag.cache_key("same question", ["student"])
