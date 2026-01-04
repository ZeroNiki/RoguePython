from .stats import Stats
from .actor import Actor
from .items.weapon import Weapon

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

        self.inventory = []
        self.inventory_limit = 10

        self.strength = 5
        self.agility = 5

        self.current_weapon: Weapon | None = None

    def add_item(self, item):
        """Добавляет предмет в инвентарь если есть место."""
        if len(self.inventory) >= self.inventory_limit:
            return False
        self.inventory.append(item)
        return True

    def remove_item(self, item):
        """Удаляет предмет если он есть."""
        if item in self.inventory:
            self.inventory.remove(item)
            return True
        return False

    def list_inventory(self):
        """Возвращает список предметов."""
        return self.inventory

    def equip_weapon(self, weapon: Weapon):
        self.current_weapon = weapon
