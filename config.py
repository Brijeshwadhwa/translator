"""
Configuration module for Voice Translator Pro.
Contains all settings, path definitions, colors, fonts, and constants.
"""

import sys
from pathlib import Path

# ==============================================================================
# PATH CONFIGURATIONS
# ==============================================================================
# Resolve base directory for PyInstaller compatibility
if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
    BASE_DIR = Path(sys._MEIPASS)
else:
    BASE_DIR = Path(__file__).resolve().parent

# User writeable directories (should exist in the runtime directory, not MEIPASS)
RUNTIME_DIR = Path(__file__).resolve().parent
ASSETS_DIR = RUNTIME_DIR / "assets"
HISTORY_DIR = RUNTIME_DIR / "history"
TEMP_DIR = RUNTIME_DIR / "temp"
LOGS_DIR = RUNTIME_DIR / "logs"

HISTORY_FILE = HISTORY_DIR / "history.json"
LOG_FILE = LOGS_DIR / "app.log"

# ==============================================================================
# GUI CONFIGURATIONS
# ==============================================================================
WINDOW_TITLE = "Voice Translator Pro"
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 700

# Theme Settings
APPEARANCE_MODE = "dark"  # "dark", "light", "system"
COLOR_THEME = "blue"      # "blue", "green", "dark-blue"

# Custom Premium Palette (Hex Codes)
COLOR_BG_DARK = "#121212"
COLOR_BG_CARD = "#1A1A1A"
COLOR_BG_CARD_HOVER = "#242424"
COLOR_TEXT_PRIMARY = "#FFFFFF"
COLOR_TEXT_SECONDARY = "#A0A0A0"
COLOR_ACCENT = "#6366F1"        # Indigo-accented
COLOR_ACCENT_HOVER = "#4F46E5"
COLOR_SUCCESS = "#10B981"       # Teal/Green
COLOR_DANGER = "#EF4444"        # Red
COLOR_BORDER = "#2A2A2A"

# Fonts
FONT_FAMILY = "Segoe UI"
FONT_TITLE = (FONT_FAMILY, 20, "bold")
FONT_HEADER = (FONT_FAMILY, 14, "bold")
FONT_BODY = (FONT_FAMILY, 12, "normal")
FONT_BUTTON = (FONT_FAMILY, 12, "bold")
FONT_STATUS = (FONT_FAMILY, 10, "italic")
FONT_CODE = ("Consolas", 11, "normal")

# ==============================================================================
# AUDIO & RECORDING CONFIGURATIONS
# ==============================================================================
AUDIO_SAMPLE_RATE = 16000  # Whisper demands 16000Hz sampling rate
AUDIO_CHANNELS = 1         # Mono
AUDIO_TEMP_RECORDING = TEMP_DIR / "input_record.wav"
AUDIO_TEMP_PLAYBACK = TEMP_DIR / "output_speech.mp3"

# ==============================================================================
# LANGUAGE CONFIGURATIONS
# ==============================================================================
# Human-readable languages
LANG_AUTO = "Auto Detect"
LANG_EN = "English"
LANG_HI = "Hindi"

LANGUAGES = [LANG_AUTO, LANG_EN, LANG_HI]

# deep-translator translation codes
TRANSLATOR_CODES = {
    LANG_AUTO: "auto",
    LANG_EN: "en",
    LANG_HI: "hi"
}

# edge-tts voice codes
TTS_VOICES = {
    LANG_EN: "en-US-AvaNeural",      # Standard professional US voice
    LANG_HI: "hi-IN-SwaraNeural"     # Standard professional Hindi voice
}

# ==============================================================================
# WHISPER CONFIGURATIONS
# ==============================================================================
# Model sizes: "tiny", "base", "small", "medium", "large"
# "base" offers a great balance of speed (~140MB) and transcription quality
WHISPER_MODEL_NAME = "base"
# Device will be determined dynamically: cuda, mps, cpu
