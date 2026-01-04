import curses
from .base import BaseScreen
from .controller import PlayerController

class GameScreen(BaseScreen):
    """Экран игры для curses: рисует карту и игрока."""

    def __init__(self, manager, game_state) -> None:
        """
        Args:
            manager (ScreenManager): менеджер экранов.
            game_state (GameState): текущее состояние игры.
        """
        super().__init__(manager)
        self.game = game_state
        self.controller = PlayerController(game_state)

    def draw(self, stdscr):
        """Рисует карту и игрока на экране.

        Args:
            stdscr (curses.window): основное окно curses.
        """
        stdscr.clear()
        curses.curs_set(0)
        level = self.game.level_manager.get_current_level()
        player = self.game.player
        level.reveal_around(player.x, player.y, radius=5)

        for y in range(level.height):
            for x in range(level.width):
                if not level.visible[y][x]:
                    ch = " "
                else:
                    if (x, y) == (player.x, player.y):
                        ch = player.char 
                    else:
                        enemy = next((e for e in level.enimies if (x, y) == (e.x, e.y)), None)
                        if enemy:
                            ch = enemy.char
                        else:
                            ch = level.tiles[y][x]

                stdscr.addch(y, x, ch)

        stdscr.addstr(level.height + 1, 0, "ESC — back to menu")

        stdscr.refresh()


    def handle_input(self, key):
        """Обрабатывает ввод клавиш.

        Args:
            key (int): код клавиши.
        """
        if key in [27, ord('p'), ord('P')]:
            from .menu import PauseMenuScreen
            self.manager.screen = PauseMenuScreen(self.manager, game=self)
            return

        self.controller.handle_input(key)
