from domain.entities.item import Item


class Weapon(Item):
    """
    Оружие повышает силу игрока при атаке и влияет на урон.
    """

    def __init__(self, name, damage, description="", strength_bonus=0):
        super().__init__(
            name=name,
            item_type="weapon",
            description=description,
            damage=damage,
            strength_bonus=strength_bonus,
        )
        self.char = "/"  # иконка оружия
        self.color = "RED"  # цвет на карте

    def on_pickup(self, player, level):
        """
        Игрок автоматически экипирует оружие при подборе.
        """
        player.current_weapon = self
        return f"You picked up {self.name}! Damage: {self.damage}, Strength bonus: {self.strength_bonus}"
