from domain.entities.items.elixir import Elixir
from domain.entities.items.scroll import Scroll
from domain.entities.items.food import Food
from domain.entities.items.weapon import Weapon

#: здесь добавляем все предметы и используем в игре
ITEM_TYPES = [
    #: FOOD
    {
        "factory": lambda: Food(
            name="Meat", heal_amount=5, description="Looks edible."
        ),
        "cost": 1,
        "spawn_weight": 6,
        "min_floor": 1,
        "max_floor": 21,
    },
    #: ELIXIRS
    {
        "factory": lambda: Elixir("Elixir of Strength", "strength", 2, 10),
        "cost": 2,
        "spawn_weight": 3,
        "min_floor": 1,
        "max_floor": 21,
    },
    {
        "factory": lambda: Elixir("Elixir of Agility", "agility", 2, 10),
        "cost": 2,
        "spawn_weight": 3,
        "min_floor": 1,
        "max_floor": 21,
    },
    {
        "factory": lambda: Elixir("Elixir of Vitality", "max_hp", 5, 10),
        "cost": 3,
        "spawn_weight": 2,
        "min_floor": 3,
        "max_floor": 21,
    },
    #: SCROLLS
    {
        "factory": lambda: Scroll("Scroll of Strength", "strength", 2),
        "cost": 3,
        "spawn_weight": 2,
        "min_floor": 2,
        "max_floor": 21,
    },
    {
        "factory": lambda: Scroll("Scroll of Vitality", "max_hp", 5),
        "cost": 4,
        "spawn_weight": 1,
        "min_floor": 4,
        "max_floor": 21,
    },
    #: WEAPONS
    {
        "factory": lambda: Weapon(
            name="Short Sword",
            damage=4,
            description="Simple blade.",
            strength_bonus=1,
        ),
        "cost": 1,
        "spawn_weight": 2,
        "min_floor": 1,
        "max_floor": 7,
    },
    {
        "factory": lambda: Weapon(
            name="Long Sword",
            damage=7,
            description="Better reach and damage.",
            strength_bonus=2,
        ),
        "cost": 2,
        "spawn_weight": 2,
        "min_floor": 3,
        "max_floor": 12,
    },
    {
        "factory": lambda: Weapon(
            name="Battle Axe",
            damage=10,
            description="Heavy, deals massive damage.",
            strength_bonus=3,
        ),
        "cost": 3,
        "spawn_weight": 1,
        "min_floor": 5,
        "max_floor": 15,
    },
    {
        "factory": lambda: Weapon(
            name="Dagger",
            damage=3,
            description="Light and fast, good for agility builds.",
            strength_bonus=0,
            agility_bonus=10,
        ),
        "cost": 1,
        "spawn_weight": 3,
        "min_floor": 1,
        "max_floor": 10,
    },
    {
        "factory": lambda: Weapon(
            name="Warhammer",
            damage=12,
            description="Slow but devastating.",
            strength_bonus=4,
        ),
        "cost": 4,
        "spawn_weight": 1,
        "min_floor": 7,
        "max_floor": 21,
    },
    {
        "factory": lambda: Weapon(
            name="Spear",
            damage=6,
            description="Good range, balanced damage.",
            strength_bonus=2,
        ),
        "cost": 2,
        "spawn_weight": 2,
        "min_floor": 2,
        "max_floor": 14,
    },
]
