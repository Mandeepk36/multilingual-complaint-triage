import os
import requests
import numpy as np
import plotly.graph_objects as go
import streamlit as st

# --- Page config ---
st.set_page_config(
    page_title="Multilingual Citizen Complaint Triage",
    page_icon="🇮🇳",
    layout="wide",
)

URL = "https://api-3cf4b59f.bharatgen.com/v1/embeddings"
MODEL = "param2-embedding"
BRICK = "#c8371e"

# Load API key from Streamlit Secrets or environment variable
API_KEY = st.secrets.get("PARAM_API_KEY", os.environ.get("PARAM_API_KEY", ""))

# --- Embedding helper (100% param2-embedding) ---
@st.cache_data(show_spinner=False)
def embed_batch(texts):
    if not API_KEY:
        raise RuntimeError("Missing PARAM_API_KEY. Add it in Streamlit App Settings → Secrets.")
    r = requests.post(
        URL,
        headers={"Authorization": f"Bearer {API_KEY}"},
        json={"model": MODEL, "input": list(texts)},
        timeout=60,
    )
    if r.status_code != 200:
        raise RuntimeError(f"HTTP {r.status_code}: {r.text[:300]}")
    data = sorted(r.json()["data"], key=lambda x: x["index"])
    vecs = np.array([d["embedding"] for d in data], dtype=np.float32)
    return vecs / np.linalg.norm(vecs, axis=1, keepdims=True)


DEPARTMENTS = {
    "Water Supply": "water leakage, no water supply, dirty drinking water, broken water pipe, पानी नहीं आ रहा",
    "Electricity": "power cut, electricity outage, broken street light, voltage issue, बिजली गुल",
    "Roads & Traffic": "pothole, broken road, traffic jam, damaged footpath, सड़क खराब है",
    "Sanitation": "garbage pile, overflowing drain, sewage smell, cleaning needed, कचरा नहीं उठाया",
    "Digital / UPI": "UPI payment failed, portal not working, OTP issue, Aadhaar update error",
}

PRIORITY = {
    "HIGH": "life threatening, accident risk, electric shock, emergency, severe danger, तुरंत, हादसा, accident ho sakta hai",
    "MEDIUM": "service disrupted for days, no water, power cut, garbage overflow, बहुत परेशानी",
    "LOW": "minor inconvenience, suggestion, general inquiry, request for information",
}

DEFAULT_COMPLAINTS = [
    "हमारे इलाके में दो दिन से पानी नहीं आ रहा है",
    "No water supply in Sector 14 since yesterday morning",
    "Main road pe bahut bada gadda hai, accident ho sakta hai",
    "Street light is not working near the bus stand",
    "ਸੜਕ 'ਤੇ ਬਹੁਤ ਟੋਏ ਹਨ, ਗੱਡੀ ਚਲਾਉਣੀ ਔਖੀ ਹੈ",
    "कचरा गाडी आज आली नाही, खूप दुर्गंधी येत आहे",
    "Bijli subah se gayi hui hai, invertor bhi band ho gaya",
    "Garbage has not been picked up for 4 days near the park",
]

# --- Header ---
st.title("🇮🇳 Multilingual Citizen Complaint & Helpline Triage")
st.caption("100% powered by BharatGen `param2-embedding` (2048-dim) · Zero LLMs · Zero translation APIs")

if not API_KEY:
    st.error("API key not configured. In Streamlit Community Cloud, open **Settings → Secrets** and add `PARAM_API_KEY = \"your-key\"`.")
    st.stop()

# Sidebar controls
with st.sidebar:
    st.header("⚙️ Controls")
    dedup_threshold = st.slider("Batch duplicate threshold", 0.55, 0.90, 0.75, 0.01)
    live_threshold = st.slider("Live match threshold", 0.55, 0.90, 0.72, 0.01)
    st.markdown("---")
    st.markdown("**Languages tested:** 14")
    st.caption("English, Hindi, Hinglish, Punjabi, Marathi, Tamil, Telugu, Bengali, Gujarati, Kannada, Malayalam, Odia, Assamese, Urdu")

