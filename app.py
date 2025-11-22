# app.py (updated — compact + working 3D hover & improved contrast)
import os
import sys
import streamlit as st

# ensure local project root is importable
sys.path.append(os.path.abspath("."))

# imports (assumes these modules exist in the project)
from crewai import Crew
from agents import data_agent, recommend_agent, summary_agent
from tasks import task_filter, task_recommend, task_summary
from watches_db import filter_watches

# path for display/reference (adjust if needed)
WATCHES_DB_PATH = os.path.abspath("watches_db.py")

st.set_page_config(page_title="Watch Suggestion AI", layout="wide", initial_sidebar_state="expanded")

# ---------------- Minimal + 3D CSS ----------------
CSS = """
<style>
/* page background */
html, body, [data-testid="stAppViewContainer"] > .main {
    background: radial-gradient(circle at 10% 10%, #080808 0%, #050505 40%, #000000 100%);
    color: #e6e6e6;
    font-family: 'Segoe UI', Roboto, Arial, sans-serif;
    -webkit-font-smoothing: antialiased;
}

/* sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg,#060606,#0c0c0c);
    color: #ffffff;
    border-right: 1px solid rgba(255,255,255,0.04);
    padding: 16px;
}

/* card container gives perspective for 3D transforms */
.card-container {
    perspective: 1200px;
    -webkit-perspective: 1200px;
}

/* 3D card */
.card {
    background: linear-gradient(180deg, rgba(255,255,255,0.02), rgba(255,255,255,0.01));
    border-radius: 14px;
    padding: 14px;
    margin-bottom: 12px;
    border: 1px solid rgba(255,255,255,0.03);
    transform-style: preserve-3d;
    -webkit-transform-style: preserve-3d;
    backface-visibility: hidden;
    -webkit-backface-visibility: hidden;
    will-change: transform, box-shadow;
    transition: transform 180ms cubic-bezier(.2,.9,.2,1), box-shadow 180ms ease;
    box-shadow: 0 10px 30px rgba(0,0,0,0.65);
}

/* stronger 3D lift + tiny rotate for depth */
.card:hover {
    transform: translateY(-14px) rotateX(2.2deg) scale(1.018);
    -webkit-transform: translateY(-14px) rotateX(2.2deg) scale(1.018);
    box-shadow: 0 30px 70px rgba(0,0,0,0.75);
}

/* watch line */
.watch-line { background: rgba(10,10,10,0.48); padding:12px; border-radius:10px; margin-bottom:10px; border:1px solid rgba(255,255,255,0.034); box-shadow:0 8px 20px rgba(0,0,0,0.55) }
.watch-line .name { color:#ffffff; font-weight:800; font-size:1.05rem; letter-spacing:0.2px; text-shadow:0 2px 6px rgba(0,0,0,0.6); }
.watch-line .model { color:#9be7c4; font-size:0.88rem; margin-top:6px; }
.watch-line .price { color:#ffd166; font-weight:800; font-size:1rem; }

/* small helper styles */
.small-muted { color:#9aa3b2; font-size:0.92rem; }
.badge { display:inline-block; padding:6px 10px; border-radius:999px; color:white; font-weight:700; font-size:0.82rem; margin-bottom:8px; }
.upgrade { background: linear-gradient(90deg,#ff8a00,#ff3d00); box-shadow:0 8px 18px rgba(255,61,0,0.12); }
.downgrade { background: linear-gradient(90deg,#00c853,#00e676); box-shadow:0 8px 18px rgba(0,200,83,0.12); }
.match { background: linear-gradient(90deg,#3b82f6,#60a5fa); box-shadow:0 8px 18px rgba(59,130,246,0.08); }

</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

# ---------------- Sidebar & Page selection ----------------
st.sidebar.title("Dashboard")
page = st.sidebar.radio("Page", ("Men", "Women", "About"))
st.sidebar.markdown("---")
st.sidebar.markdown(f"**DB file:** `{WATCHES_DB_PATH}`")
st.sidebar.markdown("---")

if page == "About":
    st.title("About — Watch Suggestion AI")
    st.markdown("""
    Minimal app that shows:
    - Local DB (exact-tier matches)
    - AI Recommendations (matches + upgrade/downgrade alternatives)
    
    Use the left sidebar to switch Men/Women and pick a budget tier.
    """)
    st.stop()

category = "men" if page == "Men" else "women"
st.title(f"⌚ Watch Suggestions — {page}")

# ---------------- Budget selector (exact tiers) ----------------
TIERS = [500,1000,1500,2000,2500,3000,3500,4000,4500,5000]
default_idx = TIERS.index(2000) if 2000 in TIERS else 0
budget = st.selectbox("Budget (exact tier)", TIERS, index=default_idx)

# ---------------- Helpers ----------------
def render_watch_html(w, badge_type=""):
    """Return HTML for a single watch card wrapped in a perspective container."""
    badge_html = ""
    if badge_type == "upgrade":
        badge_html = '<div><span class="badge upgrade">Upgrade</span></div>'
    elif badge_type == "downgrade":
        badge_html = '<div><span class="badge downgrade">Cheaper</span></div>'
    elif badge_type == "match":
        badge_html = '<div><span class="badge match">Match</span></div>'

    name = w.get("name","Unknown")
    model = w.get("model","")
    price = w.get("price","N/A")

    html = f'''
    <div class="card-container">
      <div class="card">
        <div class="watch-line">
          {badge_html}
          <div style="display:flex; justify-content:space-between; align-items:center; gap:12px;">
            <div style="min-width:0;">
              <div class="name">{name}</div>
              <div class="model">Model: <code style="color:#b7f3d1;">{model}</code></div>
            </div>
            <div style="text-align:right; min-width:80px;">
              <div class="price">₹{price}</div>
            </div>
          </div>
        </div>
      </div>
    </div>
    '''
    return html

def display_recommendations(rec):
    """Render recommendation dict with matches, upgrades, downgrades."""
    if not isinstance(rec, dict):
        st.write(rec)
        return

    matches = rec.get("matches", [])
    upgrades = rec.get("upgrade_options", [])
    downgrades = rec.get("downgrade_options", [])
    note = rec.get("note", "")

    left, right = st.columns([2,1])

    with left:
        st.markdown('<div class="card"><strong>Exact matches</strong></div>', unsafe_allow_html=True)
        if matches:
            for w in matches:
                st.markdown(render_watch_html(w, "match"), unsafe_allow_html=True)
        else:
            st.markdown('<div class="card">No exact matches.</div>', unsafe_allow_html=True)

        if downgrades:
            st.markdown('<div class="card"><strong>Cheaper alternatives</strong></div>', unsafe_allow_html=True)
            for w in downgrades:
                st.markdown(render_watch_html(w, "downgrade"), unsafe_allow_html=True)

    with right:
        st.markdown('<div class="card"><strong>Upgrade options</strong></div>', unsafe_allow_html=True)
        if upgrades:
            for w in upgrades:
                st.markdown(render_watch_html(w, "upgrade"), unsafe_allow_html=True)
        else:
            st.markdown('<div class="card">No upgrades available.</div>', unsafe_allow_html=True)

    if note:
        st.info(note)

# ---------------- Button action ----------------
if st.button("Get Suggestions"):
    # local DB exact match
    try:
        filtered = filter_watches(budget, category)
    except Exception as e:
        filtered = []
        st.error("Error filtering local DB.")
        st.text(str(e))

    # build tasks & run crew (assumes factory-style task functions)
    t1 = task_filter(data_agent, budget, category)
    t2 = task_recommend(recommend_agent)
    t3 = task_summary(summary_agent)
    crew = Crew(agents=[data_agent, recommend_agent, summary_agent], tasks=[t1, t2, t3])
    result = crew.run()

    # layout: left = DB, right = AI
    colL, colR = st.columns([1,1])

    with colL:
        st.markdown('<div class="card"><strong>Local DB — exact matches</strong></div>', unsafe_allow_html=True)
        if filtered:
            for w in filtered:
                st.markdown(render_watch_html(w, "match"), unsafe_allow_html=True)
        else:
            st.markdown('<div class="card">No watches in local DB for this exact budget/category.</div>', unsafe_allow_html=True)

    with colR:
        st.markdown('<div class="card"><strong>AI Recommendations</strong></div>', unsafe_allow_html=True)
        final = result.get("final_result") if isinstance(result, dict) else result

        # prefer structured rec dict produced by our tasks.py
        if isinstance(final, dict) and ("matches" in final or "upgrade_options" in final or "downgrade_options" in final):
            display_recommendations(final)
            # short summary card
            summary_text = []
            if final.get("matches"):
                summary_text.append(f"Exact matches: {len(final['matches'])}")
            if final.get("upgrade_options"):
                summary_text.append(f"Upgrades: {len(final['upgrade_options'])}")
            if final.get("downgrade_options"):
                summary_text.append(f"Cheaper alternatives: {len(final['downgrade_options'])}")
            if summary_text:
                st.markdown('<div class="card"><strong>' + " • ".join(summary_text) + '</strong></div>', unsafe_allow_html=True)
        else:
            # if it's a string or list, display simply
            if isinstance(final, str):
                st.markdown(f'<div class="card"><pre style="white-space:pre-wrap;color:#e6e6e6">{final}</pre></div>', unsafe_allow_html=True)
            elif isinstance(final, list):
                for w in final:
                    st.markdown(render_watch_html(w, "match"), unsafe_allow_html=True)
            else:
                st.write(result)
