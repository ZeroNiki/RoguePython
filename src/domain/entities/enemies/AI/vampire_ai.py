def vampire_take_turn(enemy, game_state):
    """
    AI вампира:
    - первый удар игрока всегда промах
    - атакует игрока как обычный враг
    - при успешной атаке уменьшает max_hp игрока на enemy.drain_hp
    """
    player = game_state.player
    level = game_state.level_manager.get_current_level()

    ex, ey = enemy.get_position()
    px, py = player.get_position()

    distance = level.distance(enemy.x, enemy.y, player.x, player.y)

    if distance > getattr(enemy, "hostility", 5):
        return


    if not level.can_see(enemy.x, enemy.y, player.x, player.y):
        return

    dx = dy = 0
    if abs(px - ex) > abs(py - ey):
        dx = 1 if px > ex else -1
    else:
        dy = 1 if py > ey else -1

    new_x, new_y = ex + dx, ey + dy
    if 0 <= new_x < level.width and 0 <= new_y < level.height:
        if level.tiles[new_y][new_x] != level.WALL:
            occupied = any(
                ent.get_position() == (new_x, new_y)
                for ent in level.entities + level.enimies
                if ent != enemy
            )
            if not occupied:
                enemy.place(new_x, new_y)

    if (abs(px - enemy.x) + abs(py - enemy.y)) == 1:
        if getattr(enemy, "first_strike_miss", False):
            enemy.first_strike_miss = False
        else:
            player.stats.max_hp = max(
                1, player.stats.max_hp - getattr(enemy, "drain_hp", 0)
            )
            if player.stats.hp > player.stats.max_hp:
                player.stats.hp = player.stats.max_hp
