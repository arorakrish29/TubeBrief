from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from youtube_transcript_api import YouTubeTranscriptApi
import httpx
import whisper
import yt_dlp
from pydub import AudioSegment
import os
from dotenv import load_dotenv

load_dotenv()

# ─────────────────────────────────────────
#  App Setup
# ─────────────────────────────────────────
app = FastAPI(
    title="Video Summarizer API",
    description="Paste any video URL → get a summary or ask questions about it",
    version="3.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─────────────────────────────────────────
#  Pydantic Models
# ─────────────────────────────────────────

class VideoRequest(BaseModel):
    video_url: str
    language: str = "English"
    use_whisper: bool = False

class QuestionRequest(BaseModel):
    video_url: str
    question: str
    use_whisper: bool = False

class SummaryResponse(BaseModel):
    video_url: str
    transcript_preview: str
    basic_summary: Optional[str] = None       # simple paragraph
    bullet_summary: Optional[str] = None      # key bullet points
    exam_summary: Optional[str] = None        # structured exam notes
    method_used: str

class AnswerResponse(BaseModel):
    video_url: str
    question: str
    answer: str


# ─────────────────────────────────────────
# Get Transcript from YouTube
# ─────────────────────────────────────────
def get_transcript_from_youtube(video_url: str) -> str:
    try:
        if "youtu.be" in video_url:
            video_id = video_url.split("youtu.be/")[1].split("?")[0]
        else:
            video_id = video_url.split("v=")[1].split("&")[0]

        ytt = YouTubeTranscriptApi()

        try:
            fetched = ytt.fetch(video_id, languages=['en', 'en-GB', 'en-US'])
        except:
            transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)
            transcript = transcript_list.find_generated_transcript(
                ['hi', 'es', 'fr', 'de', 'ar', 'ja', 'en', 'en-GB']
            )
            fetched = transcript.fetch()

        full_text = " ".join([part.text for part in fetched])
        return full_text[:4000]

    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Could not fetch transcript. Error: {str(e)}"
        )


# ─────────────────────────────────────────
# Transcribe with Whisper
# ─────────────────────────────────────────
def transcribe_with_whisper(video_url: str) -> str:
    audio_path = None
    chunks = []

    try:
        print("Downloading audio...")
        audio_path = "temp_audio.mp3"

        if os.path.exists(audio_path):
            os.remove(audio_path)

        ydl_opts = {
            "format": "worstaudio/worst",
            "outtmpl": "temp_audio.%(ext)s",
            "postprocessors": [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "32",
            }],
            "quiet": True,
            "socket_timeout": 120,
            "retries": 15,
            "fragment_retries": 15,
            "concurrent_fragment_downloads": 1,
            "http_chunk_size": 524288,
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([video_url])

        print("Audio downloaded! Loading Whisper...")
        model = whisper.load_model("tiny")

        print("Transcribing...")
        result = model.transcribe(audio_path, fp16=False)

        print("Transcription complete!")
        return result["text"].strip()[:4000]

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Whisper failed. Try on mobile hotspot. Error: {str(e)}"
        )

    finally:
        if audio_path and os.path.exists(audio_path):
            os.remove(audio_path)
        for chunk in chunks:
            if os.path.exists(chunk):
                os.remove(chunk)
        print("Cleaned up!")


# ─────────────────────────────────────────
#  Ask LLaMA via Groq
# ─────────────────────────────────────────
async def ask_llama(system_prompt: str, user_message: str) -> str:
    GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
    if not GROQ_API_KEY:
        raise HTTPException(status_code=500, detail="GROQ_API_KEY not set. Add it to your .env file.")
    GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": "llama-3.1-8b-instant",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user",   "content": user_message}
        ],
        "max_tokens": 1500
    }

    async with httpx.AsyncClient(timeout=300.0) as client:
        response = await client.post(GROQ_URL, json=payload, headers=headers)
        data = response.json()

        print("GROQ RESPONSE:", data)

        if "error" in data:
            raise HTTPException(status_code=500, detail=f"Groq error: {data['error']}")

        return data["choices"][0]["message"]["content"]


# ─────────────────────────────────────────
#   Welcome
# ─────────────────────────────────────────
@app.get("/")
def read_root():
    return {
        "message": "Welcome to Video Summarizer API v3.0",
        "endpoints": {
            "summarize": "POST /summarize -> get basic + bullet + exam summary",
            "ask":       "POST /ask       -> ask a question about the video",
            "docs":      "GET  /docs      -> interactive API documentation"
        }
    }


