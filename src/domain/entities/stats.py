class Stats:
    """Класс для хранения характеристик сущности (здоровье, атака, защита)."""

    def __init__(self, hp: int, attack: int, defense: int) -> None:
        """
        Инициализация характеристик сущности.

        :param hp: максимальное и текущее здоровье
        :param attack: сила атаки
        :param defense: защита
        """
        self.max_hp = hp
        self.hp = hp
        self.attack = attack
        self.defense = defense

    def take_damage(self, damage: int) -> int:
        """Наносит урон и уменьшает здоровье сущности.

        :param damage: количество урона
        :return: фактически нанесенный урон (не может быть больше текущего HP)
        """
        actual_damage = min(damage, self.hp)
        self.hp -= actual_damage
        return actual_damage
    
    def heal(self, amount: int) -> int:
        """Восстанавливает здоровье сущности.

        :param amount: количество восстанавливаемого HP
        :return: фактически восстановленное здоровье
        """
        healed = min(amount, self.max_hp - self.hp)
        self.hp += healed
        return healed
    
    def is_alive(self) -> bool:
        """Проверяет, жива ли сущность.

        :return: True, если HP больше 0
        """
        return self.hp > 0
