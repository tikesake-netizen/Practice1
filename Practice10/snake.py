
import pygame
import random
import sys

pygame.init()

WIDTH = 800
HEIGHT = 650
CELL_SIZE = 20

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake Game")

clock = pygame.time.Clock()

BLACK = (20, 20, 20)
WHITE = (255, 255, 255)
GREEN = (40, 200, 70)
DARK_GREEN = (20, 130, 40)
RED = (230, 40, 40)
GRAY = (70, 70, 70)
YELLOW = (255, 220, 0)

font = pygame.font.SysFont("Arial", 28)
big_font = pygame.font.SysFont("Arial", 55)

# Игровая область
GAME_WIDTH = 600
GAME_HEIGHT = 600
GAME_LEFT = 100
GAME_TOP = 40

# Создаём случайное положение еды
def create_food(snake):
    while True:
        x = random.randrange(
            GAME_LEFT,
            GAME_LEFT + GAME_WIDTH,
            CELL_SIZE
        )

        y = random.randrange(
            GAME_TOP,
            GAME_TOP + GAME_HEIGHT,
            CELL_SIZE
        )

        food = (x, y)

        # Еда не должна появляться внутри змейки
        if food not in snake:
            return food

# Начальное состояние игры
def reset_game():
    snake = [
        (300, 300),
        (280, 300),
        (260, 300)
    ]

    direction = (CELL_SIZE, 0)
    next_direction = direction

    food = create_food(snake)

    score = 0
    level = 1
    food_count = 0

    game_over = False

    return snake, direction, next_direction, food, score, level, food_count, game_over

snake, direction, next_direction, food, score, level, food_count, game_over = reset_game()

last_move = pygame.time.get_ticks()

# Рисуем игровое поле
def draw_game():
    screen.fill(BLACK)

    pygame.draw.rect(
        screen,
        GRAY,
        (GAME_LEFT, GAME_TOP, GAME_WIDTH, GAME_HEIGHT),
        3
    )

    # Рисуем змейку
    for index, part in enumerate(snake):
        color = GREEN if index == 0 else DARK_GREEN

        pygame.draw.rect(
            screen,
            color,
            (part[0], part[1], CELL_SIZE, CELL_SIZE),
            border_radius=4
        )

    # Рисуем еду
    pygame.draw.rect(
        screen,
        RED,
        (food[0], food[1], CELL_SIZE, CELL_SIZE),
        border_radius=5
    )

    # Счётчик очков
    score_text = font.render(f"Score: {score}", True, WHITE)
    screen.blit(score_text, (100, 5))

    # Счётчик уровня
    level_text = font.render(f"Level: {level}", True, YELLOW)
    screen.blit(level_text, (300, 5))

    # Количество съеденной еды
    food_text = font.render(f"Food: {food_count}", True, WHITE)
    screen.blit(food_text, (500, 5))

# Главный игровой цикл
running = True

while running:
    clock.tick(60)

    current_time = pygame.time.get_ticks()

    # Обработка событий
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            # Перезапуск игры
            if game_over and event.key == pygame.K_r:
                snake, direction, next_direction, food, score, level, food_count, game_over = reset_game()
                last_move = current_time

            if not game_over:

                # Управление змейкой
                if event.key == pygame.K_UP:
                    if direction != (0, CELL_SIZE):
                        next_direction = (0, -CELL_SIZE)

                elif event.key == pygame.K_DOWN:
                    if direction != (0, -CELL_SIZE):
                        next_direction = (0, CELL_SIZE)

                elif event.key == pygame.K_LEFT:
                    if direction != (CELL_SIZE, 0):
                        next_direction = (-CELL_SIZE, 0)

                elif event.key == pygame.K_RIGHT:
                    if direction != (-CELL_SIZE, 0):
                        next_direction = (CELL_SIZE, 0)

    if not game_over:

        # Скорость увеличивается с каждым уровнем
        move_delay = max(55, 150 - (level - 1) * 15)

        # Движение змейки через определённый интервал
        if current_time - last_move >= move_delay:
            last_move = current_time

            direction = next_direction

            head_x, head_y = snake[0]

            new_head = (
                head_x + direction[0],
                head_y + direction[1]
            )

            # Проверка столкновения со стенами
            if (
                new_head[0] < GAME_LEFT
                or new_head[0] >= GAME_LEFT + GAME_WIDTH
                or new_head[1] < GAME_TOP
                or new_head[1] >= GAME_TOP + GAME_HEIGHT
            ):
                game_over = True

            else:
                # Проверка столкновения с собственным телом
                # Разрешаем войти в клетку, которую хвост покидает
                body_to_check = snake[:-1]

                if new_head in body_to_check:
                    game_over = True

                else:
                    snake.insert(0, new_head)

                    # Проверка сбора еды
                    if new_head == food:
                        score += 10
                        food_count += 1

                        # Новый уровень каждые 3 съеденные еды
                        level = food_count // 3 + 1

                        food = create_food(snake)

                    else:
                        # Удаляем последний элемент, если еда не съедена
                        snake.pop()

    # Отрисовка игры
    draw_game()

    # Экран окончания игры
    if game_over:

        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(190)
        overlay.fill(BLACK)

        screen.blit(overlay, (0, 0))

        game_over_text = big_font.render(
            "GAME OVER",
            True,
            RED
        )

        score_text = font.render(
            f"Final Score: {score}",
            True,
            WHITE
        )

        level_text = font.render(
            f"Reached Level: {level}",
            True,
            YELLOW
        )

        restart_text = font.render(
            "Press R to restart",
            True,
            WHITE
        )

        screen.blit(
            game_over_text,
            (
                WIDTH // 2 - game_over_text.get_width() // 2,
                230
            )
        )

        screen.blit(
            score_text,
            (
                WIDTH // 2 - score_text.get_width() // 2,
                310
            )
        )

        screen.blit(
            level_text,
            (
                WIDTH // 2 - level_text.get_width() // 2,
                350
            )
        )

        screen.blit(
            restart_text,
            (
                WIDTH // 2 - restart_text.get_width() // 2,
                410
            )
        )

    pygame.display.update()

pygame.quit()
sys.exit()
