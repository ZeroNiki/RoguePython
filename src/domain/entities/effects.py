class Effect:
    def __init__(self, stat, amount, duration, name):
        self.stat = stat #: "strength" | "agility" | "max_hp"
        self.amount = amount
        self.duration = duration
        self.name = name

    def apply(self, player):
        if self.stat == "max_hp":
            player.stats.max_hp += self.amount
            player.stats.hp += self.amount
        else:
            setattr(player, self.stat, getattr(player, self.stat) + self.amount)

    def remove(self, player):
        if self.stat == "max_hp":
            player.stats.max_hp -= self.amount
            player.stats.hp = min(player.stats.hp, player.stats.max_hp)
        else:
            setattr(player, self.stat, getattr(player, self.stat) - self.amount)
