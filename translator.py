"""
Translator service module for Voice Translator Pro.
Integrates deep-translator for Google Translate with connectivity checks,
auto-routing, and retry mechanisms.
"""

import time
import logging
from typing import Tuple
from deep_translator import GoogleTranslator
from deep_translator.exceptions import TranslationNotFound, RequestError
import config
import utils

logger = logging.getLogger(__name__)

class TranslatorService:
    """
    Service class responsible for text translations between English and Hindi.
    Handles network validation, auto-detection routing, and retry logic.
    """
    
    def translate(self, text: str, source_lang: str, target_lang: str) -> Tuple[str, str]:
        """
        Translates text from source language to target language.
        
        Args:
            text: The text to translate.
            source_lang: The user-selected source language (e.g. "Auto Detect", "English", "Hindi")
            target_lang: The user-selected target language (e.g. "English", "Hindi")
            
        Returns:
            A tuple of (translated_text, actual_source_lang) where actual_source_lang is 
            the resolved language (e.g. "English" or "Hindi").
            
        Raises:
            ValueError: If input is empty.
            ConnectionError: If internet is unavailable.
            Exception: If translation fails after retry.
        """
        text = text.strip()
        if not text:
            raise ValueError("Translation input cannot be empty.")

        src_code = config.TRANSLATOR_CODES.get(source_lang)
        tgt_code = config.TRANSLATOR_CODES.get(target_lang)

        actual_source = source_lang

        # Handle Auto Detect logic
        if src_code == "auto":
            detected = utils.detect_input_language(text)
            actual_source = detected
            src_code = config.TRANSLATOR_CODES[detected]
            # Automatically route to the other language
            if detected == config.LANG_EN:
                tgt_code = config.TRANSLATOR_CODES[config.LANG_HI]
            else:
                tgt_code = config.TRANSLATOR_CODES[config.LANG_EN]
        else:
            # If target language matches source, no translation is needed
            if src_code == tgt_code:
                return text, actual_source

        # Validate internet connection before making request
        if not utils.is_internet_available():
            logger.error("Network check failed prior to translation.")
            raise ConnectionError(
                "No internet connection. Please check your network and try again."
            )

        logger.info(f"Translating: '{text[:20]}...' ({src_code} -> {tgt_code})")
        
        # Build translator instance
        translator = GoogleTranslator(source=src_code, target=tgt_code)
        
        last_error = None
        for attempt in range(2):  # Try twice (Initial attempt + 1 Retry)
            try:
                translated_text = translator.translate(text)
                if not translated_text:
                    raise ValueError("Received empty translation response from service.")
                
                logger.info(f"Translation successful on attempt {attempt + 1}")
                return translated_text, actual_source
                
            except (RequestError, Exception) as e:
                last_error = e
                logger.warning(f"Translation attempt {attempt + 1} failed: {e}")
                if attempt == 0:
                    time.sleep(1.0)  # Short pause before retry
                    
        raise Exception(f"Translation failed: {last_error}")
