"""
Main Entry point for Voice Translator Pro.
Sets up the runtime environment, initializes logging, instantiates MVC components,
binds exit hooks for clean shutdowns, and starts the event loop.
"""

import sys
import os
import logging
from pathlib import Path
import config

def initialize_directories() -> None:
    """Creates the application's workspace directories if they do not exist."""
    directories = [
        config.ASSETS_DIR,
        config.HISTORY_DIR,
        config.TEMP_DIR,
        config.LOGS_DIR
    ]
    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)

def setup_logging() -> None:
    """Configures application-wide logging to output to both console and log file."""
    # Ensure folder is created before logging starts
    config.LOGS_DIR.mkdir(parents=True, exist_ok=True)
    
    # Configure handlers
    file_handler = logging.FileHandler(config.LOG_FILE, encoding='utf-8')
    console_handler = logging.StreamHandler(sys.stdout)
    
    # Format log output
    log_format = logging.Formatter(
        fmt="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    file_handler.setFormatter(log_format)
    console_handler.setFormatter(log_format)
    
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)

def main() -> None:
    """Instantiates and launches the desktop application."""
    # 1. Initialize environment
    initialize_directories()
    setup_logging()
    
    logger = logging.getLogger("AppBootstrap")
    logger.info("========================================")
    logger.info("Starting Voice Translator Pro Application")
    logger.info(f"Python Version: {sys.version}")
    logger.info(f"Runtime Path: {Path(__file__).resolve().parent}")
    logger.info("========================================")
    
    try:
        # Import core modules
        from gui import VoiceTranslatorGUI
        from translator import TranslatorService
        from speech import SpeechManager
        from voice import VoiceManager
        from history import HistoryManager
        from controller import VoiceTranslatorController
        
        # 2. Instantiate MVC Components
        gui = VoiceTranslatorGUI()
        translator = TranslatorService()
        speech = SpeechManager()
        voice = VoiceManager()
        history = HistoryManager()
        
        # Controller binds everything
        controller = VoiceTranslatorController(
            gui=gui,
            translator=translator,
            speech=speech,
            voice=voice,
            history=history
        )
        
        # 3. Clean exit protocols
        def on_app_exit() -> None:
            logger.info("Received close signal. Shutting down engines cleanly...")
            try:
                # Cancel running processes and release files
                voice.stop_playback()
                speech.stop_recording()
                
                # Safe removal of any residual temporary files
                temp_wav = config.AUDIO_TEMP_RECORDING
                temp_mp3 = config.AUDIO_TEMP_PLAYBACK
                
                if temp_wav.exists():
                    os.remove(temp_wav)
                if temp_mp3.exists():
                    os.remove(temp_mp3)
                    
            except Exception as e:
                logger.warning(f"Error encountered during temporary files cleanup: {e}")
            finally:
                logger.info("Shutdown sequence finalized. Goodbye!")
                gui.destroy()
                sys.exit(0)

        # Hook standard close button event
        gui.protocol("WM_DELETE_WINDOW", on_app_exit)
        
        # 4. Start Event Loop
        gui.mainloop()
        
    except Exception as e:
        logger.critical(f"Critical exception occurred during startup sequence: {e}", exc_info=True)
        sys.exit(1)

if __name__ == "__main__":
    main()
