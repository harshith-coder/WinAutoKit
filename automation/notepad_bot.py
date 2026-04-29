"""Notepad automation bot using pywinauto and pywin32."""
import subprocess
import time
import os
import uuid
from datetime import datetime
from typing import Dict, Optional
import logging
import win32gui
import win32api
import win32con
from pathlib import Path

try:
    from pywinauto import Application, Desktop
    from pywinauto.findwindows import ElementNotFoundError
except ImportError:
    raise ImportError("pywinauto is required. Install with: pip install pywinauto")

logger = logging.getLogger(__name__)


class NotepadBot:
    """Automates Notepad for text input and file saving."""

    def __init__(self, timeout: int = 10):
        """
        Initialize the NotepadBot.

        Args:
            timeout: Maximum seconds to wait for window operations (default: 10)
        """
        self.app: Optional[Application] = None
        self.timeout = timeout
        self.notepad_window = None

    @staticmethod
    def _get_desktop_path(filename: Optional[str] = None) -> str:
        """
        Get the Desktop path, optionally with a filename.

        Args:
            filename: Optional filename to append. If None, generates a random filename.

        Returns:
            Full path to Desktop or file on Desktop
        """
        try:
            # Get Desktop path from environment or user home
            desktop_path = Path.home() / "Desktop"
            
            if not filename or filename.strip() == "":
                # Generate random filename with timestamp
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                random_id = str(uuid.uuid4())[:8]
                filename = f"note_{timestamp}_{random_id}.txt"
            elif not filename.endswith(('.txt', '.doc', '.docx')):
                # If filename has no extension, add .txt
                filename = filename + ".txt"
            
            return str(desktop_path / filename)
        except Exception as e:
            logger.error(f"Error generating desktop path: {e}")
            # Fallback to current directory
            return f"note_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"

    def open(self) -> bool:
        """
        Open Notepad using subprocess.

        Returns:
            True if Notepad opened successfully, False otherwise
        """
        try:
            logger.info("Opening Notepad...")
            subprocess.Popen("notepad.exe")
            
            # Wait longer and retry window detection
            for attempt in range(5):
                time.sleep(1)
                try:
                    # Try to find notepad window using win32gui
                    hwnd = win32gui.FindWindow(None, "Untitled - Notepad")
                    if hwnd:
                        logger.info(f"Notepad window found (attempt {attempt + 1})")
                        self.notepad_hwnd = hwnd
                        win32gui.SetForegroundWindow(hwnd)
                        time.sleep(0.5)
                        return True
                except Exception:
                    continue
            
            logger.error("Notepad window not found after retries")
            return False

        except Exception as e:
            logger.error(f"Unexpected error opening Notepad: {e}")
            return False

    def type_text(self, text: str) -> bool:
        """
        Type the given text into Notepad using clipboard paste (more reliable).

        Args:
            text: The text string to type into Notepad

        Returns:
            True if text was typed successfully, False otherwise
        """
        try:
            if not hasattr(self, 'notepad_hwnd'):
                logger.error("Notepad window not available")
                return False

            logger.info(f"Typing text ({len(text)} characters)...")
            
            # Make sure notepad window is focused
            win32gui.SetForegroundWindow(self.notepad_hwnd)
            time.sleep(0.3)
            
            # Use clipboard to paste text (more reliable than type_keys)
            import pyperclip
            try:
                pyperclip.copy(text)
                time.sleep(0.2)
                # Ctrl+V to paste
                win32api.keybd_event(win32con.VK_CONTROL, 0, 0, 0)
                win32api.keybd_event(ord('V'), 0, 0, 0)
                win32api.keybd_event(ord('V'), 0, win32con.KEYEVENTF_KEYUP, 0)
                win32api.keybd_event(win32con.VK_CONTROL, 0, win32con.KEYEVENTF_KEYUP, 0)
                time.sleep(0.5)
                logger.info("Text typed successfully")
                return True
            except Exception as e:
                logger.error(f"Clipboard paste failed: {e}, trying type_keys fallback")
                # Fallback: type character by character slowly
                for char in text:
                    win32api.keybd_event(ord(char.upper()), 0, 0, 0)
                    win32api.keybd_event(ord(char.upper()), 0, win32con.KEYEVENTF_KEYUP, 0)
                    time.sleep(0.05)
                return True

        except Exception as e:
            logger.error(f"Error typing text: {e}")
            return False

    def save(self, filepath: str) -> bool:
        """
        Save the file to the given filepath using Ctrl+S.

        Args:
            filepath: The full path where the file should be saved

        Returns:
            True if file was saved successfully, False otherwise
        """
        try:
            if not hasattr(self, 'notepad_hwnd'):
                logger.error("Notepad window not available")
                return False

            logger.info(f"Saving file to: {filepath}")

            # Make sure notepad window is focused
            win32gui.SetForegroundWindow(self.notepad_hwnd)
            time.sleep(0.3)

            # Press Ctrl+S to open Save dialog
            win32api.keybd_event(win32con.VK_CONTROL, 0, 0, 0)
            win32api.keybd_event(ord('S'), 0, 0, 0)
            win32api.keybd_event(ord('S'), 0, win32con.KEYEVENTF_KEYUP, 0)
            win32api.keybd_event(win32con.VK_CONTROL, 0, win32con.KEYEVENTF_KEYUP, 0)
            time.sleep(1)

            # Use clipboard to paste filepath
            import pyperclip
            try:
                pyperclip.copy(filepath)
                time.sleep(0.2)
                # Ctrl+A to select all in the filename field
                win32api.keybd_event(win32con.VK_CONTROL, 0, 0, 0)
                win32api.keybd_event(ord('A'), 0, 0, 0)
                win32api.keybd_event(ord('A'), 0, win32con.KEYEVENTF_KEYUP, 0)
                win32api.keybd_event(win32con.VK_CONTROL, 0, win32con.KEYEVENTF_KEYUP, 0)
                time.sleep(0.2)
                
                # Ctrl+V to paste filepath
                win32api.keybd_event(win32con.VK_CONTROL, 0, 0, 0)
                win32api.keybd_event(ord('V'), 0, 0, 0)
                win32api.keybd_event(ord('V'), 0, win32con.KEYEVENTF_KEYUP, 0)
                win32api.keybd_event(win32con.VK_CONTROL, 0, win32con.KEYEVENTF_KEYUP, 0)
                time.sleep(0.5)

                # Press Enter to save
                win32api.keybd_event(win32con.VK_RETURN, 0, 0, 0)
                win32api.keybd_event(win32con.VK_RETURN, 0, win32con.KEYEVENTF_KEYUP, 0)
                logger.info(f"File saved to {filepath}")
                time.sleep(1)
                return True
            except Exception as e:
                logger.error(f"Error in save dialog: {e}")
                return False

        except Exception as e:
            logger.error(f"Error saving file: {e}")
            return False

    def close(self) -> bool:
        """
        Close Notepad gracefully.

        Returns:
            True if Notepad was closed successfully, False otherwise
        """
        try:
            if hasattr(self, 'notepad_hwnd'):
                logger.info("Closing Notepad...")
                win32gui.SetForegroundWindow(self.notepad_hwnd)
                time.sleep(0.2)
                # Alt+F4 to close
                win32api.keybd_event(win32con.VK_MENU, 0, 0, 0)  # Alt
                win32api.keybd_event(win32con.VK_F4, 0, 0, 0)
                win32api.keybd_event(win32con.VK_F4, 0, win32con.KEYEVENTF_KEYUP, 0)
                win32api.keybd_event(win32con.VK_MENU, 0, win32con.KEYEVENTF_KEYUP, 0)
                time.sleep(1)
                logger.info("Notepad closed")
                return True
            return True

        except Exception as e:
            logger.error(f"Error closing Notepad: {e}")
            return False

    def run(
        self, text: str, filepath: Optional[str] = None
    ) -> Dict[str, Optional[str]]:
        """
        Execute the full automation workflow: open, type, save, close.

        Args:
            text: The text to type into Notepad
            filepath: Optional path where the file should be saved. If not provided or just a filename,
                     saves to Desktop with that filename. If just a filename (no path separators),
                     appends to Desktop path automatically.

        Returns:
            Dict with keys:
                - status: "success" or "failure"
                - message: Descriptive message
                - timestamp: ISO format timestamp
        """
        start_time = datetime.now()

        try:
            # Generate default filepath if not provided or if it's just a filename
            if not filepath or filepath.strip() == "":
                filepath = self._get_desktop_path()
            elif not os.path.isabs(filepath) and "\\" not in filepath and "/" not in filepath:
                # If it's just a filename (no path separators), save to Desktop
                filepath = self._get_desktop_path(filepath)

            # Create parent directory if it doesn't exist
            os.makedirs(os.path.dirname(filepath), exist_ok=True)

            # Step 1: Open Notepad
            if not self.open():
                return {
                    "status": "failure",
                    "message": "Failed to open Notepad",
                    "timestamp": datetime.now().isoformat(),
                }

            # Step 2: Type text
            if not self.type_text(text):
                self.close()
                return {
                    "status": "failure",
                    "message": "Failed to type text into Notepad",
                    "timestamp": datetime.now().isoformat(),
                }

            # Step 3: Save file
            if not self.save(filepath):
                self.close()
                return {
                    "status": "failure",
                    "message": f"Failed to save file to {filepath}",
                    "timestamp": datetime.now().isoformat(),
                }

            # Step 4: Close Notepad
            self.close()

            elapsed_time = (datetime.now() - start_time).total_seconds()
            return {
                "status": "success",
                "message": f"Notepad automation completed successfully. Text saved to {filepath} ({elapsed_time:.2f}s)",
                "timestamp": datetime.now().isoformat(),
            }

        except Exception as e:
            logger.error(f"Unexpected error in run(): {e}")
            self.close()
            return {
                "status": "failure",
                "message": f"Unexpected error: {str(e)}",
                "timestamp": datetime.now().isoformat(),
            }
