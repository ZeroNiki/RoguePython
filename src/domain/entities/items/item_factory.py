from domain.entities.items.weapon import Weapon
from domain.entities.items.food import Food
from domain.entities.items.elixir import Elixir
from domain.entities.items.scroll import Scroll


#: Классы и их типы для экспорта из json
ITEM_CLASSES = {
    "weapon": Weapon,
    "food": Food,
    "elixir": Elixir,
    "scroll": Scroll,
}

class ItemFactory:
    """
    Класс для работы с экспортом из json
    """

    @staticmethod
    def from_dict(data):
        t = data["type"]
        x = data.get("x")
        y = data.get("y")

        if t == "food":
            item = Food(data["name"], data["heal_amount"])
        elif t == "elixir":
            item = Elixir(data["name"], data["stat"], data["amount"], data["duration"])
        elif t == "weapon":
            item = Weapon(data["name"], data["damage"], strength_bonus=data.get("strength_bonus", 0))
        elif t == "scroll":
            item = Scroll(data["name"], data["stat"], data["amount"])
        else:
            raise ValueError(f"Unknown item type: {t}")

        if x is not None and y is not None:
            item.x = x
            item.y = y

        return item
