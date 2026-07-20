"""
Speech module for Voice Translator Pro.
Handles microphone recording using sounddevice, saving to WAV,
and speech-to-text transcription using OpenAI Whisper in background threads.
"""

import os
import logging
import threading
from typing import Callable, Any, Optional
import numpy as np
import sounddevice as sd
import soundfile as sf
import whisper
import config

logger = logging.getLogger(__name__)

class SpeechManager:
    """
    Manages audio capture and Whisper transcription services.
    Ensures model loads only once and runs transcription asynchronously.
    """
    
    def __init__(self) -> None:
        self.model: Optional[whisper.Whisper] = None
        self.is_loading: bool = False
        self.is_recording: bool = False
        self.audio_data: list = []
        self.stop_event = threading.Event()
        self.record_thread: Optional[threading.Thread] = None

    def load_model(self, callback: Optional[Callable[[bool, Optional[str]], None]] = None) -> None:
        """
        Loads the Whisper model into memory asynchronously.
        
        Args:
            callback: Called with (success_status, error_message_or_none) when finished.
        """
        if self.model is not None:
            if callback:
                callback(True, None)
            return

        if self.is_loading:
            return

        self.is_loading = True

        def _load_task() -> None:
            try:
                logger.info(f"Initializing Whisper model: {config.WHISPER_MODEL_NAME}...")
                # whisper.load_model automatically detects system capabilities (CUDA, CPU, MPS)
                loaded_model = whisper.load_model(config.WHISPER_MODEL_NAME)
                self.model = loaded_model
                self.is_loading = False
                logger.info("Whisper model successfully loaded.")
                if callback:
                    callback(True, None)
            except Exception as e:
                self.is_loading = False
                logger.critical(f"Failed to load Whisper model: {e}")
                if callback:
                    callback(False, str(e))

        thread = threading.Thread(target=_load_task, name="WhisperLoader", daemon=True)
        thread.start()

    def start_recording(self, callback: Callable[[bool, Optional[str]], None]) -> None:
        """
        Starts microphone recording in a background thread.
        
        Args:
            callback: Called with (success_status, error_message) when recording starts or fails.
        """
        if self.is_recording:
            callback(False, "Recording is already active.")
            return

        self.audio_data = []
        self.stop_event.clear()
        self.is_recording = True

        def _record_task() -> None:
            try:
                # Check for available input device
                devices = sd.query_devices(None, 'input')
                logger.info(f"Microphone device detected: {devices.get('name')}")
            except Exception as e:
                self.is_recording = False
                logger.error(f"Microphone device check failed: {e}")
                callback(False, "No microphone input device found. Please connect one.")
                return

            def _audio_callback(indata: np.ndarray, frames: int, time_info: Any, status: Any) -> None:
                if status:
                    logger.warning(f"sounddevice status: {status}")
                if self.is_recording:
                    self.audio_data.append(indata.copy())

            try:
                sample_rate = config.AUDIO_SAMPLE_RATE
                channels = config.AUDIO_CHANNELS
                
                with sd.InputStream(samplerate=sample_rate, channels=channels, callback=_audio_callback):
                    # Notify GUI that recording has successfully started
                    callback(True, None)
                    while not self.stop_event.is_set():
                        self.stop_event.wait(0.05)
                        
                # Once stopped, compile and save recording file
                if self.audio_data:
                    recorded_audio = np.concatenate(self.audio_data, axis=0)
                    config.AUDIO_TEMP_RECORDING.parent.mkdir(parents=True, exist_ok=True)
                    sf.write(config.AUDIO_TEMP_RECORDING, recorded_audio, sample_rate)
                    logger.info(f"Audio recorded successfully. Saved to {config.AUDIO_TEMP_RECORDING}")
                else:
                    raise ValueError("No audio frames were captured.")
                    
            except Exception as e:
                self.is_recording = False
                logger.error(f"Audio recording failed: {e}")
                # We don't callback here since we already called it back on start.
                # Instead, errors in recording loop are logged.

        self.record_thread = threading.Thread(target=_record_task, name="Recorder", daemon=True)
        self.record_thread.start()

    def stop_recording(self) -> None:
        """
        Signals the recording thread to stop and saves file.
        """
        if not self.is_recording:
            return
        
        logger.info("Stopping microphone recording...")
        self.stop_event.set()
        if self.record_thread:
            self.record_thread.join(timeout=3.0)
        self.is_recording = False

    def transcribe(self, language: str, callback: Callable[[bool, str], None]) -> None:
        """
        Transcribes the temporary WAV recording file using the loaded Whisper model.
        
        Args:
            language: User selection ("Auto Detect", "English", "Hindi")
            callback: Called with (success_status, text_result_or_error_message)
        """
        if self.model is None:
            callback(False, "Whisper model not initialized yet.")
            return

        if not config.AUDIO_TEMP_RECORDING.exists():
            callback(False, "No recording file found to transcribe.")
            return

        def _transcribe_task() -> None:
            try:
                audio_path = str(config.AUDIO_TEMP_RECORDING)
                logger.info(f"Transcribing audio file {audio_path} (Lang Hint: {language})...")
                
                # Map readable language to Whisper parameters
                whisper_lang = None
                if language == config.LANG_EN:
                    whisper_lang = "en"
                elif language == config.LANG_HI:
                    whisper_lang = "hi"
                
                # Run Whisper transcription
                result = self.model.transcribe(audio_path, language=whisper_lang)
                transcribed_text = result.get("text", "").strip()
                
                # Clean up the raw recording file after transcription
                try:
                    if config.AUDIO_TEMP_RECORDING.exists():
                        os.remove(config.AUDIO_TEMP_RECORDING)
                except Exception as ex:
                    logger.warning(f"Could not delete temporary WAV file: {ex}")

                logger.info("Whisper transcription completed successfully.")
                callback(True, transcribed_text)
                
            except Exception as e:
                logger.error(f"Whisper transcription failed: {e}")
                callback(False, f"Transcription error: {str(e)}")

        thread = threading.Thread(target=_transcribe_task, name="Transcriber", daemon=True)
        thread.start()
