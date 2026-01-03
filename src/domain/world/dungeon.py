from .level import Level

class Dungeon:
    """Контейнер для нескольких уровней (этажей) подземелья.

    Управляет текущим этажом и хранит сгенерированные уровни.

    :param int floors: количество этажей в подземелье
    :param int w: ширина каждого уровня в тайлах
    :param int h: высота каждого уровня в тайлах
    """

    def __init__(self, floors=3, w=60, h=25) -> None:
        self.levels = []
        self.current_floor = 0

        for _ in range(floors):
            self.levels.append(Level(w, h))


    def get_current_level(self):
        """ Возвращает уровень текущего этажа.

        :return: объект уровня
        :rtype: Level
        """
        return self.levels[self.current_floor]
