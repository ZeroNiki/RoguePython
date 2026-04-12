from .actor import Actor


class Enemy(Actor):
    """
    Класс врага наследуемый от Actor. Прописывается базовое поведения для врагов.
    """

    def __init__(self, x, y, name, char, stats, color="YELLOW") -> None:
        """
        Инициализация врага с базовыми характеристиками.

        :param x: координата X
        :param y: координата Y
        :param name: имя врага
        """
        self.strength = 5
        self.agility = 5
        self.treasure_value = 0
        super().__init__(x, y, char, name, stats, color)

    def to_dict(self):
        return {
            "type": self.type.name,
            "x": self.x,
            "y": self.y,
            "hp": self.stats.hp,
        }
