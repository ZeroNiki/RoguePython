import curses
from .base import BaseScreen
from .controller import PlayerController
from .colors import COLOR_MAP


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
        self.controller = PlayerController(game_state, self.manager)

        self._init_colors()

    def _init_colors(self):
        curses.start_color()
        curses.use_default_colors()

        self.color_pairs = {}
        pair_id = 1

        for name, curses_color in COLOR_MAP.items():
            curses.init_pair(pair_id, curses_color, -1)
            self.color_pairs[name] = curses.color_pair(pair_id)
            pair_id += 1

    def draw_entity(self, stdscr, entity):
        color_name = getattr(entity, "color", "WHITE")
        color = self.color_pairs.get(color_name, curses.A_NORMAL)

        stdscr.addch(entity.y, entity.x, entity.char, color | curses.A_BOLD)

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

        #: отрисовка карты и врагов
        for y in range(level.height):
            for x in range(level.width):
                if not level.explored[y][x]:
                    stdscr.addch(y, x, " ")
                    continue

                if not level.visible[y][x]:
                    stdscr.addch(y, x, level.tiles[y][x])
                    continue

                if (x, y) == (player.x, player.y):
                    self.draw_entity(stdscr, player)
                    continue

                enemy = next((e for e in level.enimies if (x, y) == (e.x, e.y)), None)

                if enemy:
                    if getattr(enemy, "invisible", False):
                        continue
                    self.draw_entity(stdscr, enemy)
                    continue

                item = next(
                    (i for i in level.items if (i.x, i.y) == (x, y)),
                    None
                )

                item = next((i for i in level.items if (i.x, i.y) == (x, y)), None)
                if item:
                    color_map = {
                        "food": "GREEN",
                        "elixir": "BLUE",
                        "scroll": "YELLOW",
                        "weapon": "RED",
                        "treasure": "MAGENTA"
                    }
                    color = self.color_pairs.get(color_map.get(item.item_type, "WHITE"), curses.A_NORMAL)
                    stdscr.addch(y, x, getattr(item, "char", "?"), color)
                    continue

                stdscr.addch(y, x, level.tiles[y][x])

        #: Информационный интерфейс
        hud_start_y = 0
        hud_start_x = level.width + 2
        hud_start_x = level.width + 2
        stdscr.addstr(hud_start_y, hud_start_x, "PLAYER INFO", curses.A_BOLD)
        stdscr.addstr(hud_start_y + 2, hud_start_x, f"Name: {player.name}")
        stdscr.addstr(
            hud_start_y + 3, hud_start_x, f"HP: {player.stats.hp}/{player.stats.max_hp}"
        )
        stdscr.addstr(hud_start_y + 4, hud_start_x, f"Attack: {player.stats.attack}")
        stdscr.addstr(hud_start_y + 5, hud_start_x, f"Defense: {player.stats.defense}")

        stdscr.addstr(hud_start_y + 10, hud_start_x, "HELP", curses.A_BOLD)
        stdscr.addstr(hud_start_y + 12, hud_start_x, "ESC — back to menu")
        stdscr.addstr(hud_start_y + 14, hud_start_x, "W/A/S/D to move")

        

        hud_y = level.height + 1
        hud_text = (
            f"Floor: {self.game.level_manager.current_floor}/21 | "
            f"Weapon: {player.current_weapon.name if player.current_weapon else 'None'} | "
            f"STR: {player.strength} | AGI: {player.agility}"
        )
        stdscr.addstr(hud_y, 0, hud_text)

        hud_y = level.height + 3
        stdscr.addstr(hud_y, 0, "Inventory:", curses.A_BOLD)
        for i, item in enumerate(player.inventory):
            stdscr.addstr(hud_y + i + 1, 0, f"{i+1}. {item.name}")

        if player.effects:
            stdscr.addstr(
                hud_start_y + 8,
                hud_start_x,
                "Effects:"
            )
            for e in player.effects:
                stdscr.addstr(hud_start_y + 9, hud_start_x, f"{e.stat.capitalize()} +{e.amount} ({e.duration})")


        stdscr.addstr(
            hud_start_y + 6,
            hud_start_x,
            f"Treasure: {player.treasure}"
        )

        stdscr.refresh()

    def handle_input(self, key):
        """Обрабатывает ввод клавиш.

        Args:
            key (int): код клавиши.
        """
        if key in [27, ord("p"), ord("P")]:
            from .menu import PauseMenuScreen

            self.manager.screen = PauseMenuScreen(self.manager, game=self)
            return

        self.controller.handle_input(key)
