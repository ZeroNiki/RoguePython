import curses

class BaseScreen:
    def __init__(self, manager) -> None:
        self.manager = manager

    def draw(self, stdscr):
        raise NotImplementedError

    def handle_input(self, key):
        raise NotImplementedError


class MenuScreen(BaseScreen):
    def __init__(self, manager) -> None:
        super().__init__(manager)
        self.items = [
            "New game",
            "Resume",
            "Table of records",
            "Exit"
        ]
        self.current = 0


    def draw(self, stdscr):
        stdscr.clear()
        curses.curs_set(0)

        h, w = stdscr.getmaxyx()

        title = "ROGUE 1980 - Python edition"
        stdscr.addstr(2, (w - len(title)) // 2, title, curses.A_BOLD)

        help_text = "W/S or ↑/↓ — choise, Enter — apply, Q — exit"
        stdscr.addstr(4, (w - len(title)) // 2, help_text)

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
        if key in (ord('q'), ord('Q')):
            self.manager.running = False

        elif key in (curses.KEY_DOWN, ord('s'), ord('S')):
            self.current = (self.current + 1) % len(self.items)

        elif key in (curses.KEY_UP, ord('w'), ord('W')):
            self.current = (self.current - 1) % len(self.items)

        elif key in (curses.KEY_ENTER, 10, 13):
            option = self.current

            if option == 0:
                # TODO: подключить экран игры
                self.manager.message("Запуск новой игры...")
            elif option == 1:
                self.manager.message("Продолжение игры (пока заглушка)")
            elif option == 2:
                self.manager.message("Таблица рекордов (пока заглушка)")
            elif option == 3:
                self.manager.running = False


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
