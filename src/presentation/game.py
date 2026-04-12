import math
import curses
from .base import BaseScreen
from .controller import PlayerController
from .colors import COLOR_MAP


class GameScreen(BaseScreen):
    """
    Экран игры для curses. Отвечает за отрисовку карты, игрока, врагов и HUD.

    Атрибуты:
        game (GameState): текущее состояние игры.
        controller (PlayerController): контроллер игрока.
        mode_3d (bool): флаг режима 3D отрисовки.
        color_pairs (dict[str, int]): словарь цветов для curses.
    """

    def __init__(self, manager, game_state) -> None:
        """
        Инициализация игрового экрана.

        :param manager: Менеджер экранов.
        :type manager: ScreenManager
        :param game_state: Текущее состояние игры.
        :type game_state: GameState
        """
        super().__init__(manager)
        self.game = game_state
        self.controller = PlayerController(game_state, self.manager)

        self._init_colors()

        self.mode_3d = False

    def _init_colors(self):
        """
        Инициализация цветовых пар для curses на основе COLOR_MAP.
        """
        curses.start_color()
        curses.use_default_colors()

        self.color_pairs = {}
        pair_id = 1

        for name, curses_color in COLOR_MAP.items():
            curses.init_pair(pair_id, curses_color, -1)
            self.color_pairs[name] = curses.color_pair(pair_id)
            pair_id += 1

    def draw_entity(self, stdscr, entity):
        """
        Отрисовывает сущность (игрока или врага) на экране.

        :param stdscr: окно curses
        :type stdscr: curses.window
        :param entity: объект сущности с атрибутами x, y, char и color
        :type entity: Actor | Enemy | Player
        """
        color_name = getattr(entity, "color", "WHITE")
        color = self.color_pairs.get(color_name, curses.A_NORMAL)

        stdscr.addch(entity.y, entity.x, entity.char, color | curses.A_BOLD)

    def draw(self, stdscr):
        """
        Основной метод отрисовки экрана.

        :param stdscr: окно curses
        :type stdscr: curses.window
        """
        stdscr.clear()
        curses.curs_set(0)
        level = self.game.level_manager.get_current_level()
        player = self.game.player

        if self.mode_3d:
            self.draw_3d_view(stdscr)
            self.draw_2d(stdscr, level, player)
        else:
            self.draw_2d(stdscr, level, player)

        stdscr.refresh()

    def draw_2d(self, stdscr, level, player):
        """
        Рисует карту, игрока, врагов, предметы и HUD.

        :param stdscr: окно curses
        :type stdscr: curses.window
        :param level: текущий уровень
        :type level: Level
        :param player: игрок
        :type player: Player
        """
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
        stdscr.addstr(10, hud_start_x, f"H - weapon | J - food | K - Elexir | E - scroll")

        if player.effects:
            stdscr.addstr(11, hud_start_x, "Effects:", curses.A_BOLD)
            for i, e in enumerate(player.effects):
                stdscr.addstr(12 + i, hud_start_x, f"{e.stat.capitalize()} +{e.amount} ({e.duration})")

        inv_y = 12 + len(player.effects) + 1
        stdscr.addstr(inv_y, hud_start_x, "Inventory:", curses.A_BOLD)
        for i, item in enumerate(player.inventory):
            stdscr.addstr(inv_y + i + 1, hud_start_x, f"{i+1}. {item.name}")

        legend_y = level.height + 1
        if self.game.level_manager.current_floor == 21:
            stdscr.addstr(legend_y + 2, 0, "Reach 'E' to finish the dungeon!", curses.A_BOLD)

        stdscr.refresh()


    def handle_input(self, key):
        """
        Обрабатывает нажатия клавиш.

        :param key: код клавиши
        :type key: int
        """
        if key in [ord("v"), ord("V")]:
            self.mode_3d = not self.mode_3d
            return

        if key in [27, ord("p"), ord("P")]:
            from .menu import PauseMenuScreen

            self.manager.screen = PauseMenuScreen(self.manager, game=self)
            return

        self.controller.handle_input(key, mode_3d=self.mode_3d)


    def draw_3d_view(self, stdscr) -> None:
        """
        Отрисовывает псевдо-3D вид уровня с помощью raycasting.

        Метод реализует простой алгоритм трассировки лучей:
        для каждого столбца экрана испускается луч в пределах поля зрения (FOV),
        который движется вперёд до столкновения со стеной или достижения
        максимальной дистанции.

        Расстояние до стены используется для вычисления высоты вертикального
        среза стены и выбора символа затенения, создающего эффект глубины.

        Args:
            stdscr (curses.window): Окно curses, в которое выполняется отрисовка.

        .. note::
           Алгоритм работает в клеточном пространстве, поэтому позиция игрока
           смещается на 0.5 для попадания в центр тайла.

        .. warning::
           Метод является вычислительно затратным и не оптимизирован для
           больших разрешений терминала.
        """
        level = self.game.level_manager.get_current_level()
        angle = self.controller.player_angle

        #: Позиция игрока в центре клетки
        px, py = self.game.player.x + 0.5, self.game.player.y + 0.5

        height, width = stdscr.getmaxyx()
        fov = math.pi / 3

        for col in range(width):
            #: Угол текущего луча в пределах поля зрения
            ray_angle = angle - fov / 2 + (col / width) * fov

            distance_to_wall = 0.0
            hit_wall = False

            #: Направление луча
            eye_x = math.cos(ray_angle)
            eye_y = math.sin(ray_angle)

            #: Движение луча вперёд до столкновения
            while not hit_wall and distance_to_wall < 20:
                distance_to_wall += 0.1
                test_x = int(px + eye_x * distance_to_wall)
                test_y = int(py + eye_y * distance_to_wall)

                #: Проверка выхода за границы уровня
                if (
                    test_x < 0 or test_x >= level.width
                    or test_y < 0 or test_y >= level.height
                ):
                    hit_wall = True
                    distance_to_wall = 20
                elif level.tiles[test_y][test_x] == level.WALL:
                    hit_wall = True

            #: Вычисление границ стены на экране
            ceiling = int((height / 2.0) - height / distance_to_wall)
            floor = height - ceiling

            ceiling = max(0, min(height - 1, ceiling))
            floor = max(0, min(height - 1, floor))

            #: Затенение в зависимости от расстояния
            shade = (
                "█" if distance_to_wall <= 5 else
                "▓" if distance_to_wall <= 10 else
                "▒" if distance_to_wall <= 15 else
                "░"
            )

            #: Вертикальная отрисовка столбца
            for y in range(height):
                if y < ceiling:
                    char = " "
                elif y <= floor:
                    char = shade
                else:
                    char = "."
                try:
                    stdscr.addch(y, col, char)
                except curses.error:
                    pass
