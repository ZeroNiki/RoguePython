from dataLayer.leaderboard import LeaderboardManager
from dataLayer.save_manager import SaveManager
from domain.entities.items.weapon import Weapon
from domain.world.level_manager import LevelManager
from domain.world.level_manager import LevelGenerator


class GameState:
    """Класс состояния игры.

    Атрибуты:
        dungeon (Dungeon): подземелье с уровнями.
        player (Player): игрок.
    """

    def __init__(self):
        """Инициализация нового состояния игры."""
        self.level_manager = LevelManager(generator=LevelGenerator(), start_floor=1)
        self.player = self.level_manager.player
        self.save_manager = SaveManager()
        self.leaderboard = LeaderboardManager()

        starter_sword = Weapon("Rusty sword", damage=3)

        self.player = self.level_manager.player
        self.player.add_item(starter_sword)
        self.player.equip_weapon(starter_sword)

    def resume_game(self):
        save = self.save_manager.load_progress()
        if not save:
            return False

        self.level_manager = LevelManager(
            generator=LevelGenerator(), start_floor=save["floor"]
        )

        self.level_manager.level_seeds = {int(k): v for k, v in save["seed"].items()}

        self.level_manager.current_floor = save["floor"]

        self.level_manager.generate_if_not_exists(save["floor"])

        player = self.level_manager.player
        pdata = save["player"]

        player.stats.hp = pdata["hp"]
        player.stats.max_hp = pdata["max_hp"]
        player.strength = pdata["strength"]
        player.agility = pdata["agility"]
        player.treasure = pdata["treasure"]
        # BUG: не тянется нужно преоброзовать обратно в классы
        # player.inventory = pdata["inventory"]

        if pdata.get("weapon"):
            weapon = Weapon(pdata["weapon"], damage=3)
            player.add_item(weapon)
            player.equip_weapon(weapon)

        self.level_manager.get_current_level().place_player(player)

        self.player = player
        return True

    def save_attempt_on_exit(self):
        player = self.player
        self.leaderboard.save_attempt(
            player_name=player.name,
            max_floor=self.level_manager.current_floor,
            treasure=player.treasure,
            completed=getattr(player, "completed", False),
        )
