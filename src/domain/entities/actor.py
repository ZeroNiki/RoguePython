from .entity import Entity
from .stats import Stats


class Actor(Entity):
    """
    Класс для сущностей, которые могут атаковать и иметь характеристики (здоровье, атака, защита).
    """

    def __init__(self, x, y, char, name, stats: Stats, color):
        """
        Инициализация актера.

        :param x: координата X
        :param y: координата Y
        :param char: символ для отображения
        :param name: имя актера
        :param stats: объект Stats с характеристиками
        """
        super().__init__(x, y, char, name, color)
        self.stats = stats

    def attack_target(self, other: "Actor"):
        """
        Атакует другую сущность, учитывая атаку и защиту.

        :param other: цель для атаки (другой Actor)
        :return: фактический урон, нанесенный цели
        """
        base_attack = self.stats.attack

        weapon_damage = 0
        #: если Actor – Player и у него есть оружие
        if hasattr(self, "current_weapon") and self.current_weapon:
            weapon_damage = self.current_weapon.damage

        total_attack = base_attack + weapon_damage

        damage = max(0, total_attack - other.stats.defense)

        other.stats.take_damage(damage)

        return damage
