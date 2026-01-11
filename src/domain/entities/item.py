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
        Что происходит при подборе.
        Переопределяется в наследниках.
        """
        pass
