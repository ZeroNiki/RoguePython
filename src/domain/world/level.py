from domain.entities.items.key import Key
from domain.entities.player import Player
from domain.world.corridor import Corridor
from domain.world.room import Room

import random

import logging
import os

os.makedirs("logs", exist_ok=True)

logging.basicConfig(
    filename="logs/level_debug.log",
    filemode="w",
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)

class Level:
    """
    Один уровень (карта подземелья).

    Представляет случайно сгенерированную карту с комнатами и коридорами.
    Используется алгоритм разбиения на прямоугольные комнаты.

    Константы:
        WALL (#): символ стены
        FLOOR (.): символ пола

    :param int width: ширина уровня в тайлах
    :param int height: высота уровня в тайлах
    :param int max_rooms: максимальное количество комнат
    :param int min_size: минимальная ширина/высота комнаты
    :param int max_size: максимальная ширина/высота комнаты
    """

    WALL = "#"
    FLOOR = "."
    DOOR = "+"
    KEY_COLORS = ["RED", "BLUE", "GREEN"]

    def __init__(
        self, width, height, max_rooms=9, min_size=4, max_size=8, floor_index=1
    ) -> None:
        self.width = width
        self.height = height

        self.floor_index = floor_index

        #: Двумерный массив тайлов карты
        self.tiles = [[self.WALL for _ in range(width)] for _ in range(height)]

        #: Список сгенерированных комнат (x1, y1, x2, y2)
        self.rooms = []

        #: Матрица видимости для тумана войны
        self.visible = [[False for _ in range(width)] for _ in range(height)]
        self.explored = [[False for _ in range(width)] for _ in range(height)]

        #: Информация об сущностях
        self.enimies = []
        self.entities = []
        self.player = Player() 

        #: Информации об комнатах и корридорах
        self.rooms = []
        self.corridors = []

        #: Айтемы
        self.items = []

        self.stairs_up = None
        self.stairs_down = None
        self.visability = None

        self.generate(max_rooms, min_size, max_size)
        self.place_stairs()
        self.place_doors_and_keys()
        self.spawn_enemies(self.player)
        self.spawn_items(self.player)

    def generate(self, max_rooms, min_size, max_size):
        """
        Генерирует набор комнат и соединяющих их коридоров.

        :param int max_rooms: максимум комнат
        :param int min_size: минимальный размер комнаты
        :param int max_size: максимальный размер комнаты
        """
        attempts = 0
        while len(self.rooms) < max_rooms and attempts < 100:
            attempts += 1
            w = random.randint(min_size, max_size)
            h = random.randint(min_size, max_size)

            x = random.randint(1, self.width - w - 1)
            y = random.randint(1, self.height - h - 1)

            new_room = Room(x, y, x + w, y + h)

            if self.intersect(new_room):
                continue

            self.carve_room(new_room)

            if self.rooms:
                self.connect_rooms(self.rooms[-1], new_room)

            self.rooms.append(new_room)

    def place_doors_and_keys(self):
        """Ставим двери и ключи правильно, чтобы не было линий и дверей в центре комнаты."""
        self.doors = []
        self.keys = []

        for corridor in self.corridors:
            possible_tiles = []

            for x, y in corridor.tiles:
                adjacent_rooms = []
                for nx, ny in [(x-1,y),(x+1,y),(x,y-1),(x,y+1)]:
                    for room in self.rooms:
                        if room.contains(nx, ny) and room not in adjacent_rooms:
                            adjacent_rooms.append(room)

                #: дверь ставим только если клетка граничит с **ровно двумя разными комнатами**
                if len(adjacent_rooms) == 2:
                    possible_tiles.append((x, y, adjacent_rooms))

            if not possible_tiles:
                continue

            #: выбираем случайную клетку для двери
            dx, dy, connected_rooms = random.choice(possible_tiles)
            color = random.choice(self.KEY_COLORS)
            self.tiles[dy][dx] = self.DOOR
            self.doors.append({"x": dx, "y": dy, "color": color})

            #: ставим ключ в комнату, не связанную с дверью (чтобы нельзя было открыть сразу)
            available_rooms = [r for r in self.rooms if r not in connected_rooms]
            if not available_rooms:
                available_rooms = self.rooms  # на случай маленького уровня

            key_room = random.choice(available_rooms)
            kx = random.randint(key_room.x1+1, key_room.x2-2)
            ky = random.randint(key_room.y1+1, key_room.y2-2)

            key_item = Key(color=color)
            key_item.x = kx
            key_item.y = ky
            self.items.append(key_item)
            self.keys.append(key_item)

    def validate_accessibility(self):
        """Проверка, что каждый ключ может открыть соответствующую дверь без софтлока."""
        from collections import deque

        start_x, start_y = self.center(self.rooms[0])
        visited = [[False for _ in range(self.width)] for _ in range(self.height)]
        queue = deque([(start_x, start_y)])
        obtained_keys = set()

        while queue:
            x, y = queue.popleft()
            if visited[y][x]:
                continue
            visited[y][x] = True

            #: собираем ключ, если он здесь
            for key in self.keys:
                if (key.x, key.y) == (x, y):
                    obtained_keys.add(key.color)

            #: проверяем соседей
            for dx, dy in [(-1,0),(1,0),(0,-1),(0,1)]:
                nx, ny = x + dx, y + dy
                if 0 <= nx < self.width and 0 <= ny < self.height:
                    tile = self.tiles[ny][nx]
                    if tile == self.FLOOR or (self.stairs_up and (x, y) == self.stairs_up) or (self.stairs_down and (x, y) == self.stairs_down):
                        queue.append((nx, ny))
                    elif tile == Level.DOOR:
                        #: дверь доступна только если есть ключ
                        door_color = next((d["color"] for d in self.doors if d["x"] == nx and d["y"] == ny), None)
                        if door_color in obtained_keys:
                            queue.append((nx, ny))

        for door in self.doors:
            if not visited[door["y"]][door["x"]]:
                return False
        return True


    def spawn_enemies(self, player=None):
        """
        Спавн врагов на уровне с учетом сложности этажа.
        Логирует процесс в level_debug.log
        """
        from domain.entities.enemies.registry import ENEMY_TYPES

        if not self.rooms or len(self.rooms) <= 1:
            logger.debug("No rooms available, enemies not spawned")
            return 0

        floor_index = getattr(self, "floor_index", 1)
        danger_budget = 3 + floor_index * 2
        difficulty_modifier = 1.0

        # Проверка игрока, если передан
        if player:
            hp_ratio = player.hp_lost_on_level / max(1, player.stats.max_hp)
            if hp_ratio < 0.2:
                difficulty_modifier = 1.5
            elif hp_ratio > 0.7:
                difficulty_modifier = 0.7
            logger.debug(f"Player hp ratio: {hp_ratio:.2f}, difficulty_modifier={difficulty_modifier}")
        else:
            logger.debug("Player not provided, using default difficulty_modifier=1.0")

        danger_budget = int(danger_budget * difficulty_modifier)
        logger.debug(f"Spawning enemies on floor {floor_index} with budget {danger_budget}")

        available_enemies = [
            e for e in ENEMY_TYPES if getattr(e, "min_floor", 1) <= floor_index <= getattr(e, "max_floor", 21)
        ]
        safe_rooms = self.rooms[1:]
        enemies_spawned = 0
        attempts = 0

        while danger_budget > 0 and attempts < 1000:
            attempts += 1
            if not available_enemies:
                break

            weights = [getattr(e, "spawn_weight", 1) for e in available_enemies]
            enemy_type = random.choices(available_enemies, weights=weights, k=1)[0]
            cost = getattr(enemy_type, "danger_cost", 1)
            if cost > danger_budget:
                continue

            room = random.choice(safe_rooms)
            x = random.randint(room.x1 + 1, room.x2 - 2)
            y = random.randint(room.y1 + 1, room.y2 - 2)

            if any(e.x == x and e.y == y for e in self.enimies):
                continue

            enemy = enemy_type.spawn(x, y)
            enemy.current_room = room
            self.enimies.append(enemy)

            danger_budget -= cost
            enemies_spawned += 1
            logger.debug(f"Spawned {enemy.name} at ({x},{y}), remaining budget: {danger_budget}")

        logger.debug(f"Total enemies spawned: {enemies_spawned}")
        return enemies_spawned


    def spawn_items(self, player=None):
        """
        Спавн предметов по бюджету и этажу (аналог enemies).
        Логирует процесс в level_debug.log
        """
        from domain.entities.items.registry import ITEM_TYPES

        if not self.rooms:
            logger.debug("No rooms available, items not spawned")
            return 0

        floor = self.floor_index
        item_budget = 4 + floor
        logger.debug(f"Spawning items on floor {floor} with budget {item_budget}")

        # Если игрок есть и теряет много HP, добавляем аптечки и эликсиры
        if player:
            hp_ratio = player.hp_lost_on_level / max(1, player.stats.max_hp)
            if hp_ratio > 0.5:
                item_budget += 2
                logger.debug(f"Player hp ratio {hp_ratio:.2f} > 0.5, increased item budget to {item_budget}")

        available_items = [
            i for i in ITEM_TYPES if i["min_floor"] <= floor <= i["max_floor"]
        ]

        attempts = 0
        items_spawned = 0

        while item_budget > 0 and attempts < 500:
            attempts += 1
            if not available_items:
                break

            weights = [i["spawn_weight"] for i in available_items]
            item_def = random.choices(available_items, weights=weights, k=1)[0]

            if item_def["cost"] > item_budget:
                continue

            room = random.choice(self.rooms)
            x = random.randint(room.x1 + 1, room.x2 - 2)
            y = random.randint(room.y1 + 1, room.y2 - 2)

            if any((x, y) == (i.x, i.y) for i in self.items):
                continue

            item = item_def["factory"]()
            item.x = x
            item.y = y
            self.items.append(item)
            item_budget -= item_def["cost"]
            items_spawned += 1

            logger.debug(f"Spawned {item.name} at ({x},{y}), remaining budget: {item_budget}")

        logger.debug(f"Total items spawned: {items_spawned}")
        return items_spawned

    def is_walkable(self, x, y):
        """
        Проверяет, можно ли встать на клетку (не стена и не занята другими сущностями).
        """
        if not (0 <= x < self.width and 0 <= y < self.height):
            return False

        if self.tiles[y][x] == self.WALL:
            return False

        if any(ent.get_position() == (x, y) for ent in self.entities + self.enimies):
            return False

        return True

    def place_player(self, player: Player):
        self.player = player
        x, y = self.center(self.rooms[0])
        player.place(x, y)
        self.entities.append(player)

    def carve_room(self, room: Room):
        """
        Создает прямоугольную комнату, заменяя стены полом.
        """
        for y in range(room.y1, room.y2):
            for x in range(room.x1, room.x2):
                self.tiles[y][x] = self.FLOOR


    def carve_h(self, x1, x2, y):
        """
        Создает горизонтальный коридор.

        :param int x1: начальный X
        :param int x2: конечный X
        :param int y: координата Y коридора
        """
        for x in range(min(x1, x2), max(x1, x2) + 1):
            self.tiles[y][x] = self.FLOOR

    def carve_v(self, y1, y2, x):
        """
        Создает вертикальный коридор.

        :param int y1: начальный Y
        :param int y2: конечный Y
        :param int x: координата X коридора
        """
        for y in range(min(y1, y2), max(y1, y2) + 1):
            self.tiles[y][x] = self.FLOOR

    def intersect(self, new: Room):
        """
        Проверяет пересечение комнаты с существующими.

        :param tuple new: новая комната (x1, y1, x2, y2)
        :return: True если пересекается
        :rtype: bool
        """
        for room in self.rooms:
            if new.intersects(room):
                return True
        return False

    def center(self, room: Room):
        """
        Возвращает центр комнаты.
        """
        return room.center()

    def print_ascii(self):
        """
        Печатает карту уровня в консоль в виде ASCII.
        """
        for row in self.tiles:
            print("".join(row))

    def clear_visibility(self):
        for y in range(self.height):
            for x in range(self.width):
                self.visible[y][x] = False

    def reveal_around(self, x, y, radius=5):
        """
        Открывает клетки вокруг позиции игрока (туман войны).

        :param int x: координата X игрока
        :param int y: координата Y игрока
        :param int radius: радиус видимости
        """
        self.clear_visibility()
        for dy in range(-radius, radius + 1):
            for dx in range(-radius, radius + 1):
                nx, ny = x + dx, y + dy
                if 0 <= nx < self.width and 0 <= ny < self.height:
                    self.visible[ny][nx] = True
                    self.explored[ny][nx] = True

    def reset_visability(self):
        self.visability = [
            [False for _ in range(self.width)] for _ in range(self.height)
        ]

    def place_stairs(self):
        first_room = self.rooms[0]
        last_room = self.rooms[-1]

        self.stairs_up = self.center(first_room)
        self.stairs_down = self.center(last_room)

        ux, uy = self.stairs_up
        dx, dy = self.stairs_down

        self.tiles[uy][ux] = "<"
        self.tiles[dy][dx] = ">"

    def update_enemies(self, game_state=None):
        """
        Обновляет положение все врагов на уровне.
        Логика этого говнокода такова: враг движается к игроку на 1 клетку по X или Y
        """
        if self.player is None:
            return

        for enemy in self.enimies:
            if hasattr(enemy, "ai") and enemy.ai is not None:
                enemy.ai(enemy, game_state)
            else:
                self.default_enemy_move(enemy)

    def default_enemy_move(self, enemy):
        px, py = self.player.get_position()
        ex, ey = enemy.get_position()
        dx = dy = 0

        if abs(px - ex) > abs(py - ey):
            dx = 1 if px > ex else -1
        else:
            dy = 1 if py > ey else -1

        new_x, new_y = ex + dx, ey + dy
        if 0 <= new_x < self.width and 0 <= new_y < self.height:
            if self.tiles[new_y][new_x] != self.WALL:
                occupied = any(
                    ent.get_position() == (new_x, new_y)
                    for ent in self.entities + self.enimies
                    if ent != enemy
                )
                if not occupied:
                    enemy.place(new_x, new_y)

    def connect_rooms(self, room1: Room, room2: Room):
        """Соединяет комнаты"""
        x1, y1 = room1.center()
        x2, y2 = room2.center()

        corridor_tiles = []

        if random.random() < 0.5:
            #: горизонт - вертикаль
            for x in range(min(x1, x2), max(x1, x2) + 1):
                corridor_tiles.append((x, y1))

            for y in range(min(y1, y2), max(y1, y2) + 1):
                corridor_tiles.append((x2, y))
        else:
            #: вертикаль - горизонт
            for y in range(min(y1, y2), max(y1, y2) + 1):
                corridor_tiles.append((x1, y))

            for x in range(min(x1, x2), max(x1, x2) + 1):
                corridor_tiles.append((x, y2))

        for x, y in corridor_tiles:
            self.tiles[y][x] = self.FLOOR

        self.corridors.append(Corridor(corridor_tiles))

    def can_see(self, x1, y1, x2, y2):
        """
        Проверяет, видит ли точка (x1, y1) точку (x2, y2)
        через стены.
        Использует алгоритм Брезенхема для линии.
        """
        dx = x2 - x1
        dy = y2 - y1

        n = max(abs(dx), abs(dy))

        if n == 0:
            return True

        for i in range(1, n + 1):
            xi = x1 + round(dx * i / n)
            yi = y1 + round(dy * i / n)
            if self.tiles[yi][xi] == self.WALL:
                return i == n

        return True

    def distance(self, x1, y1, x2, y2):
        return max(abs(x1 - x2), abs(y1 - y2))

    def step_towards(self, sx, sy, tx, ty):
        dx = 0 if sx == tx else (1 if tx > sx else -1)
        dy = 0 if sy == ty else (1 if ty > sy else -1)

        if abs(tx - sx) > abs(ty - sy):
            return dx, 0
        else:
            return 0, dy

    def kill_enemy(self, enemy):
        if enemy in self.enimies:
            self.enimies.remove(enemy)

        if self.player and getattr(enemy, "treasure_value", 0) > 0:
            self.player.add_treasure(enemy.treasure_value)

    def drop_item_near_player(self, item, player):
        px, py = player.get_position()

        directions = [
            (-1, 0),
            (1, 0),
            (0, -1),
            (0, 1),
            (-1, -1),
            (-1, 1),
            (1, -1),
            (1, 1),
        ]

        random.shuffle(directions)

        for dx, dy in directions:
            x, y = px + dx, py + dy

            if not (0 <= x < self.width and 0 <= y < self.height):
                continue

            if self.tiles[y][x] == self.WALL:
                continue

            if any((x, y) == (i.x, i.y) for i in self.items):
                continue

            if any(
                ent.get_position() == (x, y) for ent in self.entities + self.enimies
            ):
                continue

            item.x = x
            item.y = y
            self.items.append(item)
            return

        #: если места нет — роняем под ноги (fallback)
        item.x, item.y = px, py
        self.items.append(item)

    def compute_fov(self, px, py, radius=5):
        for y in range(self.height):
            for x in range(self.width):
                self.visible[y][x] = False

        for dy in range(-radius, radius + 1):
            for dx in range(-radius, radius + 1):
                x = px + dx
                y = py + dy

                if not (0 <= x < self.width and 0 <= y < self.height):
                    continue

                if dx * dx + dy * dy > radius * radius:
                    continue

                if self.can_see(px, py, x, y):
                    self.visible[y][x] = True
                    self.explored[y][x] = True
