import sys
import os
import json
from pathlib import Path


class SaveManager:
    """
    Отвечает за сохранение и загрузку прогресса игры.
    """

    MAIN_PATH = os.path.dirname(os.path.abspath(__file__))

    def __init__(self, path = f"{MAIN_PATH}/data/save.json") -> None:
        self.path = Path(path)

    def save_progress(self, floor, player):
        """
        Сохраняет прогресс игрока после прохождения уровня.

        :param floor: номер пройденного уровня
        :param player: объект Player
        """
        data = {
            "floor": floor,
            "player": {
                "hp": player.stats.hp,
                "max_hp": player.stats.max_hp,
                "strength": player.strength,
                "agility": player.agility,
                "gold": player.gold,
                "weapon": player.current_weapon.name if player.current_weapon else None,
                "inventory": [item.name for item in player.inventory],
            }
        }

        with self.path.open("w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
