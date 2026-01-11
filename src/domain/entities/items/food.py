from domain.entities.item import Item

class Food(Item):
    def __init__(self, name, heal_amount, description=""):
        super().__init__(
            name=name,
            item_type="food",
            description=description,
            hp_bonus=heal_amount
        )
        self.heal_amount = heal_amount
        self.char = "%"

    def on_pickup(self, player, level):
        healed = min(
            self.heal_amount,
            player.stats.max_hp - player.stats.hp
        )
        player.stats.hp += healed
        return f"You eat {self.name} and recover {healed} HP."
