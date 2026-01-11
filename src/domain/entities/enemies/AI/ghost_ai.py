import random


def ghost_take_turn(enemy, game_state):
    """
    AI приведения:
      - Телепортируется по комнате каждый ход
      - Может быть невидимым до боя
    """
    level = game_state.level_manager.get_current_level()
    player = game_state.player

    ex, ey = enemy.get_position()
    px, py = player.get_position()

    distance = level.distance(enemy.x, enemy.y, player.x, player.y)

    if distance > getattr(enemy, "hostility", 5):
        return

    if max(abs(px - ex), abs(py - ey)) <= 1:
        enemy.invisible = False
        return

    if getattr(enemy, "invisible", False):
        return

    if hasattr(enemy, "current_room") and enemy.current_room:
        room = enemy.current_room
        free_position = [
            (x, y)
            for x in range(room.x1 + 1, room.x2 - 1)
            for y in range(room.y1 + 1, room.y2 - 1)
            if level.is_walkable(x, y)
            and not any(
                ent.get_position() == (x, y)
                for ent in level.entities + level.enimies
                if ent != enemy
            )
        ]
        if free_position:
            new_x, new_y = random.choice(free_position)
            enemy.place(new_x, new_y)
