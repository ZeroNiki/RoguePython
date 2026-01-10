import curses
from .base import BaseScreen
from .game import GameScreen
from .state import GameState

class MenuScreen(BaseScreen):
    """ Главное меню. Появляется При самом запуске

    Аттрибуты:
         manager: мэнеджер окон
    """
    def __init__(self, manager) -> None:
        """ Инициализация класса """
        super().__init__(manager)
        """ Элементы меню """
        self.items = [
            "New game",
            "Resume",
            "Table of records",
            "Exit"
        ]
        """Индекс текущего выделенного пункта меню"""
        self.current = 0


    def draw(self, stdscr):
        """Класс отрисовки который взят из BaseScreen"""
        stdscr.clear()
        curses.curs_set(0)

        """Берем максимум"""
        h, w = stdscr.getmaxyx()

        """Задаем текст для окна"""
        title = "ROGUE 1980 - Python edition"
        """Для корректного отображения без смещения мы должны: 
        max_width отнять от длины текста и поделить на два без остатка
        """
        stdscr.addstr(2, (w - len(title)) // 2, title, curses.A_BOLD)

        help_text = "W/S or ↑/↓ — choise, Enter — apply, Q — exit"
        stdscr.addstr(4, (w - len(title)) // 2, help_text)

        """Цикл выбора окон: текущее выбранное окно будет выделятся
        Выделение это x и y взятый из деления длины текста и его высоты + i
        i - индекс
        item - текст
        """
        for i, item in enumerate(self.items):
            x = h // 2 - len(self.items) // 2 + i
            y = (w - len(item)) // 2

            if i == self.current:
                stdscr.attron(curses.A_REVERSE)
                stdscr.addstr(x, y, item)
                stdscr.attroff(curses.A_REVERSE)
            else:
                stdscr.addstr(x, y, item)

        stdscr.refresh()


    def handle_input(self, key):
        """ Обработка ввода пользователя """
        if key in (ord('q'), ord('Q')):
            self.manager.running = False

        elif key in (curses.KEY_DOWN, ord('s'), ord('S')):
            """Идем вниз"""
            self.current = (self.current + 1) % len(self.items)

        elif key in (curses.KEY_UP, ord('w'), ord('W')):
            """Идем вверх"""
            self.current = (self.current - 1) % len(self.items)

        elif key in (curses.KEY_ENTER, 10, 13):
            option = self.current

            if option == 0:
                self.manager.message("Starting new game...")

                state = GameState()
                self.manager.screen = GameScreen(self.manager, state)
            elif option == 1:
                self.manager.message("Resume game")
                state = GameState()

                if not state.resume_game():
                    self.manager.message("Save not found.")
                    return

                self.manager.screen = GameScreen(self.manager, state)
            elif option == 2:
                self.manager.message("Records...")
                state = GameState()
                leaderboard = state.leaderboard
                top_attempts = leaderboard.get_top_attempts(10)
                self.manager.message("TOP ATTEMPTS:")
                for i, a in enumerate(top_attempts, 1):
                    status = "✓" if a["completed"] else "✗"
                    self.manager.message(
                        f"{i}. {a['player_name']} - Floor: {a['max_floor']} Gold: {a['gold']} Completed: {status}"
                    )
            elif option == 3:
                self.manager.running = False

class PauseMenuScreen(BaseScreen):
    def __init__(self, manager, game):
        super().__init__(manager)
        self.game = game
        self.items = [
            "Resume",
            "New game",
            "Exit to main menu"
        ]
        self.current = 0
        

    def draw(self, stdscr):
        stdscr.clear()
        h, w = stdscr.getmaxyx()

        title = "PAUSED"
        stdscr.addstr(2, (w - len(title)) // 2, title, curses.A_BOLD)

        for i, item in enumerate(self.items):
            x = h // 2 - len(self.items) // 2 + i
            y = (w - len(item)) // 2

            if i == self.current:
                stdscr.attron(curses.A_REVERSE)
                stdscr.addstr(x, y, item)
                stdscr.attroff(curses.A_REVERSE)
            else:
                stdscr.addstr(x, y, item)

        stdscr.refresh()

    def handle_input(self, key):
        if key in (curses.KEY_DOWN, ord('s'), ord('S')):
            self.current = (self.current + 1) % len(self.items)

        elif key in (curses.KEY_UP, ord('w'), ord('W')):
            self.current = (self.current - 1) % len(self.items)

        elif key in (curses.KEY_ENTER, 10, 13):
            option = self.current

            # Resume game
            if option == 0:
                self.manager.screen = self.game

            # New game
            elif option == 1:
                state = GameState()
                self.manager.screen = GameScreen(self.manager, state)

            # Exit to main menu
            elif option == 2:
                from .menu import MenuScreen
                self.manager.screen = MenuScreen(self.manager)
