
import pygame
import random
import sys

pygame.init()

WIDTH = 800
HEIGHT = 600

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Racer Game")

clock = pygame.time.Clock()

WHITE = (255, 255, 255)
BLACK = (20, 20, 20)
GRAY = (65, 65, 65)
GREEN = (30, 140, 60)
RED = (220, 40, 40)
BLUE = (40, 100, 230)
YELLOW = (255, 220, 0)
ORANGE = (255, 150, 0)
GOLD = (255, 190, 0)

font = pygame.font.SysFont("Arial", 28)
big_font = pygame.font.SysFont("Arial", 55)
small_font = pygame.font.SysFont("Arial", 16)

ROAD_LEFT = 170
ROAD_RIGHT = 630
ROAD_WIDTH = ROAD_RIGHT - ROAD_LEFT

CAR_WIDTH = 45
CAR_HEIGHT = 75

# Enemy speed increases after every 5 collected coins.
COINS_TO_SPEED_UP = 5


# Create player car
def create_player():
    return pygame.Rect(
        WIDTH // 2 - CAR_WIDTH // 2,
        HEIGHT - 110,
        CAR_WIDTH,
        CAR_HEIGHT
    )


# Reset all game values
def reset_game():
    player = create_player()
    enemies = []
    coins = []
    score = 0
    collected_coins = 0
    speed = 5
    game_over = False
    last_enemy_spawn = pygame.time.get_ticks()
    last_coin_spawn = pygame.time.get_ticks()

    return (
        player, enemies, coins, score, collected_coins,
        speed, game_over, last_enemy_spawn, last_coin_spawn
    )


(
    player, enemies, coins, score, collected_coins,
    speed, game_over, last_enemy_spawn, last_coin_spawn
) = reset_game()


# Draw a car
def draw_car(rect, color):
    pygame.draw.rect(screen, color, rect, border_radius=8)

    window = pygame.Rect(rect.x + 8, rect.y + 12, rect.width - 16, 20)
    pygame.draw.rect(screen, (150, 210, 240), window, border_radius=4)

    pygame.draw.rect(screen, BLACK, (rect.x - 5, rect.y + 12, 7, 18))
    pygame.draw.rect(screen, BLACK, (rect.right - 2, rect.y + 12, 7, 18))
    pygame.draw.rect(screen, BLACK, (rect.x - 5, rect.bottom - 28, 7, 18))
    pygame.draw.rect(screen, BLACK, (rect.right - 2, rect.bottom - 28, 7, 18))


# Create enemy car
def create_enemy():
    x = random.randint(ROAD_LEFT + 25, ROAD_RIGHT - CAR_WIDTH - 25)
    return pygame.Rect(x, -CAR_HEIGHT, CAR_WIDTH, CAR_HEIGHT)


# Create coins with different weights
def create_coin():
    for attempt in range(30):
        x = random.randint(ROAD_LEFT + 20, ROAD_RIGHT - 40)
        y = random.randint(-150, -30)

        # Randomly choose coin value
        value = random.choices(
            [1, 3, 5],
            weights=[50, 30, 20]
        )[0]

        # Different coin sizes and colors
        if value == 1:
            radius = 10
            color = YELLOW
        elif value == 3:
            radius = 14
            color = ORANGE
        else:
            radius = 18
            color = GOLD

        coin_rect = pygame.Rect(
            x, y, radius * 2, radius * 2
        )

        # Check that coin does not appear inside an enemy
        if not any(coin_rect.colliderect(enemy) for enemy in enemies):
            return {
                "rect": coin_rect,
                "value": value,
                "radius": radius,
                "color": color
            }

    return None


