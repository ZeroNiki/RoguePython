from domain.entities.item import Item


class Treausre(Item):
    """
    Сокровище.
    Даёт очки и влияет на итоговый рейтинг.
    """

    item_type = "treause"

    def __init__(self, value: int):
        super().__init__(
            name="Treasure",
            item_type="treasure",
            description="Valuable loot"
        )
        self.name = "Treasure"
        self.value = value

    def __repr__(self):
        return f"Treasure(value={self.value})"

    def to_dict(self):
        return {
            "type": "treasure",
            "value": self.value
        }

    @classmethod
    def from_dict(cls, data):
        return cls(value=data["value"]) 
