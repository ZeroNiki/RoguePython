from dataLayer.leaderboard import LeaderboardManager
from dataLayer.save_manager import SaveManager
from domain.entities.items.weapon import Weapon
from domain.world.level_manager import LevelManager
from domain.world.level_manager import LevelGenerator
from domain.entities.items.item_factory import ItemFactory
from domain.entities.enemies.enemy_factory import EnemyFactory


class GameState:
    """Класс состояния игры."""

    def __init__(self):
        """
        Инициализация нового состояния игры.

        :param LevelManager level_manager:
        :param level_manager.player player:
        :param SaveManager save_manager:
        :param LeaderboardManager leaderboard:
        """
        self.level_manager = LevelManager(generator=LevelGenerator(), start_floor=1)
        self.player = self.level_manager.player
        self.save_manager = SaveManager()
        self.leaderboard = LeaderboardManager()

        starte_sword = Weapon("Rusty sword", damage=2, description="Rusty", strength_bonus=1)

        #: INFO: for testing
        #starte_sword = Weapon("God sword", damage=100, description="Sword for god", strength_bonus=100, agility_bonus=100)

        self.player.add_item(starte_sword)

    def resume_game(self):
        save = self.save_manager.load_progress()
        if not save:
            return False

        floor = save["floor"]

        self.level_manager = LevelManager(
            generator=LevelGenerator(),
            start_floor=floor
        )

        self.level_manager.level_seeds = {
            int(k): v for k, v in save["seed"].items()
        }

        self.level_manager.current_floor = floor
        self.level_manager.generate_if_not_exists(floor)

        level = self.level_manager.get_current_level()
        level_data = save["levels"][str(floor)]

        for item_data in level_data["items"]:
            level.items.append(ItemFactory.from_dict(item_data))

        for enemy_data in level_data["enemies"]:
            level.enimies.append(
                EnemyFactory.from_dict(enemy_data)
            )

        player = self.level_manager.player
        pdata = save["player"]

        player.stats.hp = pdata["hp"]
        player.stats.max_hp = pdata["max_hp"]
        player.strength = pdata["strength"]
        player.agility = pdata["agility"]
        player.treasure = pdata["treasure"]

        player.inventory.clear()
        player.current_weapon = None

        for item_data in pdata.get("inventory", []):
            player.add_item(ItemFactory.from_dict(item_data))

        if pdata.get("weapon"):
            weapon = ItemFactory.from_dict(pdata["weapon"])
            player.equip_weapon(weapon)

        level.place_player(player)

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

    def go_down_and_save(self):
        self.level_manager.go_down()
        self.save_manager.save_progress(self)
