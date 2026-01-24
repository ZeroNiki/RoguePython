from domain.entities.item import Item


class Scroll(Item):
    def __init__(self, name, stat, amount):
        super().__init__(
            name=name, item_type="scroll", description=f"Permanent +{amount} {stat}"
        )
        self.stat = stat  #: "strength", "agility" или "max_hp"
        self.amount = amount
        self.char = "?"

    def on_pickup(self, player, level):
        return super().on_pickup(player, level)

    def use(self, player, level=None):
        if self.stat == "max_hp":
            player.stats.max_hp += self.amount
            player.stats.hp += self.amount
        else:
            setattr(player, self.stat, getattr(player, self.stat) + self.amount)

        player.remove_item(self)
        return f"You read {self.name}. {self.stat.capitalize()} permanently increased by {self.amount}!"

    def to_dict(self):
        return {
            "type": "scroll",
            "name": self.name,
            "stat": self.stat,
            "amount": self.amount,
            "x": getattr(self, "x", None),
            "y": getattr(self, "y", None),
        }

    @classmethod
    def from_dict(cls, data):
        item = cls(data["name"], data["stat"], data["amount"])
        item.x = data.get("x")
        item.y = data.get("y")
        return item
