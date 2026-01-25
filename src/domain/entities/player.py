from .stats import Stats
from .actor import Actor
from .items.weapon import Weapon
from .item import Item


class Player(Actor):
    """Класс игрока с характеристиками, рюкзаком и боевой механикой."""

    def __init__(self, x=0, y=0):
        """
        Инициализация игрока с базовыми характеристиками.

        :param int x: стартовая координата X
        :param int y: стартовая координата Y
        :param Stats stats: базовая стата для игрока hp attack defense и тд
        :param int strength: сила
        :param int agility: ловкость
        :param int max_hp: максимальное hp (в зависимости от эффекта будет увеличиватся)
        :param int hp_lost_on_level: ДЛЯ БАЛАНСА, сколько потерял hp на уровне
        :param int enemies_killed_on_level: ДЛЯ БАЛАНСА, сколько убил на уровне
        :param list effects: Список эффектов от элексира
        :param bool completed: Прошел или нет
        """
        stats = Stats(hp=50, attack=5, defense=2)
        super().__init__(x, y, "@", "Player", stats, "WHITE")

        #: Основные характеристики
        self.strength = 5
        self.agility = 5
        self.max_hp = stats.hp

        #: Сохранение харектеристик на уровне для баланса
        self.hp_lost_on_level = 0
        self.enemies_killed_on_level = 0
        self.turn_on_level = 0

        #: Инвентарь
        self.inventory: list[Item] = []
        self.inventory_limit = 10
        self.current_weapon: Weapon | None = None

        #: Эффекты. От элексира
        self.effects = []

        #: Счётчик золота / сокровищ
        self.treasure = 0

        self.completed = False

    def add_item(self, item: Item) -> bool:
        """Добавляет предмет в инвентарь, если есть место.

        :param item: объект предмета
        :return: True если добавлен, False если инвентарь полный
        """
        if len(self.inventory) >= self.inventory_limit:
            return False
        self.inventory.append(item)
        return True

    def remove_item(self, item: Item) -> bool:
        """Удаляет предмет из инвентаря, если он есть.

        :param item: объект предмета
        :return: True если предмет был удалён, иначе False
        """
        if item in self.inventory:
            self.inventory.remove(item)
            return True
        return False

    def list_inventory(self) -> list[Item]:
        """Возвращает список предметов в инвентаре."""
        return self.inventory

    def equip_weapon(self, weapon: Weapon):
        """Экипирует оружие игрока.

        :param weapon: объект оружия
        """
        self.current_weapon = weapon

    def use_item(self, item: Item):
        """Использует предмет из инвентаря, применяя его бонусы.

        Предмет может изменять силу, ловкость, здоровье или максимальное здоровье.

        :param item: объект предмета
        """
        if item not in self.inventory:
            return False

        self.strength += getattr(item, "strength_bonus", 0)
        self.agility += getattr(item, "agility_bonus", 0)

        if getattr(item, "hp_bonus", 0):
            self.stats.heal(item.hp_bonus)

        if getattr(item, "max_hp_bonus", 0):
            self.max_hp += item.max_hp_bonus
            self.stats.max_hp = self.max_hp
            self.stats.hp = min(self.stats.hp + item.max_hp_bonus, self.max_hp)

        self.remove_item(item)
        return True

    def is_alive(self):
        """Проверяет жив ли игрок.

        :return: True если здоровье > 0, иначе False
        """
        return self.stats.hp > 0

    def gain_gold(self, amount: int):
        """Добавляет сокровища игроку.

        :param amount: количество золота
        """
        self.gold += amount

    def add_treasure(self, value):
        self.treasure += value

    def load_from_save(self, data):
        self.stats.hp = data["hp"]
        self.stats.max_hp = data["max_hp"]

        self.strength = data["strength"]
        self.agility = data["agility"]
        self.gold = data["gold"]

    def add_effect(self, effect):
        effect.apply(self)
        self.effects.append(effect)

    def tick_effects(self):
        expired = []
        for effect in self.effects:
            effect.duration -= 1
            if effect.duration <= 0:
                effect.remove(self)
                expired.append(effect)

        for e in expired:
            self.effects.remove(e)

    def use_item(self, item: Item):
        """Использует предмет из инвентаря."""
        if item not in self.inventory:
            return False

        from domain.entities.items.elixir import TemporaryEffect

        # Временные эффекты (эликсиры)
        for stat_name in ["strength", "agility", "max_hp"]:
            bonus = getattr(item, f"{stat_name}_bonus", 0)
            if bonus:
                effect = TemporaryEffect(
                    stat=stat_name, amount=bonus, duration=getattr(item, "duration", 10)
                )
                self.add_effect(effect)

        # Еда: восстанавливает здоровье сразу
        if getattr(item, "hp_bonus", 0):
            self.stats.heal(item.hp_bonus)

        # Свитки: постоянное увеличение характеристик
        if getattr(item, "permanent_stat", None):
            setattr(
                self,
                item.permanent_stat,
                getattr(self, item.permanent_stat) + item.permanent_amount,
            )
            if item.permanent_stat == "max_hp":
                self.stats.max_hp = self.max_hp
                self.stats.hp = min(self.stats.hp + item.permanent_amount, self.max_hp)

        self.remove_item(item)
        return True

    def to_dict(self):
        return {
            "name": self.name,
            "hp": self.stats.hp,
            "max_hp": self.stats.max_hp,
            "strength": self.strength,
            "agility": self.agility,
            "treasure": self.treasure,
            "weapon": self.current_weapon.to_dict() if self.current_weapon else None,
            "inventory": [item.to_dict() for item in self.inventory],
            "effects": [
                {
                    "stat": e.stat,
                    "amount": e.amount,
                    "duration": e.duration,
                }
                for e in getattr(self, "effects", [])
            ],
        }

    def from_dict(self, data):
        self.name = data.get("name", self.name)
        self.stats.hp = data["hp"]
        self.stats.max_hp = data["max_hp"]
        self.strength = data["strength"]
        self.agility = data["agility"]
        self.treasure = data["treasure"]

        self.inventory.clear()

        from domain.entities.items.item_factory import ItemFactory

        for item_data in data.get("inventory", []):
            self.inventory.append(ItemFactory.from_dict(item_data))

        if data.get("weapon"):
            weapon = ItemFactory.from_dict(data["weapon"])
            self.current_weapon = weapon

        # эффекты
        self.effects = []
        from domain.entities.items.elixir import TemporaryEffect

        for e in data.get("effects", []):
            self.effects.append(
                TemporaryEffect(e["stat"], e["amount"], e["duration"])
            )
