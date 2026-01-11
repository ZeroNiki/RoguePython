from .actor import Actor
from .stats import Stats


class Enemy(Actor):
    """Класс врага."""

    def __init__(self, x, y, name="Ogr", color="YELLOW") -> None:
        """
        Инициализация врага с базовыми характеристиками.

        :param x: координата X
        :param y: координата Y
        :param name: имя врага (по умолчанию 'Ogr')
        """
        stats = Stats(hp=10, attack=3, defense=1)
        super().__init__(x, y, "O", name, stats, color)
