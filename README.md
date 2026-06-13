# VidLearn AI 🎓🎥

**VidLearn AI** is a state-of-the-art educational platform that transforms static course materials (PDFs) into engaging, narrated video lessons. Powered by OpenAI's GPT-4o, it automatically generates pedagogical scripts, professional narration, and context-aware imagery to create a multi-sensory learning experience.

---

## 🌟 Key Features

- **Automated Educational Transformation**: Converts complex academic text into structured, easy-to-understand video scripts using AI.
- **Narrated Lessons**: High-quality text-to-speech (gTTS) integration for professional vocal delivery.
- **Visual Intelligence**: Automatically fetches and generates relevant imagery based on the content of each lesson segment.
- **Avatar Overlay**: Features a virtual teacher avatar to make learning more personal and engaging.
- **Secure Authentication**: Robust user system with password hashing (Bcrypt) and session-based protection.
- **Modern UI/UX**: Premium glassmorphic interface designed with a focus on usability and aesthetics.

## 🛠️ Tech Stack

### Frontend
- **HTML5 & CSS3**: Custom vanilla CSS with a modern design system.
- **JavaScript (Vanilla)**: For dynamic UI interactions and progress tracking.

### Backend
- **Node.js & Express**: Handles user authentication, session management, and view serving.
- **Flask (Python)**: Powers the "Intelligence Engine" (AI processing, PDF extraction, video compositing).
- **SQLite**: Lightweight, reliable database for user storage.

### AI & Media
- **OpenAI GPT-4o-mini**: For pedagogical script generation.
- **MoviePy**: For programmatic video editing and compositing.
- **gTTS (Google Text-to-Speech)**: For audio narration.
- **Pollinations AI / Unsplash**: For dynamic image sourcing.

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- Node.js 18+
- FFmpeg installed on your system
- An OpenAI API Key

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/your-username/vidlearn-ai.git
   cd vidlearn-ai
   ```

2. **Setup the Backend Engine (Flask)**
   ```bash
   cd flask.api
   pip install -r requirements.txt
   # Set your OpenAI Key
   export OPENAI_API_KEY='your-key-here'
   python edu.py
   ```

3. **Setup the Web Dashboard (Node.js)**
   ```bash
   cd ../eduvid
   npm install
   node server.js
   ```

4. **Access the App**
   Open [http://localhost:3000](http://localhost:3000) in your browser.

---

## 📸 Demo Screenshots

*(Add screenshots here for placement)*
- **Landing Page**: Stunning invitation to the platform.
- **Dashboard**: Central hub for user activity.
- **Video Generator**: Real-time AI processing progress.

---

## 👨‍💻 Placement Readiness

This project demonstrates:
- **Full-Stack Integration**: Seamless communication between a Python AI engine and a Node.js frontend.
- **AI Implementation**: Practical application of LLMs for content transformation.
- **Security Best Practices**: Implementation of Bcrypt hashing and protected routes.
- **Modern UI Design**: Advanced CSS techniques including glassmorphism and responsive layouts.

---
Developed with ❤️ for the future of education.
"# AI-Driven-Educational-Video-Creator" 
