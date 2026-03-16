"""
app.py
------
Streamlit front-end for the Medical Expert System.
Run with:  streamlit run app.py
"""

from __future__ import annotations
import pandas as pd
import streamlit as st
from expert_engine import get_all_symptoms, diagnose_with_flags, RULES

st.set_page_config(
    page_title="MediExpert — Diagnostic System",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display:ital@0;1&family=DM+Sans:opsz,wght@9..40,300;9..40,400;9..40,500;9..40,600&display=swap');

*, *::before, *::after { box-sizing: border-box; }

html, body, .stApp {
    font-family: 'DM Sans', sans-serif;
    background: #0d1117;
    color: #e6edf3;
}
.block-container { padding: 1.8rem 2.2rem 3rem; max-width: 1200px; }

/* Sidebar */
section[data-testid="stSidebar"] {
    background: #0d1117;
    border-right: 1px solid #21262d;
}
section[data-testid="stSidebar"] .block-container { padding: 1.6rem 1.2rem; }

.sidebar-logo {
    display: flex; align-items: center; gap: 10px;
    margin-bottom: 28px; padding-bottom: 20px;
    border-bottom: 1px solid #21262d;
}
.sidebar-logo-icon {
    width: 38px; height: 38px;
    background: linear-gradient(135deg, #1a7f5a 0%, #0ea5e9 100%);
    border-radius: 10px;
    display: flex; align-items: center; justify-content: center;
    font-size: 1.2rem; flex-shrink: 0;
}
.sidebar-logo-text { font-family: 'DM Serif Display', serif; font-size: 1.15rem; color: #e6edf3; line-height: 1.1; }
.sidebar-logo-text span {
    display: block; font-family: 'DM Sans', sans-serif;
    font-size: 0.72rem; color: #7d8590; font-weight: 400;
    letter-spacing: 0.04em; text-transform: uppercase; margin-top: 1px;
}
.sidebar-label {
    font-size: 0.7rem; font-weight: 600; letter-spacing: 0.1em;
    text-transform: uppercase; color: #7d8590; margin-bottom: 10px; display: block;
}
.sidebar-stat {
    background: #161b22; border: 1px solid #21262d;
    border-radius: 10px; padding: 12px 14px; margin-bottom: 8px;
}
.sidebar-stat-val { font-family: 'DM Serif Display', serif; font-size: 1.5rem; color: #3fb950; line-height: 1; }
.sidebar-stat-label { font-size: 0.78rem; color: #7d8590; margin-top: 2px; }

/* Hero */
.mes-hero {
    position: relative; overflow: hidden;
    background: linear-gradient(135deg, #0f2027 0%, #161b22 50%, #0d1117 100%);
    border: 1px solid #21262d; border-radius: 20px;
    padding: 36px 40px; margin-bottom: 28px;
}
.mes-hero::before {
    content: ''; position: absolute; top: -60px; right: -60px;
    width: 260px; height: 260px;
    background: radial-gradient(circle, rgba(30,215,145,0.12) 0%, transparent 70%);
    pointer-events: none;
}
.mes-hero::after {
    content: ''; position: absolute; bottom: -40px; left: 30%;
    width: 180px; height: 180px;
    background: radial-gradient(circle, rgba(14,165,233,0.08) 0%, transparent 70%);
    pointer-events: none;
}
.mes-hero-eyebrow {
    font-size: 0.72rem; font-weight: 600; letter-spacing: 0.14em;
    text-transform: uppercase; color: #3fb950; margin-bottom: 10px;
    display: flex; align-items: center; gap: 8px;
}
.mes-hero-eyebrow::before { content: ''; width: 20px; height: 1.5px; background: #3fb950; display: inline-block; }
.mes-hero-title {
    font-family: 'DM Serif Display', serif; font-size: 2.6rem;
    line-height: 1.1; color: #e6edf3; margin: 0 0 12px 0;
}
.mes-hero-title em { font-style: italic; color: #3fb950; }
.mes-hero-sub { font-size: 0.95rem; color: #7d8590; max-width: 520px; line-height: 1.6; margin: 0; }
.mes-hero-badge {
    display: inline-flex; align-items: center; gap: 6px;
    background: rgba(63,185,80,0.1); border: 1px solid rgba(63,185,80,0.3);
    border-radius: 999px; padding: 4px 12px; font-size: 0.75rem; color: #3fb950; margin-top: 16px;
}

/* Tabs */
div[data-testid="stTabs"] > div:first-child { border-bottom: 1px solid #21262d; gap: 0; }
div[data-testid="stTabs"] button[role="tab"] {
    font-family: 'DM Sans', sans-serif; font-size: 0.88rem; font-weight: 500; color: #7d8590;
    padding: 10px 20px; border-radius: 0; border-bottom: 2px solid transparent;
    transition: color 0.2s, border-color 0.2s;
}
div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] { color: #e6edf3; border-bottom-color: #3fb950; background: transparent; }
div[data-testid="stTabs"] button[role="tab"]:hover { color: #c9d1d9; background: rgba(255,255,255,0.03); }

/* Section headers */
.section-header { margin: 28px 0 16px; }
.section-header h3 { font-family: 'DM Serif Display', serif; font-size: 1.25rem; color: #e6edf3; margin: 0 0 4px 0; }
.section-header p { font-size: 0.83rem; color: #7d8590; margin: 0; }

/* Badges */
.badge-wrap { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 4px; }
.sym-badge {
    display: inline-flex; align-items: center; gap: 5px;
    background: rgba(14,165,233,0.12); border: 1px solid rgba(14,165,233,0.3);
    border-radius: 999px; padding: 4px 12px; font-size: 0.8rem; color: #58a6ff; font-weight: 500;
}

/* Status panel */
.status-panel { background: #161b22; border: 1px solid #21262d; border-radius: 14px; padding: 16px; }
.status-panel h4 { font-size: 0.7rem; font-weight: 600; letter-spacing: 0.1em; text-transform: uppercase; color: #7d8590; margin: 0 0 12px 0; }
.status-engine { background: rgba(63,185,80,0.1); border: 1px solid rgba(63,185,80,0.25); border-radius: 8px; padding: 8px 12px; font-size: 0.8rem; color: #3fb950; }

/* Match status badges */
.match-strong {
    display: inline-flex; align-items: center; gap: 5px;
    background: rgba(63,185,80,0.12); border: 1px solid rgba(63,185,80,0.35);
    border-radius: 999px; padding: 3px 11px; font-size: 0.75rem;
    font-weight: 600; color: #3fb950; letter-spacing: 0.03em;
}
.match-possible {
    display: inline-flex; align-items: center; gap: 5px;
    background: rgba(210,153,34,0.12); border: 1px solid rgba(210,153,34,0.35);
    border-radius: 999px; padding: 3px 11px; font-size: 0.75rem;
    font-weight: 600; color: #d9a71e; letter-spacing: 0.03em;
}
.match-weak {
    display: inline-flex; align-items: center; gap: 5px;
    background: rgba(125,133,144,0.12); border: 1px solid rgba(125,133,144,0.3);
    border-radius: 999px; padding: 3px 11px; font-size: 0.75rem;
    font-weight: 600; color: #7d8590; letter-spacing: 0.03em;
}

/* Explanation tag */
.explanation-tag {
    display: inline-flex; align-items: center;
    background: rgba(88,166,255,0.08); border: 1px solid rgba(88,166,255,0.2);
    border-radius: 6px; padding: 2px 10px; font-size: 0.75rem;
    color: #58a6ff; font-style: italic; margin-top: 4px;
}

/* Red-flag warning box */
.red-flag-box {
    background: rgba(218,54,51,0.08); border: 1px solid rgba(218,54,51,0.4);
    border-radius: 14px; padding: 16px 18px; margin-bottom: 20px;
}
.red-flag-title {
    font-size: 0.75rem; font-weight: 700; letter-spacing: 0.1em;
    text-transform: uppercase; color: #f85149; margin-bottom: 10px;
    display: flex; align-items: center; gap: 6px;
}
.red-flag-item {
    font-size: 0.85rem; color: #ffa198; line-height: 1.5;
    padding: 5px 0; border-bottom: 1px solid rgba(218,54,51,0.15);
}
.red-flag-item:last-child { border-bottom: none; padding-bottom: 0; }

/* Buttons */
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #1a7f5a, #0d9d6f) !important;
    border: none !important; border-radius: 12px !important;
    font-family: 'DM Sans', sans-serif !important; font-weight: 600 !important;
    font-size: 0.9rem !important; color: #ffffff !important;
    padding: 10px 28px !important; letter-spacing: 0.01em;
    transition: opacity 0.2s, transform 0.15s !important;
}
.stButton > button[kind="primary"]:hover { opacity: 0.9 !important; transform: translateY(-1px) !important; }
.stButton > button:not([kind="primary"]) {
    background: #161b22 !important; border: 1px solid #30363d !important;
    border-radius: 12px !important; color: #c9d1d9 !important;
    font-family: 'DM Sans', sans-serif !important; font-weight: 500 !important;
}

/* Result cards */
.result-card {
    background: #161b22; border: 1px solid #21262d;
    border-radius: 16px; padding: 20px 22px; margin-bottom: 14px;
    position: relative; overflow: hidden;
}
.result-card.top-card {
    border-color: rgba(63,185,80,0.4);
    background: linear-gradient(135deg, #0d1f14 0%, #161b22 100%);
}
.result-card.top-card::before {
    content: 'TOP MATCH'; position: absolute; top: 14px; right: 16px;
    font-size: 0.65rem; font-weight: 700; letter-spacing: 0.12em; color: #3fb950;
    background: rgba(63,185,80,0.12); border: 1px solid rgba(63,185,80,0.3);
    border-radius: 999px; padding: 3px 10px;
}
.result-card-title { font-family: 'DM Serif Display', serif; font-size: 1.15rem; color: #e6edf3; margin: 0 0 6px 0; }
.result-card-meta { font-size: 0.8rem; color: #7d8590; display: flex; gap: 16px; margin-bottom: 8px; flex-wrap: wrap; align-items: center; }
.result-card-meta strong { color: #c9d1d9; }
.result-card-explain { margin-bottom: 12px; }
.progress-bar-wrap { height: 5px; background: #21262d; border-radius: 999px; overflow: hidden; margin-bottom: 16px; }
.progress-bar-fill { height: 100%; border-radius: 999px; background: linear-gradient(90deg, #1a7f5a, #3fb950); }
.result-col-label {
    font-size: 0.72rem; font-weight: 600; letter-spacing: 0.08em;
    text-transform: uppercase; color: #7d8590; margin-bottom: 8px; display: block;
}
.symptom-pill {
    display: inline-block; background: rgba(88,166,255,0.1); border: 1px solid rgba(88,166,255,0.2);
    border-radius: 6px; padding: 3px 10px; font-size: 0.79rem; color: #58a6ff; margin: 0 4px 5px 0;
}
.rule-row {
    display: flex; align-items: flex-start; gap: 8px; padding: 6px 0;
    border-bottom: 1px solid #21262d; font-size: 0.82rem; color: #c9d1d9;
}
.rule-row:last-child { border-bottom: none; }
.rule-num {
    background: rgba(63,185,80,0.15); border: 1px solid rgba(63,185,80,0.25);
    border-radius: 5px; padding: 1px 7px; font-size: 0.72rem; font-weight: 600;
    color: #3fb950; white-space: nowrap; flex-shrink: 0; margin-top: 1px;
}
.no-rule-note { font-size: 0.8rem; color: #7d8590; font-style: italic; padding: 6px 0; }
.advice-box {
    background: rgba(14,165,233,0.07); border: 1px solid rgba(14,165,233,0.2);
    border-radius: 10px; padding: 12px 14px; font-size: 0.84rem; color: #c9d1d9;
    line-height: 1.55; margin-top: 12px; display: flex; gap: 10px;
}
.advice-icon { font-size: 1rem; flex-shrink: 0; margin-top: 1px; }

/* Evidence table */
div[data-testid="stDataFrame"] { border-radius: 12px; overflow: hidden; border: 1px solid #21262d; }

/* Rule base tab */
.rule-card {
    background: #161b22; border: 1px solid #21262d; border-radius: 14px;
    padding: 14px 18px; margin-bottom: 10px; display: flex; align-items: flex-start; gap: 14px;
}
.rule-card-num { font-family: 'DM Serif Display', serif; font-size: 1.4rem; color: #3fb950; line-height: 1; min-width: 36px; padding-top: 2px; }
.rule-card-disease { font-weight: 600; font-size: 0.9rem; color: #e6edf3; margin-bottom: 4px; }
.rule-card-conds { font-size: 0.8rem; color: #7d8590; line-height: 1.6; }
.rule-card-conds span { color: #58a6ff; font-weight: 500; }

/* About tab */
.about-card { background: #161b22; border: 1px solid #21262d; border-radius: 16px; padding: 24px 26px; margin-bottom: 14px; }
.about-card h4 { font-family: 'DM Serif Display', serif; font-size: 1.1rem; color: #e6edf3; margin: 0 0 10px 0; }
.about-card p { font-size: 0.87rem; color: #7d8590; line-height: 1.7; margin: 0; }
.warning-box {
    background: rgba(210,153,34,0.08); border: 1px solid rgba(210,153,34,0.3);
    border-radius: 12px; padding: 14px 16px; font-size: 0.84rem; color: #d9a71e;
    display: flex; gap: 10px; align-items: flex-start; line-height: 1.5;
}

/* Inputs */
div[data-testid="stMultiSelect"] > div {
    background: #161b22 !important; border: 1px solid #30363d !important;
    border-radius: 12px !important; color: #e6edf3 !important;
}
div[data-testid="stMultiSelect"] > div:focus-within {
    border-color: #3fb950 !important; box-shadow: 0 0 0 3px rgba(63,185,80,0.12) !important;
}
div[data-testid="stToggle"] label { font-size: 0.85rem !important; color: #c9d1d9 !important; }
div[data-testid="stExpander"] { background: #161b22; border: 1px solid #21262d !important; border-radius: 14px !important; }
div[data-testid="stExpander"] summary { color: #c9d1d9 !important; }
hr { border-color: #21262d !important; }
.stCaption, small { color: #7d8590 !important; }
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: #0d1117; }
::-webkit-scrollbar-thumb { background: #30363d; border-radius: 999px; }
</style>
""", unsafe_allow_html=True)


def ps(s: str) -> str:
    return s.replace("_", " ").strip().title()

def pd_disease(d: str) -> str:
    return d.replace("_", " ").strip().title()

def status_badge(status: str) -> str:
    if status == "Strong match":
        return '<span class="match-strong">● Strong match</span>'
    elif status == "Possible match":
        return '<span class="match-possible">◐ Possible match</span>'
    else:
        return '<span class="match-weak">○ Weak match</span>'


# ─── Sidebar ────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div class="sidebar-logo">
        <div class="sidebar-logo-icon">🩺</div>
        <div class="sidebar-logo-text">MediExpert<span>Diagnostic System</span></div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<span class="sidebar-label">Engine</span>', unsafe_allow_html=True)
    use_prolog = st.toggle("Use SWI-Prolog (pyswip)", value=False,
                           help="Requires SWI-Prolog + pyswip. Falls back to Python automatically.")

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<span class="sidebar-label">Knowledge Base</span>', unsafe_allow_html=True)
    st.markdown(f"""
    <div class="sidebar-stat"><div class="sidebar-stat-val">{len(RULES)}</div><div class="sidebar-stat-label">Diagnostic rules</div></div>
    <div class="sidebar-stat"><div class="sidebar-stat-val">10</div><div class="sidebar-stat-label">Medical conditions</div></div>
    <div class="sidebar-stat"><div class="sidebar-stat-val">{len(get_all_symptoms())}</div><div class="sidebar-stat-label">Unique symptoms</div></div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<span class="sidebar-label">Module</span>', unsafe_allow_html=True)
    st.markdown('<div style="font-size:0.8rem;color:#7d8590;line-height:1.7;">COM6008 Knowledge-Based<br>Systems in AI — CW1</div>', unsafe_allow_html=True)


# ─── Hero ───────────────────────────────────────────────────
st.markdown("""
<div class="mes-hero">
    <div class="mes-hero-eyebrow">Knowledge-Based AI System</div>
    <h1 class="mes-hero-title">Medical <em>Diagnostic</em><br>Expert System</h1>
    <p class="mes-hero-sub">Select your symptoms and the rule-based engine will evaluate diagnostic rules, rank conditions by symptom overlap, and surface any urgent safety warnings.</p>
    <div class="mes-hero-badge">⚡ Rule-based expert system with overlap ranking</div>
</div>
""", unsafe_allow_html=True)


# ─── Tabs ───────────────────────────────────────────────────
tab_diagnose, tab_rules, tab_about = st.tabs(["  🔬  Diagnose  ", "  📋  Rule Base  ", "  ℹ️  About  "])


# ════════════════════════════════════════════════
# TAB 1 — DIAGNOSE
# ════════════════════════════════════════════════
with tab_diagnose:
    all_symptoms = sorted(get_all_symptoms())

    left, right = st.columns([2.4, 1])

    with left:
        st.markdown("""
        <div class="section-header">
            <h3>Symptom Selection</h3>
            <p>Search or scroll to select all symptoms you are experiencing.</p>
        </div>
        """, unsafe_allow_html=True)

        selected = st.multiselect(
            "Symptoms", options=all_symptoms, format_func=ps,
            placeholder="Type to search symptoms…", label_visibility="collapsed",
        )

        c1, c2, _ = st.columns([1.2, 1, 2])
        with c1:
            run = st.button("🔬  Run Diagnosis", type="primary", use_container_width=True)
        with c2:
            clear = st.button("✕  Clear", use_container_width=True)

    with right:
        engine_label = st.session_state.get("mes_engine", None)
        badge_html = "".join([f'<span class="sym-badge">● {ps(s)}</span>' for s in selected])
        st.markdown(f"""
        <div class="status-panel">
            <h4>Engine Status</h4>
            {"<div class='status-engine'>✓ &nbsp;" + engine_label + "</div>" if engine_label else "<div style='font-size:0.8rem;color:#7d8590;'>No diagnosis run yet.</div>"}
            <div style="margin-top:14px;">
                <h4>Selected Symptoms</h4>
                {"<div class='badge-wrap'>" + badge_html + "</div>" if selected else "<div style='font-size:0.8rem;color:#7d8590;'>None selected.</div>"}
            </div>
        </div>
        """, unsafe_allow_html=True)

    if clear:
        for k in ("mes_results", "mes_engine", "mes_selected", "mes_flags"):
            st.session_state.pop(k, None)
        st.rerun()

    if run:
        if not selected:
            st.warning("Please select at least one symptom before running diagnosis.")
        else:
            with st.spinner("Consulting knowledge base…"):
                results, engine, flag_syms, flag_msgs = diagnose_with_flags(
                    selected, use_prolog=use_prolog
                )
            st.session_state["mes_results"]  = results
            st.session_state["mes_engine"]   = engine
            st.session_state["mes_selected"] = selected
            st.session_state["mes_flags"]    = flag_msgs
            st.rerun()

    results       = st.session_state.get("mes_results")
    engine        = st.session_state.get("mes_engine", "")
    last_selected = st.session_state.get("mes_selected", [])
    flag_msgs     = st.session_state.get("mes_flags", [])

    if results is not None:
        st.markdown("<hr>", unsafe_allow_html=True)

        # ── Red-flag warnings ──────────────────────────────
        if flag_msgs:
            flag_items = "".join([f'<div class="red-flag-item">{msg}</div>' for msg in flag_msgs])
            st.markdown(f"""
            <div class="red-flag-box">
                <div class="red-flag-title">🚨 &nbsp;Red-Flag Symptoms Detected</div>
                {flag_items}
            </div>
            """, unsafe_allow_html=True)

        if not results:
            st.error("No matching condition found. Please consult a qualified clinician.")
        else:
            st.markdown(f"""
            <div class="section-header">
                <h3>Results</h3>
                <p>Ranked by fired rules then symptom overlap · {len(last_selected)} symptom(s) reported · Engine: {engine}</p>
            </div>
            """, unsafe_allow_html=True)

            chart_df = pd.DataFrame([
                {"Condition": r["disease"], "Match %": r["pct"]} for r in results[:5]
            ]).set_index("Condition")
            st.bar_chart(chart_df, height=220, color="#3fb950")

            st.markdown("<br>", unsafe_allow_html=True)

            for idx, r in enumerate(results):
                is_top      = idx == 0
                pct         = r["pct"]
                fired       = r.get("fired_rules", [])
                matched     = r.get("matched", [])
                status      = r.get("status", "Weak match")
                explanation = r.get("explanation", "Partial symptom overlap only")

                matched_pills = "".join(
                    [f'<span class="symptom-pill">{ps(m)}</span>' for m in matched]
                ) if matched else '<span style="color:#7d8590;font-size:0.82rem;">None detected.</span>'

                rules_html = "".join([
                    f'<div class="rule-row"><span class="rule-num">R{fr["rule_no"]}</span>'
                    f'<span>{"  AND  ".join(ps(c) for c in fr["conditions"])}</span></div>'
                    for fr in fired
                ]) if fired else '<div class="no-rule-note">No exact rule fired — partial symptom match only.</div>'

                st.markdown(f"""
                <div class="result-card {"top-card" if is_top else ""}">
                    <div class="result-card-title">{r["disease"]}</div>
                    <div class="result-card-meta">
                        <span>Match: <strong>{pct}%</strong></span>
                        <span>Symptoms: <strong>{r["score"]}/{r["total"]}</strong></span>
                        <span>Rules fired: <strong>{len(fired)}</strong></span>
                        <span>Rank: <strong>#{idx+1}</strong></span>
                        {status_badge(status)}
                    </div>
                    <div class="result-card-explain">
                        <span class="explanation-tag">Explanation: {explanation}</span>
                    </div>
                    <div class="progress-bar-wrap">
                        <div class="progress-bar-fill" style="width:{pct}%"></div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

                with st.expander(f"View details — {r['disease']}", expanded=is_top):
                    col_a, col_b = st.columns(2)
                    with col_a:
                        st.markdown('<span class="result-col-label">Matching Symptoms</span>', unsafe_allow_html=True)
                        st.markdown(f'<div style="margin-bottom:10px">{matched_pills}</div>', unsafe_allow_html=True)
                    with col_b:
                        st.markdown('<span class="result-col-label">Fired Rules</span>', unsafe_allow_html=True)
                        st.markdown(rules_html, unsafe_allow_html=True)
                    st.markdown(f"""
                    <div class="advice-box">
                        <span class="advice-icon">💊</span>
                        <span>{r.get("advice", "Please consult a healthcare professional.")}</span>
                    </div>
                    """, unsafe_allow_html=True)

            st.markdown("<hr>", unsafe_allow_html=True)
            st.markdown("""
            <div class="section-header">
                <h3>Test Evidence Table</h3>
                <p>Full scoring breakdown across all conditions for the reported symptom set.</p>
            </div>
            """, unsafe_allow_html=True)

            df = pd.DataFrame([{
                "Condition":        r["disease"],
                "Symptoms Matched": r["score"],
                "Total Symptoms":   r["total"],
                "Match %":          r["pct"],
                "Rules Fired":      len(r.get("fired_rules", [])),
                "Status":           r.get("status", ""),
                "Explanation":      r.get("explanation", ""),
            } for r in results])
            st.dataframe(df, use_container_width=True, hide_index=True)


# ════════════════════════════════════════════════
# TAB 2 — RULE BASE
# ════════════════════════════════════════════════
with tab_rules:
    st.markdown("""
    <div class="section-header">
        <h3>Diagnostic Rule Base</h3>
        <p>All rules use AND conjunction — every condition must be satisfied for a rule to fire.</p>
    </div>
    """, unsafe_allow_html=True)

    diseases_order = [
        "common_cold", "influenza", "diabetes", "urinary_tract_infection",
        "gastroenteritis", "migraine", "high_blood_pressure",
        "conjunctivitis", "fungal_infection", "dengue",
    ]

    for disease in diseases_order:
        disease_rules = [(rno, conds) for rno, d, conds in RULES if d == disease]
        if not disease_rules:
            continue
        with st.expander(f"**{pd_disease(disease)}**  —  {len(disease_rules)} rule(s)", expanded=False):
            for rule_num, conds in disease_rules:
                cond_parts = "  →  ".join([f'<span>{ps(c)}</span>' for c in conds])
                st.markdown(f"""
                <div class="rule-card">
                    <div class="rule-card-num">{rule_num}</div>
                    <div>
                        <div class="rule-card-disease">{pd_disease(disease)}</div>
                        <div class="rule-card-conds">IF {cond_parts}</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)


# ════════════════════════════════════════════════
# TAB 3 — ABOUT
# ════════════════════════════════════════════════
with tab_about:
    st.markdown("""
    <div class="section-header">
        <h3>About this System</h3>
        <p>Architecture, methodology, and implementation notes.</p>
    </div>

    <div class="about-card">
        <h4>System Architecture</h4>
        <p>MediExpert is a <strong style="color:#c9d1d9">rule-based expert system with forward rule evaluation and symptom-overlap ranking</strong>. The knowledge base is encoded in Prolog (<code>medical_kb.pl</code>) and queried via <em>pyswip</em> when SWI-Prolog is available. A self-contained Python fallback ensures the system operates without any external dependencies. The Streamlit interface provides the user-facing consultation layer.</p>
    </div>

    <div class="about-card">
        <h4>Knowledge Representation</h4>
        <p>Knowledge is encoded as <strong style="color:#c9d1d9">production rules</strong> in Prolog — each rule maps a conjunction of symptoms to a diagnostic conclusion. The knowledge base contains 10 conditions and 20 diagnostic rules across a 45-symptom vocabulary. A separate safety subsystem encodes four red-flag symptoms as independent <code>red_flag/1</code> facts, isolated from the disease knowledge to preserve architectural clarity.</p>
    </div>

    <div class="about-card">
        <h4>Inferencing Mechanism</h4>
        <p>The engine operates in two complementary modes. First, <strong style="color:#c9d1d9">exact rule evaluation</strong>: reported symptoms are asserted as facts and all 20 diagnostic rules are evaluated; any rule whose conditions are fully satisfied fires and marks the result as a <strong style="color:#3fb950">Strong match</strong>. Second, <strong style="color:#c9d1d9">symptom-overlap ranking</strong>: for all conditions, the engine computes a percentage overlap between reported and canonical symptoms, ranking results even when no exact rule fires. Results with no fired rule are labelled <strong style="color:#d9a71e">Possible match</strong> (≥ 40% overlap, ≥ 2 matched symptoms) or <strong style="color:#7d8590">Weak match</strong> otherwise.</p>
    </div>

    <div class="about-card">
        <h4>Red-Flag Safety Subsystem</h4>
        <p>Certain high-risk symptoms — chest pain, rapid pulse, loss of consciousness, and vomiting blood — are encoded as <code>red_flag/1</code> Prolog facts separate from the diagnostic rules. The <code>urgent_warning/1</code> rule fires independently of diagnosis and surfaces warnings above the results. When Prolog is active, red flags are queried directly from the safety knowledge base via <code>triggered_red_flags/1</code>; otherwise the Python mirror handles detection.</p>
    </div>

    <div class="about-card">
        <h4>Result Explanation</h4>
        <p>Every result includes an <strong style="color:#c9d1d9">explanation field</strong> that describes how the conclusion was reached: <em>Exact rule fired</em> when at least one diagnostic rule was fully satisfied, or <em>Partial symptom overlap only</em> when the result is derived from overlap scoring alone. This supports transparency and traceability of the inference process.</p>
    </div>

    <div class="warning-box">
        ⚠️ &nbsp;<span><strong>Educational use only.</strong> This system is a coursework demonstration and does not constitute medical advice. Always consult a qualified healthcare professional for medical concerns.</span>
    </div>
    """, unsafe_allow_html=True)