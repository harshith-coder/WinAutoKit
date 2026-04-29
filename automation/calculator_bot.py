"""Calculator automation bot using pywinauto."""
import subprocess
import time
import re
from datetime import datetime
from typing import Dict, Optional
import logging
import win32gui
import win32api
import win32con

try:
    from pywinauto import Application
    from pywinauto.findwindows import ElementNotFoundError
except ImportError:
    raise ImportError("pywinauto is required. Install with: pip install pywinauto")

logger = logging.getLogger(__name__)


class CalculatorBot:
    """Automates Windows Calculator for mathematical calculations."""

    def __init__(self, timeout: int = 10):
        """
        Initialize the CalculatorBot.

        Args:
            timeout: Maximum seconds to wait for window operations (default: 10)
        """
        self.app: Optional[Application] = None
        self.timeout = timeout
        self.calc_hwnd = None
        self.supported_operators = {"+", "-", "*", "/"}

    def open(self) -> bool:
        """
        Open Windows Calculator in Standard mode.

        Returns:
            True if Calculator opened successfully, False otherwise
        """
        try:
            logger.info("Opening Windows Calculator...")
            subprocess.Popen("calc.exe")
            
            # Wait longer and retry window detection
            for attempt in range(5):
                time.sleep(1)
                try:
                    # Try to find calculator window using win32gui
                    hwnd = win32gui.FindWindow(None, "Calculator")
                    if hwnd:
                        logger.info(f"Calculator window found (attempt {attempt + 1})")
                        self.calc_hwnd = hwnd
                        win32gui.SetForegroundWindow(hwnd)
                        time.sleep(0.5)
                        return True
                except Exception:
                    continue
            
            logger.error("Calculator window not found after retries")
            return False

        except Exception as e:
            logger.error(f"Unexpected error opening Calculator: {e}")
            return False

    def read_result(self) -> Optional[str]:
        """
        Read the result from the Calculator display using clipboard.

        Returns:
            The result string from the calculator display, or None if unreadable
        """
        try:
            if not hasattr(self, 'calc_hwnd') or not self.calc_hwnd:
                logger.error("Calculator window not available")
                return None

            # Read result from clipboard (copy with Ctrl+C)
            logger.info("Trying to read result from clipboard...")
            win32gui.SetForegroundWindow(self.calc_hwnd)
            time.sleep(0.2)
            
            win32api.keybd_event(win32con.VK_CONTROL, 0, 0, 0)
            win32api.keybd_event(ord('C'), 0, 0, 0)
            win32api.keybd_event(ord('C'), 0, win32con.KEYEVENTF_KEYUP, 0)
            win32api.keybd_event(win32con.VK_CONTROL, 0, win32con.KEYEVENTF_KEYUP, 0)
            time.sleep(0.3)
            
            import pyperclip
            result = pyperclip.paste().strip()
            if result:
                logger.info(f"Result read from clipboard: {result}")
                return result

            logger.error("Could not read result from Calculator display or clipboard")
            return None

        except Exception as e:
            logger.error(f"Error reading result: {e}")
            return None

    def calculate(self, expression: str) -> bool:
        """
        Perform a calculation using the given expression.

        Args:
            expression: Mathematical expression as string (e.g., "15 + 27", "100 * 3")

        Returns:
            True if calculation was performed, False otherwise
        """
        try:
            if not hasattr(self, 'calc_hwnd'):
                logger.error("Calculator window not available")
                return False

            logger.info(f"Calculating expression: {expression}")
            
            # Make sure calculator window is focused
            win32gui.SetForegroundWindow(self.calc_hwnd)
            time.sleep(0.3)

            # Clean up the expression: remove extra spaces
            expression = expression.strip()

            # Parse the expression to extract operands and operator
            # Match patterns like "15 + 27" or "100*3"
            match = re.match(r"(\d+(?:\.\d+)?)\s*([+\-*/])\s*(\d+(?:\.\d+)?)", expression)

            if not match:
                logger.error(f"Invalid expression format: {expression}")
                return False

            operand1, operator, operand2 = match.groups()
            logger.info(
                f"Parsed: {operand1} {operator} {operand2}"
            )

            # Type first operand
            self._type_number(operand1)
            time.sleep(0.3)

            # Type operator
            operator_keys = {
                "+": win32con.VK_ADD,
                "-": win32con.VK_SUBTRACT,
                "*": win32con.VK_MULTIPLY,
                "/": win32con.VK_DIVIDE,
            }
            
            vk_operator = operator_keys[operator]
            win32api.keybd_event(vk_operator, 0, 0, 0)
            win32api.keybd_event(vk_operator, 0, win32con.KEYEVENTF_KEYUP, 0)
            time.sleep(0.3)

            # Type second operand
            self._type_number(operand2)
            time.sleep(0.3)

            # Press Enter or equals to calculate
            win32api.keybd_event(win32con.VK_RETURN, 0, 0, 0)
            win32api.keybd_event(win32con.VK_RETURN, 0, win32con.KEYEVENTF_KEYUP, 0)
            time.sleep(1)

            logger.info("Calculation performed")
            return True

        except Exception as e:
            logger.error(f"Error during calculation: {e}")
            return False

    def _type_number(self, number: str) -> None:
        """
        Type a number using VK_NUMPAD keys for numerical input.

        Args:
            number: The number to type (e.g., "123", "45.67")
        """
        for char in number:
            if char == ".":
                win32api.keybd_event(win32con.VK_DECIMAL, 0, 0, 0)
                win32api.keybd_event(win32con.VK_DECIMAL, 0, win32con.KEYEVENTF_KEYUP, 0)
            else:
                digit = int(char)
                vk_key = win32con.VK_NUMPAD0 + digit
                win32api.keybd_event(vk_key, 0, 0, 0)
                win32api.keybd_event(vk_key, 0, win32con.KEYEVENTF_KEYUP, 0)
            time.sleep(0.1)

    def close(self) -> bool:
        """
        Close the Calculator.

        Returns:
            True if Calculator was closed successfully, False otherwise
        """
        try:
            if hasattr(self, 'calc_hwnd'):
                logger.info("Closing Calculator...")
                win32gui.SetForegroundWindow(self.calc_hwnd)
                time.sleep(0.2)
                # Alt+F4 to close
                win32api.keybd_event(win32con.VK_MENU, 0, 0, 0)  # Alt
                win32api.keybd_event(win32con.VK_F4, 0, 0, 0)
                win32api.keybd_event(win32con.VK_F4, 0, win32con.KEYEVENTF_KEYUP, 0)
                win32api.keybd_event(win32con.VK_MENU, 0, win32con.KEYEVENTF_KEYUP, 0)
                time.sleep(1)
                logger.info("Calculator closed")
                return True
            return True

        except Exception as e:
            logger.error(f"Error closing Calculator: {e}")
            return False

    def run(self, expression: str) -> Dict[str, Optional[str]]:
        """
        Execute the full automation workflow: open, calculate, read result, close.

        Args:
            expression: Mathematical expression as string (e.g., "15 + 27", "100 * 3")

        Returns:
            Dict with keys:
                - status: "success" or "failure"
                - result: The calculated result, or error message
                - expression: The original expression
                - timestamp: ISO format timestamp
        """
        start_time = datetime.now()

        try:
            # Step 1: Open Calculator
            if not self.open():
                return {
                    "status": "failure",
                    "result": "Failed to open Calculator",
                    "expression": expression,
                    "timestamp": datetime.now().isoformat(),
                }

            # Step 2: Perform calculation
            if not self.calculate(expression):
                self.close()
                return {
                    "status": "failure",
                    "result": "Failed to perform calculation",
                    "expression": expression,
                    "timestamp": datetime.now().isoformat(),
                }

            # Step 3: Read result
            result = self.read_result()
            if result is None:
                self.close()
                return {
                    "status": "failure",
                    "result": "Failed to read result from Calculator",
                    "expression": expression,
                    "timestamp": datetime.now().isoformat(),
                }

            # Step 4: Close Calculator
            self.close()

            elapsed_time = (datetime.now() - start_time).total_seconds()
            return {
                "status": "success",
                "result": result,
                "expression": expression,
                "timestamp": datetime.now().isoformat(),
            }

        except Exception as e:
            logger.error(f"Unexpected error in run(): {e}")
            self.close()
            return {
                "status": "failure",
                "result": f"Unexpected error: {str(e)}",
                "expression": expression,
                "timestamp": datetime.now().isoformat(),
            }
