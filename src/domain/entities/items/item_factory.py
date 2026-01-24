from domain.entities.items.weapon import Weapon
from domain.entities.items.food import Food
from domain.entities.items.elixir import Elixir
from domain.entities.items.scroll import Scroll

ITEM_CLASSES = {
    "weapon": Weapon,
    "food": Food,
    "elixir": Elixir,
    "scroll": Scroll,
}

class ItemFactory:
    @staticmethod
    def from_dict(data: dict):
        item_type = data["type"]
        cls = ITEM_CLASSES.get(item_type)

        if not cls:
            raise ValueError(f"Unknown item type: {item_type}")

        return cls.from_dict(data)
