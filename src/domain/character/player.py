# WARNING: пока пустышка для тестов
class Player:
    def __init__(self) -> None:
        self.x = 0
        self.y = 0


    def place_on(self, level):
        room = level.rooms[0]
        self.x, self.y = level.center(room)
