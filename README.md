# TubeBrief 🎬

> AI-powered YouTube video summarizer and Q&A tool. Paste any YouTube link and get instant summaries, key points, exam notes — and ask questions about the video.

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green)
![LLaMA](https://img.shields.io/badge/LLaMA_3.1-Groq-orange)
![License](https://img.shields.io/badge/License-MIT-purple)

---

## ✨ Features

- 📝 **Basic Summary** — clean paragraph overview of any video
- • **Bullet Points** — key facts extracted at a glance
- 🎓 **Exam Notes** — structured study material with concepts, facts & likely exam questions
- 💬 **Ask Anything** — Q&A mode, ask any question about the video
- 🎙️ **Whisper Mode** — works on videos without subtitles using OpenAI Whisper
- 🌍 **Multi-language** — get summaries in English, Hindi, Spanish, French, Arabic, German or Japanese

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | FastAPI (Python) |
| AI Model | LLaMA 3.1 8B via Groq API |
| Transcription | YouTube Transcript API + OpenAI Whisper |
| Audio Download | yt-dlp + pydub |
| Frontend | Vanilla HTML, CSS, JavaScript |

---

## 🚀 Getting Started

### 1. Clone the repo
```bash
git clone https://github.com/YOUR_USERNAME/tubebrief.git
cd tubebrief
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Set up your Groq API key
Get a free key at [console.groq.com](https://console.groq.com)

Create a `.env` file in the project folder:
```
GROQ_API_KEY=your_groq_api_key_here
```

### 4. Run the server

**Windows:**
```bash
start.bat
```

**Mac/Linux:**
```bash
bash start.sh
```

Or manually:
```bash
uvicorn main:app --reload
```

### 5. Open the app
Open `index.html` in your browser. That's it! 🎉

---

## 📁 Project Structure

```
tubebrief/
├── index.html        # Frontend UI
├── script.js         # Frontend logic
├── style.css         # Styling
├── main.py           # FastAPI backend
├── requirements.txt  # Python dependencies
├── start.bat         # Windows start script
├── start.sh          # Mac/Linux start script
├── .env.example      # API key template
└── .gitignore        # Ignores .env and other files
```

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Welcome + endpoint list |
| `POST` | `/summarize` | Get 3 types of summaries |
| `POST` | `/ask` | Ask a question about the video |
| `GET` | `/docs` | Interactive API documentation |

---

## ⚙️ Environment Variables

| Variable | Description |
|----------|-------------|
| `GROQ_API_KEY` | Your Groq API key (required) |

---

## 🤝 Contributing

Pull requests are welcome! For major changes, open an issue first.

---

## 📄 License

MIT License — feel free to use and modify.

---

*Built with FastAPI + LLaMA + Whisper*