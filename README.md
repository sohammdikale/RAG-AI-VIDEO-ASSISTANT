# 🎬 RAG AI Video Assistant

Turn any video or audio recording into a searchable, conversational transcript.

Drop in a **YouTube URL** or a **local audio/video file**, and the pipeline will transcribe it, generate a title and summary, pull out action items / decisions / open questions, and spin up a **RAG-based chatbot** so you can ask follow-up questions about the content — just like you'd ask someone who was in the room.

Built as a Streamlit app on top of a modular Python pipeline (transcription → summarization → extraction → retrieval-augmented Q&A).

---

## ✨ Features

- **Flexible input** — paste a YouTube link or point to a local audio/video file; both are normalized to WAV and chunked automatically.
- **Bilingual transcription**
  - `english` → local **Whisper** model (offline, no API cost)
  - `hinglish` → **Sarvam AI** speech-to-text-translate API (transcribes Hindi/Hinglish speech directly into English)
- **AI-generated title & summary** — a map-reduce summarization chain (LangChain + Mistral) condenses long transcripts into a clean, bullet-point summary.
- **Structured extraction** — automatically pulls out:
  - ✅ Action items (task, owner, deadline)
  - 📌 Key decisions
  - ❓ Open questions
- **RAG chat over the transcript** — the transcript is embedded into a **ChromaDB** vector store (via `sentence-transformers`) and wrapped in a LangChain LCEL retrieval chain, so you can ask natural-language questions and get answers grounded only in what was actually said.
- **Polished Streamlit UI** — animated, dark/light-mode-aware interface (`main.py`) with tabbed results (Summary / Actions / Decisions / Questions / Transcript / Chat).

---

## 🧠 How it works

```
YouTube URL / local file
        │
        ▼
 utils/audio_processor.py   → download / convert to WAV, split into chunks
        │
        ▼
 core/transcriber.py        → Whisper (English) or Sarvam AI (Hinglish → English)
        │
        ▼
 core/summarizer.py         → map-reduce summarization + title generation (LangChain + Mistral)
        │
        ▼
 core/extractor.py          → action items / key decisions / open questions
        │
        ▼
 core/vector_store.py       → chunk + embed transcript into ChromaDB
        │
        ▼
 core/rag_engine.py         → LCEL RAG chain for Q&A over the transcript
        │
        ▼
      app.py / main.py      → Streamlit UI ties it all together
```

---

## 📁 Project structure

```
RAG-AI-VIDEO-ASSISTANT/
├── app.py                     # Streamlit UI (v1 — animated mesh-gradient theme)
├── main.py                    # Streamlit UI (v2 — refined design system, light/dark toggle)
├── core/
│   ├── transcriber.py         # Whisper + Sarvam AI transcription
│   ├── summarizer.py          # Map-reduce summarization + title generation
│   ├── extractor.py           # Action items / decisions / open questions
│   ├── rag_engine.py          # LCEL RAG chain for chat
│   └── vector_store.py        # Chroma vector store + retriever
├── utils/
│   └── audio_processor.py     # YouTube download, WAV conversion, chunking
├── Requirements.txt
└── .gitignore
```

---

## 🛠️ Tech stack

| Layer            | Tools |
|-------------------|-------|
| UI                | Streamlit |
| Audio input       | yt-dlp, pydub, ffmpeg-python |
| Transcription     | OpenAI Whisper (local), Sarvam AI STT-Translate API |
| LLM orchestration | LangChain (LCEL), langchain-mistralai |
| LLM               | Mistral (`mistral-small-latest`) |
| Embeddings        | sentence-transformers (`all-MiniLM-L6-v2`) via HuggingFace |
| Vector store      | ChromaDB |
| Export (planned)  | reportlab, fpdf2 |

Full pinned versions are in [`Requirements.txt`](./Requirements.txt).

---

## 🚀 Getting started

### 1. Clone the repo

```bash
git clone https://github.com/sohammdikale/RAG-AI-VIDEO-ASSISTANT.git
cd RAG-AI-VIDEO-ASSISTANT
```

### 2. Set up a virtual environment & install dependencies

```bash
python -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate
pip install -r Requirements.txt
```

> **Note:** you'll also need [FFmpeg](https://ffmpeg.org/) installed and available on your system PATH (required by `pydub` / `yt-dlp` for audio conversion).

### 3. Configure environment variables

Create a `.env` file in the project root:

```env
MISTRAL_API_KEY=your_mistral_api_key
SARVAM_API_KEY=your_sarvam_api_key      # only needed for the "hinglish" language mode
WHISPER_MODEL=small                     # optional — tiny / base / small / medium / large
```

### 4. Run the app

```bash
streamlit run main.py
```

(`app.py` is an earlier UI variant and also works with `streamlit run app.py`.)

### 5. Use it

1. Paste a YouTube URL or a local file path.
2. Pick the language mode (`english` or `hinglish`).
3. Hit **Process** — the pipeline transcribes, summarizes, and extracts insights.
4. Browse the **Summary / Actions / Decisions / Questions / Transcript** tabs.
5. Switch to the **Chat** tab and ask questions about the video.

---

## 🗺️ Roadmap

- [ ] PDF / TXT export of summaries and transcripts (`reportlab`, `fpdf2` already in requirements)
- [ ] Support for additional languages beyond English/Hinglish
- [ ] Speaker diarization
- [ ] CLI entry point alongside the Streamlit UI

---

## 👤 Author

**Soham Dikale**
GitHub: [@sohammdikale](https://github.com/sohammdikale)

---

## 📄 License

No license file is currently included in this repository. Add one (e.g. MIT) if you intend for others to reuse this code.
