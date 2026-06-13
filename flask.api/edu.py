import os
import time
import threading
import requests
import numpy as np
import json
import uuid
import re
from io import BytesIO

from flask import Flask, request, jsonify
from flask_cors import CORS

import pdfplumber
from gtts import gTTS
from PIL import Image, ImageDraw, ImageFont

from moviepy.editor import (
    AudioFileClip,
    VideoClip,
    VideoFileClip,
    concatenate_videoclips
)

# ================================
# FFMPEG FIX
# ================================
import imageio_ffmpeg
import moviepy.config as mpconfig
mpconfig.change_settings({"FFMPEG_BINARY": imageio_ffmpeg.get_ffmpeg_exe()})

# ================================
# OPENAI AI
# ================================
from openai import OpenAI

OPENAI_KEY = os.getenv("OPENAI_API_KEY") or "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"
if not OPENAI_KEY:
    raise RuntimeError("OPENAI_API_KEY not set")

client = OpenAI(api_key=OPENAI_KEY)

# ================================
# PATHS
# ================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
AUDIO_DIR = os.path.join(BASE_DIR, "audio")
IMAGE_DIR = os.path.join(BASE_DIR, "images")
STATIC_DIR = os.path.join(BASE_DIR, "static")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
HISTORY_DIR = os.path.join(BASE_DIR, "history")
VIDEO_HISTORY_DIR = os.path.join(STATIC_DIR, "videos")
HISTORY_FILE = os.path.join(HISTORY_DIR, "history.json")

for d in [
    UPLOAD_FOLDER,
    AUDIO_DIR,
    IMAGE_DIR,
    STATIC_DIR,
    ASSETS_DIR,
    HISTORY_DIR,
    VIDEO_HISTORY_DIR,
]:
    os.makedirs(d, exist_ok=True)

# ================================
# VIDEO SETTINGS
# ================================
VIDEO_WIDTH = 1280
VIDEO_HEIGHT = 720
FPS = 24

AVATAR_VIDEO = os.path.join(ASSETS_DIR, "avatar.mp4")
AVATAR_SIZE = (260, 260)

# ================================
# FLASK
# ================================
app = Flask(__name__, static_folder=STATIC_DIR)
CORS(app)

progress_state = {
    "percent": 0,
    "eta": "Waiting...",
    "status": "idle",
    "error": "",
    "intelligence": ""
}

# ================================
# HISTORY
# ================================
def load_history():
    if not os.path.exists(HISTORY_FILE):
        return []
    with open(HISTORY_FILE, "r") as f:
        return json.load(f)

def save_history(history):
    with open(HISTORY_FILE, "w") as f:
        json.dump(history, f, indent=4)

@app.route("/history")
def history_api():
    return jsonify(load_history())

# ================================
# AVATAR CACHE
# ================================
_avatar_clip = None

def get_avatar_clip():
    global _avatar_clip
    if _avatar_clip is None:
        _avatar_clip = VideoFileClip(AVATAR_VIDEO, audio=False)
    return _avatar_clip

# ================================
# PDF TEXT EXTRACTION
# ================================
def extract_page_text(pdf_path, start, end):

    text = ""

    with pdfplumber.open(pdf_path) as pdf:
        for i in range(start - 1, min(end, len(pdf.pages))):
            page = pdf.pages[i]
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"

    print("EXTRACTED TEXT SAMPLE:\n", text[:500])

    return text.strip()