# ─────────────────────────────────────────
#  Summarize a Video
#  Returns 3 types of summaries:
#  1. Basic summary (simple paragraph)
#  2. Bullet summary (key points)
#  3. Exam summary (structured study notes)
# ─────────────────────────────────────────
@app.post("/summarize", response_model=SummaryResponse)
async def summarize_video(request: VideoRequest):

    # Step 1: Get transcript
    if request.use_whisper:
        print("Using Whisper method...")
        transcript = transcribe_with_whisper(request.video_url)
        method = "Whisper (Audio Transcription)"
    else:
        print("Using YouTube Transcript API...")
        transcript = get_transcript_from_youtube(request.video_url)
        method = "YouTube Transcript API"

    response = SummaryResponse(
        video_url=request.video_url,
        transcript_preview=transcript[:300] + "...",
        method_used=method
    )

    # ─────────────────────────────────────
    # Summary Type 1: Basic Summary
    # Simple paragraph for quick understanding
    # ─────────────────────────────────────
    response.basic_summary = await ask_llama(
        system_prompt=f"""
            You are a helpful video summarizer.
            Rules:
            - ALWAYS respond in {request.language}
            - Write a clear simple paragraph (max 5 sentences)
            - Explain the main topic in simple words
            - Anyone should be able to understand it
            - Do NOT use technical jargon
            - Do NOT start with "Here is" or "This video"
            - Jump straight into the content
            - Only use what is in the transcript
        """,
        user_message=f"Write a simple summary of this transcript:\n\n{transcript}"
    )

    # ─────────────────────────────────────
    # Summary Type 2: Bullet Points
    # Quick key points at a glance
    # ─────────────────────────────────────
    response.bullet_summary = await ask_llama(
        system_prompt=f"""
            You are an expert at extracting key points.
            Rules:
            - ALWAYS respond in {request.language}
            - Write maximum 8 bullet points
            - Each bullet = one important point
            - Format: "- [point]"
            - Focus on:
                * Core concepts
                * Important facts
                * Key conclusions
            - Skip filler content
            - Do NOT start with intro phrases
            - Only use what is in the transcript
        """,
        user_message=f"Extract the key bullet points from this transcript:\n\n{transcript}"
    )

    # ─────────────────────────────────────
    # Summary Type 3: Exam Notes
    # Structured study notes for students
    # ─────────────────────────────────────
    response.exam_summary = await ask_llama(
        system_prompt=f""" You are an expert academic notes creator
    specializing in creating exam-ready study material.

    ALWAYS respond in {request.language}

    Create notes in this EXACT structure:

    📌 TOPIC: [Main subject in one line]

    📖 CONCEPTS TO KNOW:
    [List every important term with clear definition]
    → Term 1: Definition
    → Term 2: Definition

    🔢 KEY FACTS & NUMBERS:
    [Any specific data, stats, dates, figures mentioned]
    → Fact 1
    → Fact 2

    ⚙️ PROCESSES & HOW THINGS WORK:
    [Any step by step processes or mechanisms explained]
    → Step 1
    → Step 2

    ❓ LIKELY EXAM QUESTIONS:
    [3 questions a teacher might ask based on this content]
    1. 
    2.
    3.

    ⚡ ONE LINE RECAP:
    [Single sentence capturing the entire topic]

    STRICT RULES:
    - Only use information from the transcript
    - Be precise and factual
    - No opinions or filler
    - Every point must be exam relevant
""",
        user_message=f"Create exam notes from this transcript:\n\n{transcript}"
    )

    return response


# ─────────────────────────────────────────
#  Ask a Question About the Video
# ─────────────────────────────────────────
@app.post("/ask", response_model=AnswerResponse)
async def ask_about_video(request: QuestionRequest):

    if request.use_whisper:
        transcript = transcribe_with_whisper(request.video_url)
    else:
        transcript = get_transcript_from_youtube(request.video_url)

    answer = await ask_llama(
        system_prompt="""
            You are a helpful video assistant AI.
            Rules:
            - Answer questions based ONLY on the video transcript provided
            - If the answer is not in the transcript say "This was not covered in the video"
            - Keep answers clear and concise
            - Do not make up any information
        """,
        user_message=f"""
            Video Transcript:
            {transcript}

            User Question:
            {request.question}
        """
    )

    return AnswerResponse(
        video_url=request.video_url,
        question=request.question,
        answer=answer
    )