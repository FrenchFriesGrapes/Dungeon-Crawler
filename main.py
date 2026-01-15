import pygame
import sys
from pygame.locals import *
from player import Player
from level import RandomLevel
import json
from tiles import TILE_SIZE

pygame.init()
size = (800, 640)
screen = pygame.display.set_mode(size)
clock = pygame.time.Clock()
BLACK = (0, 0, 0)
FONT = pygame.font.SysFont(None, 24)

TILE_COLORS = {
    "w": (60, 60, 60),
    "f": (150, 150, 150),
    "s": {True: (120, 200, 120), False: (40, 120, 40)},
    "e": {True: (120, 150, 250), False: (40, 60, 120)},
}

MODE_EXPLORE = "explore"
MODE_BATTLE = "battle"
SAVE_FILE = "gamedata.json"
EXP_PER_ENEMY = 50

player = None
levels = []
level_num = 0
current_level = None
debug = True

mode = MODE_EXPLORE
battle_enemy = None
battle_menu_index = 0
battle_message = ""



def save_game():
    global player, level_num
    if player is None:
        return
    data = {
        "level_num": level_num,
        "player_data": player.get_save_data(),
    }
    try:
        with open(SAVE_FILE, 'w') as f:
            json.dump(data, f, indent=4)
        print("Game saved!")
    except Exception as e:
        print(f"Error saving game: {e}")


def load_game():
    global player, levels, level_num, current_level, mode
    try:
        with open(SAVE_FILE, 'r') as f:
            data = json.load(f)
        level_num = data.get("level_num", 0)
        player_data = data.get("player_data")
        player = Player(player_data.pop('x'), player_data.pop('y'), **player_data)

        levels = []
        for i in range(level_num + 1):
            levels.append(RandomLevel(player, TILE_COLORS, 0.28, i))

        current_level = levels[level_num]
        player.level = current_level
        mode = MODE_EXPLORE
        print("Game loaded!")
        return True

    except FileNotFoundError:
        print("No save file found. Starting new game.")
        return False
    except Exception as e:
        print(f"Error loading game: {e}. Starting new game.")
        return False



def restart():
    global player, levels, level_num, current_level, mode, battle_enemy, battle_message
    player = Player(0, 0)
    levels = [RandomLevel(player, TILE_COLORS, 0.28, 0)]
    level_num = 0
    current_level = levels[level_num]
    player.level = current_level

    sx, sy = current_level.start_pos
    player.x = sx * TILE_SIZE + (TILE_SIZE - player.w) // 2
    player.y = sy * TILE_SIZE + (TILE_SIZE - player.h) // 2

    mode = MODE_EXPLORE
    battle_enemy = None
    current_level.in_battle = False
    battle_message = ""


def change_level(change):
    global level_num, current_level, battle_message
    if change == 1:
        next_level_depth = level_num + 1
        if next_level_depth >= len(levels):
            levels.append(RandomLevel(player, TILE_COLORS, 0.28, next_level_depth))
        level_num += 1
        current_level = levels[level_num]

        sx, sy = current_level.start_pos
        player.x = sx * TILE_SIZE + (TILE_SIZE - player.w) // 2
        player.y = sy * TILE_SIZE + (TILE_SIZE - player.h) // 2
        current_level.in_battle = False
        battle_message = f"Descended to Level {level_num}"

    elif change == -1 and level_num > 0:
        level_num -= 1
        current_level = levels[level_num]

        ex, ey = current_level.exit_pos
        player.x = ex * TILE_SIZE + (TILE_SIZE - player.w) // 2
        player.y = ey * TILE_SIZE + (TILE_SIZE - player.h) // 2
        current_level.in_battle = False
        battle_message = f"Ascended to Level {level_num}"

    player.level = current_level



def draw_hud():
    hp_text = FONT.render(f"HP: {player.hp}/{player.max_hp}", True, (255, 255, 255))
    screen.blit(hp_text, (10, 10))

    lvl_text = FONT.render(f"Dungeon Level: {level_num}", True, (255, 255, 255))
    screen.blit(lvl_text, (10, 34))

    exp_text = FONT.render(
        f"Lvl: {player.player_level} EXP: {player.exp}/{player.exp_to_next_level}",
        True, (255, 255, 255)
    )
    screen.blit(exp_text, (10, 58))



def start_battle(enemy):
    global mode, battle_enemy, battle_menu_index, battle_message
    mode = MODE_BATTLE
    battle_enemy = enemy
    battle_menu_index = 0
    battle_message = f"A wild {type(enemy).__name__} appeared!"
    current_level.in_battle = True


