# AYUVERSE Shodhana

An AI personal nurse for Panchakarma, grounded in the classical texts. Built by Team Vajra for AyushTech Innovate (Techfest, IIT Bombay).

The prototype follows one patient journey end to end: **Snehapana** (internal oleation with ghee) before **Vamana** or **Virechana**, then the **Samsarjana** recovery diet.

| Module | What it does |
|---|---|
| **Saathi** (`/patient.html`) | The patient's installable web app (PWA), in Hindi or English. Shows the dose the Vaidya set, a digestion timer, a 4-question evening check-in, "I feel unwell" red flags, messages, the recovery diet with recipes and meal photos, and do/avoid advice. Every piece of advice shows its source verse in Devanagari. Read-aloud on patient messages. |
| **Vaidya Console** (`/console.html`) | Patients sorted by alert, readiness signs, dose ladder and digestion trend, eligibility checklist, set the daily dose, declare samyak snigdha, Vamana-day nurse form, grade of cleansing and diet plan. |
| **Granth** (`/granth.html`) | Cited answers from Charaka Samhita, Ashtanga Hridaya and part of Sushruta Samhita. A safety gate runs first, retrieval finds verses, AyurParam answers only from them, and every sentence must cite a retrieved verse. It abstains when nothing matches. |
| **Pramana** (`/pramana.html`) | Anonymised course records, a FHIR R4 export (NAMASTE and ICD-11 codes) and adverse-reaction drafts. Only for courses with the patient's research consent. |

## Safety rules (hard-coded, not left to the model)

- The app **never sets or suggests a dose**. Only the Vaidya does. Dose questions are referred.
- Emergency words show emergency steps (call the Vaidya or 108) without calling the model.
- No cure claims, no medicine or drug-interaction advice, no emergency drug suggestions.
- Snehapana stops at day 7 (CS Su 13/51); undigested ghee after 18 hours holds the next dose (ajīrṇa).
- Eligibility is a checklist for the Vaidya; the app never clears a patient.
- Granth abstains when retrieval confidence is low or the text isn't in the corpus.

## Run locally

```bash
pip install -r requirements.txt
./scripts/build_corpus.sh            # downloads SARIT texts, builds data/verses.json (16,664 verses)
cd backend && uvicorn ayuverse.api:app --port 8000
# open http://localhost:8000
pytest -q ../tests
```

Without `AYURPARAM_URL`, Granth runs in retrieval-only mode and shows the verse summaries.

## Deploy (Modal)

```bash
modal deploy deploy/modal_app.py
```

Needs a Modal secret `huggingface` with `HF_TOKEN`. Then set `AYURPARAM_URL` to the `llm` endpoint and deploy again.

## Layout

```
backend/ayuverse/  ingest.py (TEI to verses), knowledge.py (curated verse cards, glossary), retrieval.py (BM25),
                   safety.py (gate), granth.py (cited answers), rules.py (clinical rules), api.py (FastAPI),
                   store.py (SQLite), seed.py (demo patients), pramana.py (records, FHIR)
web/               Saathi, Console, Granth, Pramana pages, service worker, manifest
tests/             safety, citations, rules, API flow
deploy/            Modal app
```

## Sources and licence

- Classical texts: [SARIT corpus](https://github.com/sarit/SARIT-corpus) TEI editions of Carakasaṃhitā, Aṣṭāṅgahṛdayasaṃhitā and Suśrutasaṃhitā (partial), licensed **CC BY-SA 3.0**. Verse references follow the form "CS Su 13/58".
- The English verse summaries in `knowledge.py` are the team's own, reviewed by our clinical lead.
- Model: AyurParam.
- All patients in the demo are made up.
- Code: MIT, see [LICENSE](LICENSE).

This is a research prototype. It does not replace a qualified Vaidya's examination.
