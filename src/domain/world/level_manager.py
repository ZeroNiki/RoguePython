import random
from typing import Dict

from dataLayer.save_manager import SaveManager
from .level import Level
from domain.entities.player import Player


class LevelManager:
    """
    Менеджер уровней подземелья.

    Отвечает за:
        - хранение всех сгенерированных уровней;
        - текущий этаж, на котором находится игрок;
        - создание уровней по мере необходимости;
        - перемещение игрока между уровнями.

    Атрибуты:
        generator (LevelGenerator): генератор уровней.
        levels (Dict[int, Level]): словарь всех уровней, где ключ — номер этажа.
        current_floor (int): текущий этаж.
        player (Player): объект игрока.
    """

    MAX_FLOOR = 21

    def __init__(self, generator, start_floor) -> None:
        """
        Инициализация LevelManager.

        Создаёт игрока, генерирует стартовый уровень и размещает игрока на нём.

        Args:
            generator (LevelGenerator): генератор уровней.
            start_floor (int): этаж, с которого начинается игра.
        """
        self.generator = generator
        self.levels: Dict[int, Level] = {}
        self.level_seeds: Dict[int, int] = {}
        self.current_floor = start_floor

        self.player = Player()
        self.save_manager = SaveManager()

        # Генерация стартового уровня
        self.generate_if_not_exists(self.current_floor)

        # Размещение игрока на стартовом уровне
        self.levels[self.current_floor].place_player(self.player)

    def get_current_level(self) -> Level:
        """
        Возвращает текущий уровень, на котором находится игрок.

        Returns:
            Level: объект текущего уровня.
        """
        return self.levels[self.current_floor]

    def generate_if_not_exists(self, floor: int) -> None:
        """
        Генерирует уровень, если он ещё не существует.

        Args:
            floor (int): этаж, который необходимо сгенерировать.
        """
        if floor in self.levels:
            return

        if floor not in self.level_seeds:
            self.level_seeds[floor] = random.randint(0, 10_000_000)

        seed = self.level_seeds[floor]

        random.seed(seed)

        level = self.generator.generate_level(floor)

        self.levels[floor] = level

    def go_down(self) -> Level:
        """
        Перемещает игрока на следующий этаж вниз.

        Генерирует уровень при необходимости, размещает игрока на лестнице вверх
        нового уровня и добавляет его в список сущностей уровня.

        Returns:
            Level: объект нового уровня, на который переместился игрок.
        """

        self.player.hp_lost_on_level = 0
        self.player.enemies_killed_on_level = 0
        self.player.turns_on_level = 0

        if self.current_floor >= self.MAX_FLOOR:
            return self.get_current_level()

        self.save_manager.save_progress(
            floor=self.current_floor, player=self.player, level_seeds=self.level_seeds
        )

        self.current_floor += 1
        self.generate_if_not_exists(self.current_floor)

        level = self.get_current_level()
        level.place_player(self.player)

        x, y = level.stairs_up
        self.player.place(x, y)

        if self.player not in level.entities:
            level.entities.append(self.player)

        for enemy in level.enimies:
            if enemy not in level.entities:
                level.entities.append(enemy)

        return level

    def go_up(self) -> Level:
        """
        Перемещает игрока на этаж вверх.

        Если игрок на первом этаже, остаётся на нём.
        Размещает игрока на лестнице вниз уровня и добавляет его в список сущностей уровня.

        Returns:
            Level: объект уровня, на который переместился игрок.
        """
        if self.current_floor == 1:
            return self.get_current_level()

        self.current_floor -= 1
        level = self.get_current_level()

        x, y = level.stairs_down
        self.player.place(x, y)

        if self.player not in level.entities:
            level.entities.append(self.player)

        return level


class LevelGenerator:
    """
    Генератор уровней подземелья.

    Отвечает за:
        - создание новых объектов Level;
        - настройку параметров генерации: размеры уровня, количество комнат и размеры комнат;
        - возможность добавления врагов при генерации уровня.
    """

    def __init__(self, width=60, height=25, max_rooms=9, min_size=4, max_size=8):
        """
        Инициализация генератора уровня.

        Args:
            width (int, optional): ширина уровня в тайлах. Defaults to 60.
            height (int, optional): высота уровня в тайлах. Defaults to 25.
            max_rooms (int, optional): максимальное количество комнат на уровне. Defaults to 10.
            min_size (int, optional): минимальная ширина/высота комнаты. Defaults to 4.
            max_size (int, optional): максимальная ширина/высота комнаты. Defaults to 8.
        """
        self.width = width
        self.height = height
        self.max_rooms = max_rooms
        self.min_size = min_size
        self.max_size = max_size

    def generate_level(self, floor_index) -> Level:
        """
        Генерирует новый уровень.

        Создаёт объект Level с заданными параметрами и (опционально) добавляет врагов.

        Returns:
            Level: сгенерированный объект уровня.
        """
        level = Level(
            width=self.width,
            height=self.height,
            max_rooms=self.max_rooms,
            min_size=self.min_size,
            max_size=self.max_size,
            floor_index=floor_index,
        )

        return level
