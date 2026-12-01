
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
PURPLE = (170, 50, 220)

font = pygame.font.SysFont("Arial", 28)
big_font = pygame.font.SysFont("Arial", 55)

# Game area
GAME_WIDTH = 600
GAME_HEIGHT = 600
GAME_LEFT = 100
GAME_TOP = 40

# Food lifetime in milliseconds
FOOD_LIFETIME = 5000


# Create food with random value and position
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

        position = (x, y)

        # Food cannot appear inside the snake
        if position not in snake:
            break

    # Randomly choose food value
    value = random.choice([10, 20, 30])

    # Different colors for different food values
    if value == 10:
        color = RED
    elif value == 20:
        color = YELLOW
    else:
        color = PURPLE

    # Save food position, value, color and expiration time
    return {
        "position": position,
        "value": value,
        "color": color,
        "expires_at": pygame.time.get_ticks() + FOOD_LIFETIME
    }


# Reset game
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

    return (
        snake, direction, next_direction,
        food, score, level, food_count, game_over
    )


(
    snake, direction, next_direction,
    food, score, level, food_count, game_over
) = reset_game()

last_move = pygame.time.get_ticks()


# Draw game
def draw_game():
    screen.fill(BLACK)

    pygame.draw.rect(
        screen,
        GRAY,
        (GAME_LEFT, GAME_TOP, GAME_WIDTH, GAME_HEIGHT),
        3
    )

    # Draw snake
    for index, part in enumerate(snake):
        color = GREEN if index == 0 else DARK_GREEN

        pygame.draw.rect(
            screen,
            color,
            (part[0], part[1], CELL_SIZE, CELL_SIZE),
            border_radius=4
        )

    # Draw food with its own color
    food_x, food_y = food["position"]

    pygame.draw.rect(
        screen,
        food["color"],
        (food_x, food_y, CELL_SIZE, CELL_SIZE),
        border_radius=5
    )

    # Show food value
    food_value_text = font.render(
        str(food["value"]),
        True,
        WHITE
    )

    screen.blit(food_value_text, (food_x - 5, food_y - 28))

    # Calculate remaining food time
    remaining_time = max(
        0,
        (food["expires_at"] - pygame.time.get_ticks() + 999) // 1000
    )

    timer_text = font.render(
        f"Time: {remaining_time}s",
        True,
        WHITE
    )

    screen.blit(timer_text, (100, 5))

    # Show score
    score_text = font.render(f"Score: {score}", True, WHITE)
    screen.blit(score_text, (300, 5))

    # Show level
    level_text = font.render(f"Level: {level}", True, YELLOW)
    screen.blit(level_text, (480, 5))

    # Show collected food count
    food_text = font.render(f"Food: {food_count}", True, WHITE)
    screen.blit(food_text, (650, 5))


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

            # Restart game
            if game_over and event.key == pygame.K_r:
                (
                    snake, direction, next_direction,
                    food, score, level, food_count, game_over
                ) = reset_game()

                last_move = current_time

            if not game_over:

                # Snake controls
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

        # Remove food when its timer reaches zero
        if current_time >= food["expires_at"]:
            food = create_food(snake)

        # Increase snake speed with each level
        move_delay = max(55, 150 - (level - 1) * 15)

        # Move snake after a time interval
        if current_time - last_move >= move_delay:
            last_move = current_time

            direction = next_direction

            head_x, head_y = snake[0]

            new_head = (
                head_x + direction[0],
                head_y + direction[1]
            )

            # Check wall collision
            if (
                new_head[0] < GAME_LEFT
                or new_head[0] >= GAME_LEFT + GAME_WIDTH
                or new_head[1] < GAME_TOP
                or new_head[1] >= GAME_TOP + GAME_HEIGHT
            ):
                game_over = True

            else:
                # Check collision with snake body
                body_to_check = snake[:-1]

                if new_head in body_to_check:
                    game_over = True

                else:
                    snake.insert(0, new_head)

                    # Check if snake eats food
                    if new_head == food["position"]:
                        # Add points according to food value
                        score += food["value"]
                        food_count += 1

                        # Increase level every 3 collected foods
                        level = food_count // 3 + 1

                        # Create new food with a new timer
                        food = create_food(snake)

                    else:
                        # Remove last part if food was not eaten
                        snake.pop()

    # Draw game
    draw_game()

    # Game over screen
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
