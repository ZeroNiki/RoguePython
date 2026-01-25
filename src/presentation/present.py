import curses
from .manager import ScreenManager


def main(stdscr):
    """
    Тут идет запуск и первая иницилизация. Это начало твоего конца. Готов ли ты рескнуть воин погружаясь в этот говнокод?
    """
    curses.curs_set(0)
    stdscr.keypad(True)

    manager = ScreenManager()
    manager.loop(stdscr)
