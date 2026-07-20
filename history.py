"""
History module for Voice Translator Pro.
Handles saving, loading, filtering, and deleting translation records in JSON format.
"""

import json
import logging
import uuid
from datetime import datetime
from typing import List, Dict, Optional
import config

logger = logging.getLogger(__name__)

class HistoryManager:
    """
    Manages the translation history stored locally in JSON format.
    Ensures persistent storage, search capability, and single/bulk deletion.
    """
    
    def __init__(self) -> None:
        self.history_file = config.HISTORY_FILE
        # Ensure the history directory exists
        self.history_file.parent.mkdir(parents=True, exist_ok=True)
        self.records: List[Dict[str, str]] = []
        self.load_history()

    def load_history(self) -> List[Dict[str, str]]:
        """
        Loads history records from the JSON file.
        
        Returns:
            A list of dictionary records.
        """
        if not self.history_file.exists():
            self.records = []
            return self.records

        try:
            with open(self.history_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if isinstance(data, list):
                    self.records = data
                else:
                    self.records = []
                    logger.warning("History file format invalid. Resetting history.")
        except json.JSONDecodeError:
            logger.error("Failed to parse history JSON. Starting with empty history.")
            self.records = []
        except Exception as e:
            logger.error(f"Error loading history file: {e}")
            self.records = []
            
        return self.records

    def save_history_to_file(self) -> bool:
        """
        Writes the current records list to the JSON file.
        
        Returns:
            True if write succeeded, False otherwise.
        """
        try:
            # Ensure folder exists
            self.history_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(self.records, f, ensure_ascii=False, indent=4)
            return True
        except Exception as e:
            logger.error(f"Failed to save history to file: {e}")
            return False

    def add_record(self, source_lang: str, target_lang: str, input_text: str, output_text: str) -> Optional[Dict[str, str]]:
        """
        Adds a new translation record to history.
        
        Args:
            source_lang: Name of the source language (e.g. "English")
            target_lang: Name of the target language (e.g. "Hindi")
            input_text: The original text.
            output_text: The translated text.
            
        Returns:
            The created record dictionary, or None if input was empty.
        """
        # Skip saving if text is empty or only whitespace
        if not input_text.strip() or not output_text.strip():
            return None

        # Build new record with unique ID
        record = {
            "id": uuid.uuid4().hex,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "source_lang": source_lang,
            "target_lang": target_lang,
            "input_text": input_text.strip(),
            "output_text": output_text.strip()
        }

        # Add to the beginning of the list (most recent first)
        self.records.insert(0, record)
        self.save_history_to_file()
        logger.info(f"Added history record: {record['id']} ({source_lang} -> {target_lang})")
        return record

    def delete_record_by_id(self, record_id: str) -> bool:
        """
        Deletes a specific history record matching the given ID.
        
        Args:
            record_id: The unique ID string of the record.
            
        Returns:
            True if found and deleted, False otherwise.
        """
        original_len = len(self.records)
        self.records = [r for r in self.records if r.get("id") != record_id]
        
        if len(self.records) < original_len:
            self.save_history_to_file()
            logger.info(f"Deleted history record with ID: {record_id}")
            return True
        
        logger.warning(f"Record with ID {record_id} not found for deletion.")
        return False

    def clear_all_history(self) -> None:
        """
        Clears all history records and updates the storage file.
        """
        self.records.clear()
        self.save_history_to_file()
        logger.info("Cleared all translation history.")

    def search_records(self, query: str) -> List[Dict[str, str]]:
        """
        Searches translation records by matching input_text or output_text.
        
        Args:
            query: The search term.
            
        Returns:
            A filtered list of record dictionaries.
        """
        if not query.strip():
            return self.records

        query = query.lower().strip()
        filtered = []
        for r in self.records:
            input_matches = query in r.get("input_text", "").lower()
            output_matches = query in r.get("output_text", "").lower()
            if input_matches or output_matches:
                filtered.append(r)
        return filtered
