# -*- coding: utf-8 -*-
import streamlit as st
import time
from utils.llm_handler import get_answer
from utils.translator import translate_text, SUPPORTED_LANGUAGES
from utils.prompt_engine import build_prompt, detect_intent

# ─── Page Config ────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Student Doubt Solver",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

/* Root variables */
:root {
    --bg-primary: #0d0f1a;
    --bg-secondary: #131625;
    --bg-card: #1a1d2e;
    --bg-card-hover: #1f2235;
    --accent-blue: #4f8ef7;
    --accent-purple: #8b5cf6;
    --accent-teal: #14b8a6;
    --accent-amber: #f59e0b;
    --text-primary: #e8eaf6;
    --text-secondary: #9ca3c0;
    --text-muted: #5a6080;
    --border: #252840;
    --border-active: #4f8ef7;
    --gradient-main: linear-gradient(135deg, #4f8ef7 0%, #8b5cf6 100%);
    --shadow-glow: 0 0 30px rgba(79,142,247,0.15);
}

/* Global reset */
html, body, [class*="css"] {
    font-family: 'Sora', sans-serif !important;
    color: var(--text-primary) !important;
}

.stApp {
    background: var(--bg-primary) !important;
}

/* Hide Streamlit chrome */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 2rem 3rem !important; max-width: 1200px; }

/* ── Header ── */
.app-header {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 20px;
    padding: 2.5rem 3rem;
    margin-bottom: 2rem;
    position: relative;
    overflow: hidden;
    box-shadow: var(--shadow-glow);
}
.app-header::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
    background: var(--gradient-main);
}
.app-header h1 {
    font-size: 2.4rem !important;
    font-weight: 700 !important;
    background: var(--gradient-main);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin: 0 !important;
    line-height: 1.2 !important;
}
.app-header p {
    color: var(--text-secondary) !important;
    font-size: 1rem !important;
    margin-top: 0.5rem !important;
    font-weight: 300 !important;
}
.header-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: rgba(79,142,247,0.12);
    border: 1px solid rgba(79,142,247,0.3);
    border-radius: 20px;
    padding: 4px 14px;
    font-size: 0.78rem;
    color: var(--accent-blue) !important;
    margin-top: 1rem;
    font-weight: 500;
}

/* ── Cards ── */
.card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 1.8rem;
    margin-bottom: 1.5rem;
    transition: border-color 0.2s, box-shadow 0.2s;
}
.card:hover { border-color: rgba(79,142,247,0.3); }
.card-title {
    font-size: 0.8rem !important;
    font-weight: 600 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.1em !important;
    color: var(--text-muted) !important;
    margin-bottom: 1rem !important;
}

