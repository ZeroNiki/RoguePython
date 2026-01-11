from domain.entities.item import Item
from domain.entities.effects import Effect

class Elixir(Item):
    def __init__(self, name, stat, amount, duration):
        super().__init__(
            name=name,
            item_type="elixir",
            description=f"+{amount} {stat} for {duration} turns"
        )
        self.stat = stat
        self.amount = amount
        self.duration = duration
        self.char = "!"

    def on_pickup(self, player, level):
        effect = Effect(
            stat=self.stat,
            amount=self.amount,
            duration=self.duration,
            name=self.name
        )
        player.add_effect(effect)
        return f"You drink {self.name}. Effect lasts {self.duration} turns."
