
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

font = pygame.font.SysFont("Arial", 28)
big_font = pygame.font.SysFont("Arial", 55)

# Размеры дороги
ROAD_LEFT = 170
ROAD_RIGHT = 630
ROAD_WIDTH = ROAD_RIGHT - ROAD_LEFT

# Размеры машин
CAR_WIDTH = 45
CAR_HEIGHT = 75

# Создаём игрока
def create_player():
    return pygame.Rect(
        WIDTH // 2 - CAR_WIDTH // 2,
        HEIGHT - 110,
        CAR_WIDTH,
        CAR_HEIGHT
    )

# Начальное состояние игры
def reset_game():
    player = create_player()
    enemies = []
    coins = []
    score = 0
    speed = 5
    game_over = False
    last_enemy_spawn = pygame.time.get_ticks()
    last_coin_spawn = pygame.time.get_ticks()

    return player, enemies, coins, score, speed, game_over, last_enemy_spawn, last_coin_spawn


player, enemies, coins, score, speed, game_over, last_enemy_spawn, last_coin_spawn = reset_game()

# Рисуем машину
def draw_car(rect, color):
    pygame.draw.rect(screen, color, rect, border_radius=8)

    # Окно машины
    window = pygame.Rect(rect.x + 8, rect.y + 12, rect.width - 16, 20)
    pygame.draw.rect(screen, (150, 210, 240), window, border_radius=4)

    # Колёса
    pygame.draw.rect(screen, BLACK, (rect.x - 5, rect.y + 12, 7, 18))
    pygame.draw.rect(screen, BLACK, (rect.right - 2, rect.y + 12, 7, 18))
    pygame.draw.rect(screen, BLACK, (rect.x - 5, rect.bottom - 28, 7, 18))
    pygame.draw.rect(screen, BLACK, (rect.right - 2, rect.bottom - 28, 7, 18))

# Создаём противника
def create_enemy():
    x = random.randint(ROAD_LEFT + 25, ROAD_RIGHT - CAR_WIDTH - 25)
    return pygame.Rect(x, -CAR_HEIGHT, CAR_WIDTH, CAR_HEIGHT)

# Создаём монету
def create_coin():
    for attempt in range(30):
        x = random.randint(ROAD_LEFT + 20, ROAD_RIGHT - 40)
        y = random.randint(-150, -30)

        coin = pygame.Rect(x, y, 25, 25)

        # Проверяем, чтобы монета не появилась внутри машины
        if not any(coin.colliderect(enemy) for enemy in enemies):
            return coin

    return None

# Рисуем дорогу
def draw_road():
    screen.fill(GREEN)

    pygame.draw.rect(
        screen,
        GRAY,
        (ROAD_LEFT, 0, ROAD_WIDTH, HEIGHT)
    )

    # Границы дороги
    pygame.draw.line(screen, WHITE, (ROAD_LEFT, 0), (ROAD_LEFT, HEIGHT), 5)
    pygame.draw.line(screen, WHITE, (ROAD_RIGHT, 0), (ROAD_RIGHT, HEIGHT), 5)

    # Разметка дороги
    for y in range(0, HEIGHT, 100):
        pygame.draw.rect(
            screen,
            YELLOW,
            (WIDTH // 2 - 5, y, 10, 50)
        )

# Основной игровой цикл
running = True

while running:
    clock.tick(60)

    current_time = pygame.time.get_ticks()

    # Обработка событий
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if game_over and event.key == pygame.K_r:
                player, enemies, coins, score, speed, game_over, last_enemy_spawn, last_coin_spawn = reset_game()

    # Управление машиной
    if not game_over:
        keys = pygame.key.get_pressed()

        if keys[pygame.K_LEFT]:
            player.x -= 6

        if keys[pygame.K_RIGHT]:
            player.x += 6

        if keys[pygame.K_UP]:
            player.y -= 5

        if keys[pygame.K_DOWN]:
            player.y += 5

        # Не разрешаем машине выезжать за границы дороги
        if player.left < ROAD_LEFT + 5:
            player.left = ROAD_LEFT + 5

        if player.right > ROAD_RIGHT - 5:
            player.right = ROAD_RIGHT - 5

        if player.top < 0:
            player.top = 0

        if player.bottom > HEIGHT:
            player.bottom = HEIGHT

        # Появление машин противников
        if current_time - last_enemy_spawn > 1100:
            enemies.append(create_enemy())
            last_enemy_spawn = current_time

        # Случайное появление монет
        if current_time - last_coin_spawn > 1300:
            new_coin = create_coin()

            if new_coin is not None:
                coins.append(new_coin)

            last_coin_spawn = current_time

        # Движение противников
        for enemy in enemies[:]:
            enemy.y += speed

            if enemy.top > HEIGHT:
                enemies.remove(enemy)

            # Проверка столкновения с игроком
            if player.colliderect(enemy):
                game_over = True

        # Движение монет
        for coin in coins[:]:
            coin.y += speed

            # Удаляем монеты, которые ушли за экран
            if coin.top > HEIGHT:
                coins.remove(coin)

            # Проверка сбора монеты
            elif player.colliderect(coin):
                coins.remove(coin)
                score += 1

        # Постепенно увеличиваем скорость
        speed = 5 + score // 5

    # Отрисовка игры
    draw_road()

    # Отрисовка игрока
    draw_car(player, BLUE)

    # Отрисовка противников
    for enemy in enemies:
        draw_car(enemy, RED)

    # Отрисовка монет
    for coin in coins:
        pygame.draw.circle(screen, YELLOW, coin.center, 13)
        pygame.draw.circle(screen, ORANGE, coin.center, 13, 3)
        pygame.draw.circle(screen, WHITE, coin.center, 4)

    # Счётчик монет справа сверху
    score_text = font.render(f"Coins: {score}", True, WHITE)
    screen.blit(score_text, (WIDTH - 160, 15))

    # Отображение скорости
    speed_text = font.render(f"Speed: {speed}", True, WHITE)
    screen.blit(speed_text, (20, 15))

    # Экран окончания игры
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
