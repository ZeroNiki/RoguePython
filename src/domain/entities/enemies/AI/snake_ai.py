import random


def snake_mage_take_turn(enemy, game_state):
    """
    AI Змея-мага:
    - двигается по диагонали, меняя направление при столкновении с стеной
    - атакует игрока, шанс усыпить на один ход
    """
    level = game_state.level_manager.get_current_level()
    player = game_state.player

    dist = level.distance(enemy.x, enemy.y, player.x, player.y)

    if dist <= getattr(enemy, "hostility", 5) and level.can_see(
        enemy.x, enemy.y, player.x, player.y
    ):
        dx, dy = level.step_towards(enemy.x, enemy.y, player.x, player.y)
        new_x, new_y = enemy.x + dx, enemy.y + dy

        if (new_x, new_y) == player.get_position():
            enemy.attack_target(player)
            return

        if level.is_walkable(new_x, new_y):
            enemy.place(new_x, new_y)
        return

    dx, dy = getattr(enemy, "diagonal_dir", (1, 1))
    new_x, new_y = enemy.x + dx, enemy.y + dy

    if not level.is_walkable(new_x, new_y):
        dx, dy = -dx, -dy
        enemy.diagonal_dir = (dx, dy)
        return

    enemy.place(new_x, new_y)
