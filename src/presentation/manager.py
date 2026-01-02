import curses
from .menu import MenuScreen

class ScreenManager:
    def __init__(self):
        self.screen = MenuScreen(self)
        self.running = True

    def message(self, text):
        self.temp_message = text

    def loop(self, stdscr):
        while self.running:
            self.screen.draw(stdscr)

            if hasattr(self, "temp_message"):
                stdscr.addstr(1, 2, f"[INFO] {self.temp_message}")
                del self.temp_message

            key = stdscr.getch()
            self.screen.handle_input(key)
