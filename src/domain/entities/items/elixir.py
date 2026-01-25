from domain.entities.item import Item


class Elixir(Item):
    """
    Класс элексира

    :param string item_type: тип для дольнейшего сохранения
    """
    item_type = "elixir"

    def __init__(self, name, stat, amount, duration):
        super().__init__(
            name=name,
            item_type="elixir",
            description=f"Temporarily +{amount} {stat} for {duration} turns",
            **{f"{stat}_bonus": amount},  # strength_bonus, agility_bonus, max_hp_bonus
        )
        self.stat = stat
        self.amount = amount
        self.duration = duration
        self.char = "!"

    def on_pickup(self, player, level):
        return super().on_pickup(player, level)

    def use(self, player, level=None):
        effect = TemporaryEffect(self.stat, self.amount, self.duration)
        player.add_effect(effect)
        player.remove_item(self)
        return f"You drink {self.name}. Effect lasts {self.duration} turns."

    def to_dict(self):
        return {
            "type": "elixir",
            "name": self.name,
            "stat": self.stat,
            "amount": self.amount,
            "duration": self.duration,
            "x": getattr(self, "x", None),
            "y": getattr(self, "y", None),
        }

    @classmethod
    def from_dict(cls, data):
        item = cls(
            data["name"],
            data["stat"],
            data["amount"],
            data["duration"]
        )
        item.x = data.get("x")
        item.y = data.get("y")
        return item

class TemporaryEffect:
    """
    Класс для работы с эффектами

    Поведение:
        - Применяет эффект
        - Удаляет эффект
    """

    def __init__(self, stat, amount, duration):
        self.stat = stat  # "strength", "agility", "max_hp"
        self.amount = amount
        self.duration = duration

    def apply(self, player):
        if self.stat == "max_hp":
            player.max_hp += self.amount
            player.stats.max_hp = player.max_hp
            player.stats.hp += self.amount
        else:
            setattr(player, self.stat, getattr(player, self.stat) + self.amount)

    def remove(self, player):
        if self.stat == "max_hp":
            player.max_hp -= self.amount
            player.stats.max_hp = player.max_hp
            player.stats.hp = min(player.stats.hp, player.max_hp)
        else:
            setattr(player, self.stat, getattr(player, self.stat) - self.amount)
