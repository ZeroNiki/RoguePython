class Item:
    """
    Базовый предмет.

    Attributes:
        name (str): отображаемое имя.
        item_type (str): тип предмета (weapon, food, potion, gold etc).
    """

    def __init__(
        self,
        name: str,
        item_type: str,
        description: str = "",
        strength_bonus: int = 0,
        agility_bonus: int = 0,
        hp_bonus: int = 0,
        max_hp_bonus: int = 0,
        damage: int = 0,
        value: int = 0,
    ) -> None:
        self.name = name
        self.item_type = item_type
        self.description = description

        self.strength_bonus = strength_bonus
        self.agility_bonus = agility_bonus

        self.hp_bonus = hp_bonus
        self.max_hp_bonus = max_hp_bonus

        self.damage = damage
        self.value = value

    def __repr__(self):
        return f"<Item {self.name} ({self.item_type})>"

    def on_pickup(self, player, level):
        """
        Кладет предмет в инвентарь. Эффект не применяется сразу.
        """
        if player.add_item(self):
            return f"You picked up {self.name}."
        else:
            return f"Your inventory is full! Cannot pick up {self.name}."

    def use(self, player):
        """
        Применяет предмет на игроке.
        Возвращает строку с сообщением.
        """
        return "Nothing happens..."

    def to_dict(self):
        """
        BASE (goida) сериализация (работает для 80% предметов)
        """
        data = {
            "type": self.item_type,
            "class": self.__class__.__name__,
            "name": self.name,
            "x": getattr(self, "x", None),
            "y": getattr(self, "y", None),
        }

        for k, v in self.__dict__.items():
            if k in ("char", "color"):
                continue
            if isinstance(v, (int, float, str, bool)):
                data[k] = v

        return data
