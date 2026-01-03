import curses

class PlayerController:
    """Контроллер игрока: обрабатывает ввод и перемещение.

    Атрибуты:
        game (GameState): объект состояния игры
    """
    def __init__(self, game_state) -> None:
        """Инициализация контроллера.

        Args:
            game_state (GameState): состояние игры.
        """
        self.game = game_state

    def handle_input(self, key):
        """Обрабатывает нажатие клавиши и двигает игрока.

        Args:
            key (int): код клавиши, полученный от curses.
        """
        dx, dy = 0, 0

        if key == curses.KEY_UP or key in (ord('w'), ord('W')):
            dy = -1
        elif key == curses.KEY_DOWN or key in (ord('s'), ord('S')):
            dy = 1
        elif key == curses.KEY_LEFT or key in (ord('a'), ord('A')):
            dx = -1
        elif key == curses.KEY_RIGHT or key in (ord('d'), ord('D')):
            dx = 1

        self.move_player(dx, dy)


    def move_player(self, dx, dy):
        """Двигает игрока, проверяя стены и границы.

        Args:
            dx (int): смещение по X.
            dy (int): смещение по Y.
        """
        level = self.game.dungeon.get_current_level()
        player = self.game.player

        new_x = player.x + dx
        new_y = player.y + dy

        if new_x < 0 and new_x > level.width:
            return
        if new_y < 0 and new_y > level.width:
            return

        if level.tiles[new_y][new_x] == level.WALL:
            return

        player.x = new_x
        player.y = new_y

    def try_go_up(self):
        level = self.game.dungeon.get_current_level()
        player = self.game.player

        if (player.x, player.y) == level.stairs_down:
            new_level = self.game.dungeon.go_down()
            player.x, player.y = new_level.stairs_up
            new_level.reset_visability()
            new_level.reveal_around(player.x, player.y)

    def try_go_down(self):
        level = self.game.dungeon.get_current_level()
        player = self.game.player

        if (player.x, player.y) == level.stairs_up:
            new_level = self.game.dungeon.go_down()
            player.x, player.y = new_level.stairs_down
            new_level.reset_visability()
            new_level.reveal_around(player.x, player.y)
