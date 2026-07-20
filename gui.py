"""
GUI module for Voice Translator Pro.
Implements the CustomTkinter dark-themed interface, grid system, widgets,
and event hooks. Contains no business logic.
"""

import logging
from typing import Callable, List, Dict, Optional, Any
import customtkinter as ctk
import config
import utils

logger = logging.getLogger(__name__)

# Configure CustomTkinter default themes
ctk.set_appearance_mode(config.APPEARANCE_MODE)
ctk.set_default_color_theme(config.COLOR_THEME)

class VoiceTranslatorGUI(ctk.CTk):
    """
    Main GUI Window for Voice Translator Pro.
    Maintains all layout structure, controls, and display updates.
    """
    
    def __init__(self) -> None:
        super().__init__()
        
        # Window configuration
        self.title(config.WINDOW_TITLE)
        self.geometry(f"{config.WINDOW_WIDTH}x{config.WINDOW_HEIGHT}")
        self.minsize(950, 650)
        
        # Track selected history record ID
        self.selected_history_id: Optional[str] = None
        self.history_cards: Dict[str, ctk.CTkFrame] = {}

        # Set up grid layout (3 rows: Header, Main Workspace, Footer)
        self.grid_rowconfigure(0, weight=0)  # Header
        self.grid_rowconfigure(1, weight=1)  # Workspace & History
        self.grid_rowconfigure(2, weight=0)  # Status bar
        self.grid_columnconfigure(0, weight=1)

        self._create_header()
        self._create_workspace()
        self._create_footer()

    def _create_header(self) -> None:
        """Creates the top header bar with title."""
        header_frame = ctk.CTkFrame(self, height=60, corner_radius=0, fg_color=config.COLOR_BG_CARD)
        header_frame.grid(row=0, column=0, sticky="ew", padx=0, pady=(0, 10))
        header_frame.grid_columnconfigure(0, weight=1)

        # Title Label
        title_label = ctk.CTkLabel(
            header_frame,
            text="🗣️ VOICE TRANSLATOR PRO",
            font=config.FONT_TITLE,
            text_color=config.COLOR_TEXT_PRIMARY
        )
        title_label.grid(row=0, column=0, sticky="w", padx=20, pady=15)

    def _create_workspace(self) -> None:
        """Creates the main workspace: Translation inputs/outputs (Left) and History (Right)."""
        workspace_frame = ctk.CTkFrame(self, fg_color="transparent")
        workspace_frame.grid(row=1, column=0, sticky="nsew", padx=15, pady=0)
        
        workspace_frame.grid_columnconfigure(0, weight=7)  # Translation section
        workspace_frame.grid_columnconfigure(1, weight=3)  # History section
        workspace_frame.grid_rowconfigure(0, weight=1)

        # ==============================================================================
        # LEFT PANEL: TRANSLATION WORKSPACE
        # ==============================================================================
        left_panel = ctk.CTkFrame(workspace_frame, fg_color="transparent")
        left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 10), pady=0)
        left_panel.grid_columnconfigure(0, weight=1)
        left_panel.grid_rowconfigure(0, weight=0)  # Lang selector
        left_panel.grid_rowconfigure(1, weight=1)  # Input Textbox
        left_panel.grid_rowconfigure(2, weight=0)  # Translate Button
        left_panel.grid_rowconfigure(3, weight=1)  # Output Textbox

        # 1. Language Selectors Row
        lang_frame = ctk.CTkFrame(left_panel, fg_color=config.COLOR_BG_CARD, height=50)
        lang_frame.grid(row=0, column=0, sticky="ew", padx=0, pady=(0, 10))
        lang_frame.grid_columnconfigure(0, weight=1)
        lang_frame.grid_columnconfigure(1, weight=0)
        lang_frame.grid_columnconfigure(2, weight=1)

        self.src_lang_menu = ctk.CTkOptionMenu(
            lang_frame,
            values=config.LANGUAGES,
            font=config.FONT_BUTTON,
            fg_color=config.COLOR_BORDER,
            button_color=config.COLOR_BORDER,
            button_hover_color=config.COLOR_BG_CARD_HOVER,
            dropdown_font=config.FONT_BODY
        )
        self.src_lang_menu.grid(row=0, column=0, padx=15, pady=10, sticky="ew")
        self.src_lang_menu.set(config.LANG_AUTO)

        self.swap_btn = ctk.CTkButton(
            lang_frame,
            text="⇄",
            width=40,
            height=30,
            font=(config.FONT_FAMILY, 16, "bold"),
            fg_color="transparent",
            hover_color=config.COLOR_BG_CARD_HOVER,
            text_color=config.COLOR_ACCENT
        )
        self.swap_btn.grid(row=0, column=1, padx=5, pady=10)

        # Output language does not support Auto Detect
        output_langs = [l for l in config.LANGUAGES if l != config.LANG_AUTO]
        self.tgt_lang_menu = ctk.CTkOptionMenu(
            lang_frame,
            values=output_langs,
            font=config.FONT_BUTTON,
            fg_color=config.COLOR_BORDER,
            button_color=config.COLOR_BORDER,
            button_hover_color=config.COLOR_BG_CARD_HOVER,
            dropdown_font=config.FONT_BODY
        )
        self.tgt_lang_menu.grid(row=0, column=2, padx=15, pady=10, sticky="ew")
        self.tgt_lang_menu.set(config.LANG_HI)

        # 2. Input Section
        input_container = ctk.CTkFrame(left_panel, fg_color=config.COLOR_BG_CARD)
        input_container.grid(row=1, column=0, sticky="nsew", padx=0, pady=(0, 10))
        input_container.grid_columnconfigure(0, weight=1)
        input_container.grid_rowconfigure(0, weight=1)
        input_container.grid_rowconfigure(1, weight=0)

        self.input_textbox = ctk.CTkTextbox(
            input_container,
            font=config.FONT_BODY,
            fg_color="transparent",
            text_color=config.COLOR_TEXT_PRIMARY,
            wrap="word",
            border_width=0
        )
        self.input_textbox.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        self.input_textbox.bind("<KeyRelease>", self._on_input_key_release)

        # Input Toolbar
        input_toolbar = ctk.CTkFrame(input_container, fg_color="transparent", height=40)
        input_toolbar.grid(row=1, column=0, sticky="ew", padx=10, pady=(0, 10))
        input_toolbar.grid_columnconfigure(3, weight=1)

        self.speak_btn = ctk.CTkButton(
            input_toolbar,
            text="🎙️ Speak",
            width=90,
            fg_color=config.COLOR_ACCENT,
            hover_color=config.COLOR_ACCENT_HOVER,
            font=config.FONT_BUTTON
        )
        self.speak_btn.grid(row=0, column=0, padx=(0, 10))

        self.paste_btn = ctk.CTkButton(
            input_toolbar,
            text="📋 Paste",
            width=80,
            fg_color=config.COLOR_BORDER,
            hover_color=config.COLOR_BG_CARD_HOVER,
            font=config.FONT_BUTTON
        )
        self.paste_btn.grid(row=0, column=1, padx=(0, 10))

        self.clear_btn = ctk.CTkButton(
            input_toolbar,
            text="🧹 Clear",
            width=80,
            fg_color=config.COLOR_BORDER,
            hover_color=config.COLOR_BG_CARD_HOVER,
            font=config.FONT_BUTTON
        )
        self.clear_btn.grid(row=0, column=2, padx=(0, 10))

        self.char_counter = ctk.CTkLabel(
            input_toolbar,
            text="0 / 5000 chars",
            font=config.FONT_STATUS,
            text_color=config.COLOR_TEXT_SECONDARY
        )
        self.char_counter.grid(row=0, column=4, sticky="e")

        # 3. Translate Button
        self.translate_btn = ctk.CTkButton(
            left_panel,
            text="🔄 Translate",
            height=45,
            font=config.FONT_BUTTON,
            fg_color=config.COLOR_ACCENT,
            hover_color=config.COLOR_ACCENT_HOVER
        )
        self.translate_btn.grid(row=2, column=0, sticky="ew", padx=0, pady=(0, 10))

        # 4. Output Section
        output_container = ctk.CTkFrame(left_panel, fg_color=config.COLOR_BG_CARD)
        output_container.grid(row=3, column=0, sticky="nsew", padx=0, pady=0)
        output_container.grid_columnconfigure(0, weight=1)
        output_container.grid_rowconfigure(0, weight=1)
        output_container.grid_rowconfigure(1, weight=0)

        self.output_textbox = ctk.CTkTextbox(
            output_container,
            font=config.FONT_BODY,
            fg_color="transparent",
            text_color=config.COLOR_TEXT_PRIMARY,
            wrap="word",
            border_width=0
        )
        self.output_textbox.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        self.output_textbox.configure(state="disabled")

        # Output Toolbar
        output_toolbar = ctk.CTkFrame(output_container, fg_color="transparent", height=40)
        output_toolbar.grid(row=1, column=0, sticky="ew", padx=10, pady=(0, 10))

        self.play_voice_btn = ctk.CTkButton(
            output_toolbar,
            text="🔊 Play Voice",
            width=100,
            fg_color=config.COLOR_BORDER,
            hover_color=config.COLOR_BG_CARD_HOVER,
            font=config.FONT_BUTTON,
            state="disabled"
        )
        self.play_voice_btn.grid(row=0, column=0, padx=(0, 10))

        self.stop_voice_btn = ctk.CTkButton(
            output_toolbar,
            text="⏹️ Stop",
            width=70,
            fg_color=config.COLOR_BORDER,
            hover_color=config.COLOR_BG_CARD_HOVER,
            font=config.FONT_BUTTON,
            state="disabled"
        )
        self.stop_voice_btn.grid(row=0, column=1, padx=(0, 10))

        self.copy_btn = ctk.CTkButton(
            output_toolbar,
            text="📄 Copy",
            width=75,
            fg_color=config.COLOR_BORDER,
            hover_color=config.COLOR_BG_CARD_HOVER,
            font=config.FONT_BUTTON
        )
        self.copy_btn.grid(row=0, column=2, padx=(0, 10))

        self.save_btn = ctk.CTkButton(
            output_toolbar,
            text="💾 Save History",
            width=115,
            fg_color=config.COLOR_BORDER,
            hover_color=config.COLOR_BG_CARD_HOVER,
            font=config.FONT_BUTTON
        )
        self.save_btn.grid(row=0, column=3, padx=(0, 10))

        # ==============================================================================
        # RIGHT PANEL: HISTORY PANEL
        # ==============================================================================
        right_panel = ctk.CTkFrame(workspace_frame, fg_color=config.COLOR_BG_CARD)
        right_panel.grid(row=0, column=1, sticky="nsew", padx=(10, 0), pady=0)
        right_panel.grid_columnconfigure(0, weight=1)
        right_panel.grid_rowconfigure(0, weight=0)  # Label
        right_panel.grid_rowconfigure(1, weight=0)  # Search field
        right_panel.grid_rowconfigure(2, weight=1)  # History list scroll frame
        right_panel.grid_rowconfigure(3, weight=0)  # Controls

        history_title = ctk.CTkLabel(
            right_panel,
            text="📜 History",
            font=config.FONT_HEADER,
            text_color=config.COLOR_TEXT_PRIMARY
        )
        history_title.grid(row=0, column=0, sticky="w", padx=15, pady=(15, 5))

        self.search_entry = ctk.CTkEntry(
            right_panel,
            placeholder_text="🔍 Search history...",
            font=config.FONT_BODY,
            fg_color=config.COLOR_BG_DARK,
            border_color=config.COLOR_BORDER
        )
        self.search_entry.grid(row=1, column=0, sticky="ew", padx=15, pady=(5, 10))

        # Scrollable Frame for History Cards
        self.history_scroll = ctk.CTkScrollableFrame(
            right_panel,
            fg_color="transparent",
            label_text=""
        )
        self.history_scroll.grid(row=2, column=0, sticky="nsew", padx=10, pady=5)
        self.history_scroll.grid_columnconfigure(0, weight=1)

        # History Buttons
        history_controls = ctk.CTkFrame(right_panel, fg_color="transparent")
        history_controls.grid(row=3, column=0, sticky="ew", padx=15, pady=15)
        history_controls.grid_columnconfigure(0, weight=1)
        history_controls.grid_columnconfigure(1, weight=1)

        self.delete_history_btn = ctk.CTkButton(
            history_controls,
            text="🗑️ Delete Selected",
            fg_color=config.COLOR_BORDER,
            hover_color=config.COLOR_DANGER,
            font=config.FONT_BUTTON
        )
        self.delete_history_btn.grid(row=0, column=0, padx=(0, 5), sticky="ew")

        self.clear_history_btn = ctk.CTkButton(
            history_controls,
            text="🔥 Clear All",
            fg_color=config.COLOR_BORDER,
            hover_color=config.COLOR_DANGER,
            font=config.FONT_BUTTON
        )
        self.clear_history_btn.grid(row=0, column=1, padx=(5, 0), sticky="ew")

    def _create_footer(self) -> None:
        """Creates the bottom status bar and progress indicator."""
        footer_frame = ctk.CTkFrame(self, height=35, corner_radius=0, fg_color=config.COLOR_BG_DARK)
        footer_frame.grid(row=2, column=0, sticky="ew", padx=0, pady=(10, 0))
        footer_frame.grid_columnconfigure(0, weight=1)
        footer_frame.grid_columnconfigure(1, weight=0)

        # Status Label
        self.status_label = ctk.CTkLabel(
            footer_frame,
            text="Ready",
            font=config.FONT_STATUS,
            text_color=config.COLOR_TEXT_SECONDARY
        )
        self.status_label.grid(row=0, column=0, sticky="w", padx=20, pady=5)

        # Progress Indicator
        self.progress_bar = ctk.CTkProgressBar(
            footer_frame,
            width=150,
            height=6,
            fg_color=config.COLOR_BORDER,
            progress_color=config.COLOR_ACCENT
        )
        self.progress_bar.grid(row=0, column=1, sticky="e", padx=20, pady=5)
        self.progress_bar.set(0)

    # ==============================================================================
    # GUI UTILITY METHODS
    # ==============================================================================
    def get_input_text(self) -> str:
        """Retrieves raw content of the input textbox."""
        return self.input_textbox.get("1.0", "end-1c")

    def set_input_text(self, text: str) -> None:
        """Replaces the content of the input textbox and triggers char counter update."""
        self.input_textbox.delete("1.0", "end")
        self.input_textbox.insert("1.0", text)
        self._update_char_counter(len(text))

    def get_output_text(self) -> str:
        """Retrieves raw content of the output textbox."""
        return self.output_textbox.get("1.0", "end-1c")

    def set_output_text(self, text: str) -> None:
        """Replaces the content of the output textbox (safely toggles state)."""
        self.output_textbox.configure(state="normal")
        self.output_textbox.delete("1.0", "end")
        self.output_textbox.insert("1.0", text)
        self.output_textbox.configure(state="disabled")

    def get_source_lang(self) -> str:
        """Gets current source language dropdown value."""
        return self.src_lang_menu.get()

    def set_source_lang(self, lang: str) -> None:
        """Sets source language dropdown value."""
        self.src_lang_menu.set(lang)

    def get_target_lang(self) -> str:
        """Gets current target language dropdown value."""
        return self.tgt_lang_menu.get()

    def set_target_lang(self, lang: str) -> None:
        """Sets target language dropdown value."""
        self.tgt_lang_menu.set(lang)

    def set_status(self, text: str) -> None:
        """Updates text in the status bar."""
        self.status_label.configure(text=text)
        logger.info(f"UI Status update: {text}")

    def start_progress(self) -> None:
        """Starts indeterminate animation of progress bar."""
        self.progress_bar.configure(mode="indeterminate")
        self.progress_bar.start()

    def stop_progress(self) -> None:
        """Stops animation and resets progress bar."""
        self.progress_bar.stop()
        self.progress_bar.configure(mode="determinate")
        self.progress_bar.set(0)

    def show_error_dialog(self, title: str, message: str) -> None:
        """Shows a popup error dialog to the user."""
        dialog = ctk.CTkToplevel(self)
        dialog.title(title)
        dialog.geometry("400x200")
        dialog.resizable(False, False)
        dialog.transient(self)      # Keeps top level centered above root window
        dialog.grab_set()           # Modal dialog
        
        # Center the modal
        x = self.winfo_x() + (self.winfo_width() // 2) - 200
        y = self.winfo_y() + (self.winfo_height() // 2) - 100
        dialog.geometry(f"+{x}+{y}")

        dialog.grid_columnconfigure(0, weight=1)
        dialog.grid_rowconfigure(0, weight=1)
        dialog.grid_rowconfigure(1, weight=0)

        msg_label = ctk.CTkLabel(
            dialog,
            text=message,
            font=config.FONT_BODY,
            wraplength=350,
            text_color=config.COLOR_TEXT_PRIMARY
        )
        msg_label.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")

        close_btn = ctk.CTkButton(
            dialog,
            text="OK",
            width=100,
            fg_color=config.COLOR_ACCENT,
            hover_color=config.COLOR_ACCENT_HOVER,
            command=dialog.destroy
        )
        close_btn.grid(row=1, column=0, pady=(0, 20))

    def enable_play_buttons(self, play_state: bool, stop_state: bool) -> None:
        """Helper to enable or disable speech play and stop buttons."""
        self.play_voice_btn.configure(state="normal" if play_state else "disabled")
        self.stop_voice_btn.configure(state="normal" if stop_state else "disabled")

    # ==============================================================================
    # CALLBACK HELPER METHODS
    # ==============================================================================
    def _on_input_key_release(self, event: Any) -> None:
        """Updates the character counter dynamically as user types."""
        length = len(self.get_input_text())
        self._update_char_counter(length)

    def _update_char_counter(self, count: int) -> None:
        """Updates character counter text color warning if threshold crossed."""
        self.char_counter.configure(text=f"{count} / 5000 chars")
        if count > 4500:
            self.char_counter.configure(text_color=config.COLOR_DANGER)
        else:
            self.char_counter.configure(text_color=config.COLOR_TEXT_SECONDARY)

    def update_history_view(self, records: List[Dict[str, str]], on_click_record: Callable[[Dict[str, str]], None]) -> None:
        """
        Dynamically populates the history scrollable frame with history cards.
        
        Args:
            records: A list of dict records from HistoryManager.
            on_click_record: Callback triggered when a history card is clicked.
        """
        # 1. Clean previous cards
        for card in self.history_cards.values():
            card.destroy()
        self.history_cards.clear()
        
        # Reset selection if old item deleted
        if self.selected_history_id not in [r.get("id") for r in records]:
            self.selected_history_id = None

        if not records:
            empty_lbl = ctk.CTkLabel(
                self.history_scroll,
                text="No translation history yet.",
                font=config.FONT_STATUS,
                text_color=config.COLOR_TEXT_SECONDARY
            )
            empty_lbl.grid(row=0, column=0, padx=10, pady=20, sticky="ew")
            self.history_cards["_empty"] = empty_lbl
            return

        # 2. Draw new cards
        for idx, rec in enumerate(records):
            rec_id = rec.get("id", "")
            
            # Select background based on selection state
            is_selected = (rec_id == self.selected_history_id)
            bg_color = config.COLOR_BG_CARD_HOVER if is_selected else config.COLOR_BG_DARK
            border_color = config.COLOR_ACCENT if is_selected else config.COLOR_BORDER

            # Create frame card
            card = ctk.CTkFrame(
                self.history_scroll,
                fg_color=bg_color,
                border_color=border_color,
                border_width=1,
                corner_radius=6
            )
            card.grid(row=idx, column=0, padx=5, pady=5, sticky="ew")
            card.grid_columnconfigure(0, weight=1)

            # Metadata header: Timestamp + Language Direction
            lang_from = rec.get("source_lang", "")
            lang_to = rec.get("target_lang", "")
            timestamp = rec.get("timestamp", "")
            
            header_text = f"⏱️ {timestamp} | {lang_from} ➔ {lang_to}"
            header_lbl = ctk.CTkLabel(
                card,
                text=header_text,
                font=(config.FONT_FAMILY, 9, "bold"),
                text_color=config.COLOR_TEXT_SECONDARY
            )
            header_lbl.grid(row=0, column=0, padx=10, pady=(5, 0), sticky="w")

            # Input Text snippet (shortened if long)
            inp_snippet = rec.get("input_text", "")
            if len(inp_snippet) > 30:
                inp_snippet = inp_snippet[:27] + "..."
            
            body_lbl = ctk.CTkLabel(
                card,
                text=inp_snippet,
                font=config.FONT_BODY,
                text_color=config.COLOR_TEXT_PRIMARY,
                anchor="w"
            )
            body_lbl.grid(row=1, column=0, padx=10, pady=(2, 5), sticky="w")

            # Bind click events on all child elements of the card to act as a button
            def make_click_handler(r=rec, r_id=rec_id):
                return lambda event: self._on_card_clicked(r, r_id, on_click_record)

            card.bind("<Button-1>", make_click_handler())
            header_lbl.bind("<Button-1>", make_click_handler())
            body_lbl.bind("<Button-1>", make_click_handler())

            self.history_cards[rec_id] = card

    def _on_card_clicked(self, record: Dict[str, str], record_id: str, on_click_record: Callable[[Dict[str, str]], None]) -> None:
        """Handles selecting a card, highlighting it, and triggering the callback."""
        self.selected_history_id = record_id
        
        # Redraw borders/colors
        for r_id, card in self.history_cards.items():
            if r_id == "_empty":
                continue
            if r_id == record_id:
                card.configure(fg_color=config.COLOR_BG_CARD_HOVER, border_color=config.COLOR_ACCENT)
            else:
                card.configure(fg_color=config.COLOR_BG_DARK, border_color=config.COLOR_BORDER)
                
        on_click_record(record)
