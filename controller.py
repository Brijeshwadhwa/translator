"""
Controller module for Voice Translator Pro.
Binds GUI elements with business logic services, manages background worker threads,
and ensures thread-safe GUI updates.
"""

import logging
from typing import Dict, Any, Optional
import config
import utils
from gui import VoiceTranslatorGUI
from translator import TranslatorService
from speech import SpeechManager
from voice import VoiceManager
from history import HistoryManager

logger = logging.getLogger(__name__)

class VoiceTranslatorController:
    """
    Controller class coordinating GUI interactions and system services.
    Enforces clean separation of concerns and runs processing in worker threads.
    """
    
    def __init__(
        self,
        gui: VoiceTranslatorGUI,
        translator: TranslatorService,
        speech: SpeechManager,
        voice: VoiceManager,
        history: HistoryManager
    ) -> None:
        self.gui = gui
        self.translator = translator
        self.speech = speech
        self.voice = voice
        self.history = history

        # Connect GUI event handlers
        self._bind_events()
        
        # Load translation history in the GUI scrollable frame
        self._refresh_history_view()

        # Load Whisper model in the background at startup
        self._initialize_whisper()

    def _safe_call(self, func: callable, *args: Any) -> None:
        """Schedules a callback to be run on the main GUI thread."""
        self.gui.after(0, func, *args)

    def _bind_events(self) -> None:
        """Binds GUI button clicks and keyboard inputs to controller handlers."""
        self.gui.swap_btn.configure(command=self.handle_swap)
        self.gui.speak_btn.configure(command=self.handle_speak)
        self.gui.paste_btn.configure(command=self.handle_paste)
        self.gui.clear_btn.configure(command=self.handle_clear)
        self.gui.translate_btn.configure(command=self.handle_translation)
        self.gui.play_voice_btn.configure(command=self.handle_play_voice)
        self.gui.stop_voice_btn.configure(command=self.handle_stop_voice)
        self.gui.copy_btn.configure(command=self.handle_copy)
        self.gui.save_btn.configure(command=self.handle_save_manually)
        
        # History panel events
        self.gui.search_entry.bind("<KeyRelease>", self.handle_history_search)
        self.gui.delete_history_btn.configure(command=self.handle_delete_history_item)
        self.gui.clear_history_btn.configure(command=self.handle_clear_history)

    def _initialize_whisper(self) -> None:
        """Initiates Whisper model loading asynchronously on startup."""
        self.gui.set_status("Loading speech recognition engine...")
        self.gui.start_progress()

        def _on_whisper_loaded(success: bool, error_msg: Optional[str]) -> None:
            def _gui_update() -> None:
                self.gui.stop_progress()
                if success:
                    self.gui.set_status("Ready")
                    logger.info("Whisper model loaded on startup.")
                else:
                    self.gui.set_status("Speech engine unavailable.")
                    self.gui.show_error_dialog(
                        "Startup Warning",
                        f"Speech engine could not be loaded: {error_msg}\nVoice inputs will be disabled."
                    )
            self._safe_call(_gui_update)

        self.speech.load_model(callback=_on_whisper_loaded)

    # ==============================================================================
    # TRANSLATION HANDLERS
    # ==============================================================================
    def handle_translation(self) -> None:
        """Reads input text, runs translation in background, and updates GUI."""
        text = self.gui.get_input_text()
        source_lang = self.gui.get_source_lang()
        target_lang = self.gui.get_target_lang()

        if not text.strip():
            self.gui.show_error_dialog("Empty Input", "Please type or speak some text first.")
            return

        self.gui.set_status("Translating...")
        self.gui.start_progress()

        def _translation_worker() -> None:
            try:
                translated_text, resolved_source = self.translator.translate(
                    text, source_lang, target_lang
                )
                
                # Determine target language from source language (if auto-detected)
                resolved_target = target_lang
                if source_lang == config.LANG_AUTO:
                    resolved_target = config.LANG_EN if resolved_source == config.LANG_HI else config.LANG_HI

                def _success_gui() -> None:
                    self.gui.set_output_text(translated_text)
                    self.gui.enable_play_buttons(play_state=True, stop_state=False)
                    self.gui.set_status("Translation completed")
                    self.gui.stop_progress()
                    
                    # Automatically save record to history database
                    self.history.add_record(resolved_source, resolved_target, text, translated_text)
                    self._refresh_history_view()

                self._safe_call(_success_gui)

            except Exception as err:
                def _error_gui() -> None:
                    self.gui.set_status("Translation failed")
                    self.gui.stop_progress()
                    self.gui.show_error_dialog("Translation Error", str(err))
                self._safe_call(_error_gui)

        utils.run_in_thread(_translation_worker, name="TranslationWorker")

    # ==============================================================================
    # VOICE SPEECH INPUT HANDLERS
    # ==============================================================================
    def handle_speak(self) -> None:
        """Toggles audio recording. Records microphone input and feeds to Whisper."""
        if self.speech.is_loading:
            self.gui.show_error_dialog("Engine Loading", "The speech engine is still loading. Please wait.")
            return

        if self.speech.model is None:
            self.gui.show_error_dialog("Engine Offline", "The speech engine could not be initialized.")
            return

        # Toggle recording behavior
        if not self.speech.is_recording:
            # Start Recording
            self.gui.set_status("Recording audio...")
            self.gui.start_progress()
            self.gui.speak_btn.configure(text="⏹️ Stop", fg_color=config.COLOR_DANGER)

            def _on_record_started(success: bool, error_msg: Optional[str]) -> None:
                if not success:
                    def _error_gui() -> None:
                        self.gui.set_status("Recording failed")
                        self.gui.stop_progress()
                        self.gui.speak_btn.configure(text="🎙️ Speak", fg_color=config.COLOR_ACCENT)
                        self.gui.show_error_dialog("Microphone Error", error_msg or "Unknown error.")
                    self._safe_call(_error_gui)

            self.speech.start_recording(callback=_on_record_started)

        else:
            # Stop Recording and start transcription
            self.gui.set_status("Recognizing speech...")
            self.gui.speak_btn.configure(text="🎙️ Speak", fg_color=config.COLOR_ACCENT)
            
            self.speech.stop_recording()
            
            # Request transcription
            selected_lang = self.gui.get_source_lang()
            
            def _on_transcription_completed(success: bool, result_text: str) -> None:
                def _gui_update() -> None:
                    self.gui.stop_progress()
                    if success:
                        self.gui.set_input_text(result_text)
                        self.gui.set_status("Speech recognized successfully")
                    else:
                        self.gui.set_status("Speech recognition failed")
                        self.gui.show_error_dialog("Recognition Error", result_text)
                self._safe_call(_gui_update)

            self.speech.transcribe(selected_lang, callback=_on_transcription_completed)

    # ==============================================================================
    # SPEECH PLAYBACK HANDLERS
    # ==============================================================================
    def handle_play_voice(self) -> None:
        """Gets translated text, detects language script, and plays speech."""
        text = self.gui.get_output_text()
        if not text.strip():
            return

        # Determine target language from characters
        output_lang = config.LANG_HI if utils.contains_devanagari(text) else config.LANG_EN

        self.gui.set_status("Generating voice...")
        self.gui.start_progress()
        self.gui.enable_play_buttons(play_state=False, stop_state=True)

        def _on_playback_done(success: bool, error_msg: Optional[str]) -> None:
            def _gui_update() -> None:
                self.gui.stop_progress()
                self.gui.enable_play_buttons(play_state=True, stop_state=False)
                if success:
                    self.gui.set_status("Playback finished")
                else:
                    self.gui.set_status("Playback failed")
                    if error_msg:
                        self.gui.show_error_dialog("Voice Playback Error", error_msg)
            self._safe_call(_gui_update)

        self.voice.generate_and_play(text, output_lang, callback=_on_playback_done)

    def handle_stop_voice(self) -> None:
        """Halts playing speech immediately."""
        self.voice.stop_playback()
        self.gui.stop_progress()
        self.gui.enable_play_buttons(play_state=True, stop_state=False)
        self.gui.set_status("Ready")

    # ==============================================================================
    # CLIPBOARD & SWAP HANDLERS
    # ==============================================================================
    def handle_swap(self) -> None:
        """Swaps source and target dropdown choices, along with text boxes."""
        src_text = self.gui.get_input_text()
        tgt_text = self.gui.get_output_text()

        src_lang = self.gui.get_source_lang()
        tgt_lang = self.gui.get_target_lang()

        # Handle swaps involving Auto Detect
        if src_lang == config.LANG_AUTO:
            # Infer resolved source from the text
            detected = utils.detect_input_language(src_text)
            new_src_lang = config.LANG_EN if detected == config.LANG_HI else config.LANG_HI
            new_tgt_lang = detected
        else:
            new_src_lang = tgt_lang
            new_tgt_lang = src_lang

        # Apply configuration swaps
        self.gui.set_source_lang(new_src_lang)
        self.gui.set_target_lang(new_tgt_lang)

        # Swap text contents
        self.gui.set_input_text(tgt_text)
        self.gui.set_output_text(src_text)

        # Playback states should be reset
        self.gui.enable_play_buttons(play_state=bool(src_text), stop_state=False)
        self.gui.set_status("Languages swapped")

    def handle_copy(self) -> None:
        """Copies translation text output to system clipboard."""
        text = self.gui.get_output_text()
        if text.strip():
            utils.copy_to_clipboard(self.gui, text)
            self.gui.set_status("Copied output text to clipboard")

    def handle_paste(self) -> None:
        """Pastes text from system clipboard to input textbox."""
        text = utils.get_from_clipboard(self.gui)
        if text.strip():
            self.gui.set_input_text(text)
            self.gui.set_status("Pasted text from clipboard")

    def handle_clear(self) -> None:
        """Clears all text boxes and resets playback states."""
        self.gui.set_input_text("")
        self.gui.set_output_text("")
        self.gui.enable_play_buttons(play_state=False, stop_state=False)
        self.gui.set_status("Cleared inputs")

    def handle_save_manually(self) -> None:
        """Saves current translation details manually into history."""
        src_text = self.gui.get_input_text()
        tgt_text = self.gui.get_output_text()
        src_lang = self.gui.get_source_lang()
        tgt_lang = self.gui.get_target_lang()

        if not src_text.strip() or not tgt_text.strip():
            self.gui.show_error_dialog("Nothing to Save", "Perform a translation first before saving.")
            return

        resolved_src = src_lang
        resolved_tgt = tgt_lang
        if src_lang == config.LANG_AUTO:
            detected = utils.detect_input_language(src_text)
            resolved_src = detected
            resolved_tgt = config.LANG_EN if detected == config.LANG_HI else config.LANG_HI

        self.history.add_record(resolved_src, resolved_tgt, src_text, tgt_text)
        self._refresh_history_view()
        self.gui.set_status("Translation record saved to history")

    # ==============================================================================
    # HISTORY PANEL CONTROL HANDLERS
    # ==============================================================================
    def handle_history_search(self, event: Any = None) -> None:
        """Filters list view cards dynamically based on search box input."""
        query = self.gui.search_entry.get()
        filtered = self.history.search_records(query)
        self.gui.update_history_view(filtered, on_click_record=self._on_history_record_clicked)

    def handle_delete_history_item(self) -> None:
        """Removes the selected record card from database and GUI frame."""
        selected_id = self.gui.selected_history_id
        if not selected_id:
            self.gui.show_error_dialog("No Selection", "Please click a history item to select it first.")
            return

        self.history.delete_record_by_id(selected_id)
        self._refresh_history_view()
        self.gui.set_status("History record deleted")

    def handle_clear_history(self) -> None:
        """Deletes all history records from disk."""
        self.history.clear_all_history()
        self._refresh_history_view()
        self.gui.set_status("All history cleared")

    def _refresh_history_view(self) -> None:
        """Re-draws history container items based on current records."""
        query = self.gui.search_entry.get()
        records = self.history.search_records(query)
        self.gui.update_history_view(records, on_click_record=self._on_history_record_clicked)

    def _on_history_record_clicked(self, record: Dict[str, str]) -> None:
        """Callback loaded when user clicks on a card in scroll panel."""
        self.gui.set_source_lang(record.get("source_lang", config.LANG_AUTO))
        self.gui.set_target_lang(record.get("target_lang", config.LANG_HI))
        self.gui.set_input_text(record.get("input_text", ""))
        self.gui.set_output_text(record.get("output_text", ""))
        self.gui.enable_play_buttons(play_state=True, stop_state=False)
        self.gui.set_status("Restored record from history")
