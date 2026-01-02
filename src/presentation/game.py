import curses
from .base import BaseScreen

class GameScreen(BaseScreen):
    def __init__(self, manager) -> None:
        super().__init__(manager)

    def draw(self, stdscr):
        stdscr.clear()
        h, w = stdscr.getmaxyx()

        title = "Game (Empty for now)"
        stdscr.addstr(1, (w - len(title)) // 2, title, curses.A_BOLD)

        stdscr.addstr(h // 2, w // 2 - 10, "Here will be the dungeon")

        stdscr.addstr(h - 2, 2, "Press ESC or P to pause")
        stdscr.refresh()


    def handle_input(self, key):
        if key in [27, ord('p'), ord('P')]:
            self.manager.screen = PauseMenuScreen(self.manager, game=self)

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
                self.manager.screen = GameScreen(self.manager)

            # Exit to main menu
            elif option == 2:
                from .menu import MenuScreen
                self.manager.screen = MenuScreen(self.manager)
