"""
Utility helper functions for Voice Translator Pro.
Includes clipboard utilities, language script detection, and network verification.
"""

import socket
import re
import threading
from typing import Callable, Any, Optional

def is_internet_available(timeout: float = 2.0) -> bool:
    """
    Checks if internet is available by connecting to a public DNS server.
    
    Args:
        timeout: Socket connection timeout in seconds.
        
    Returns:
        True if connection succeeded, False otherwise.
    """
    try:
        # Connect to Google's primary DNS (8.8.8.8) on port 53 (DNS)
        socket.setdefaulttimeout(timeout)
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.connect(("8.8.8.8", 53))
        return True
    except (socket.timeout, socket.error):
        return False

def contains_devanagari(text: str) -> bool:
    """
    Checks if the text contains Devanagari characters (used in Hindi script).
    
    Args:
        text: Input string to test.
        
    Returns:
        True if any Devanagari character is found, False otherwise.
    """
    # Devanagari unicode range is U+0900 to U+097F
    devanagari_regex = re.compile(r"[\u0900-\u097F]")
    return bool(devanagari_regex.search(text))

def detect_input_language(text: str) -> str:
    """
    Detects if the input text is primarily Hindi or English based on script.
    
    Args:
        text: Input text string.
        
    Returns:
        "Hindi" if Devanagari characters are present, "English" otherwise.
    """
    if contains_devanagari(text):
        return "Hindi"
    return "English"

def copy_to_clipboard(widget: Any, text: str) -> None:
    """
    Copies text to the system clipboard using the given tkinter/customtkinter widget context.
    
    Args:
        widget: A tkinter-derived widget or root window.
        text: Text to copy.
    """
    try:
        widget.clipboard_clear()
        widget.clipboard_append(text)
        # Required on some platforms to finalize the clipboard ownership
        widget.update()
    except Exception:
        pass

def get_from_clipboard(widget: Any) -> str:
    """
    Reads text from the system clipboard using the given tkinter/customtkinter widget context.
    
    Args:
        widget: A tkinter-derived widget or root window.
        
    Returns:
        Clipboard content as string, or empty string on error/empty.
    """
    try:
        return widget.clipboard_get()
    except Exception:
        return ""

def run_in_thread(target: Callable[..., Any], name: Optional[str] = None, *args: Any, **kwargs: Any) -> threading.Thread:
    """
    Helper to run a function in a background daemon thread.
    
    Args:
        target: Target function to execute.
        name: Name of the thread.
        args: Positional arguments for the target.
        kwargs: Keyword arguments for the target.
        
    Returns:
        The started Thread object.
    """
    thread = threading.Thread(target=target, name=name, args=args, kwargs=kwargs, daemon=True)
    thread.start()
    return thread
