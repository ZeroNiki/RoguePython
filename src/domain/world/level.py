from domain.entities.player import Player
from domain.entities.enemy import Enemy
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

    def __init__(self, width, height, max_rooms=10, min_size=4, max_size=8, enemy_count=7) -> None:
        self.width = width
        self.height = height

        #: Двумерный массив тайлов карты
        self.tiles = [[self.WALL for _ in range(width)] for _ in range(height)]

        #: Список сгенерированных комнат (x1, y1, x2, y2)
        self.rooms = []

        #: Матрица видимости для тумана войны
        self.visible = [[False for _ in range(width)] for _ in range(height)]

        #: Информация об сущностях
        self.enimies = []
        self.entities = []
        self.player = None

        self.stairs_up = None
        self.stairs_down = None
        self.visability = None

        self.generate(max_rooms, min_size, max_size)
        self.place_stairs()
        self.spawn_enemies(count=enemy_count)

    def generate(self, max_rooms, min_size, max_size):
        """
        Генерирует набор комнат и соединяющих их коридоров.

        :param int max_rooms: максимум комнат
        :param int min_size: минимальный размер комнаты
        :param int max_size: максимальный размер комнаты
        """
        for _ in range(max_rooms):
            w = random.randint(min_size, max_size)
            h = random.randint(min_size, max_size)

            x = random.randint(1, self.width - w - 1)
            y = random.randint(1, self.height - h - 1)

            new_room = (x, y, x + w, y + h)

            #: если пересекается — пропускаем комнату
            if self.intersect(new_room):
                continue

            #: вырезаем пол комнаты
            self.carve_room(*new_room)

            #: соединяем с предыдущей комнатой
            if self.rooms:
                (p_x, p_y) = self.center(self.rooms[-1])
                (n_x, n_y) = self.center(new_room)

                #: случайно сначала по X затем Y или наоборот
                if random.random() < 0.5:
                    self.carve_h(p_x, n_x, p_y)
                    self.carve_v(p_y, n_y, n_x)
                else:
                    self.carve_v(p_y, n_y, p_x)
                    self.carve_h(p_x, n_x, n_y)

            self.rooms.append(new_room)

    def spawn_enemies(self, count=7):
        for _ in range(count):
            while True:
                x = random.randint(1, self.width - 2)
                y = random.randint(1, self.height - 2)

                #: только по полу
                if self.tiles[y][x] != self.FLOOR:
                    continue

                #: не на лестницах
                if (x, y) == self.stairs_up or (x, y) == self.stairs_down:
                    continue

                #: создаем врага
                enemy = Enemy(x, y)
                self.enimies.append(enemy)
                break

    def place_player(self, player: Player):
        self.player = player
        x, y = self.center(self.rooms[0])
        player.place(x, y)
        self.entities.append(player)

    def carve_room(self, x1, y1, x2, y2):
        """
        Создает прямоугольную комнату, заменяя стены полом.

        :param int x1: левая координата
        :param int y1: верхняя координата
        :param int x2: правая координата
        :param int y2: нижняя координата
        """
        for y in range(y1, y2):
            for x in range(x1, x2):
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

    def intersect(self, new):
        """
        Проверяет пересечение комнаты с существующими.

        :param tuple new: новая комната (x1, y1, x2, y2)
        :return: True если пересекается
        :rtype: bool
        """
        x1, y1, x2, y2 = new
        for x3, y3, x4, y4 in self.rooms:
            if (x1 <= x4 and x2 >= x3 and y1 <= y4 and y2 >= y3):
                return True
        return False

    def center(self, room):
        """
        Возвращает центр комнаты.

        :param tuple room: (x1, y1, x2, y2)
        :return: координаты центра (x, y)
        :rtype: tuple[int, int]
        """
        x1, y1, x2, y2 = room
        return (x1 + x2) // 2, (y1 + y2) // 2

    def print_ascii(self):
        """
        Печатает карту уровня в консоль в виде ASCII.
        """
        for row in self.tiles:
            print("".join(row))

    def reveal_around(self, x, y, radius=5):
        """
        Открывает клетки вокруг позиции игрока (туман войны).

        :param int x: координата X игрока
        :param int y: координата Y игрока
        :param int radius: радиус видимости
        """
        for dy in range(-radius, radius + 1):
            for dx in range(-radius, radius + 1):
                nx, ny = x + dx, y + dy
                if 0 <= nx < self.width and 0 <= ny < self.height:
                    self.visible[ny][nx] = True

    def reset_visability(self):
        self.visability = [
            [False for _ in range(self.width)]
            for _ in range(self.height)
        ]


    def place_stairs(self):
        first_room = self.rooms[0]
        last_room = self.rooms[-1]

        self.stairs_up = self.center(first_room) 
        self.stairs_down = self.center(last_room) 

        ux, uy = self.stairs_up
        dx, dy = self.stairs_down

        self.tiles[uy][ux] = '<'
        self.tiles[dy][dx] = '>'

    def update_enemies(self):
        """
        Обновляет положение все врагов на уровне.
        Логика этого говнокода такова: враг движается к игроку на 1 клетку по X или Y
        """
        if self.player is None:
            return

        px, py = self.player.get_position()

        for enemy in self.enimies:
            ex, ey = enemy.get_position()
            dx = dy = 0

            #: Двигаемся по X, если горизонтальное расстояние больше вертикального 
            if abs(px - ex) > abs(py - ey):
                dx = 1 if px > ex else -1
            else:
                dy = 1 if py > ey else -1

            #: проверка на стенку
            new_x, new_y = ex + dx, ey + dy
            if 0 <= new_x < self.width and 0 <= new_y < self.height:
                if self.tiles[new_y][new_x] != self.WALL:
                    occupied = any(
                        ent.get_position() == (new_x, new_y) for ent in self.entities + self.enimies
                        if ent != enemy
                    )
                    if not occupied:
                        enemy.place(new_x, new_y)
