
import pygame
import sys

from racer import RacerGame
from ui import (
    draw_menu,
    draw_name_screen,
    draw_settings,
    draw_leaderboard,
    draw_game_over
)

from persistence import (
    load_settings,
    save_settings,
    add_score,
    get_top_scores
)


pygame.init()

WIDTH = 800
HEIGHT = 600

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("TSIS 3 - Racer Game")

clock = pygame.time.Clock()

settings = load_settings()

state = "menu"
player_name = ""
game = None
saved_result = False

buttons = {}


def start_game():
    global game, state, saved_result

    game = RacerGame(settings)
    saved_result = False
    state = "game"



def finish_game():
    global state, saved_result

    if game is not None and not saved_result:

        add_score(
            player_name,
            game.final_score(),
            game.distance
        )

        saved_result = True

    state = "game_over"



def change_setting(key, value):
    settings[key] = value
    save_settings(settings)


running = True

while running:

    clock.tick(60)

    buttons = {}

    # DRAW CURRENT SCREEN FIRST

    if state == "menu":

        buttons = draw_menu(screen)

    elif state == "name":

        buttons["start"] = draw_name_screen(
            screen, player_name
        )

    elif state == "settings":

        buttons = draw_settings(screen, settings)

    elif state == "leaderboard":

        buttons["back"] = draw_leaderboard(
            screen, get_top_scores()
        )

    elif state == "game":

        if game is not None:

            game.update()

            if game.game_over or game.finished:
                finish_game()

            if state == "game":
                game.draw(screen)

    elif state == "game_over":

        buttons = draw_game_over(
            screen, game, player_name
        )

    # HANDLE EVENTS AFTER DRAWING

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:

            if state == "name":

                if event.key == pygame.K_RETURN:

                    if player_name.strip():
                        player_name = player_name.strip()[:15]
                        start_game()

                elif event.key == pygame.K_BACKSPACE:

                    player_name = player_name[:-1]

                elif event.unicode.isprintable():

                    if len(player_name) < 15:
                        player_name += event.unicode

            elif event.key == pygame.K_ESCAPE:

                if state == "game":
                    game.game_over = True
                    finish_game()

                elif state != "menu":
                    state = "menu"

        elif event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == 1:

                mouse = event.pos

                # MAIN MENU

                if state == "menu":

                    if buttons.get("play") and buttons["play"].collidepoint(mouse):

                        player_name = ""
                        state = "name"

                    elif buttons.get("leaderboard") and buttons["leaderboard"].collidepoint(mouse):

                        state = "leaderboard"

                    elif buttons.get("settings") and buttons["settings"].collidepoint(mouse):

                        state = "settings"

                    elif buttons.get("quit") and buttons["quit"].collidepoint(mouse):

                        running = False

                # NAME SCREEN

                elif state == "name":

                    if buttons.get("start") and buttons["start"].collidepoint(mouse):

                        if player_name.strip():
                            player_name = player_name.strip()[:15]
                            start_game()

                # SETTINGS

                elif state == "settings":

                    if buttons.get("sound") and buttons["sound"].collidepoint(mouse):

                        settings["sound"] = not settings["sound"]
                        save_settings(settings)

                    elif buttons.get("color") and buttons["color"].collidepoint(mouse):

                        colors = [
                            "blue", "red", "green", "yellow"
                        ]

                        current = settings.get("car_color", "blue")

                        index = colors.index(current) if current in colors else 0

                        change_setting(
                            "car_color",
                            colors[(index + 1) % len(colors)]
                        )

                    elif buttons.get("difficulty") and buttons["difficulty"].collidepoint(mouse):

                        levels = [
                            "easy", "normal", "hard"
                        ]

                        current = settings.get("difficulty", "normal")

                        index = levels.index(current) if current in levels else 1

                        change_setting(
                            "difficulty",
                            levels[(index + 1) % len(levels)]
                        )

                    elif buttons.get("back") and buttons["back"].collidepoint(mouse):

                        save_settings(settings)
                        state = "menu"

                # LEADERBOARD

                elif state == "leaderboard":

                    if buttons.get("back") and buttons["back"].collidepoint(mouse):

                        state = "menu"

                # GAME OVER

                elif state == "game_over":

                    if buttons.get("retry") and buttons["retry"].collidepoint(mouse):

                        start_game()

                    elif buttons.get("menu") and buttons["menu"].collidepoint(mouse):

                        state = "menu"

    pygame.display.flip()


save_settings(settings)

pygame.quit()
sys.exit()
