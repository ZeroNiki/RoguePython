from domain.entities.player import Player
from domain.world.corridor import Corridor
from domain.world.room import Room
from domain.entities.enemies.registry import ENEMY_TYPES

import random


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
        self.player = None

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
        self.spawn_enemies()
        self.spawn_items()
        # self.spawn_food(count=5)
        # self.spawn_elixirs()
        # self.spawn_scrolls()
        # self.spawn_weapons(count=3)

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

    def spawn_enemies(self):
        """
        Спавн врагов на уровне с учетом сложности этажа.

        Логика:
        - Каждый этаж имеет budget = 3 + floor_index * 2
        - Враги имеют danger_cost и spawn_weight
        - Пока есть бюджет, добавляем случайного врага, который подходит по этажу
        """

        from domain.entities.enemies.registry import ENEMY_TYPES

        if not self.rooms or len(self.rooms) <= 1:
            return

        floor_index = getattr(self, "floor_index", 1)
        danger_budget = 3 + floor_index * 2

        available_enemies = [
            e for e in ENEMY_TYPES
            if getattr(e, "min_floor", 1) <= floor_index <= getattr(e, "max_floor", 21)
        ]

        safe_rooms = self.rooms[1:]

        enemies_spawned = 0
        attempts = 0

        while danger_budget > 0 and attempts < 1000:
            attempts += 1
            if not available_enemies:
                break


            #: Выбираем врага по весу
            weights = [getattr(e, "spawn_weight", 1) for e in available_enemies]
            enemy_type = random.choices(available_enemies, weights=weights, k=1)[0]

            #: Если стоимость врага больше оставшегося бюджета — пропускаем
            cost = getattr(enemy_type, "danger_cost", 1)
            if cost > danger_budget:
                continue

            #: Выбираем случайную комнату
            room = random.choice(safe_rooms)
            x = random.randint(room.x1 + 1, room.x2 - 2)
            y = random.randint(room.y1 + 1, room.y2 - 2)

            #: Проверка на занятость
            if any(e.x == x and e.y == y for e in self.enimies):
                continue

            #: Спавним врага
            enemy = enemy_type.spawn(x, y)
            enemy.current_room = room
            self.enimies.append(enemy)

            #: Уменьшаем бюджет
            danger_budget -= cost
            enemies_spawned += 1

        return enemies_spawned

    def spawn_items(self):
        """
        Спавн предметов по бюджету и этажу (аналог enemies).
        """
        from domain.entities.items.registry import ITEM_TYPES

        if not self.rooms:
            return

        floor = self.floor_index
        item_budget = 4 + floor

        available_items = [
            i for i in ITEM_TYPES
            if i["min_floor"] <= floor <= i["max_floor"]
        ]

        attempts = 0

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
            #: горизонт → вертикаль
            for x in range(min(x1, x2), max(x1, x2) + 1):
                corridor_tiles.append((x, y1))

            for y in range(min(y1, y2), max(y1, y2) + 1):
                corridor_tiles.append((x2, y))
        else:
            #: вертикаль → горизонт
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
                return False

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

    def spawn_food(self, count=5):
        from domain.entities.items.food import Food

        if not self.rooms:
            return

        for _ in range(count):
            room = random.choice(self.rooms)
            x = random.randint(room.x1 + 1, room.x2 - 2)
            y = random.randint(room.y1 + 1, room.y2 - 2)

            if any(
                (x, y) == ent.get_position() for ent in self.entities + self.enimies
            ):
                continue

            food = Food(
                name="Meat",
                heal_amount=random.randint(3, 7),
                description="Looks edible.",
            )
            food.x = x
            food.y = y

            self.items.append(food)

    def spawn_elixirs(self, count=3):
        from domain.entities.items.elixir import Elixir

        for _ in range(count):
            room = random.choice(self.rooms)
            x = random.randint(room.x1 + 1, room.x2 - 2)
            y = random.randint(room.y1 + 1, room.y2 - 2)

            if any((x, y) == (i.x, i.y) for i in self.items):
                continue

            elixir = random.choice(
                [
                    Elixir("Elixir of Strength", "strength", 2, 10),
                    Elixir("Elixir of Agility", "agility", 2, 10),
                    Elixir("Elixir of Vitality", "max_hp", 5, 10),
                ]
            )

            elixir.x = x
            elixir.y = y
            self.items.append(elixir)

    def spawn_scrolls(self, count=2):
        from domain.entities.items.scroll import Scroll

        for _ in range(count):
            room = random.choice(self.rooms)
            x = random.randint(room.x1 + 1, room.x2 - 2)
            y = random.randint(room.y1 + 1, room.y2 - 2)

            if any((x, y) == (i.x, i.y) for i in self.items):
                continue

            scroll = random.choice(
                [
                    Scroll("Scroll of Strength", "strength", 2),
                    Scroll("Scroll of Agility", "agility", 2),
                    Scroll("Scroll of Vitality", "max_hp", 5),
                ]
            )

            scroll.x = x
            scroll.y = y
            self.items.append(scroll)

    def spawn_weapons(self, count=3):
        """
        Размещает оружие в случайных комнатах уровня.
        """
        from domain.entities.items.weapon import Weapon

        if not self.rooms:
            return

        for _ in range(count):
            room = random.choice(self.rooms)
            x = random.randint(room.x1 + 1, room.x2 - 2)
            y = random.randint(room.y1 + 1, room.y2 - 2)

            # Проверка на занятость
            if any(
                (x, y) == ent.get_position() for ent in self.entities + self.enimies
            ):
                continue
            if any((x, y) == (i.x, i.y) for i in self.items):
                continue

            weapon = Weapon(
                name=random.choice(["Short Sword", "Long Sword", "Axe", "Dagger"]),
                damage=random.randint(3, 7),
                description="A weapon to increase your damage.",
                strength_bonus=random.randint(1, 3),
            )
            weapon.x = x
            weapon.y = y

            self.items.append(weapon)
