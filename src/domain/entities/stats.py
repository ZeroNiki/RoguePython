class Stats:
    def __init__(self, hp: int, attack: int, defense: int) -> None:
        self.max_hp = hp
        self.hp = hp
        self.attack = attack
        self.defense = defense

    def take_damage(self, damage: int) -> int:
        actual_damage = min(damage, self.hp)
        self.hp -= actual_damage
        return actual_damage
    
    def heal(self, amount: int) -> int:
        healed = min(amount, self.max_hp - self.hp)
        self.hp += healed
        return healed
    
    def is_alive(self) -> bool:
        return self.hp > 0
