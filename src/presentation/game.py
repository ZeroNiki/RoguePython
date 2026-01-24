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
        level.compute_fov(player.x, player.y, radius=5)

        map_w = level.width
        hud_start_x = map_w + 2

        #: Карта и прочее дерьмо
        for y in range(level.height):
            for x in range(level.width):
                #: Игрок видит только то, что видно сейчас
                if not level.visible[y][x]:
                    stdscr.addch(y, x, " ")
                    continue

                stdscr.addch(y, x, level.tiles[y][x])

                if (x, y) == (player.x, player.y):
                    self.draw_entity(stdscr, player)
                    continue

                enemy = next((e for e in level.enimies if (x, y) == (e.x, e.y)), None)
                if enemy and not getattr(enemy, "invisible", False):
                    self.draw_entity(stdscr, enemy)
                    continue

                # Предметы
                item = next((i for i in level.items if (i.x, i.y) == (x, y)), None)
                if item:
                    color_map = {
                        "food": "GREEN",
                        "elixir": "BLUE",
                        "scroll": "YELLOW",
                        "weapon": "RED",
                        "treasure": "MAGENTA",
                    }
                    color = self.color_pairs.get(color_map.get(item.item_type, "WHITE"), curses.A_NORMAL)
                    stdscr.addch(y, x, getattr(item, "char", "?"), color)

        #: HUI (HUD) 
        stdscr.addstr(0, hud_start_x, "PLAYER INFO", curses.A_BOLD)
        stdscr.addstr(2, hud_start_x, f"Name: {player.name}")
        stdscr.addstr(3, hud_start_x, f"HP: {player.stats.hp}/{player.stats.max_hp}")
        stdscr.addstr(4, hud_start_x, f"ATK: {player.stats.attack}")
        stdscr.addstr(5, hud_start_x, f"DEF: {player.stats.defense}")
        stdscr.addstr(6, hud_start_x, f"Treasure: {player.treasure}")
        stdscr.addstr(7, hud_start_x, f"Floor: {self.game.level_manager.current_floor}/21")
        stdscr.addstr(8, hud_start_x, f"Weapon: {player.current_weapon.name if player.current_weapon else 'None'}")
        stdscr.addstr(9, hud_start_x, f"STR: {player.strength} | AGI: {player.agility}")

        if player.effects:
            stdscr.addstr(11, hud_start_x, "Effects:", curses.A_BOLD)
            for i, e in enumerate(player.effects):
                stdscr.addstr(12 + i, hud_start_x, f"{e.stat.capitalize()} +{e.amount} ({e.duration})")

        inv_y = 12 + len(player.effects) + 1
        stdscr.addstr(inv_y, hud_start_x, "Inventory:", curses.A_BOLD)
        for i, item in enumerate(player.inventory):
            stdscr.addstr(inv_y + i + 1, hud_start_x, f"{i+1}. {item.name}")

        legend_y = level.height + 1
        stdscr.addstr(legend_y, 0, "Legend: @=Player, E=Exit, <=Up, >=Down, #:Wall, .=Floor, Colors=Enemies/Items")

        if self.game.level_manager.current_floor == 21:
            stdscr.addstr(legend_y + 2, 0, "Reach 'E' to finish the dungeon!", curses.A_BOLD)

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
