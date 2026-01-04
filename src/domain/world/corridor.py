class Corridor:
    """
    Соединительный коридор между комнатами.

    Представляет собой набор клеток пути.
    """

    def __init__(self, tiles):
        #: tiles = list[(x,y)]
        self.tiles = tiles

    def contains(self, x, y):
        return (x, y) in self.tiles
