import random


def snake_mage_take_turn(enemy, game_state):
    """
    AI Змея-мага:
    - двигается по диагонали, меняя направление при столкновении с стеной
    - атакует игрока, шанс усыпить на один ход
    """
    level = game_state.level_manager.get_current_level()
    player = game_state.player

    dx, dy = getattr(enemy, "diagonal_dir", (1, 1))
    new_x, new_y = enemy.x + dx, enemy.y + dy

    if not level.can_see(enemy.x, enemy.y, player.x, player.y):
        return

    if (
        not (0 <= new_x < level.width and 0 <= new_y < level.height)
        or level.tiles[new_y][new_x] == level.WALL
        or any(
            ent.get_position() == (new_x, new_y)
            for ent in level.entities + level.enimies
            if ent != enemy
        )
    ):
        dx, dy = -dx, -dy
        new_x, new_y = enemy.x + dx, enemy.y + dy

    enemy.diagonal_dir = (dx, dy)

    if (
        0 <= new_x < level.width
        and 0 <= new_y < level.height
        and level.tiles[new_y][new_x] != level.WALL
        and not any(
            ent.get_position() == (new_x, new_y)
            for ent in level.entities + level.enimies
            if ent != enemy
        )
    ):
        enemy.place(new_x, new_y)

    if max(abs(player.x - enemy.x), abs(player.y - enemy.y)) == 1:
        dmg_msg = game_state.controller.attack_actor(enemy, player)
        game_state.manager.message(dmg_msg)

        if random.random() < getattr(enemy, "sleep_chance", 0):
            setattr(player, "asleep_turns", 1)
            game_state.manager.message(
                f"{player.name} is put to sleep by {enemy.name}!"
            )
