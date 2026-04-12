from domain.entities.item import Item


class Weapon(Item):
    """
    Оружие повышает силу игрока при атаке и влияет на урон.
    """
    item_type = "weapon"

    def __init__(self, name, damage, description="", strength_bonus=0, agility_bonus=0):
        super().__init__(
            name=name,
            item_type="weapon",
            description=description,
            damage=damage,
            strength_bonus=strength_bonus,
            agility_bonus=agility_bonus
        )
        self.char = "/"  # иконка оружия
        self.color = "RED"  # цвет на карте

    def on_pickup(self, player, level):
        """
        Кладется в инвентарь
        """
        return super().on_pickup(player, level)

    def use(self, player, level=None):
        old_weapon = player.current_weapon

        player.current_weapon = self

        player.inventory.remove(self)

        player.strength += self.strength_bonus
        player.agility += self.agility_bonus
        player.stats.attack += self.damage

        if old_weapon:
            level.drop_item_near_player(old_weapon, player)
            player.stats.attack -= old_weapon.damage
            player.strength -= old_weapon.strength_bonus
            player.agility -= old_weapon.agility_bonus

        return f"You equipped {self.name}."

    def to_dict(self):
        return {
            "type": "weapon",
            "name": self.name,
            "damage": self.damage,
            "strength_bonus": self.strength_bonus,
            "x": getattr(self, "x", None),
            "y": getattr(self, "y", None),
        }

    @classmethod
    def from_dict(cls, data):
        item = cls(
            name=data["name"],
            damage=data["damage"],
            strength_bonus=data.get("strength_bonus", 0)
        )
        item.x = data.get("x")
        item.y = data.get("y")
        return item
