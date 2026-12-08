
import pygame
import json
import sys

from game import Game
from db import (
    get_or_create_player,
    save_score,
    get_top_players,
    get_personal_best
)

from config import WIDTH, HEIGHT


pygame.init()

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake Game - TSIS 4")

clock = pygame.time.Clock()

font = pygame.font.SysFont("Arial", 28)
big_font = pygame.font.SysFont("Arial", 55)
small_font = pygame.font.SysFont("Arial", 20)

BLACK = (20, 20, 20)
WHITE = (255, 255, 255)
GREEN = (40, 200, 70)
DARK_GREEN = (20, 130, 40)
GRAY = (100, 100, 100)
BLUE = (40, 100, 200)
RED = (230, 40, 40)
YELLOW = (255, 220, 0)


# Load settings from JSON
def load_settings():
    try:
        with open("settings.json", "r") as file:
            return json.load(file)

    except (FileNotFoundError, json.JSONDecodeError):
        return {
            "snake_color": [40, 200, 70],
            "show_grid": True,
            "sound": True
        }


# Save settings to JSON
def save_settings(settings):
    with open("settings.json", "w") as file:
        json.dump(settings, file, indent=4)


settings = load_settings()

# Game variables
game = None
player_name = ""
player_id = None
personal_best = 0

name_input = ""

current_screen = "menu"

top_players = []

saved_result = False

# Available snake colors
snake_colors = [
    [40, 200, 70],
    [230, 40, 40],
    [40, 150, 255],
    [255, 220, 0],
    [170, 50, 220]
]


# Draw text in the center
def draw_center(text, y, text_font=font, color=WHITE):
    image = text_font.render(text, True, color)

    screen.blit(
        image,
        (
            WIDTH // 2 - image.get_width() // 2,
            y
        )
    )


# Draw button
def draw_button(text, rect, color=GREEN):
    pygame.draw.rect(
        screen,
        color,
        rect,
        border_radius=10
    )

    pygame.draw.rect(
        screen,
        WHITE,
        rect,
        2,
        border_radius=10
    )

    image = font.render(text, True, WHITE)

    screen.blit(
        image,
        (
            rect.centerx - image.get_width() // 2,
            rect.centery - image.get_height() // 2
        )
    )


# Main menu
def draw_menu():
    screen.fill(BLACK)

    draw_center(
        "SNAKE GAME",
        100,
        big_font,
        GREEN
    )

    draw_center(
        "TSIS 4 - PostgreSQL Edition",
        170,
        small_font
    )

    play_button = pygame.Rect(250, 250, 300, 55)
    leaderboard_button = pygame.Rect(250, 325, 300, 55)
    settings_button = pygame.Rect(250, 400, 300, 55)
    exit_button = pygame.Rect(250, 475, 300, 55)

    draw_button("Play", play_button)
    draw_button("Leaderboard", leaderboard_button, BLUE)
    draw_button("Settings", settings_button, GRAY)
    draw_button("Exit", exit_button, RED)

    return (
        play_button,
        leaderboard_button,
        settings_button,
        exit_button
    )


# Name input screen
def draw_name_screen():
    screen.fill(BLACK)

    draw_center(
        "ENTER YOUR NAME",
        150,
        big_font,
        GREEN
    )

    draw_center(
        "Type your username and press ENTER",
        240,
        small_font
    )

    input_rect = pygame.Rect(200, 310, 400, 60)

    pygame.draw.rect(
        screen,
        WHITE,
        input_rect,
        2,
        border_radius=8
    )

    name_text = font.render(name_input, True, WHITE)

    screen.blit(
        name_text,
        (input_rect.x + 15, input_rect.y + 12)
    )

    draw_center(
        "Maximum 50 characters",
        390,
        small_font,
        GRAY
    )

    draw_center(
        "Press ESC to return",
        450,
        small_font
    )


# Leaderboard screen
def draw_leaderboard():
    screen.fill(BLACK)

    draw_center(
        "TOP 10 PLAYERS",
        40,
        big_font,
        YELLOW
    )

    try:
        top_players = get_top_players()

        if not top_players:
            draw_center(
                "No results yet",
                150,
                font
            )

        else:
            for index, result in enumerate(top_players):
                username, best_score = result

                text = (
                    f"{index + 1}. {username} "
                    f"- {best_score} points"
                )

                image = small_font.render(
                    text,
                    True,
                    WHITE
                )

                screen.blit(
                    image,
                    (220, 125 + index * 38)
                )

    except Exception as error:
        draw_center(
            "Database error",
            200,
            font,
            RED
        )

        print("Leaderboard error:", error)

    back_button = pygame.Rect(250, 570, 300, 55)

    draw_button(
        "Back to Menu",
        back_button,
        BLUE
    )

    return back_button


# Settings screen
def draw_settings():
    screen.fill(BLACK)

    draw_center(
        "SETTINGS",
        70,
        big_font,
        GREEN
    )

    grid_status = "ON" if settings["show_grid"] else "OFF"
    sound_status = "ON" if settings["sound"] else "OFF"

    color = tuple(settings["snake_color"])

    grid_button = pygame.Rect(250, 190, 300, 55)
    sound_button = pygame.Rect(250, 275, 300, 55)
    color_button = pygame.Rect(250, 360, 300, 55)
    back_button = pygame.Rect(250, 470, 300, 55)

    draw_button(
        f"Grid: {grid_status}",
        grid_button,
        BLUE
    )

    draw_button(
        f"Sound: {sound_status}",
        sound_button,
        BLUE
    )

    draw_button(
        "Change Snake Color",
        color_button,
        color
    )

    draw_button(
        "Back to Menu",
        back_button,
        GRAY
    )

    return (
        grid_button,
        sound_button,
        color_button,
        back_button
    )


