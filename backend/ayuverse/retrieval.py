"""Hybrid retrieval over curated verse cards and the full SARIT corpus (BM25)."""
import json, re, os
from rank_bm25 import BM25Okapi
from .knowledge import CARDS, GLOSSARY

DATA = os.environ.get("AYUVERSE_DATA", os.path.join(os.path.dirname(__file__), "..", "..", "data"))
TOK = re.compile(r"[a-zāīūṛṝḷṅñṭḍṇśṣḥṃ]+")
STOP = set("the a an of to and or in on for is are what which who when how should be does do with after before during my i me can".split())

def toks(s):
    return [t for t in TOK.findall(s.lower()) if t not in STOP and len(t) > 1]

class Index:
    def __init__(self):
        self.verses = {r["id"]: r for r in json.load(open(os.path.join(DATA, "verses.json")))}
        self.cards = CARDS
        self.card_bm = BM25Okapi([toks(c["gist"] + " " + c["tags"] + " " + c["topic"]) for c in CARDS])
        self.all_ids = list(self.verses)
        self.all_bm = BM25Okapi([toks(self.verses[i]["iast"]) for i in self.all_ids])

    def expand(self, q):
        extra = " ".join(v for k, v in GLOSSARY.items() if k in q.lower())
        return q + " " + extra

    def search(self, q, k=4):
        qt = toks(q)
        scores = self.card_bm.get_scores(qt)
        top = max(scores) if len(scores) else 0
        ranked = sorted(range(len(self.cards)), key=lambda i: -scores[i])[:k]
        hits = []
        for i in ranked:
            if scores[i] <= 0: continue
            c = self.cards[i]; v = self.verses[c["id"]]
            hits.append({**v, "gist": c["gist"], "topic": c["topic"], "score": round(float(scores[i] / top), 2) if top else 0, "curated": True})
        if not hits:  # fall back to the whole corpus via Sanskrit glossary terms
            et = toks(self.expand(q))
            s2 = self.all_bm.get_scores(et)
            for i in sorted(range(len(self.all_ids)), key=lambda i: -s2[i])[:k]:
                if s2[i] > 0:
                    hits.append({**self.verses[self.all_ids[i]], "gist": None, "score": round(float(s2[i]), 2), "curated": False})
        return hits, float(top)

_INDEX = None
def index():
    global _INDEX
    if _INDEX is None: _INDEX = Index()
    return _INDEX
