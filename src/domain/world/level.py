import random

class Level:
    WALL = "#"
    FLOOR = "."

    def __init__(self, width, height, max_rooms=10, min_size=4, max_size=8) -> None:
        self.width = width
        self.height = height

        self.tiles = [[self.WALL for _ in range(width)] for _ in range(height)]
        self.rooms = []
        self.visible = [[False for _ in range(width)] for _ in range(height)]

        self.generate(max_rooms, min_size, max_size)

    def generate(self, max_rooms, min_size, max_size):
        for _ in range(max_rooms):
            w = random.randint(min_size, max_size)
            h = random.randint(min_size, max_size)

            x = random.randint(1, self.width - w - 1)
            y = random.randint(1, self.height - h - 1)

            new_room = (x, y, x + w, y + h)

            if self.intersect(new_room):
                continue

            self.carve_room(*new_room)

            if self.rooms:
                (p_x, p_y) = self.center(self.rooms[-1]) 
                (n_x, n_y) = self.center(new_room) 

                if random.random() < 0.5:
                    self.carve_h(p_x, n_x, p_y)
                    self.carve_v(p_y, n_y, n_x)
                else:
                    self.carve_v(p_y, n_y, p_x)
                    self.carve_h(p_x, n_x, n_y)

            self.rooms.append(new_room)


    def carve_room(self, x1, y1, x2, y2):
        for y in range(y1, y2):
            for x in range(x1, x2):
                self.tiles[y][x] = self.FLOOR

    def carve_h(self, x1, x2, y):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            self.tiles[y][x] = self.FLOOR

    def carve_v(self, y1, y2, x):
        for y in range(min(y1, y2), max(y1, y2) + 1):
            self.tiles[y][x] = self.FLOOR

    def intersect(self, new):
        x1, y1, x2, y2 = new
        for x3, y3, x4, y4 in self.rooms:
            if (x1 <= x4 and x2 >= x3 and y1 <= y4 and y2 >= y3):
                return True
        return False

    def center(self, room):
        x1, y1, x2, y2 = room
        return (x1 + x2) // 2, (y1 + y2) // 2

    def print_ascii(self):
        for row in self.tiles:
            print("".join(row))

    def reveal_around(self, x, y, radius=5):
        """Открывает клетки вокруг позиции игрока.

        Args:
            x (int): координата X игрока.
            y (int): координата Y игрока.
            radius (int, optional): радиус видимости. Defaults to 5.
        """
        for dy in range(-radius, radius + 1):
            for dx in range(-radius, radius + 1):
                nx, ny = x + dx, y + dy
                if 0 <= nx < self.width and 0 <= ny < self.height:
                    self.visible[ny][nx] = True
