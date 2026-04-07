# 🎓 AI Student Doubt Solver

A complete **AI-powered academic assistant** built with Streamlit + Python + Claude AI.
Students ask questions; the app delivers structured answers, step-by-step explanations,
and optional multi-language translation — all in a sleek dark-themed UI.

---

## ✨ Features

| Feature | Details |
|---|---|
| 🤖 AI Answers | Claude claude-3-haiku via Anthropic API |
| 🧠 NLP Intent Detection | Auto-classifies: Problem Solving / Concept / Definition |
| 📋 Structured Explanations | Numbered steps, bold terms, examples |
| 🌐 Multi-language (15 languages) | Tamil, Hindi, French, Spanish, German, Arabic, and more |
| 📚 10 Subjects | Math, Physics, Chemistry, Biology, Programming, and more |
| 🎚️ Difficulty Levels | Basic / Intermediate / Advanced |
| 💬 Chat History | Full session history with per-question metadata |
| 📥 Download Answers | Export any answer as a `.txt` file |
| 🔊 Text-to-Speech | Browser-native TTS (toggle in sidebar) |
| 🔐 Secure Key Handling | API key entered in UI or loaded from `.env` |

---

## 📂 Project Structure

```
student_doubt_solver/
├── app.py                  # Main Streamlit application
├── utils/
│   ├── __init__.py
│   ├── llm_handler.py      # Anthropic Claude API calls
│   ├── prompt_engine.py    # Prompt building + NLP intent detection
│   └── translator.py       # LLM-based multi-language translation
├── requirements.txt
├── .env.example            # Template — copy to .env
└── README.md
```

---

## 🚀 Setup & Run

### 1 — Clone / download the project
```bash
git clone <your-repo-url>
cd student_doubt_solver
```

### 2 — Create a virtual environment (recommended)
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3 — Install dependencies
```bash
pip install -r requirements.txt
```

### 4 — Configure your API key

**Option A — via `.env` file (recommended for development)**
```bash
cp .env.example .env
# Open .env and replace sk-ant-your-key-here with your real key
```

**Option B — via the Streamlit sidebar** (paste the key directly in the app UI — no file needed)

Get your free API key at: https://console.anthropic.com/

### 5 — Run the app
```bash
streamlit run app.py
```

The app opens automatically at `http://localhost:8501`.

---

## 🧪 Test Cases

| Input | Expected Behaviour |
|---|---|
| "What is Newton's second law?" | Direct answer + 3-step breakdown |
| "Solve: 2x + 5 = 15" | Step-by-step algebra solution |
| "Explain photosynthesis" | Concept explanation with real-world use |
| "What does API stand for?" | Clean definition with characteristics |
| Any question + Tamil selected | Full answer translated into Tamil |

---

## 🔧 Configuration

All runtime settings are available in the **sidebar** without touching code:

- **Difficulty Level**: Basic → Intermediate → Advanced
- **Translation**: Toggle on/off; choose target language
- **Text-to-Speech**: Browser-native audio playback
- **Advanced Options** (in Ask tab): example inclusion, formula toggle, word limit

---

## 🌐 Supported Languages (Translation)

Tamil · Hindi · French · Spanish · German · Arabic · Mandarin Chinese ·
Japanese · Portuguese · Bengali · Telugu · Kannada · Malayalam · Urdu · Russian

---

## 📦 Dependencies

```
streamlit>=1.32.0     # UI framework
anthropic>=0.25.0     # Claude AI SDK
python-dotenv>=1.0.0  # .env loading
langdetect>=1.0.9     # Language detection (optional NLP)
```

---

## 🔐 Security Notes

- API keys are **never stored** between sessions
- `.env` is listed in `.gitignore` — never commit it
- Keys entered in the sidebar are held only in `st.session_state` (in-memory)

---

## 📄 License

MIT — free to use, modify, and share for educational purposes.
