import streamlit as st
from dotenv import load_dotenv
from utils.audio_processor import process_input
from core.transcriber import transcribe_all
from core.summarizer import summarize, generate_title
from core.extractor import extract_action_items, extract_key_decisions, extract_questions
from core.rag_engine import build_rag_chain, ask_question

load_dotenv()

st.set_page_config(page_title="AI Video Assistant", page_icon="🎬", layout="centered")

# ---------------- Styling ----------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=Inter:wght@400;500;600&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

/* Animated mesh gradient background */
.stApp {
    background: #0a0a12;
    background-image:
        radial-gradient(at 20% 15%, rgba(127, 90, 240, 0.25) 0px, transparent 50%),
        radial-gradient(at 80% 10%, rgba(44, 182, 125, 0.20) 0px, transparent 50%),
        radial-gradient(at 50% 90%, rgba(240, 90, 172, 0.15) 0px, transparent 50%);
    background-attachment: fixed;
}

#MainMenu, header, footer { visibility: hidden; }

@keyframes fadeInUp {
    0% { opacity: 0; transform: translateY(16px); }
    100% { opacity: 1; transform: translateY(0); }
}
@keyframes floatGlow {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(-6px); }
}
@keyframes shimmer {
    0% { background-position: -400px 0; }
    100% { background-position: 400px 0; }
}
@keyframes pulse {
    0%, 100% { opacity: 1; box-shadow: 0 0 0 0 rgba(44, 182, 125, 0.5); }
    50% { opacity: 0.6; box-shadow: 0 0 0 6px rgba(44, 182, 125, 0); }
}
@keyframes gradientShift {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

.fade-in { animation: fadeInUp 0.6s ease forwards; }

/* Hero */
.hero-wrap {
    text-align: center;
    padding: 18px 0 8px 0;
    animation: fadeInUp 0.7s ease forwards;
}
.hero-badge {
    display: inline-block;
    padding: 5px 14px;
    border-radius: 999px;
    background: rgba(127, 90, 240, 0.12);
    border: 1px solid rgba(127, 90, 240, 0.35);
    color: #c9beff;
    font-size: 0.72rem;
    letter-spacing: 1px;
    text-transform: uppercase;
    margin-bottom: 14px;
    animation: floatGlow 3.5s ease-in-out infinite;
}
.hero-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 2.6rem;
    font-weight: 700;
    background: linear-gradient(90deg, #7f5af0, #2cb67d, #f05ac0, #7f5af0);
    background-size: 300% auto;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: gradientShift 6s ease infinite;
    margin-bottom: 6px;
    letter-spacing: -0.5px;
}
.hero-sub {
    color: #9a9cb8;
    font-size: 1rem;
    font-weight: 400;
}

/* Glass card */
.glass {
    background: rgba(255,255,255,0.045);
    border: 1px solid rgba(255,255,255,0.09);
    border-radius: 20px;
    padding: 24px 26px;
    margin-bottom: 18px;
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    box-shadow: 0 8px 32px rgba(0,0,0,0.35);
    animation: fadeInUp 0.5s ease forwards;
    transition: border-color 0.2s ease, transform 0.2s ease;
}
.glass:hover {
    border-color: rgba(127, 90, 240, 0.35);
}
.glass h4 {
    margin-top: 0;
    font-family: 'Space Grotesk', sans-serif;
    background: linear-gradient(90deg, #7f5af0, #2cb67d);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-size: 1.15rem;
    letter-spacing: 0.3px;
}
.glass-content {
    color: #dcdcec;
    font-size: 0.93rem;
    line-height: 1.65;
}

.pulse-dot {
    display: inline-block;
    width: 9px; height: 9px;
    border-radius: 50%;
    background: #2cb67d;
    margin-right: 8px;
    animation: pulse 1.5s infinite;
}

/* Inputs */
.stTextInput>div>div>input, .stSelectbox>div>div {
    background: rgba(255,255,255,0.05) !important;
    border: 1px solid rgba(255,255,255,0.12) !important;
    border-radius: 12px !important;
    color: #eaeaf5 !important;
}

/* Buttons */
.stButton>button, .stFormSubmitButton>button {
    background: linear-gradient(90deg, #7f5af0, #6246ea 50%, #2cb67d);
    background-size: 200% auto;
    color: white;
    border: none;
    border-radius: 12px;
    padding: 0.6rem 1.6rem;
    font-weight: 600;
    letter-spacing: 0.3px;
    transition: all 0.25s ease;
    box-shadow: 0 4px 18px rgba(127, 90, 240, 0.25);
}
.stButton>button:hover, .stFormSubmitButton>button:hover {
    background-position: right center;
    transform: translateY(-2px);
    box-shadow: 0 8px 26px rgba(127, 90, 240, 0.45);
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    gap: 6px;
    background: rgba(255,255,255,0.03);
    padding: 6px;
    border-radius: 14px;
    border: 1px solid rgba(255,255,255,0.08);
}
.stTabs [data-baseweb="tab"] {
    border-radius: 10px;
    color: #9a9cb8;
    font-weight: 500;
    padding: 8px 16px;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(90deg, rgba(127,90,240,0.25), rgba(44,182,125,0.25));
    color: #fff !important;
}

[data-testid="stChatMessage"] { animation: fadeInUp 0.4s ease forwards; }

.skeleton {
    height: 14px;
    border-radius: 6px;
    background: linear-gradient(90deg, #1c1c30 25%, #2a2a48 37%, #1c1c30 63%);
    background-size: 400px 100%;
    animation: shimmer 1.4s infinite linear;
    margin-bottom: 8px;
}

.stExpander {
    background: rgba(255,255,255,0.03);
    border-radius: 14px !important;
    border: 1px solid rgba(255,255,255,0.08) !important;
}
</style>
""", unsafe_allow_html=True)

# ---------------- Session State ----------------
if "result" not in st.session_state:
    st.session_state.result = None
if "messages" not in st.session_state:
    st.session_state.messages = []

# ---------------- Hero ----------------
st.markdown("""
<div class="hero-wrap">
    <span class="hero-badge">AI-POWERED · TRANSCRIBE · SUMMARIZE · CHAT</span>
    <div class="hero-title">🎬 AI Video Assistant</div>
    <div class="hero-sub">Turn any video or audio into insights — instantly.</div>
</div>
""", unsafe_allow_html=True)
st.write("")

# ---------------- Input Form ----------------
with st.form("pipeline_form"):
    col1, col2 = st.columns([3, 1])
    with col1:
        source = st.text_input("YouTube URL or local file path", placeholder="https://youtube.com/watch?v=...")
    with col2:
        language = st.selectbox("Language", ["english", "hinglish"])
    submitted = st.form_submit_button("🚀 Run Pipeline", use_container_width=True)

if submitted:
    if not source.strip():
        st.error("Please provide a YouTube URL or file path.")
    else:
        st.session_state.messages = []
        placeholder = st.empty()
        with placeholder.container():
            st.markdown('<div class="glass fade-in"><span class="pulse-dot"></span>'
                        '<span class="glass-content">Processing input & extracting audio...</span></div>',
                        unsafe_allow_html=True)

        try:
            chunks = process_input(source)

            placeholder.empty()
            with st.spinner("🎙️ Transcribing..."):
                transcript = transcribe_all(chunks, language)

            with st.spinner("✍️ Generating title & summary..."):
                title = generate_title(transcript)
                summary = summarize(transcript)

            with st.spinner("📌 Extracting insights..."):
                action_items = extract_action_items(transcript)
                decisions = extract_key_decisions(transcript)
                questions = extract_questions(transcript)

            with st.spinner("🔗 Building chat engine..."):
                rag_chain = build_rag_chain(transcript)

            st.session_state.result = {
                "title": title,
                "transcript": transcript,
                "summary": summary,
                "action_items": action_items,
                "key_decisions": decisions,
                "open_questions": questions,
                "rag_chain": rag_chain,
            }
            st.success("Done!")
        except Exception as e:
            st.error(f"Something went wrong: {e}")

# ---------------- Results ----------------
result = st.session_state.result
if result:
    st.markdown(f'<div class="glass fade-in"><h4>📌 {result["title"]}</h4></div>', unsafe_allow_html=True)

    tabs = st.tabs(["📋 Summary", "✅ Action Items", "🔑 Decisions", "❓ Questions", "📝 Transcript", "💬 Chat"])

    with tabs[0]:
        st.markdown(f'<div class="glass fade-in"><div class="glass-content">{result["summary"]}</div></div>',
                     unsafe_allow_html=True)

    with tabs[1]:
        st.markdown(f'<div class="glass fade-in"><div class="glass-content">{result["action_items"]}</div></div>',
                     unsafe_allow_html=True)

    with tabs[2]:
        st.markdown(f'<div class="glass fade-in"><div class="glass-content">{result["key_decisions"]}</div></div>',
                     unsafe_allow_html=True)

    with tabs[3]:
        st.markdown(f'<div class="glass fade-in"><div class="glass-content">{result["open_questions"]}</div></div>',
                     unsafe_allow_html=True)

    with tabs[4]:
        with st.expander("View full transcript", expanded=False):
            st.markdown(f'<div class="glass-content">{result["transcript"]}</div>', unsafe_allow_html=True)

    with tabs[5]:
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

        question = st.chat_input("Ask something about this video...")
        if question:
            st.session_state.messages.append({"role": "user", "content": question})
            with st.chat_message("user"):
                st.markdown(question)

            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    answer = ask_question(result["rag_chain"], question)
                    st.markdown(answer)
            st.session_state.messages.append({"role": "assistant", "content": answer})
else:
    st.markdown('<div class="glass fade-in"><div class="glass-content">'
                'Paste a YouTube link or local file path above and hit '
                '<b>Run Pipeline</b> to get started.</div></div>', unsafe_allow_html=True)