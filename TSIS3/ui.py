
import pygame

WHITE = (255, 255, 255)
BLACK = (20, 20, 25)
BLUE = (40, 100, 220)
DARK_BLUE = (25, 45, 90)
GRAY = (100, 100, 110)
GREEN = (30, 170, 90)


def draw_text(screen, text, x, y, size=30, color=WHITE, center=True):
    font = pygame.font.Font(None, size)
    image = font.render(str(text), True, color)

    if center:
        rect = image.get_rect(center=(x, y))
    else:
        rect = image.get_rect(topleft=(x, y))

    screen.blit(image, rect)


def draw_button(screen, text, x, y, width=220, height=48):
    rect = pygame.Rect(x, y, width, height)

    mouse = pygame.mouse.get_pos()
    color = BLUE if rect.collidepoint(mouse) else DARK_BLUE

    pygame.draw.rect(
        screen, color, rect, border_radius=10
    )

    pygame.draw.rect(
        screen, WHITE, rect, 2, border_radius=10
    )

    draw_text(
        screen, text,
        x + width // 2,
        y + height // 2,
        27
    )

    return rect


def draw_menu(screen):
    screen.fill(BLACK)

    draw_text(screen, "RACER GAME", 400, 100, 65, BLUE)

    buttons = {}

    buttons["play"] = draw_button(
        screen, "PLAY", 290, 200
    )

    buttons["leaderboard"] = draw_button(
        screen, "LEADERBOARD", 290, 270
    )

    buttons["settings"] = draw_button(
        screen, "SETTINGS", 290, 340
    )

    buttons["quit"] = draw_button(
        screen, "EXIT", 290, 410
    )

    return buttons


def draw_name_screen(screen, name):
    screen.fill(BLACK)

    draw_text(screen, "ENTER YOUR NAME", 400, 180, 50)

    pygame.draw.rect(
        screen, WHITE,
        (220, 260, 360, 55),
        2, border_radius=8
    )

    draw_text(screen, name + "|", 400, 287, 32)

    button = draw_button(
        screen, "START RACE", 290, 370
    )

    draw_text(
        screen, "Type your name and press Enter",
        400, 450, 23, GRAY
    )

    return button


def draw_settings(screen, settings):
    screen.fill(BLACK)

    draw_text(screen, "SETTINGS", 400, 100, 55, BLUE)

    draw_text(
        screen,
        f"Sound: {'ON' if settings['sound'] else 'OFF'}",
        400, 200
    )

    draw_text(
        screen,
        f"Car color: {settings['car_color'].upper()}",
        400, 280
    )

    draw_text(
        screen,
        f"Difficulty: {settings['difficulty'].upper()}",
        400, 360
    )

    buttons = {}

    buttons["sound"] = draw_button(
        screen, "TOGGLE SOUND", 290, 225
    )

    buttons["color"] = draw_button(
        screen, "CHANGE COLOR", 290, 305
    )

    buttons["difficulty"] = draw_button(
        screen, "CHANGE DIFFICULTY", 290, 385
    )

    buttons["back"] = draw_button(
        screen, "BACK", 290, 465
    )

    return buttons


def draw_leaderboard(screen, scores):
    screen.fill(BLACK)

    draw_text(
        screen, "TOP 10 PLAYERS",
        400, 65, 50, BLUE
    )

    draw_text(
        screen, "RANK       NAME       SCORE       DISTANCE",
        400, 125, 25, GRAY
    )

    for i, player in enumerate(scores):
        y = 165 + i * 35

        name = str(player.get("name", "Player"))[:12]
        score = player.get("score", 0)
        distance = player.get("distance", 0)

        line = (
            f"{i + 1}.          {name}          "
            f"{score}          {distance} m"
        )

        draw_text(screen, line, 400, y, 23)

    button = draw_button(
        screen, "BACK", 290, 535
    )

    return button


def draw_game_over(screen, game, player_name):
    screen.fill(BLACK)

    if game.finished:
        draw_text(
            screen, "YOU WIN!",
            400, 130, 65, GREEN
        )
    else:
        draw_text(
            screen, "GAME OVER",
            400, 130, 65, (255, 60, 60)
        )

    draw_text(
        screen, f"Player: {player_name}",
        400, 220, 30
    )

    draw_text(
        screen, f"Score: {game.final_score()}",
        400, 270, 30
    )

    draw_text(
        screen, f"Distance: {int(game.distance)} m",
        400, 320, 30
    )

    draw_text(
        screen, f"Coins: {game.coins_collected}",
        400, 370, 30
    )

    buttons = {}

    buttons["retry"] = draw_button(
        screen, "PLAY AGAIN", 290, 430
    )

    buttons["menu"] = draw_button(
        screen, "MAIN MENU", 290, 495
    )

    return buttons
