from domain.entities.item import Item


class Food(Item):
    """
    Класс элексира

    :param string item_type: тип для дольнейшего сохранения
    """
    item_type = "food"

    def __init__(self, name, heal_amount, description=""):
        super().__init__(
            name=name, item_type="food", description=description, hp_bonus=heal_amount
        )
        self.heal_amount = heal_amount
        self.char = "%"

    def on_pickup(self, player, level):
        return super().on_pickup(player, level)

    def use(self, player, level=None):
        player.stats.heal(self.hp_bonus)
        player.remove_item(self)
        return f"You eat {self.name} and restore {self.hp_bonus} HP."

    def to_dict(self):
        return {
            "type": "food",
            "name": self.name,
            "heal_amount": self.heal_amount,
            "x": getattr(self, "x", None),
            "y": getattr(self, "y", None),
        }

    @classmethod
    def from_dict(cls, data):
        item = cls(data["name"], data["heal_amount"])
        item.x = data.get("x")
        item.y = data.get("y")
        return item
