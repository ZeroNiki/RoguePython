from domain.entities.item import Item

class Key(Item):
    """
    Ключ к двери.

    Атрибуты:
        color (str): цвет ключа, совпадает с дверью
        x, y (int): позиция на уровне
    """
    def __init__(self, color: str):
        super().__init__(
            name=f"{color} Key",
            item_type="key",
            description=f"A {color} key to open doors of the same color"
        )
        self.color = color

    def on_pickup(self, player, level=None):
        player.add_item(self)
        return f"You picked up a {self.color} key."
