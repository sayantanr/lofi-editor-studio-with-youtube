# 📼 Lofi Editor
> **The Ultimate Ambience Generator.**  
> Transform any video or audio into a chill, study-ready lofi track with over 100+ granular controls.

![Lofi Editor Banner](https://img.shields.io/badge/Status-Premium-purple?style=for-the-badge) ![Python](https://img.shields.io/badge/Built%20With-Django-green?style=for-the-badge) ![Style](https://img.shields.io/badge/Style-Tailwind-blue?style=for-the-badge)

## ✨ Features

Turn a sterile recording into a warm, nostalgic memory.

### 🎚️ The Mega-Mixer (100+ Controls)
- **10-Band Graphic EQ**: Surgical control from 30Hz sub-bass to 16kHz air.
- **Atmosphere Synthesis**: Layer **Rain (Pink Noise)**, **Thunder (Brown Noise)**, and **Tape Hiss (White Noise)**.
- **Tape Deck**: Independent controls for **Wow** & **Flutter** rates and depths. simluating worn-out cassette mechanics.
- **Pitch & Speed**: "Chopped and Screwed" style slowdowns that affect pitch naturally (`asetrate` resampling).

### 🚀 Zero-Latency Workflow
- **Instant Preview**: Compare Original vs. Processed audio in real-time.
- **One-Click Presets**:
    - `📚 Study Mode` (Muffled high-end, steady rain)
    - `🌙 3 AM` (Deeply slowed, heavy reverb)
    - `📼 Broken Tape` (High flutter, unstable pitch)
    - `🌆 Vaporwave` (Slowed significantly, spacey)

---

## 🛠️ Installation

### Prerequisites
1.  **Python 3.10+**
2.  **FFmpeg** (Must be installed and added to System PATH, or at `C:\ffmpeg`)

### Quick Start

```bash
# 1. Clone the repository
git clone https://github.com/sayantanr/lofi-editor.git
cd lofi-editor

# 2. Install Dependencies
pip install django ffmpeg-python whitenoise

# 3. Initialize Database
python manage.py makemigrations
python manage.py migrate

# 4. Start the Engine
python manage.py runserver
```

Visit **`http://127.0.0.1:8000`** to start creating.

---

## 🎨 Under the Hood

Built with a focus on aesthetic and performance.
- **Backend**: Django 5.x handles the request lifecycle.
- **Audio Engine**: A custom Python service layer wrapping `ffmpeg` to construct complex, dynamic filter graphs based on user keyframes.
- **Frontend**: Tailwind CSS with a "Glassmorphism" dark mode design, completely responsive from desktop to mobile.

---

## 🧪 Verification

Included is a test script to verify your local FFmpeg processing capabilities.

```bash
python verify_lofi.py
```

---

*Crafted with 💜 for the spinning cosmos.*
