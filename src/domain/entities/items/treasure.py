from domain.entities.item import Item


class Treausre(Item):
    """
    Сокровище.
    Даёт очки и влияет на итоговый рейтинг.
    """

    def __init__(self, value: int):
        self.name = "Treasure"
        self.value = value

    def __repr__(self):
        return f"Treasure(value={self.value})"