# Compute anchor & batch embeddings (cached)
dept_names = list(DEPARTMENTS.keys())
prio_names = list(PRIORITY.keys())
dept_vecs = embed_batch(tuple(DEPARTMENTS.values()))
prio_vecs = embed_batch(tuple(PRIORITY.values()))
comp_vecs = embed_batch(tuple(DEFAULT_COMPLAINTS))

# --- Live Triage Section ---
st.subheader("🔎 Live Triage & Duplicate Check")
user_complaint = st.text_input(
    "Type a citizen complaint in any Indian language, English, or Hinglish:",
    value="paani ki pipeline toot gayi hai",
)
if st.button("Triage & Match", type="primary") or user_complaint:
    q = embed_batch((user_complaint,))[0]
    d_scores = dept_vecs @ q
    p_scores = prio_vecs @ q
    m_scores = comp_vecs @ q

    best_d = int(np.argmax(d_scores))
    best_p = int(np.argmax(p_scores))
    best_m = int(np.argmax(m_scores))

    c1, c2, c3 = st.columns(3)
    c1.metric("Routed Department", dept_names[best_d], f"Score: {d_scores[best_d]:.3f}")
    badge = {"HIGH": "🔴 HIGH", "MEDIUM": "🟡 MEDIUM", "LOW": "🟢 LOW"}[prio_names[best_p]]
    c2.metric("Urgency / Priority", badge, f"Score: {p_scores[best_p]:.3f}")
    if m_scores[best_m] >= live_threshold:
        c3.metric("Duplicate Status", "♻️ Possible Duplicate", f"Score: {m_scores[best_m]:.3f}")
        st.info(f"**Closest existing complaint:** \"{DEFAULT_COMPLAINTS[best_m]}\"")
    else:
        c3.metric("Duplicate Status", "🆕 New Unique Ticket", f"Max sim: {m_scores[best_m]:.3f}")

st.markdown("---")

# --- Batch Dashboard Section ---
dept_scores = comp_vecs @ dept_vecs.T
prio_scores = comp_vecs @ prio_vecs.T
routed_depts = [dept_names[int(np.argmax(dept_scores[i]))] for i in range(len(DEFAULT_COMPLAINTS))]
routed_prios = [prio_names[int(np.argmax(prio_scores[i]))] for i in range(len(DEFAULT_COMPLAINTS))]

# Union-Find Deduplication
sim_matrix = comp_vecs @ comp_vecs.T
parent = list(range(len(DEFAULT_COMPLAINTS)))
def find(x):
    while parent[x] != x:
        x = parent[x]
    return x

for i in range(len(DEFAULT_COMPLAINTS)):
    for j in range(i + 1, len(DEFAULT_COMPLAINTS)):
        if sim_matrix[i, j] >= dedup_threshold:
            parent[find(j)] = find(i)

unique_tickets = {}
for i in range(len(DEFAULT_COMPLAINTS)):
    unique_tickets.setdefault(find(i), []).append(i)

st.subheader("📊 Batch Deduplication Impact")
k1, k2, k3 = st.columns(3)
k1.metric("Raw Complaints", len(DEFAULT_COMPLAINTS))
k2.metric("Unique Tickets", len(unique_tickets))
k3.metric("High Urgency", routed_prios.count("HIGH"))

raw_counts = {d: routed_depts.count(d) for d in dept_names}
uniq_counts = {d: 0 for d in dept_names}
for root in unique_tickets:
    uniq_counts[routed_depts[root]] += 1

fig = go.Figure(data=[
    go.Bar(name="Raw Incoming Complaints", x=dept_names, y=[raw_counts[d] for d in dept_names], marker_color="#cfc8bd"),
    go.Bar(name="Unique Tickets (After Dedup)", x=dept_names, y=[uniq_counts[d] for d in dept_names], marker_color=BRICK),
])
fig.update_layout(
    barmode="group",
    height=360,
    template="plotly_white",
    yaxis_title="Number of Complaints",
    margin=dict(t=20, b=20, l=20, r=20),
)
st.plotly_chart(fig, use_container_width=True)

with st.expander("View all triaged batch complaints"):
    for i, text in enumerate(DEFAULT_COMPLAINTS):
        p_icon = {"HIGH": "🔴 HIGH", "MEDIUM": "🟡 MEDIUM", "LOW": "🟢 LOW"}[routed_prios[i]]
        st.write(f"**[{p_icon}] [{routed_depts[i]}]** — {text}")
