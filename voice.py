"""
Voice module for Voice Translator Pro.
Manages TTS generation via edge-tts (async) and audio playback via pygame.mixer,
ensuring thread safety and Windows file handle release before deletion.
"""

import os
import asyncio
import logging
import threading
import pygame
from typing import Callable, Optional
import edge_tts
import config
import utils

logger = logging.getLogger(__name__)

class VoiceManager:
    """
    Service class responsible for generating voice from text and playing it.
    Uses edge-tts to generate files, pygame to play them, and handles locking.
    """
    
    def __init__(self) -> None:
        self.stop_playback_event = threading.Event()
        self.is_playing: bool = False
        self.playback_thread: Optional[threading.Thread] = None

        # Attempt to pre-initialize pygame mixer
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            logger.info("Pygame mixer initialized successfully.")
        except Exception as e:
            logger.error(f"Could not pre-initialize pygame mixer: {e}")

    def generate_and_play(self, text: str, language: str, callback: Callable[[bool, Optional[str]], None]) -> None:
        """
        Generates TTS audio and plays it in a non-blocking background thread.
        
        Args:
            text: Text content to read.
            language: Target language of the text ("English" or "Hindi").
            callback: Invoked with (success_status, error_message) when done.
        """
        if not text.strip():
            callback(False, "No text provided for voice generation.")
            return

        self.stop_playback_event.clear()
        self.is_playing = True

        def _tts_play_task() -> None:
            temp_file = str(config.AUDIO_TEMP_PLAYBACK)
            try:
                # 1. Stop any currently active playback
                self.stop_playback()

                # 2. Check network connectivity (needed for edge-tts)
                if not utils.is_internet_available():
                    raise ConnectionError("No internet connection available. TTS requires internet.")

                # 3. Resolve voice profile
                voice_name = config.TTS_VOICES.get(language)
                if not voice_name:
                    logger.warning(f"Voice for language '{language}' not configured. Defaulting to English.")
                    voice_name = config.TTS_VOICES[config.LANG_EN]

                # 4. Remove previous temp files safely
                if os.path.exists(temp_file):
                    try:
                        os.remove(temp_file)
                    except Exception as err:
                        logger.warning(f"Could not remove old temp playback file: {err}")

                # 5. Run edge-tts asynchronously in this worker thread
                logger.info(f"Requesting edge-tts for '{text[:30]}...' using voice {voice_name}")
                communicate = edge_tts.Communicate(text, voice_name)
                
                # Since we are in a background thread, running asyncio here is safe
                asyncio.run(communicate.save(temp_file))

                # 6. Verify success of file creation
                if not os.path.exists(temp_file) or os.path.getsize(temp_file) == 0:
                    raise FileNotFoundError("TTS file generation failed or returned empty.")

                # 7. Check if user cancelled while generating
                if self.stop_playback_event.is_set():
                    logger.info("Playback cancelled during audio generation.")
                    self._cleanup_temp_file(temp_file)
                    callback(True, None)
                    return

                # 8. Playback using pygame
                logger.info("Initializing mixer and loading audio...")
                if not pygame.mixer.get_init():
                    pygame.mixer.init()

                pygame.mixer.music.load(temp_file)
                pygame.mixer.music.play()

                # 9. Wait for playback completion or cancellation
                while pygame.mixer.music.get_busy() and not self.stop_playback_event.is_set():
                    pygame.time.Clock().tick(20)  # Check 20 times per second

                # 10. Stop and unload
                self.stop_playback()

                # 11. Cleanup temp file
                self._cleanup_temp_file(temp_file)
                
                logger.info("TTS playback sequence completed.")
                callback(True, None)

            except Exception as e:
                logger.error(f"TTS generation or playback error: {e}")
                self.stop_playback()
                self._cleanup_temp_file(temp_file)
                callback(False, str(e))
            finally:
                self.is_playing = False

        self.playback_thread = threading.Thread(target=_tts_play_task, name="VoicePlayer", daemon=True)
        self.playback_thread.start()

    def stop_playback(self) -> None:
        """
        Interrupts any active playback and unloads the loaded audio file 
        to release the Windows system lock.
        """
        logger.info("Triggering stop playback...")
        self.stop_playback_event.set()
        try:
            if pygame.mixer.get_init():
                pygame.mixer.music.stop()
                # CRITICAL: unload() releases the file lock on Windows, allowing deletion
                pygame.mixer.music.unload()
        except Exception as e:
            logger.warning(f"Error while stopping/unloading pygame audio: {e}")
        self.is_playing = False

    def _cleanup_temp_file(self, filepath: str) -> None:
        """
        Safely attempts to remove the temporary MP3 file.
        """
        if os.path.exists(filepath):
            try:
                os.remove(filepath)
                logger.info(f"Temporary playback file deleted: {filepath}")
            except Exception as e:
                logger.warning(f"Failed to delete temp file {filepath}: {e}")
