# Voice Translator Pro

**Voice Translator Pro** is a complete, production-ready, dark-themed desktop translation suite. Built in Python 3.12+ using **CustomTkinter** and powered by offline/online machine learning engines, it facilitates seamless text typing and voice translation between **English and Hindi** with offline-supported **Auto Detect** script routing.

## Key Features
- **MVC Architecture**: Fully modular design with clean separation of concerns.
- **Multimodal Inputs**: Supports traditional typing and real-time microphone recording.
- **Single-Load Speech-to-Text**: Loads the OpenAI Whisper model once in a background worker thread on startup.
- **Auto-Routing Script Detection**: Detects Devanagari Unicode characters (Hindi script) offline to automatically toggle translation targets when "Auto Detect" is chosen.
- **Rich Audio Playback**: Performs asynchronous voice synthesis via Microsoft Edge TTS and clear playback using `pygame.mixer` (with safe file lock releases on Windows).
- **Modern Dark UI**: Features rounded cards, high-contrast typography, character limits, a responsive layout, status bar prompts, and animations.
- **Translation History**: Automatically caches translations with unique record IDs, search indexing, single card deletion, and full history purges.

---

## Technical Stack
- **Python**: 3.12+
- **GUI Layout**: CustomTkinter
- **Speech-to-Text**: OpenAI Whisper (Default: `base` model)
- **Text Translation**: deep-translator (Google Translate engine with retry-once mechanism)
- **Text-to-Speech**: edge-tts
- **Audio Output**: pygame.mixer
- **Recording**: sounddevice, soundfile, numpy
- **Runtime**: asyncio, threading

---

## Project Structure
```text
VoiceTranslator/
├── app.py           # Application Bootstrap (sets logs, directories, exit protocols)
├── config.py        # Project Configuration (colors, layouts, language models, paths)
├── gui.py           # View Layer (CustomTkinter widgets & window setup)
├── controller.py    # Controller Layer (handles event callbacks, starts worker threads)
├── translator.py    # Translation Model (Google Translator, offline checks, retries)
├── speech.py        # Voice Input Model (microphone capture & Whisper transcriber)
├── voice.py         # Voice Output Model (edge-tts communicate & pygame play manager)
├── history.py       # Cache Model (saves/queries JSON translation entries)
├── utils.py         # Utility Scripts (clipboard, DNS verification, Devanagari detection)
├── requirements.txt # Python dependency file
├── README.md        # Documentation
│
├── assets/          # Directory for branding icons, images, etc.
├── history/         # JSON translation history persistence directory
├── temp/            # Temp audio recording (.wav) and speech playback (.mp3) directory
└── logs/            # Runtime diagnostic log files
```

---

## Installation & Setup

### 1. Prerequisites (FFmpeg System Dependency)
The OpenAI Whisper engine and audio playback libraries require **FFmpeg** to encode/decode audio. Make sure it is installed and added to your system's `PATH`.

#### Windows
```powershell
# Using Winget (recommended)
winget install Gyan.FFmpeg

# Manual installation:
# 1. Download the release build from https://www.gyan.dev/ffmpeg/builds/
# 2. Extract the ZIP to a permanent folder (e.g. C:\ffmpeg)
# 3. Add the "bin" folder (e.g. C:\ffmpeg\bin) to your System Environment variables PATH.
```

#### macOS
```bash
brew install ffmpeg
```

#### Linux (Debian/Ubuntu)
```bash
sudo apt update
sudo apt install ffmpeg
```

---

### 2. Environment Configuration
Navigate to the root directory, create a virtual environment, and install dependencies.

```bash
# Clone or navigate to the workspace
cd VoiceTranslator

# Create and activate virtual environment
python -m venv venv
# On Windows:
.\venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install requirements
pip install -r requirements.txt
```

---

## How to Run

After completing the installation steps, launch the application via:

```bash
python app.py
```

On initial startup, Whisper will download the default `base` model files (~140MB). The progress bar and status bar will reflect this state ("Loading speech recognition engine..."). Subsequent launches will utilize the cached model files and open instantly.

---

## How to Build Executable (EXE)

To bundle the application into a single standalone executable using `pyinstaller`, execute:

```bash
# Install PyInstaller
pip install pyinstaller

# Package the application
pyinstaller --onefile --windowed --name "VoiceTranslatorPro" app.py
```

*Note: Since OpenAI Whisper relies on PyTorch (`torch`), the resulting standalone executable will compile successfully but will be quite large (~2-3GB) as it packages PyTorch dependencies.*

---

## Future Improvements
- **Offline Translation Model**: Integrate Hugging Face translation pipelines (e.g., MarianMT) to enable complete offline translation support.
- **Language Expansion**: Support more languages beyond English & Hindi (Spanish, French, Japanese, etc.).
- **Voice Customization**: Allow users to adjust voice speed, pitch, and choose between different TTS voices in a Settings menu.
- **Hotkeys**: Implement system-wide microphone hotkeys to record voice input.

---

## License
Distributed under the MIT License. See `LICENSE` for more information (if applicable).
