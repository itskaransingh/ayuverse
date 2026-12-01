"""Parse the SARIT TEI edition of the Carakasamhita into verse records.

Each record keeps the SARIT verse ID (e.g. Ca.1.13.58), so every answer can cite it.
Source: SARIT, CC BY-SA 3.0 (https://github.com/sarit/SARIT-corpus).
"""
import json, re, sys
from collections import OrderedDict
from lxml import etree
from indic_transliteration import sanscript

TEI = "{http://www.tei-c.org/ns/1.0}"
XMLID = "{http://www.w3.org/XML/1998/namespace}id"
BOOKS = {
    "Ca": ("Charaka Samhita", "CS", {1: ("Sutrasthana", "Su"), 2: ("Nidanasthana", "Ni"), 3: ("Vimanasthana", "Vi"),
            4: ("Sharirasthana", "Sha"), 5: ("Indriyasthana", "In"), 6: ("Chikitsasthana", "Chi"),
            7: ("Kalpasthana", "Ka"), 8: ("Siddhisthana", "Si")}),
    "Ah": ("Ashtanga Hridaya", "AH", {1: ("Sutrasthana", "Su"), 2: ("Sharirasthana", "Sha"), 3: ("Nidanasthana", "Ni"),
            4: ("Chikitsasthana", "Chi"), 5: ("Kalpasiddhisthana", "Ka"), 6: ("Uttarasthana", "U")}),
    "Su": ("Sushruta Samhita", "SS", {1: ("Sutrasthana", "Su"), 2: ("Nidanasthana", "Ni"), 3: ("Sharirasthana", "Sha"),
            4: ("Chikitsasthana", "Chi"), 5: ("Kalpasthana", "Ka"), 6: ("Uttaratantra", "U")}),
}
ID_RE = re.compile(r"^(Ca|Ah|Su)\.(\d+)\.(\d+)\.0*(\d+)")

def text_of(el):
    parts = []
    for node in el.iter():
        if node.tag == TEI + "label":
            if node.tail: parts.append(node.tail)
            continue
        if node is el and node.text: parts.append(node.text)
        elif node is not el and node.getparent().tag != TEI + "label":
            if node.text: parts.append(node.text)
            if node.tail: parts.append(node.tail)
    return re.sub(r"\s+", " ", "".join(parts)).strip()

def clean(t):
    t = re.sub(r"\b(Ca|Ah|Su)\.\d+\.\d+\.\d+v.*$", "", t)  # drop variant-reading apparatus
    t = t.replace("&", "").replace(" 'a", "'").replace("'a", "'")
    return re.sub(r"\s+", " ", t).strip()

def deva(t):
    t = re.sub(r"\|\|\s*\d+\s*\|\|", "//", t).replace("|", "/").replace("-", "")
    d = sanscript.transliterate(t, sanscript.IAST, sanscript.DEVANAGARI)
    return d.replace("//", " ॥").replace("/", " ।").replace("  ", " ")

def parse(path):
    root = etree.parse(path).getroot()
    body = root.find(f"{TEI}text")
    verses = OrderedDict(); current = None
    for el in body.iter(TEI + "p", TEI + "l"):
        vid = el.get(XMLID)
        m = ID_RE.match(vid or "")
        if vid and re.match(r"^\w+\.\d+\.\d+\.\d+v", vid):  # variant readings apparatus
            current = None; continue
        if m:
            b = m.group(1); s, a, v = map(int, m.groups()[1:]); current = f"{b}.{s}.{a}.{v}"
            verses.setdefault(current, {"b": b, "s": s, "a": a, "v": v, "lines": []})
        if current is None: continue
        t = text_of(el)
        if t: verses[current]["lines"].append(t)
    out = []
    for vid, d in verses.items():
        iast = clean(" ".join(d["lines"]))
        book, bshort, sth = BOOKS[d["b"]]
        name, short = sth.get(d["s"], (f"Part {d['s']}", str(d["s"])))
        out.append({"id": vid, "text": book, "sthana": name,
                    "chapter": d["a"], "verse": d["v"],
                    "cite": f"{bshort} {short} {d['a']}/{d['v']}",
                    "iast": iast,
                    "devanagari": deva(iast)})
    return out

if __name__ == "__main__":
    recs = [r for p in sys.argv[1:-1] for r in parse(p)]
    json.dump(recs, open(sys.argv[-1], "w"), ensure_ascii=False)
    print(len(recs), "verses")
