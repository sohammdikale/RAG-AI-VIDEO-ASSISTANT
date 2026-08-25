import streamlit as st
from dotenv import load_dotenv

from utils.audio_processor import process_input
from core.transcriber import transcribe_all
from core.summarizer import summarize, generate_title
from core.extractor import extract_action_items, extract_key_decisions, extract_questions
from core.rag_engine import build_rag_chain, ask_question

load_dotenv()

# ----------------------------------------------------------------------------
# Page config
# ----------------------------------------------------------------------------
st.set_page_config(
    page_title="Reel — AI Video Assistant",
    page_icon="◈",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ----------------------------------------------------------------------------
# Session state
# ----------------------------------------------------------------------------
defaults = {"result": None, "chat_history": [], "dark_mode": False}
for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# ----------------------------------------------------------------------------
# Design tokens
#   Display   Space Grotesk   Body  Inter   Mono  JetBrains Mono
#   Same structure, two palettes — light stays the warm-bone studio look,
#   dark keeps the same violet signal but on a soft charcoal, not pure black.
# ----------------------------------------------------------------------------
LIGHT = {
    "bg": "#F6F5F1",
    "surface": "#FFFFFF",
    "ink": "#14141A",
    "muted": "#6B6B76",
    "line": "#E7E4DC",
    "signal": "#4F3FF0",
    "signal-soft": "#EEEBFD",
    "warm": "#FFB000",
    "shadow": "rgba(20,20,26,0.05)",
}
DARK = {
    "bg": "#17161D",
    "surface": "#201F28",
    "ink": "#F3F1EA",
    "muted": "#96939F",
    "line": "#333140",
    "signal": "#9C8CFF",
    "signal-soft": "#2A2540",
    "warm": "#FFC24D",
    "shadow": "rgba(0,0,0,0.25)",
}
tokens = DARK if st.session_state.dark_mode else LIGHT

# ----------------------------------------------------------------------------
# Mode toggle — top right, quiet
# ----------------------------------------------------------------------------
top_l, top_r = st.columns([5, 1])
with top_r:
    st.session_state.dark_mode = st.toggle(
        "Dark",
        value=st.session_state.dark_mode,
        label_visibility="visible",
    )

st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap');

    :root {{
        --bg: {tokens["bg"]};
        --surface: {tokens["surface"]};
        --ink: {tokens["ink"]};
        --muted: {tokens["muted"]};
        --line: {tokens["line"]};
        --signal: {tokens["signal"]};
        --signal-soft: {tokens["signal-soft"]};
        --warm: {tokens["warm"]};
        --shadow: {tokens["shadow"]};
    }}

    #MainMenu, footer, header {{visibility: hidden;}}
    .stDeployButton {{display: none;}}

    html, body, [class*="css"] {{
        font-family: 'Inter', -apple-system, sans-serif;
        color: var(--ink);
    }}

    .stApp {{
        background: var(--bg);
    }}

    .block-container {{
        max-width: 720px;
        padding-top: 0.6rem;
        padding-bottom: 4rem;
    }}

    /* ---------------- Mode toggle ---------------- */
    div[data-testid="stToggle"] label p {{
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.68rem;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: var(--muted);
    }}

    /* ---------------- Hero ---------------- */
    .hero-eyebrow {{
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.72rem;
        letter-spacing: 0.14em;
        text-transform: uppercase;
        color: var(--signal);
        font-weight: 500;
        display: flex;
        align-items: center;
        gap: 0.5rem;
        margin: 1rem 0 0.7rem;
    }}

    .hero-title {{
        font-family: 'Space Grotesk', sans-serif;
        font-size: 2.35rem;
        font-weight: 700;
        letter-spacing: -0.03em;
        line-height: 1.08;
        margin-bottom: 0.55rem;
        color: var(--ink);
    }}

    .hero-title span {{
        color: var(--signal);
    }}

    .hero-sub {{
        color: var(--muted);
        font-size: 1rem;
        line-height: 1.5;
        max-width: 32rem;
        margin-bottom: 2.1rem;
    }}

    /* waveform signature */
    .wave {{
        display: inline-flex;
        align-items: flex-end;
        gap: 3px;
        height: 14px;
    }}
    .wave span {{
        display: block;
        width: 3px;
        background: var(--signal);
        border-radius: 2px;
        animation: wave-pulse 1.1s ease-in-out infinite;
    }}
    .wave span:nth-child(1) {{ height: 5px;  animation-delay: 0s; }}
    .wave span:nth-child(2) {{ height: 12px; animation-delay: 0.1s; }}
    .wave span:nth-child(3) {{ height: 7px;  animation-delay: 0.2s; }}
    .wave span:nth-child(4) {{ height: 14px; animation-delay: 0.3s; }}
    .wave span:nth-child(5) {{ height: 6px;  animation-delay: 0.4s; }}
    @keyframes wave-pulse {{
        0%, 100% {{ transform: scaleY(0.55); opacity: 0.65; }}
        50%      {{ transform: scaleY(1);    opacity: 1; }}
    }}
    @media (prefers-reduced-motion: reduce) {{
        .wave span {{ animation: none; }}
    }}

    /* ---------------- Input card ---------------- */
    .input-card {{
        background: var(--surface);
        border: 1px solid var(--line);
        border-radius: 16px;
        padding: 1.4rem 1.4rem 1rem;
        box-shadow: 0 1px 2px var(--shadow);
        margin-bottom: 1.8rem;
    }}

    .field-label {{
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.68rem;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        color: var(--muted);
        margin-bottom: 0.35rem;
        display: block;
    }}

    .stTextInput input {{
        border-radius: 10px !important;
        border: 1px solid var(--line) !important;
        background: var(--bg) !important;
        color: var(--ink) !important;
        font-family: 'Inter', sans-serif !important;
        padding: 0.6rem 0.8rem !important;
    }}
    .stTextInput input:focus {{
        border-color: var(--signal) !important;
        box-shadow: 0 0 0 3px var(--signal-soft) !important;
    }}

    .stSelectbox div[data-baseweb="select"] > div {{
        border-radius: 10px !important;
        border: 1px solid var(--line) !important;
        background: var(--bg) !important;
        color: var(--ink) !important;
    }}

    div.stButton > button, div.stFormSubmitButton > button {{
        border-radius: 10px;
        padding: 0.6rem 1.5rem;
        font-weight: 600;
        font-size: 0.92rem;
        border: none;
        background: var(--ink);
        color: var(--bg);
        transition: transform 0.12s ease, background 0.12s ease;
    }}
    div.stButton > button:hover, div.stFormSubmitButton > button:hover {{
        background: var(--signal);
        color: white;
        transform: translateY(-1px);
    }}
    div.stButton > button:active, div.stFormSubmitButton > button:active {{
        transform: translateY(0);
    }}

    /* progress bar */
    .stProgress > div > div > div > div {{
        background-color: var(--signal) !important;
    }}

    /* ---------------- Result header ---------------- */
    .result-eyebrow {{
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.68rem;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        color: var(--muted);
        margin-bottom: 0.2rem;
    }}
    .result-title {{
        font-family: 'Space Grotesk', sans-serif;
        font-size: 1.55rem;
        font-weight: 700;
        letter-spacing: -0.02em;
        margin-bottom: 1.4rem;
        color: var(--ink);
    }}

    /* ---------------- Tabs as pills ---------------- */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 4px;
        background: transparent;
        border-bottom: 1px solid var(--line);
        padding-bottom: 0;
    }}
    .stTabs [data-baseweb="tab"] {{
        height: 38px;
        border-radius: 8px 8px 0 0;
        font-family: 'Inter', sans-serif;
        font-weight: 500;
        font-size: 0.88rem;
        color: var(--muted);
        background: transparent;
    }}
    .stTabs [aria-selected="true"] {{
        color: var(--ink) !important;
        background: var(--signal-soft) !important;
        font-weight: 600;
    }}
    .stTabs [data-baseweb="tab-highlight"] {{
        background-color: var(--signal) !important;
    }}

    /* ---------------- Content card ---------------- */
    .card {{
        background: var(--surface);
        border: 1px solid var(--line);
        border-radius: 14px;
        padding: 1.5rem 1.6rem;
        margin-top: 1.1rem;
        line-height: 1.65;
        font-size: 0.95rem;
        color: var(--ink);
    }}

    /* ---------------- Chat ---------------- */
    [data-testid="stChatMessage"] {{
        border-radius: 14px;
        border: 1px solid var(--line);
        background: var(--surface);
    }}
    .stChatInput textarea {{
        border-radius: 12px !important;
        background: var(--surface) !important;
        color: var(--ink) !important;
    }}

    /* ---------------- Empty state ---------------- */
    .empty-state {{
        border: 1px dashed var(--line);
        border-radius: 14px;
        padding: 2.2rem 1.6rem;
        text-align: center;
        color: var(--muted);
        font-size: 0.92rem;
        margin-top: 0.5rem;
    }}
    .empty-state b {{ color: var(--ink); }}

    /* alerts */
    .stAlert {{
        border-radius: 12px;
    }}

    /* expander */
    .streamlit-expanderHeader {{
        color: var(--ink) !important;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

# ----------------------------------------------------------------------------
# Pipeline runner
# ----------------------------------------------------------------------------
def run_pipeline(source: str, language: str) -> dict:
    steps = st.progress(0, text="Reading source…")

    chunks = process_input(source)
    steps.progress(15, text="Preparing audio…")

    transcript = transcribe_all(chunks, language)
    steps.progress(45, text="Transcribing…")

    title = generate_title(transcript)
    steps.progress(55, text="Naming it…")

    summary = summarize(transcript)
    steps.progress(70, text="Summarizing…")

    action_items = extract_action_items(transcript)
    key_decisions = extract_key_decisions(transcript)
    open_questions = extract_questions(transcript)
    steps.progress(90, text="Pulling out the details…")

    rag_chain = build_rag_chain(transcript)
    steps.progress(100, text="Ready")
    steps.empty()

    return {
        "title": title,
        "transcript": transcript,
        "summary": summary,
        "action_items": action_items,
        "key_decisions": key_decisions,
        "open_questions": open_questions,
        "rag_chain": rag_chain,
    }


# ----------------------------------------------------------------------------
# Hero
# ----------------------------------------------------------------------------
st.markdown(
    """
    <div class="hero-eyebrow">
        <span class="wave"><span></span><span></span><span></span><span></span><span></span></span>
        TRANSCRIBE · SUMMARIZE · ASK
    </div>
    <div class="hero-title">Turn any recording<br>into a <span>conversation</span>.</div>
    <div class="hero-sub">
        Drop in a YouTube link or a local file. Get the summary, the action items,
        and the decisions — then just ask it whatever you'd have asked in the room.
    </div>
    """,
    unsafe_allow_html=True,
)

# ----------------------------------------------------------------------------
# Input form
# ----------------------------------------------------------------------------
st.markdown('<div class="input-card">', unsafe_allow_html=True)
with st.form("input_form"):
    st.markdown('<span class="field-label">Source</span>', unsafe_allow_html=True)
    col1, col2 = st.columns([3, 1])
    with col1:
        source = st.text_input(
            "Source",
            placeholder="YouTube URL or local file path",
            label_visibility="collapsed",
        )
    with col2:
        language = st.selectbox(
            "Language",
            options=["english", "hinglish"],
            label_visibility="collapsed",
        )
    submitted = st.form_submit_button("Process")
st.markdown("</div>", unsafe_allow_html=True)

if submitted:
    if not source.strip():
        st.warning("Add a YouTube URL or file path first.")
    else:
        st.session_state.chat_history = []
        try:
            st.session_state.result = run_pipeline(source.strip(), language)
        except Exception as e:
            st.session_state.result = None
            st.error(f"That didn't work: {e}")

# ----------------------------------------------------------------------------
# Results
# ----------------------------------------------------------------------------
result = st.session_state.result

if result:
    st.markdown('<div class="result-eyebrow">NOW VIEWING</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="result-title">{result["title"]}</div>', unsafe_allow_html=True)

    tab_summary, tab_actions, tab_decisions, tab_questions, tab_transcript, tab_chat = st.tabs(
        ["Summary", "Actions", "Decisions", "Questions", "Transcript", "Chat"]
    )

    with tab_summary:
        st.markdown(f'<div class="card">{result["summary"]}</div>', unsafe_allow_html=True)

    with tab_actions:
        st.markdown(f'<div class="card">{result["action_items"]}</div>', unsafe_allow_html=True)

    with tab_decisions:
        st.markdown(f'<div class="card">{result["key_decisions"]}</div>', unsafe_allow_html=True)

    with tab_questions:
        st.markdown(f'<div class="card">{result["open_questions"]}</div>', unsafe_allow_html=True)

    with tab_transcript:
        with st.expander("Full transcript", expanded=False):
            st.write(result["transcript"])

    with tab_chat:
        for role, msg in st.session_state.chat_history:
            with st.chat_message(role):
                st.write(msg)

        question = st.chat_input("Ask something about this video…")
        if question:
            st.session_state.chat_history.append(("user", question))
            with st.chat_message("user"):
                st.write(question)

            with st.chat_message("assistant"):
                with st.spinner("Thinking…"):
                    answer = ask_question(result["rag_chain"], question)
                st.write(answer)
            st.session_state.chat_history.append(("assistant", answer))
else:
    st.markdown(
        '<div class="empty-state">Nothing processed yet — drop a link or file path above '
        "and hit <b>Process</b> to get started.</div>",
        unsafe_allow_html=True,
    )