def ogr_take_turn(enemy, game_state):
    """Реализация AI для Огра"""
    player = game_state.player
    level = game_state.level_manager.get_current_level()

    dx = player.x - enemy.x
    dy = player.y - enemy.y

    distance = level.distance(enemy.x, enemy.y, player.x, player.y)

    if distance > getattr(enemy, "hostility", 5):
        return

    if getattr(enemy, "resting", False):
        enemy.resting = False
        return

    if distance <= 1:
        enemy.attack_target(player)
        enemy.resting = True
        return

    step_x = 0
    step_y = 0

    if not level.can_see(enemy.x, enemy.y, player.x, player.y):
        return

    if abs(dx) > abs(dy):
        step_x = 2 if dx > 0 else -2
    else:
        step_y = 2 if dy > 0 else -2

    new_x = enemy.x + step_x
    new_y = enemy.y + step_y

    if level.is_walkable(new_x, new_y):
        enemy.place(new_x, new_y)
