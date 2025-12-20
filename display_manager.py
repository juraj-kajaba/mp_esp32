"""
DisplayManager: Manages SSD1306 OLED display configuration and rendering.
- Handles SPI/pin configuration
- Provides simple text drawing with automatic line spacing
- Supports 4 lines with nice readable spacing
"""

from machine import Pin, SPI
import ssd1306


class DisplayManager:
    """Manage SSD1306 OLED display with easy text rendering."""

    # Display dimensions
    WIDTH = 128
    HEIGHT = 64

    # Line spacing configuration (for 4 lines with nice gaps)
    LINE_HEIGHT = 16  # 16 pixels per line (8px text + 8px spacing)
    MAX_LINES = 4

    def __init__(self, sck_pin=14, mosi_pin=13, dc_pin=4, res_pin=5, cs_pin=15):
        """
        Initialize DisplayManager with SPI and pin configuration.

        Default pins configured for ESP32:
        - SCK (D5)  -> GPIO 14
        - MOSI (D7) -> GPIO 13
        - DC (D2)   -> GPIO 4
        - RES (D1)  -> GPIO 5
        - CS (D8)   -> GPIO 15

        Args:
            sck_pin: SPI clock pin (default 14)
            mosi_pin: SPI MOSI pin (default 13)
            dc_pin: Data/Command pin (default 4)
            res_pin: Reset pin (default 5)
            cs_pin: Chip Select pin (default 15)
        """
        # Initialize Hardware SPI (ID 1)
        self.spi = SPI(1, baudrate=8000000, polarity=0, phase=0)

        # Define control pins
        self.dc = Pin(dc_pin)  # Data/Command
        self.res = Pin(res_pin)  # Reset
        self.cs = Pin(cs_pin)  # Chip Select

        # Initialize the display
        self.display = ssd1306.SSD1306_SPI(
            self.WIDTH, self.HEIGHT, self.spi, self.dc, self.res, self.cs
        )

        print(f"DisplayManager initialized: {self.WIDTH}x{self.HEIGHT} display")

    def clear(self):
        """Clear the display (fill with black)."""
        self.display.fill(0)

    def show(self):
        """Update the display to show changes."""
        self.display.show()

    def text(self, line_num, text):
        """
        Draw text at a specific line.

        Automatically calculates Y position based on line number.
        Supports 4 lines (0-3) with 16px spacing each.

        Args:
            line_num: Line number (0-3)
            text: Text to display (string)

        Raises:
            ValueError: If line_num is not 0-3
        """
        if not isinstance(line_num, int) or line_num < 0 or line_num >= self.MAX_LINES:
            raise ValueError(
                f"Line number must be 0-{self.MAX_LINES - 1}, got {line_num}"
            )

        y_pos = line_num * self.LINE_HEIGHT
        self.display.text(str(text), 0, y_pos)

    def draw(self, lines):
        """
        Draw multiple lines at once.

        Args:
            lines: List or tuple of text strings (max 4 items)

        Example:
            display_mgr.clear()
            display_mgr.draw([
                "WiFi Connected",
                "IP: 192.168.1.100",
                "Motor: Running",
                "Speed: 75%"
            ])
            display_mgr.show()
        """
        self.clear()

        if len(lines) > self.MAX_LINES:
            print(f"Warning: Only first {self.MAX_LINES} lines will be displayed")

        for line_num, text in enumerate(lines[: self.MAX_LINES]):
            self.text(line_num, text)

        self.show()

    def clear_line(self, line_num):
        """
        Clear a specific line by filling it with black.

        Args:
            line_num: Line number (0-3)
        """
        if not isinstance(line_num, int) or line_num < 0 or line_num >= self.MAX_LINES:
            raise ValueError(
                f"Line number must be 0-{self.MAX_LINES - 1}, got {line_num}"
            )

        y_pos = line_num * self.LINE_HEIGHT
        # Fill a rectangle covering the entire line width
        self.display.fill_rect(0, y_pos, self.WIDTH, self.LINE_HEIGHT, 0)

    def update_line(self, line_num, text):
        """
        Update a single line without clearing the entire display.

        Args:
            line_num: Line number (0-3)
            text: Text to display
        """
        self.clear_line(line_num)
        self.text(line_num, text)
        self.show()


# Example usage in main.py:
# from display_manager import DisplayManager
#
# display = DisplayManager()
#
# # Method 1: Draw multiple lines at once
# display.draw([
#     "WiFi Connected",
#     "IP: 192.168.1.100",
#     "Motor: Ready",
#     "Speed: 0%"
# ])
#
# # Method 2: Clear and draw individually
# display.clear()
# display.text(0, "Status: OK")
# display.text(1, "Temp: 45C")
# display.show()
#
# # Method 3: Update single line
# display.update_line(3, "Speed: 100%")
