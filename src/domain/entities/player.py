from .stats import Stats
from .actor import Actor

class Player(Actor):
    """Класс игрока."""

    def __init__(self, x=0, y=0):
        """
        Инициализация игрока с базовыми характеристиками.

        :param x: стартовая координата X
        :param y: стартовая координата Y
        """
        stats = Stats(
            hp=20,
            attack=5,
            defense=2
        )
        super().__init__(x, y, "@", "Player", stats)

