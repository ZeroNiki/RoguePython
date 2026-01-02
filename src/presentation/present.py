import curses
from .screens import ScreenManager

def main(stdscr):
    curses.curs_set(0)
    stdscr.keypad(True)

    manager = ScreenManager()
    manager.loop(stdscr)
