# KathaChitra 📖✨

**AI-Powered Cultural Storytelling Platform**

Transform imagination into culturally grounded stories, images, and narrated videos using modular open AI systems.

---

## 🌟 Overview

KathaChitra is a **stateless, privacy-first** web application that generates culturally authentic stories from diverse traditions worldwide. Users select a culture, language, and theme to create unique narratives complete with AI-generated illustrations and optional video narration.

### Key Features

- 🌍 **20+ Cultural Traditions** - Bengali, Japanese, Norse, African, Greek, and more
- 🗣️ **14+ Languages** - Stories generated in English, Hindi, Bengali, Tamil, and other languages
- 📖 **Authentic Stories** - AI-crafted narratives respecting cultural elements
- 🎨 **AI Illustrations** - Culturally styled images via Pollinations.ai
- 🎬 **Video Narration** - Narrated videos with Edge TTS and optional captions
- 🔒 **Privacy First** - No database, no tracking, all content is ephemeral

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        FRONTEND                                  │
│                   (HTML / CSS / JavaScript)                      │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐                │
│  │   Culture   │ │  Language   │ │   Theme     │                │
│  │  Selector   │ │  Selector   │ │  Selector   │                │
│  └─────────────┘ └─────────────┘ └─────────────┘                │
│                          │                                       │
│                     HTTP/JSON                                    │
└──────────────────────────┼───────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                    BACKEND (FastAPI - Port 8000)                 │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │                      API Endpoints                          │ │
│  │     /health     /generate     /generate-video               │ │
│  └────────────────────────────────────────────────────────────┘ │
│                                                                  │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌────────────┐ │
│  │    Groq    │ │   Image     │ │   Audio     │ │   Video    │ │
│  │  Service   │ │  Service    │ │  Service    │ │  Service   │ │
│  │(Llama 3.3) │ │(Pollinations)│ │ (Edge TTS) │ │  (FFmpeg)  │ │
│  └─────────────┘ └─────────────┘ └─────────────┘ └────────────┘ │
│         │              │               │               │         │
└─────────┼──────────────┼───────────────┼───────────────┼─────────┘
          │              │               │               │
          ▼              ▼               ▼               ▼
    ┌──────────┐  ┌────────────┐  ┌───────────┐  ┌────────────┐
    │Groq API  │  │Pollinations│  │ Microsoft │  │   FFmpeg   │
    │(Cloud)   │  │.ai (Cloud) │  │ Edge TTS  │  │  (Local)   │
    └──────────┘  └────────────┘  └───────────┘  └────────────┘
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- FFmpeg installed on system
- Groq API Key (free at [console.groq.com](https://console.groq.com))
- Pollinations API Key (optional, for faster image generation)

### Installation

1. **Navigate to the project**
   ```bash
   cd /path/to/KathaChitra
   ```

2. **Set up the backend**
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Configure environment**
   Create a `.env` file in the project root:
   ```bash
   # .env file in KathaChitra/ directory
   GROQ_API_KEY=your_groq_api_key_here
   POLLINATIONS_API_KEY=your_pollinations_key_here  # Optional
   ```

4. **Run the backend**
   ```bash
   cd backend
   source venv/bin/activate
   python main.py
   # Backend runs on http://localhost:8000
   ```

5. **Access the frontend**
   
   **Option A: Direct file access**
   ```
   Open frontend/index.html in your browser
   ```
   
   **Option B: Local server**
   ```bash
   cd frontend
   python -m http.server 3000
   # Open http://localhost:3000 in your browser
   ```

---

## 📁 Project Structure

```
KathaChitra/
├── .env                      # Environment variables (API keys)
├── KathaChitra_Documentation.ipynb  # Project documentation notebook
├── backend/
│   ├── main.py               # FastAPI application & endpoints
│   ├── config.py             # Configuration management
│   ├── requirements.txt      # Python dependencies
│   ├── services/
│   │   ├── groq_service.py   # Text generation (Groq/Llama 3.3)
│   │   ├── image_service.py  # Image generation (Pollinations.ai)
│   │   ├── audio_service.py  # TTS narration (Edge TTS)
│   │   └── video_service.py  # Video composition (FFmpeg)
│   └── utils/
│       └── file_handler.py   # Temporary file management
├── frontend/
│   ├── index.html            # Main page
│   ├── styles.css            # Cultural design system
│   └── app.js                # UI logic & API calls
└── docs/
    └── README.md             # This documentation
```

---

## 🔌 API Reference

### Health Check
```
GET /health
```
Returns service status and supported cultures/languages.

**Response:**
```json
{
  "status": "healthy",
  "version": "2.1.0",
  "groq_configured": true,
  "pollinations_configured": true,
  "supported_cultures": ["Bengali", "Hindi", "Tamil", ...],
  "supported_languages": ["English", "Hindi", "Bengali", ...],
  "story_themes": ["myth", "folklore", "legend", ...]
}
```

### Generate Story with Images
```
POST /generate
Content-Type: application/json

{
    "culture": "Bengali",
    "language": "English",
    "theme": "folklore",
    "generate_textual": true,
    "generate_video": true
}
```

**Response:**
```json
{
  "title": "The Tale of the River Spirit",
  "culture": "Bengali",
  "language": "English",
  "story_text": "Long ago in a village by the Ganges...",
  "moral": "Kindness flows like the eternal river.",
  "story_image": "<base64 encoded PNG>",
  "video_image": "<base64 encoded PNG>"
}
```

### Generate Video
```
POST /generate-video
Content-Type: application/json

{
    "title": "Story Title",
    "culture": "Bengali",
    "language": "English",
    "story_text": "The complete story text...",
    "video_image": "<base64 image>",
    "enable_captions": true,
    "voice_style": "storyteller"
}
```
**Returns:** MP4 video stream

---

## 🤖 AI Pipeline Details

### Text Generation: Groq API (Llama 3.3 70B)
- **Free tier** with generous limits
- **Ultra-fast** inference (~3-4 seconds per story)
- Excellent for **structured JSON output**
- Strong multilingual and creative writing capabilities

### Image Generation: Pollinations.ai
- **Free API** with optional API key for priority
- High-quality image generation
- Responds well to cultural style prompts
- No local GPU required

### Audio Generation: Edge TTS (Microsoft Neural Voices)
- **Completely free** with no API keys
- **14+ languages** including 7 Indian languages
- Natural-sounding neural voices
- Voice style options: friendly, professional, storyteller, gentle, energetic

### Video Composition: FFmpeg
- Professional video encoding
- Subtitle overlay support (SRT format)
- Ken Burns zoom effect
- MP4 output with AAC audio

---

## 🎨 Supported Configurations

### Cultures (20+)
Bengali, Hindi, Tamil, Japanese, Chinese, Korean, African, Norse, Greek, Egyptian, Celtic, Native American, Mayan, Persian, Arabic, Russian, Irish, Scottish, Vietnamese, Thai

### Languages (14)
- **Indian:** English, Hindi, Bengali, Tamil, Telugu, Kannada, Punjabi
- **European:** Spanish, French, German, Italian, Portuguese, Dutch, Russian

### Story Themes (10)
Myth, Folklore, Legend, Moral Tale, Creation Story, Hero Journey, Love Story, Wisdom Tale, Trickster Tale, Nature Spirit

### Voice Styles (5)
- **Friendly** - Warm, approachable
- **Professional** - Clear, authoritative
- **Storyteller** - Natural narration pace (default)
- **Gentle** - Calm, soothing
- **Energetic** - Dynamic, excited

---

## 🔒 Privacy & Stateless Design

KathaChitra is designed with privacy as a core principle:

| Aspect | Design Choice |
|--------|---------------|
| **User Data** | No accounts, no tracking |
| **Storage** | No database, no persistence |
| **Files** | Temporary, auto-deleted after 5 minutes |
| **Sessions** | None - each request is isolated |
| **Logs** | No content logging |

All generated content exists only during the request lifecycle and is automatically cleaned up.

---

## 🛠️ Troubleshooting

### Backend won't start
- Ensure Python 3.9+ is installed
- Check dependencies: `pip install -r requirements.txt`
- Verify `.env` file exists in project root with API keys

### Story generation fails ("Story service not configured")
- Check `GROQ_API_KEY` is set in `.env` file
- Verify API key at [console.groq.com](https://console.groq.com)
- Restart the backend server after adding keys

### Images not generating
- Pollinations.ai works without API key but may be slower
- First request may take 15-20 seconds

### Video generation fails
- Ensure FFmpeg is installed: `ffmpeg -version`
- Install with: `sudo apt install ffmpeg` (Linux) or `brew install ffmpeg` (Mac)
- Check console logs for specific errors

### Download saves with wrong filename
- Use the "Download Video" button (not right-click save)
- If issue persists, right-click video and select "Save video as..."

---

## 📜 License

This project is for educational purposes. Cultural content is AI-generated and should be verified against authentic sources.

---

## 🙏 Acknowledgments

- **Groq** for ultra-fast LLM inference
- **Pollinations.ai** for free image generation
- **Microsoft Edge TTS** for multilingual neural voices
- **FFmpeg** for video composition
- Cultural traditions worldwide that inspire this project

---

<p align="center">
  <strong>KathaChitra</strong> - Where Technology Meets Cultural Heritage
  <br>
  <em>📖 Every culture has a story. Let's tell them. 🌍</em>
</p>