/* ── Intent badge ── */
.intent-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    border-radius: 20px;
    padding: 5px 14px;
    font-size: 0.8rem;
    font-weight: 500;
    margin-bottom: 1rem;
}
.intent-problem { background: rgba(245,158,11,0.15); border: 1px solid rgba(245,158,11,0.35); color: #f59e0b !important; }
.intent-concept { background: rgba(79,142,247,0.15); border: 1px solid rgba(79,142,247,0.35); color: #4f8ef7 !important; }
.intent-definition { background: rgba(20,184,166,0.15); border: 1px solid rgba(20,184,166,0.35); color: #14b8a6 !important; }
.intent-default { background: rgba(139,92,246,0.15); border: 1px solid rgba(139,92,246,0.35); color: #8b5cf6 !important; }

/* ── Answer block ── */
.answer-block {
    background: var(--bg-secondary);
    border: 1px solid var(--border);
    border-left: 3px solid var(--accent-blue);
    border-radius: 12px;
    padding: 1.5rem;
    margin-top: 1rem;
    font-size: 0.97rem;
    line-height: 1.8;
    color: var(--text-primary) !important;
}
.answer-block code {
    font-family: 'JetBrains Mono', monospace !important;
    background: rgba(79,142,247,0.1) !important;
    padding: 2px 6px !important;
    border-radius: 4px !important;
    font-size: 0.88em !important;
    color: #93c5fd !important;
}

/* ── Translation block ── */
.translation-block {
    background: var(--bg-secondary);
    border: 1px solid var(--border);
    border-left: 3px solid var(--accent-teal);
    border-radius: 12px;
    padding: 1.5rem;
    margin-top: 1rem;
    font-size: 0.97rem;
    line-height: 1.8;
}

/* ── Streamlit widgets ── */
div[data-testid="stTextArea"] textarea,
div[data-testid="stTextInput"] input {
    background: var(--bg-card) !important;
    border: 1px solid var(--border) !important;
    border-radius: 12px !important;
    color: var(--text-primary) !important;
    font-family: 'Sora', sans-serif !important;
    font-size: 0.95rem !important;
    padding: 0.8rem 1rem !important;
    transition: border-color 0.2s !important;
}
div[data-testid="stTextArea"] textarea:focus,
div[data-testid="stTextInput"] input:focus {
    border-color: var(--accent-blue) !important;
    box-shadow: 0 0 0 2px rgba(79,142,247,0.15) !important;
}

div[data-testid="stSelectbox"] > div > div {
    background: var(--bg-card) !important;
    border: 1px solid var(--border) !important;
    border-radius: 12px !important;
    color: var(--text-primary) !important;
}

/* Button */
div[data-testid="stButton"] > button {
    background: var(--gradient-main) !important;
    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 0.75rem 2.5rem !important;
    font-size: 0.95rem !important;
    font-weight: 600 !important;
    font-family: 'Sora', sans-serif !important;
    letter-spacing: 0.02em !important;
    transition: opacity 0.2s, transform 0.1s !important;
    cursor: pointer !important;
    width: 100% !important;
}
div[data-testid="stButton"] > button:hover {
    opacity: 0.9 !important;
    transform: translateY(-1px) !important;
}

/* Labels */
div[data-testid="stTextArea"] label,
div[data-testid="stTextInput"] label,
div[data-testid="stSelectbox"] label,
div[data-testid="stSlider"] label {
    color: var(--text-secondary) !important;
    font-size: 0.85rem !important;
    font-weight: 500 !important;
    letter-spacing: 0.03em !important;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: var(--bg-secondary) !important;
    border-right: 1px solid var(--border) !important;
}
section[data-testid="stSidebar"] .block-container {
    padding: 1.5rem !important;
}

/* Expander */
div[data-testid="stExpander"] {
    background: var(--bg-card) !important;
    border: 1px solid var(--border) !important;
    border-radius: 12px !important;
    overflow: hidden !important;
}
div[data-testid="stExpander"] summary {
    color: var(--text-secondary) !important;
    font-size: 0.9rem !important;
    font-weight: 500 !important;
    padding: 0.8rem 1rem !important;
}

/* Tabs */
div[data-testid="stTabs"] button {
    color: var(--text-secondary) !important;
    font-family: 'Sora', sans-serif !important;
    font-size: 0.9rem !important;
}
div[data-testid="stTabs"] button[aria-selected="true"] {
    color: var(--accent-blue) !important;
    border-bottom-color: var(--accent-blue) !important;
}

/* Metrics */
div[data-testid="stMetric"] {
    background: var(--bg-card) !important;
    border: 1px solid var(--border) !important;
    border-radius: 12px !important;
    padding: 1rem 1.2rem !important;
}
div[data-testid="stMetric"] label {
    color: var(--text-muted) !important;
    font-size: 0.78rem !important;
    text-transform: uppercase !important;
    letter-spacing: 0.08em !important;
}
div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
    color: var(--text-primary) !important;
    font-size: 1.6rem !important;
    font-weight: 700 !important;
}

/* Spinner */
div[data-testid="stSpinner"] { color: var(--accent-blue) !important; }

/* Scrollbar */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: var(--bg-primary); }
::-webkit-scrollbar-thumb { background: var(--border); border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: var(--text-muted); }

/* Chat message */
.chat-msg {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1rem 1.2rem;
    margin-bottom: 0.75rem;
    font-size: 0.9rem;
}
.chat-msg-user { border-left: 3px solid var(--accent-purple); }
.chat-msg-ai   { border-left: 3px solid var(--accent-teal);   }
.chat-msg-meta {
    font-size: 0.75rem;
    color: var(--text-muted) !important;
    margin-bottom: 0.4rem;
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: 0.06em;
}
.chat-msg-text { color: var(--text-secondary) !important; line-height: 1.6; }

/* Divider */
hr { border-color: var(--border) !important; margin: 1.5rem 0 !important; }

/* Info/warning/success overrides */
div[data-testid="stAlert"] {
    background: var(--bg-card) !important;
    border: 1px solid var(--border) !important;
    border-radius: 12px !important;
    color: var(--text-secondary) !important;
}
</style>
""", unsafe_allow_html=True)

# ─── Session State ────────────────────────────────────────────────────────────
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "total_questions" not in st.session_state:
    st.session_state.total_questions = 0
if "api_key_set" not in st.session_state:
    st.session_state.api_key_set = False

# ─── SIDEBAR ─────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='text-align:center; padding: 1rem 0 1.5rem;'>
        <div style='font-size:2.5rem; margin-bottom:0.5rem;'>🎓</div>
        <div style='font-weight:700; font-size:1.1rem; color:#e8eaf6;'>Doubt Solver</div>
        <div style='font-size:0.78rem; color:#5a6080; margin-top:0.25rem;'>AI-Powered Learning</div>
    </div>
    """, unsafe_allow_html=True)

    # API Key
    st.markdown("<div class='card-title'>🔑 API Configuration</div>", unsafe_allow_html=True)
    api_key = st.text_input(
        "Groq API Key",
        type="password",
        placeholder="gsk_...",
        help="Get your key at console.groq.com"
    )
    if api_key:
        st.session_state.api_key = api_key
        st.session_state.api_key_set = True
        st.success("✓ API key loaded")
    elif "api_key" not in st.session_state:
        st.session_state.api_key = ""

    st.divider()

    # Settings
    st.markdown("<div class='card-title'>⚙️ Settings</div>", unsafe_allow_html=True)

    difficulty = st.select_slider(
        "Difficulty Level",
        options=["Basic", "Intermediate", "Advanced"],
        value="Intermediate",
    )

    show_translation = st.toggle("Enable Translation", value=False)

    if show_translation:
        output_language = st.selectbox(
            "Translate output to",
            options=list(SUPPORTED_LANGUAGES.keys()),
            index=0,
        )
    else:
        output_language = "English"

    tts_enabled = st.toggle("Text-to-Speech (browser)", value=False)

    st.divider()

    # Stats
    st.markdown("<div class='card-title'>📊 Session Stats</div>", unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Questions", st.session_state.total_questions)
    with col2:
        st.metric("Chats", len(st.session_state.chat_history))

    st.divider()

    # Clear history
    if st.button("🗑 Clear History", use_container_width=True):
        st.session_state.chat_history = []
        st.session_state.total_questions = 0
        st.rerun()

    # History
    if st.session_state.chat_history:
        st.markdown("<div class='card-title'>💬 Chat History</div>", unsafe_allow_html=True)
        for i, entry in enumerate(reversed(st.session_state.chat_history[-8:])):
            q_short = entry["question"][:45] + "…" if len(entry["question"]) > 45 else entry["question"]
            st.markdown(f"""
            <div class='chat-msg chat-msg-user'>
                <div class='chat-msg-meta'>Q {len(st.session_state.chat_history)-i}</div>
                <div class='chat-msg-text'>{q_short}</div>
            </div>""", unsafe_allow_html=True)

# ─── MAIN CONTENT ─────────────────────────────────────────────────────────────
# Header
st.markdown("""
<div class='app-header'>
    <h1>🎓 AI Student Doubt Solver</h1>
    <p>Ask any academic question — get clear answers, step-by-step explanations, and multi-language support.</p>
    <span class='header-badge'>⚡ Powered by Groq AI</span>
    <span class='header-badge' style='margin-left:8px; background:rgba(139,92,246,0.12); border-color:rgba(139,92,246,0.3); color:#8b5cf6'>🌐 Multi-language</span>
    <span class='header-badge' style='margin-left:8px; background:rgba(20,184,166,0.12); border-color:rgba(20,184,166,0.3); color:#14b8a6'>🧠 NLP-Enhanced</span>
</div>
""", unsafe_allow_html=True)

# Tabs
tab_ask, tab_history, tab_about = st.tabs(["💡 Ask a Question", "📚 Full History", "ℹ️ About"])

# ── TAB 1: ASK ────────────────────────────────────────────────────────────────
with tab_ask:
    col_input, col_output = st.columns([1, 1], gap="large")

    with col_input:
        st.markdown("<div class='card-title'>📝 Your Question</div>", unsafe_allow_html=True)

        SUBJECTS = [
            "📐 Mathematics", "🔭 Physics", "⚗️ Chemistry", "🧬 Biology",
            "💻 Programming", "📖 English / Literature", "🌍 Geography",
            "📜 History", "💰 Economics", "🧩 General Knowledge",
        ]
        subject = st.selectbox("Subject", SUBJECTS)

        question = st.text_area(
            "Type your question here",
            height=160,
            placeholder="e.g. Explain Newton's second law of motion with an example...",
        )

        # Extra options
        with st.expander("🔧 Advanced Options"):
            include_example = st.checkbox("Include worked example", value=True)
            include_formula  = st.checkbox("Include formulas / code", value=True)
            word_limit = st.slider("Max response length (words)", 100, 800, 350, 50)

        ask_btn = st.button("🚀 Get Answer", use_container_width=True)

        # Quick examples
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("<div class='card-title'>⚡ Quick Examples</div>", unsafe_allow_html=True)
        examples = [
            "What is the Pythagorean theorem?",
            "Explain photosynthesis step by step",
            "How does a for loop work in Python?",
            "What causes seasons on Earth?",
        ]
        for ex in examples:
            if st.button(ex, key=f"ex_{ex}", use_container_width=True):
                st.session_state["prefill_question"] = ex
                st.rerun()

        # Handle prefill
        if "prefill_question" in st.session_state:
            question = st.session_state.pop("prefill_question")

    with col_output:
        st.markdown("<div class='card-title'>🤖 AI Response</div>", unsafe_allow_html=True)

        if ask_btn and question.strip():
            if not st.session_state.api_key_set:
                st.error("⚠️ Please enter your Anthropic API key in the sidebar first.")
            else:
                intent = detect_intent(question)
                intent_labels = {
                    "problem_solving": ("🔢 Problem Solving", "intent-problem"),
                    "concept_explanation": ("💡 Concept Explanation", "intent-concept"),
                    "definition": ("📖 Definition", "intent-definition"),
                }
                label, css = intent_labels.get(intent, ("🧠 General Query", "intent-default"))
                st.markdown(f"<span class='intent-badge {css}'>{label}</span>", unsafe_allow_html=True)

                prompt = build_prompt(
                    question=question,
                    subject=subject,
                    difficulty=difficulty,
                    intent=intent,
                    include_example=include_example,
                    include_formula=include_formula,
                    word_limit=word_limit,
                )

                with st.spinner("Thinking…"):
                    start = time.time()
                    answer, error = get_answer(prompt, st.session_state.api_key)
                    elapsed = round(time.time() - start, 2)

                if error:
                    st.error(f"❌ {error}")
                else:
                    st.markdown(f"<div class='answer-block'>{answer}</div>", unsafe_allow_html=True)

                    # TTS
                    if tts_enabled:
                        tts_safe = answer[:500].replace("'", "").replace('"', "").replace("\n", " ")
                        st.markdown(
                            "<script>window.speechSynthesis.speak("
                            "new SpeechSynthesisUtterance('" + tts_safe + "'));</script>",
                            unsafe_allow_html=True,
                        )
                    # Translation
                    translated = None
                    if show_translation and output_language != "English":
                        with st.spinner(f"Translating to {output_language}…"):
                            translated, t_err = translate_text(
                                answer,
                                output_language,
                                prompt_key=st.session_state.api_key
                            )
                        if t_err:
                            st.warning(f"Translation note: {t_err}")
                        else:
                            st.markdown(f"""
                            <div style='margin-top:1.2rem;'>
                                <div class='card-title'>🌐 Translated ({output_language})</div>
                                <div class='translation-block'>{translated}</div>
                            </div>""", unsafe_allow_html=True)

                    # Meta info
                    st.markdown(f"""
                    <div style='display:flex; gap:12px; margin-top:1rem; flex-wrap:wrap;'>
                        <span style='font-size:0.78rem; color:#5a6080;'>⏱ {elapsed}s</span>
                        <span style='font-size:0.78rem; color:#5a6080;'>📚 {subject}</span>
                        <span style='font-size:0.78rem; color:#5a6080;'>🎯 {difficulty}</span>
                    </div>""", unsafe_allow_html=True)

                    # PDF download
                    pdf_content = f"""AI Student Doubt Solver - Answer Report
{'='*50}

QUESTION:
{question}

SUBJECT: {subject} | DIFFICULTY: {difficulty} | INTENT: {intent}

ANSWER:
{answer}
"""
                    if translated:
                        pdf_content += f"\nTRANSLATED ANSWER ({output_language}):\n{translated}\n"

                    st.download_button(
                        label="📥 Download Answer",
                        data=pdf_content,
                        file_name="doubt_answer.txt",
                        mime="text/plain",
                        use_container_width=True,
                    )

                    # Save to history
                    st.session_state.chat_history.append({
                        "question": question,
                        "subject": subject,
                        "difficulty": difficulty,
                        "intent": intent,
                        "answer": answer,
                        "translated": translated,
                        "language": output_language if show_translation else "English",
                        "time": elapsed,
                    })
                    st.session_state.total_questions += 1

        elif ask_btn:
            st.warning("Please type a question before clicking Get Answer.")
        else:
            st.markdown("""
            <div style='display:flex; flex-direction:column; align-items:center;
                        justify-content:center; height:320px; text-align:center;
                        color:#5a6080;'>
                <div style='font-size:3rem; margin-bottom:1rem; opacity:0.4;'>🤔</div>
                <div style='font-size:1rem; font-weight:500;'>Ask your first question</div>
                <div style='font-size:0.85rem; margin-top:0.5rem;'>
                    Type in the box on the left and hit Get Answer
                </div>
            </div>""", unsafe_allow_html=True)

# ── TAB 2: HISTORY ─────────────────────────────────────────────────────────────
with tab_history:
    if not st.session_state.chat_history:
        st.info("No questions asked yet. Head to the Ask tab to get started!")
    else:
        st.markdown(f"<div class='card-title'>Showing {len(st.session_state.chat_history)} conversations</div>",
                    unsafe_allow_html=True)
        for i, entry in enumerate(reversed(st.session_state.chat_history)):
            idx = len(st.session_state.chat_history) - i
            with st.expander(f"Q{idx}: {entry['question'][:70]}…" if len(entry['question']) > 70 else f"Q{idx}: {entry['question']}"):
                meta_col1, meta_col2, meta_col3, meta_col4 = st.columns(4)
                meta_col1.metric("Subject", entry["subject"].split(" ", 1)[-1])
                meta_col2.metric("Difficulty", entry["difficulty"])
                meta_col3.metric("Intent", entry["intent"].replace("_", " ").title())
                meta_col4.metric("Time", f"{entry['time']}s")

                st.markdown("**Answer:**")
                st.markdown(f"<div class='answer-block'>{entry['answer']}</div>", unsafe_allow_html=True)

                if entry.get("translated"):
                    st.markdown(f"**Translation ({entry['language']}):**")
                    st.markdown(f"<div class='translation-block'>{entry['translated']}</div>",
                                unsafe_allow_html=True)

# ── TAB 3: ABOUT ──────────────────────────────────────────────────────────────
with tab_about:
    st.markdown("""
    <div class='card'>
        <div class='card-title'>🎓 About This Platform</div>
        <p style='color:#9ca3c0; line-height:1.8;'>
        The <strong style='color:#e8eaf6;'>AI Student Doubt Solver</strong> is an intelligent academic assistant
        that helps students get clear, structured answers to their questions across multiple subjects.
        </p>
    </div>

    <div class='card'>
        <div class='card-title'>🧠 How It Works</div>
        <p style='color:#9ca3c0; line-height:1.8;'>
        1. <strong style='color:#e8eaf6;'>NLP Intent Detection</strong> — Classifies your question as problem-solving,
           concept explanation, or definition.<br><br>
        2. <strong style='color:#e8eaf6;'>Smart Prompt Engineering</strong> — Builds a tailored prompt based on subject,
           difficulty, and intent to get the best possible answer.<br><br>
        3. <strong style='color:#e8eaf6;'>Claude AI (grok-3)</strong> — Generates structured answers with
           step-by-step breakdowns and examples.<br><br>
        4. <strong style='color:#e8eaf6;'>Multi-language Translation</strong> — Optionally translates the answer into
           Tamil, Hindi, French, Spanish, and more using Claude itself.
        </p>
    </div>

    <div class='card'>
        <div class='card-title'>📦 Tech Stack</div>
        <p style='color:#9ca3c0; line-height:1.8;'>
        <strong style='color:#e8eaf6;'>Frontend:</strong> Streamlit · Custom CSS · Google Fonts (Sora + JetBrains Mono)<br>
        <strong style='color:#e8eaf6;'>AI Engine:</strong> Anthropic Claude API (grok-3-20240307)<br>
        <strong style='color:#e8eaf6;'>NLP:</strong> Regex-based intent detection + keyword scoring<br>
        <strong style='color:#e8eaf6;'>Translation:</strong> LLM-based (via Claude — no external API needed)<br>
        <strong style='color:#e8eaf6;'>Language Detection:</strong> langdetect library<br>
        <strong style='color:#e8eaf6;'>Security:</strong> python-dotenv for API key management
        </p>
    </div>
    """, unsafe_allow_html=True)