def end_battle(win=True, fled=False):
    global mode, battle_enemy, battle_message
    if win:
        exp_gained = EXP_PER_ENEMY + (current_level.depth * 10)
        lvl_message = player.gain_exp(exp_gained)
        battle_message = f"You defeated the enemy! Gained {exp_gained} EXP. {lvl_message}"
        try:
            current_level.enemies.remove(battle_enemy)
        except:
            pass
    elif fled:
        battle_message = "You fled!"
    else:
        battle_message = "You were defeated..."
    battle_enemy = None
    mode = MODE_EXPLORE
    current_level.in_battle = False


def handle_battle_input(event):
    global battle_menu_index, battle_message
    if event.type == KEYDOWN:
        if event.key == K_UP or event.key == K_w:
            battle_menu_index = max(0, battle_menu_index - 1)
        elif event.key == K_DOWN or event.key == K_s:
            battle_menu_index = min(1, battle_menu_index + 1)
        elif event.key == K_RETURN:
            if battle_menu_index == 0:
                dmg = player.attack_power()
                battle_enemy.take_damage(dmg)
                battle_message = f"You hit for {dmg}!"

                if battle_enemy.hp <= 0:
                    end_battle(win=True)
                    return

                edmg = battle_enemy.attack_power()
                player.damage(edmg)
                battle_message += f" Enemy hit you for {edmg}."

                if player.hp <= 0:
                    battle_message += " You fainted..."
                    restart()
            else:
                import random
                if random.random() < 0.5:
                    end_battle(win=False, fled=True)
                else:
                    battle_message = "Couldn't escape!"
                    edmg = battle_enemy.attack_power()
                    player.damage(edmg)
                    battle_message += f" Enemy hit you for {edmg}."
                    if player.hp <= 0:
                        battle_message += " You fainted..."
                        restart()


def draw_battle_screen():
    overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 160))
    screen.blit(overlay, (0, 0))
    bw, bh = 560, 200
    bx = (screen.get_width() - bw) // 2
    by = screen.get_height() - bh - 20
    pygame.draw.rect(screen, (40, 40, 40), (bx, by, bw, bh))
    pygame.draw.rect(screen, (200, 200, 200), (bx, by, bw, bh), 2)

    if battle_enemy:
        e_name = FONT.render(f"{type(battle_enemy).__name__}", True, (255, 255, 255))
        screen.blit(e_name, (bx + 20, by + 20))
        e_hp = FONT.render(f"HP: {battle_enemy.hp}", True, (255, 255, 255))
        screen.blit(e_hp, (bx + 20, by + 48))
        pygame.draw.rect(screen, battle_enemy.color, (bx + 420, by + 20, 96, 96))

    p_name = FONT.render("Player", True, (255, 255, 255))
    screen.blit(p_name, (bx + 20, by + 88))
    p_hp = FONT.render(f"HP: {player.hp}/{player.max_hp}", True, (255, 255, 255))
    screen.blit(p_hp, (bx + 20, by + 116))

    options = ["Attack", "Flee"]
    for i, opt in enumerate(options):
        prefix = ">" if i == battle_menu_index else " "
        opt_text = FONT.render(f"{prefix} {opt}", True, (255, 255, 255))
        screen.blit(opt_text, (bx + 300, by + 40 + i * 28))

    msg = FONT.render(battle_message, True, (255, 255, 255))
    screen.blit(msg, (bx + 20, by + 150))



def main():
    global mode, current_level

    if not load_game():
        restart()

    restart_pressed = False

    while True:
        dt = clock.tick(60)
        keys = pygame.key.get_pressed()

        for event in pygame.event.get():
            if event.type == QUIT:
                save_game()
                sys.exit()

            if mode == MODE_BATTLE:
                handle_battle_input(event)

            if event.type == KEYDOWN and mode == MODE_EXPLORE:
                if event.key == K_r:
                    restart_pressed = True
                elif restart_pressed:
                    if event.key == K_RETURN:
                        restart()
                        restart_pressed = False
                    elif event.key == K_ESCAPE:
                        restart_pressed = False

                elif event.key == K_p:
                    save_game()

                if debug and keys[pygame.K_LSHIFT]:
                    if event.key == K_w:
                        change_level(1)
                    elif event.key == K_s:
                        change_level(-1)

        if mode == MODE_EXPLORE:
            player.update(current_level, keys)
            collided = current_level.update()

            if collided == "exit_ready":
                change_level(1)
            elif collided == "entrance":
                change_level(-1)
            elif collided and collided.alive:
                start_battle(collided)

        screen.fill(BLACK)
        current_level.draw(screen)
        player.draw(screen)
        draw_hud()

        if mode == MODE_BATTLE:
            draw_battle_screen()

        pygame.display.flip()


if __name__ == "__main__":
    main()