# Game over screen
def draw_game_over():
    screen.fill(BLACK)

    draw_center(
        "GAME OVER",
        100,
        big_font,
        RED
    )

    draw_center(
        f"Player: {player_name}",
        210
    )

    draw_center(
        f"Final Score: {game.score}",
        260
    )

    draw_center(
        f"Reached Level: {game.level}",
        310
    )

    draw_center(
        f"Personal Best: {personal_best}",
        360,
        font,
        YELLOW
    )

    menu_button = pygame.Rect(250, 450, 300, 55)
    retry_button = pygame.Rect(250, 525, 300, 55)

    draw_button(
        "Main Menu",
        menu_button,
        BLUE
    )

    draw_button(
        "Play Again",
        retry_button,
        GREEN
    )

    return menu_button, retry_button


# Start a new game
def start_game():
    global game
    global player_id
    global personal_best
    global saved_result
    global current_screen

    try:
        player_id = get_or_create_player(player_name)

        personal_best = get_personal_best(player_id)

        game = Game(screen, settings)

        saved_result = False

        current_screen = "playing"

    except Exception as error:
        print("Could not start game:", error)


# Save result after game over
def finish_game():
    global personal_best
    global saved_result

    if saved_result:
        return

    try:
        save_score(
            player_id,
            game.score,
            game.level
        )

        personal_best = get_personal_best(player_id)

        saved_result = True

        print("Game result saved successfully!")

    except Exception as error:
        print("Could not save result:", error)


# Main loop
running = True

while running:

    clock.tick(60)

    mouse_position = pygame.mouse.get_pos()

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        # Main menu events
        if current_screen == "menu":

            if event.type == pygame.MOUSEBUTTONDOWN:

                (
                    play_button,
                    leaderboard_button,
                    settings_button,
                    exit_button
                ) = draw_menu()

                if play_button.collidepoint(mouse_position):
                    name_input = ""
                    current_screen = "name"

                elif leaderboard_button.collidepoint(mouse_position):
                    current_screen = "leaderboard"

                elif settings_button.collidepoint(mouse_position):
                    current_screen = "settings"

                elif exit_button.collidepoint(mouse_position):
                    running = False

        # Name input events
        elif current_screen == "name":

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:
                    current_screen = "menu"

                elif event.key == pygame.K_RETURN:

                    player_name = name_input.strip()

                    if player_name:
                        start_game()

                elif event.key == pygame.K_BACKSPACE:
                    name_input = name_input[:-1]

                else:
                    if len(name_input) < 50:
                        if event.unicode.isprintable():
                            name_input += event.unicode

        # Game events
        elif current_screen == "playing":

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    current_screen = "menu"

            game.handle_event(event)

        # Leaderboard events
        elif current_screen == "leaderboard":

            if event.type == pygame.MOUSEBUTTONDOWN:

                back_button = pygame.Rect(
                    250, 570, 300, 55
                )

                if back_button.collidepoint(mouse_position):
                    current_screen = "menu"

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    current_screen = "menu"

        # Settings events
        elif current_screen == "settings":

            if event.type == pygame.MOUSEBUTTONDOWN:

                (
                    grid_button,
                    sound_button,
                    color_button,
                    back_button
                ) = draw_settings()

                if grid_button.collidepoint(mouse_position):
                    settings["show_grid"] = not settings["show_grid"]
                    save_settings(settings)

                elif sound_button.collidepoint(mouse_position):
                    settings["sound"] = not settings["sound"]
                    save_settings(settings)

                elif color_button.collidepoint(mouse_position):

                    current_color = settings["snake_color"]

                    try:
                        color_index = snake_colors.index(current_color)
                    except ValueError:
                        color_index = 0

                    next_index = (
                        color_index + 1
                    ) % len(snake_colors)

                    settings["snake_color"] = snake_colors[next_index]

                    save_settings(settings)

                elif back_button.collidepoint(mouse_position):
                    current_screen = "menu"

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    current_screen = "menu"

        # Game over events
        elif current_screen == "game_over":

            if event.type == pygame.MOUSEBUTTONDOWN:

                (
                    menu_button,
                    retry_button
                ) = draw_game_over()

                if menu_button.collidepoint(mouse_position):
                    current_screen = "menu"

                elif retry_button.collidepoint(mouse_position):
                    start_game()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    current_screen = "menu"

                elif event.key == pygame.K_r:
                    start_game()

    # Update and draw active game
    if current_screen == "playing":

        game.update()

        game.draw()

        # Show personal best during game
        best_text = small_font.render(
            f"Personal Best: {personal_best}",
            True,
            YELLOW
        )

        screen.blit(
            best_text,
            (100, 615)
        )

        if game.game_over:
            finish_game()
            current_screen = "game_over"

    # Draw other screens
    elif current_screen == "menu":
        draw_menu()

    elif current_screen == "name":
        draw_name_screen()

    elif current_screen == "leaderboard":
        draw_leaderboard()

    elif current_screen == "settings":
        draw_settings()

    elif current_screen == "game_over":
        draw_game_over()

    pygame.display.update()


pygame.quit()
sys.exit()
