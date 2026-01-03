import curses
from .base import BaseScreen
from .state import GameState

class GameScreen(BaseScreen):
    def __init__(self, manager, game_state) -> None:
        super().__init__(manager)
        self.game = game_state

    def draw(self, stdscr):
        stdscr.clear()
        curses.curs_set(0)
        level = self.game.dungeon.get_current_level()
        player = self.game.player

        for y in range(level.height):
            for x in range(level.width):
                if x == player.x and y == player.y:
                    ch = "@"
                else:
                    ch = level.tiles[y][x]

                stdscr.addch(y, x, ch)

        stdscr.addstr(level.height + 1, 0, "ESC — back to menu")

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
                state = GameState()
                self.manager.screen = GameScreen(self.manager, state)

            # Exit to main menu
            elif option == 2:
                from .menu import MenuScreen
                self.manager.screen = MenuScreen(self.manager)
