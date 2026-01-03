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
            self.levels[-1].place_stairs()


    def get_current_level(self):
        """ Возвращает уровень текущего этажа.

        :return: объект уровня
        :rtype: Level
        """
        return self.levels[self.current_floor]

    def go_down(self):
        if self.current_floor < len(self.levels) - 1:
            self.current_floor += 1
        return self.get_current_level()

    def go_up(self):
        if self.current_floor > 0:
            self.current_floor -= 1
        return self.get_current_level()
