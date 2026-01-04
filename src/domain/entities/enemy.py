from .actor import Actor 
from .stats import Stats

class Enemy(Actor):
    """Класс врага."""

    def __init__(self, x, y, name="Goblin") -> None:
        """
        Инициализация врага с базовыми характеристиками.

        :param x: координата X
        :param y: координата Y
        :param name: имя врага (по умолчанию 'Goblin')
        """
        stats = Stats(
            hp=10,
            attack=3,
            defense=1
        )
        super().__init__(x, y, "g", name, stats)