# ================================
# AI EXPLANATION
# ================================
def explain_text(text, update):

    update(30)

    progress_state["intelligence"] = "Generating teacher explanation..."

    clean_text = re.sub(r"\s+", " ", text)

    prompt = f"""
You are a world-class teacher who can explain complex ideas in a simple, engaging way.

Your mission is to TEACH the following content to a beginner student who has never seen this topic before.

Follow these teaching principles:
1. Teach for **deep understanding**, not memorization.
2. Use **very simple language** without losing correctness.
3. Break complicated ideas into **small logical steps**.
4. Use **relatable real-world examples**.
5. Make the explanation feel like a **friendly conversation with a great teacher**.

STRUCTURE THE EXPLANATION EXACTLY LIKE THIS:
1. **Hook (Why this matters)**: Start with a short and interesting hook explaining why this topic is useful.
2. **Build intuition first**: Explain the core idea in very simple terms so the student develops intuition.
3. **Step-by-step explanation**: Explain the concept clearly and logically. Avoid jargon.
4. **Powerful analogy or story**: Use a vivid analogy or story that helps the student visualize the concept.
5. **Key insight**: Highlight the most important idea.
6. **Quick recap**: End with a short memorable takeaway.

IMPORTANT OUTPUT RULES:
- Write ONLY spoken narration for an educational video.
- DO NOT include bullet points, headings, or stage directions.
- DO NOT simply repeat the source text. Synthesize and explain it.
- Flow naturally like a teacher speaking.

Content to transform:
{clean_text[:4000]}
"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=1500
        )
        script = response.choices[0].message.content.strip()

        print("\nAI RESPONSE:\n", script[:500])
        progress_state["intelligence"] = script
        update(35)
        return script

    except Exception as e:

        print("AI ERROR:", e)

        fallback = "Let's understand this topic step by step. " + clean_text[:500]

        progress_state["intelligence"] = fallback

        update(35)

        return fallback

# ================================
# IMAGE FETCH
# ================================
def fetch_image(sentence, index):

    topic_words = re.findall(r'\b\w+\b', sentence)
    query = "%20".join(topic_words[:3]) if topic_words else "education"

    # Using Pollinations AI for high-quality contextual imagery
    url = f"https://image.pollinations.ai/prompt/{query}%20cinematic%20educational%20style%201280x720?width=1280&height=720&nologo=true"

    try:
        print(f"🖼️ Fetching image for: {query}")
        res = requests.get(url, timeout=15)
        res.raise_for_status()
        img = Image.open(BytesIO(res.content)).convert("RGB")
    except Exception as e:
        print(f"⚠️ Image fetch failed for {query}: {e}. Using fallback.")
        # Fallback to a solid professional gradient-like color if AI image fails
        img = Image.new("RGB", (1280, 720), "#0f172a")
        draw = ImageDraw.Draw(img)
        draw.text((540, 340), "VidLearn AI", fill="#38bdf8")

    path = os.path.join(IMAGE_DIR, f"{index}.jpg")
    img.save(path)
    return path

# ================================
# AUDIO
# ================================
def generate_audio(sentences, update):

    audio_files = []

    for i, s in enumerate(sentences):

        path = os.path.join(AUDIO_DIR, f"{i}.mp3")

        gTTS(s).save(path)

        audio_files.append(path)

        update(35 + int((i + 1) / len(sentences) * 10))

    return audio_files

# ================================
# VIDEO FRAME
# ================================
def make_frame_factory(sentence, avatar_clip, bg_img):

    def make_frame(t):

        frame = bg_img.resize((VIDEO_WIDTH, VIDEO_HEIGHT)).copy()

        draw = ImageDraw.Draw(frame)

        try:
            font = ImageFont.truetype("arial.ttf", 40)
        except:
            font = ImageFont.load_default()

        wrapped = "\n".join(sentence[i:i+55] for i in range(0, len(sentence), 55))

        draw.text((40, VIDEO_HEIGHT - 220), wrapped, fill="white", font=font)

        av = avatar_clip.get_frame(min(t, avatar_clip.duration - 0.01))

        avatar = Image.fromarray(av).resize(AVATAR_SIZE)

        frame.paste(
            avatar,
            (VIDEO_WIDTH - AVATAR_SIZE[0] - 40,
             VIDEO_HEIGHT - AVATAR_SIZE[1] - 40)
        )

        return np.array(frame)

    return make_frame

def make_clip(sentence, audio_path, img_path):

    audio = AudioFileClip(audio_path)

    avatar = get_avatar_clip()

    bg = Image.open(img_path).convert("RGB")

    clip = VideoClip(
        make_frame_factory(sentence, avatar, bg),
        duration=audio.duration
    ).set_audio(audio)

    return clip

# ================================
# ROUTES
# ================================
@app.route("/")
def home():
    return jsonify({"status": "Vidlearn AI Running"})

@app.route("/progress")
def progress():
    return jsonify(progress_state)

# ================================
# PROCESS
# ================================
@app.route("/process", methods=["POST"])
def process():

    global progress_state

    progress_state = {
        "percent": 0,
        "eta": "Starting",
        "status": "running",
        "error": ""
    }

    start_time = time.time()

    def update(p):

        elapsed = time.time() - start_time

        if p > 0:
            total = elapsed * (100 / p)
            progress_state["eta"] = f"{int(total - elapsed)} sec"

        progress_state["percent"] = p

    try:

        pdf = request.files["pdf"]

        start_page = int(request.form["start_page"])
        end_page = int(request.form["end_page"])

        pdf_path = os.path.join(UPLOAD_FOLDER, pdf.filename)

        pdf.save(pdf_path)

        update(10)

        text = extract_page_text(pdf_path, start_page, end_page)

        update(25)

        explained = explain_text(text, update)

        sentences = re.split(r'(?<=[.!?]) +', explained)

        sentences = [s.strip() for s in sentences if len(s) > 20][:15]

        audio_files = generate_audio(sentences, update)

        clips = []

        for i, s in enumerate(sentences):

            img = fetch_image(s, i)

            clips.append(make_clip(s, audio_files[i], img))

            update(45 + int((i + 1) / len(sentences) * 40))

        threading.Thread(
            target=encode_video,
            args=(clips, explained),
            daemon=True
        ).start()

        return jsonify({"status": "encoding"})

    except Exception as e:

        progress_state["status"] = "failed"
        progress_state["error"] = str(e)

        return jsonify({"error": str(e)})

# ================================
# ENCODE VIDEO
# ================================
def encode_video(clips, script):

    global progress_state

    try:

        progress_state["status"] = "encoding"

        video_id = str(uuid.uuid4())

        out = os.path.join(VIDEO_HISTORY_DIR, f"{video_id}.mp4")

        final = concatenate_videoclips(clips, method="compose")

        final.write_videofile(
            out,
            fps=FPS,
            codec="libx264",
            audio_codec="aac"
        )

        final.close()

        progress_state["percent"] = 100
        progress_state["status"] = "done"
        progress_state["eta"] = "Completed"

        history = load_history()

        history.append({
            "file": f"static/videos/{video_id}.mp4",
            "time": time.ctime(),
            "script": script
        })

        save_history(history)

    except Exception as e:

        progress_state["status"] = "failed"
        progress_state["error"] = str(e)

# ================================
# RUN
# ================================
if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000, use_reloader=False)