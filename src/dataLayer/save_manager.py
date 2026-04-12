import json
from pathlib import Path


class SaveManager:
    """
    Отвечает за сохранение и загрузку прогресса игры.

    Поведение:
        - Проверяет существует ли сохранение
        - Сохраняет игру
    """
    item_type = "generic"

    def __init__(self) -> None:
        self.path = Path(__file__).parent / "data" / "save.json"

    def save_progress(self, game_state):
        """
        Основной метод которы сохраняет текущий стейт (Игрок и тд) в save.json

        Args:
            game_state: State игры из GameState
        """

        #: FIX: Не правильно подгружается мир, а так в целом норм
        lm = game_state.level_manager
        data = {
            "floor": lm.current_floor,
            "seed": lm.level_seeds,
            "player": game_state.player.to_dict(),
            "levels": {}
        }

        for floor, level in lm.levels.items():
            data["levels"][str(floor)] = {
                "items": [i.to_dict() for i in level.items],
                "enemies": [e.to_dict() for e in level.enimies],
                "stairs_up": list(level.stairs_up),
                "stairs_down": list(level.stairs_down),
            }

        with self.path.open("w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)

    def has_save(self) -> bool:
        """
        Проверка существует ли сохранение

        Returns:
            bool: True, сохранение есть
        """
        return self.path.exists()

    def load_progress(self) -> dict | None:
        """
        Если есть сохранение будет подгружается

        Returns:
            save: json сохранение из save.json
        """
        if not self.has_save():
            return None

        with self.path.open("r", encoding="utf-8") as f:
            return json.load(f)

    def to_dict(self):
        return {
            "type": self.item_type,
            "class": self.__class__.__name__,
            "data": self.__dict__,
        }

    @classmethod
    def from_dict(cls, data: dict):
        raise NotImplementedError
