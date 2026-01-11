from typing import Tuple


class Entity:
    """Базовый класс для всех сущностей на карте.

    Атрибуты:
        x (int): координата X на уровне.
        y (int): координата Y на уровне.
        char (str): символ для отображения на карте.
        name (str): имя сущности.
    """

    def __init__(self, x, y, char, name, color) -> None:
        """
        Инициализация сущности.

        :param x: начальная координата X
        :param y: начальная координата Y
        :param char: символ для отображения
        :param name: имя сущности
        """
        self.x = x
        self.y = y
        self.char = char
        self.name = name
        self.color = color

    def move(self, dx: int, dy: int) -> None:
        """Перемещает сущность на карте относительно текущей позиции.

        :param dx: смещение по X
        :param dy: смещение по Y
        """
        self.x += dx
        self.y += dy

    def place(self, x, y):
        """Устанавливает сущность в конкретную позицию.

        :param x: координата X
        :param y: координата Y
        """
        self.x = x
        self.y = y

    def get_position(self) -> Tuple[int, int]:
        """Возвращает текущую позицию сущности.

        :return: кортеж (x, y)
        """
        return (self.x, self.y)