# Draw the road
def draw_road():
    screen.fill(GREEN)

    pygame.draw.rect(
        screen,
        GRAY,
        (ROAD_LEFT, 0, ROAD_WIDTH, HEIGHT)
    )

    pygame.draw.line(screen, WHITE, (ROAD_LEFT, 0), (ROAD_LEFT, HEIGHT), 5)
    pygame.draw.line(screen, WHITE, (ROAD_RIGHT, 0), (ROAD_RIGHT, HEIGHT), 5)

    for y in range(0, HEIGHT, 100):
        pygame.draw.rect(
            screen,
            YELLOW,
            (WIDTH // 2 - 5, y, 10, 50)
        )


# Main game loop
running = True

while running:
    clock.tick(60)

    current_time = pygame.time.get_ticks()

    # Handle events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if game_over and event.key == pygame.K_r:
                (
                    player, enemies, coins, score, collected_coins,
                    speed, game_over, last_enemy_spawn, last_coin_spawn
                ) = reset_game()

    if not game_over:
        # Player movement
        keys = pygame.key.get_pressed()

        if keys[pygame.K_LEFT]:
            player.x -= 6

        if keys[pygame.K_RIGHT]:
            player.x += 6

        if keys[pygame.K_UP]:
            player.y -= 5

        if keys[pygame.K_DOWN]:
            player.y += 5

        # Keep player inside the road
        if player.left < ROAD_LEFT + 5:
            player.left = ROAD_LEFT + 5

        if player.right > ROAD_RIGHT - 5:
            player.right = ROAD_RIGHT - 5

        if player.top < 0:
            player.top = 0

        if player.bottom > HEIGHT:
            player.bottom = HEIGHT

        # Spawn enemy cars
        if current_time - last_enemy_spawn > 1100:
            enemies.append(create_enemy())
            last_enemy_spawn = current_time

        # Spawn coins randomly
        if current_time - last_coin_spawn > 1300:
            new_coin = create_coin()

            if new_coin is not None:
                coins.append(new_coin)

            last_coin_spawn = current_time

        # Move enemy cars
        for enemy in enemies[:]:
            enemy.y += speed

            if enemy.top > HEIGHT:
                enemies.remove(enemy)

            # Check collision with player
            if player.colliderect(enemy):
                game_over = True

        # Move and collect coins
        for coin in coins[:]:
            coin_rect = coin["rect"]
            coin_rect.y += speed

            # Remove coins outside the screen
            if coin_rect.top > HEIGHT:
                coins.remove(coin)

            # Collect coin and add its value to score
            elif player.colliderect(coin_rect):
                score += coin["value"]
                collected_coins += 1
                coins.remove(coin)

        # Increase enemy speed after every 5 collected coins
        speed = 5 + collected_coins // COINS_TO_SPEED_UP

    # Draw everything
    draw_road()

    draw_car(player, BLUE)

    for enemy in enemies:
        draw_car(enemy, RED)

    # Draw coins with different sizes and values
    for coin in coins:
        coin_rect = coin["rect"]
        radius = coin["radius"]
        color = coin["color"]

        pygame.draw.circle(screen, color, coin_rect.center, radius)
        pygame.draw.circle(screen, ORANGE, coin_rect.center, radius, 3)

        value_text = small_font.render(
            str(coin["value"]), True, BLACK
        )

        screen.blit(
            value_text,
            (
                coin_rect.centerx - value_text.get_width() // 2,
                coin_rect.centery - value_text.get_height() // 2
            )
        )

    # Show score and speed
    score_text = font.render(f"Coins: {score}", True, WHITE)
    screen.blit(score_text, (WIDTH - 160, 15))

    speed_text = font.render(f"Speed: {speed}", True, WHITE)
    screen.blit(speed_text, (20, 15))

    collected_text = font.render(
        f"Collected: {collected_coins}", True, WHITE
    )
    screen.blit(collected_text, (20, 50))

    # Game over screen
    if game_over:
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(180)
        overlay.fill(BLACK)
        screen.blit(overlay, (0, 0))

        game_over_text = big_font.render("GAME OVER", True, RED)
        final_score = font.render(f"Your coins: {score}", True, WHITE)
        restart_text = font.render("Press R to restart", True, YELLOW)

        screen.blit(
            game_over_text,
            (WIDTH // 2 - game_over_text.get_width() // 2, 210)
        )

        screen.blit(
            final_score,
            (WIDTH // 2 - final_score.get_width() // 2, 290)
        )

        screen.blit(
            restart_text,
            (WIDTH // 2 - restart_text.get_width() // 2, 350)
        )

    pygame.display.update()

pygame.quit()
sys.exit()
