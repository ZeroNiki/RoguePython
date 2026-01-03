# WARNING: пока пустышка для тестов
class Player:
    """Класс игрока.

    Атрибуты:
        x (int): координата X на карте.
        y (int): координата Y на карте.
    """
    def __init__(self) -> None:
        self.x = 0
        self.y = 0

    def place_on(self, level):
        """Ставит игрока в центр первой комнаты уровня.

        Args:
            level (Level): уровень, на котором спавнится игрок.
        """
        room = level.rooms[0]
        self.x, self.y = level.center(room)
