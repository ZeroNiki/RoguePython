from domain.entities.item import Item


class Weapon(Item):
    def __init__(self, name: str, damage: int):
        super().__init__(
            name=name,
            item_type="weapon",
            damage=damage,
        )

    def __repr__(self):
        return f"<Weapon {self.name} dmg={self.damage}>"
