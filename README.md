# Multilingual Citizen Complaint & Helpline Triage

An AI-powered civic complaint routing, urgency scoring, and cross-lingual deduplication system built for **BharatGen Techfest '26 (Embeddathon 2026)**. It runs **100% on `param2-embedding`** — with **zero LLMs** and **zero translation APIs**.

## The Problem
Indian municipal portals, college helpdesks, and citizen helplines receive duplicate complaints in Hindi, Punjabi, Marathi, Hinglish, Tamil, Telugu, and more. Staff waste hours manually reading, translating, sorting by department, and closing repeat tickets about the exact same issue.

## Who It's For
- Municipal corporations and civic grievance portals
- Public helplines and citizen-service teams across India
- College/campus helpdesks handling multilingual queries

## Key Features
- **Zero-Shot Department Routing:** Automatically classifies incoming complaints into `Water Supply`, `Electricity`, `Roads & Traffic`, `Sanitation`, and `Digital / UPI` using cosine similarity against department anchor vectors.
- **Urgency / Priority Tagging:** Flags every complaint as `HIGH`, `MEDIUM`, or `LOW` urgency (e.g., pothole accident risk → `🔴 HIGH`, multi-day water cut → `🟡 MEDIUM`).
- **Cross-Lingual Duplicate Detection:** Merges duplicate complaints written in different languages and scripts (e.g., Hinglish pothole ↔ Punjabi pothole at **0.88** similarity; Marathi garbage ↔ English garbage at **0.75** similarity).
- **Impact Visualization:** Grouped Plotly bar chart comparing raw incoming complaints vs. unique tickets after deduplication.
- **Interactive Live Triage UI:** Built with `ipywidgets` so judges or operators can type any complaint in their language and instantly see its routed department, priority level, and duplicate match.
- **Fast Batching:** Uses `embed_batch()` to embed lists of texts in a single API call to `param2-embedding`.

## Strict Model Constraint (Every Model Call)
This project strictly uses **only one AI model**:
- **Model:** `param2-embedding` (`2048` dimensions)
- **Endpoint:** `https://api-3cf4b59f.bharatgen.com/v1/embeddings`
- **Where it is called:**
  - `embed(text)` — single-string embedding (cached in `_cache`) for live queries and step-by-step exploration.
  - `embed_batch(texts)` — batched embedding for department anchors, priority anchors, incoming complaints, and the 9-language stress test.
- No generative LLMs, external translation models, or secondary classifiers are used anywhere in the pipeline.

## Tech Stack
- **Python 3** (Google Colab)
- **BharatGen Param 2 Embedding API** (`requests`)
- **NumPy** (vector normalization, cosine similarity, matrix dot products)
- **Plotly** & **Matplotlib** (interactive bar charts, gauges, heatmaps, 2-D PCA meaning map)
- **ipywidgets** (live triage interface)

## How to Run (Google Colab)
1. Open `src/Nodezero.ipynb` in Google Colab.
2. Add your API key to **Colab Secrets** (`🔑` icon on the left sidebar):
   - Name: `PARAM_API_KEY`
   - Value: your BharatGen Param API key
   - Toggle **Notebook access** ON.
   - *(Never commit your real API key—see `.env.example` for the variable name only.)*
3. Click **Runtime → Run all** to execute all cells (`[1]` to `[17]`) top-to-bottom.
4. Scroll to cells **`[15]`–`[17]`** to view the triage table, **Raw vs. Unique Tickets** Plotly chart, live **Triage & Match** box, and 9-language stress test.

## Evaluation Results Summary
Full breakdown is in [`evaluation/results.md`](evaluation/results.md).

- **Batch routing accuracy (5 languages — English, Hindi, Hinglish, Punjabi, Marathi):** **8 / 8 (100%)**
- **Extra-language stress test (9 languages — Tamil, Telugu, Bengali, Gujarati, Kannada, Malayalam, Odia, Assamese, Urdu):** **8 / 9 (89%)**
- **Overall routing accuracy:** **16 / 17 (94%)**
- **Cross-lingual deduplication:** `8 raw complaints → merged into 7 unique tickets` (`threshold = 0.75`)
- **Live query test:** `"paani ki pipeline toot gayi hai"` → **Water Supply** (`0.791`), **MEDIUM** (`0.727`), matched duplicate `"हमारे इलाके में दो दिन से पानी नहीं आ रहा है"` (`0.733`)

## Languages Tested (14)
English, Hindi, Hinglish, Punjabi, Marathi, Tamil, Telugu, Bengali, Gujarati, Kannada, Malayalam, Odia, Assamese, Urdu.

## Future Plans
- Deploy the backend logic as a standalone **Streamlit** web dashboard.
- Add persistent vector caching (`np.save`) and real municipal/helpline CSV ingestion.
- Expand language anchors to cover all **22 scheduled Indian languages** and fine-tune the Telugu street-light vs. roads anchor.

## Credits
Built by **Mandeep Kaur** for **BharatGen Techfest '26 · Embeddathon 2026** using BharatGen's `param2-embedding` model.
