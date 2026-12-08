
import pygame
import random

from config import (
    WIDTH, HEIGHT, CELL_SIZE,
    GAME_WIDTH, GAME_HEIGHT,
    GAME_LEFT, GAME_TOP
)


class Game:
    def __init__(self, screen, settings):
        self.screen = screen
        self.settings = settings

        self.font = pygame.font.SysFont("Arial", 22)
        self.small_font = pygame.font.SysFont("Arial", 16)

        self.reset()

    # Reset game
    def reset(self):
        self.snake = [
            (300, 300),
            (280, 300),
            (260, 300)
        ]

        self.direction = (CELL_SIZE, 0)
        self.next_direction = self.direction

        self.score = 0
        self.level = 1
        self.food_count = 0

        self.game_over = False

        self.last_move = pygame.time.get_ticks()

        self.food = None
        self.poison = None

        self.powerup = None
        self.powerup_type = None
        self.powerup_spawn_time = 0

        self.active_powerup_type = None
        self.powerup_end_time = 0

        self.shield = False

        self.obstacles = []

        self.food_created = pygame.time.get_ticks()

        self.create_food()
        self.create_poison()

    # Generate random free position
    def random_position(self):
        available_positions = []

        for x in range(
            GAME_LEFT,
            GAME_LEFT + GAME_WIDTH,
            CELL_SIZE
        ):
            for y in range(
                GAME_TOP,
                GAME_TOP + GAME_HEIGHT,
                CELL_SIZE
            ):
                position = (x, y)

                if position in self.snake:
                    continue

                if position in self.obstacles:
                    continue

                if self.food and position == self.food["position"]:
                    continue

                if position == self.poison:
                    continue

                if position == self.powerup:
                    continue

                available_positions.append(position)

        if not available_positions:
            return None

        return random.choice(available_positions)

    # Create normal food
    def create_food(self):
        position = self.random_position()

        if position is None:
            self.game_over = True
            return

        value = random.choice([10, 20, 30])

        if value == 10:
            color = (230, 40, 40)

        elif value == 20:
            color = (255, 220, 0)

        else:
            color = (170, 50, 220)

        current_time = pygame.time.get_ticks()

        self.food = {
            "position": position,
            "value": value,
            "color": color,
            "expires_at": current_time + 5000
        }

        self.food_created = current_time

    # Create poisonous food
    def create_poison(self):
        self.poison = self.random_position()

    # Create powerup
    def create_powerup(self):
        position = self.random_position()

        if position is None:
            return

        self.powerup = position

        self.powerup_type = random.choice([
            "speed",
            "slow",
            "shield"
        ])

        self.powerup_spawn_time = pygame.time.get_ticks()

    # Create obstacles from level 3
    def create_obstacles(self):
        self.obstacles = []

        head_x, head_y = self.snake[0]

        for _ in range(5):
            position = self.random_position()

            if position is None:
                break

            x, y = position

            distance = abs(x - head_x) + abs(y - head_y)

            # Keep obstacles away from the snake
            if distance < 120:
                continue

            # Keep obstacles separated
            if any(
                abs(x - ox) + abs(y - oy) < CELL_SIZE * 2
                for ox, oy in self.obstacles
            ):
                continue

            self.obstacles.append(position)

    # Change snake direction
    def change_direction(self, new_direction):
        opposite = (
            -self.direction[0],
            -self.direction[1]
        )

        if new_direction != opposite:
            self.next_direction = new_direction

    # Handle keyboard events
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_UP:
                self.change_direction((0, -CELL_SIZE))

            elif event.key == pygame.K_DOWN:
                self.change_direction((0, CELL_SIZE))

            elif event.key == pygame.K_LEFT:
                self.change_direction((-CELL_SIZE, 0))

            elif event.key == pygame.K_RIGHT:
                self.change_direction((CELL_SIZE, 0))

    # Activate collected powerup
    def activate_powerup(self):
        current_time = pygame.time.get_ticks()

        self.active_powerup_type = self.powerup_type

        if self.powerup_type == "speed":
            self.powerup_end_time = current_time + 5000

        elif self.powerup_type == "slow":
            self.powerup_end_time = current_time + 5000

        elif self.powerup_type == "shield":
            self.shield = True
            self.powerup_end_time = 0

        self.powerup = None
        self.powerup_type = None

    # Check collisions
    def check_collision(self, new_head):
        x, y = new_head

        wall_collision = (
            x < GAME_LEFT
            or x >= GAME_LEFT + GAME_WIDTH
            or y < GAME_TOP
            or y >= GAME_TOP + GAME_HEIGHT
        )

        body_collision = new_head in self.snake[:-1]

        obstacle_collision = new_head in self.obstacles

        collision = (
            wall_collision
            or body_collision
            or obstacle_collision
        )

        if collision:

            # Shield ignores one collision
            if self.shield:
                self.shield = False
                self.active_powerup_type = None

                # Keep snake in its current position
                return self.snake[0]

            return None

        return new_head

    # Update game logic
    def update(self):
        if self.game_over:
            return

        current_time = pygame.time.get_ticks()

        # Remove expired powerup
        if (
            self.powerup is not None
            and current_time - self.powerup_spawn_time >= 8000
        ):
            self.powerup = None
            self.powerup_type = None

        # End temporary powerup effect
        if (
            self.powerup_end_time > 0
            and current_time >= self.powerup_end_time
        ):
            self.powerup_end_time = 0
            self.active_powerup_type = None

        # Spawn a new powerup
        if (
            self.powerup is None
            and self.powerup_end_time == 0
            and not self.shield
        ):
            if random.randint(1, 300) == 1:
                self.create_powerup()

        # Remove expired normal food
        if (
            self.food is not None
            and current_time >= self.food["expires_at"]
        ):
            self.create_food()

        # Calculate movement speed
        move_delay = max(
            55,
            150 - (self.level - 1) * 15
        )

        if self.active_powerup_type == "speed":
            move_delay = max(35, move_delay // 2)

        elif self.active_powerup_type == "slow":
            move_delay *= 2

        # Move snake after time interval
        if current_time - self.last_move < move_delay:
            return

        self.last_move = current_time

        self.direction = self.next_direction

        head_x, head_y = self.snake[0]

        new_head = (
            head_x + self.direction[0],
            head_y + self.direction[1]
        )

        checked_head = self.check_collision(new_head)

        if checked_head is None:
            self.game_over = True
            return

        # Shield blocked the collision
        if checked_head == self.snake[0]:
            return

        new_head = checked_head

        self.snake.insert(0, new_head)

        # Eat normal food
        if (
            self.food is not None
            and new_head == self.food["position"]
        ):
            self.score += self.food["value"]

            self.food_count += 1

            # Increase level every 3 foods
            self.level = self.food_count // 3 + 1

            self.create_food()

        # Eat poisonous food
        elif new_head == self.poison:

            # Remove two segments from the original snake
            for _ in range(3):
                if self.snake:
                    self.snake.pop()

            if len(self.snake) <= 1:
                self.game_over = True
                return

            self.create_poison()

        # Collect powerup
        elif new_head == self.powerup:
            self.activate_powerup()

        else:
            # Remove tail if no food was collected
            self.snake.pop()

        # Add obstacles from level 3
        if self.level >= 3 and not self.obstacles:
            self.create_obstacles()

    # Draw text
    def draw_text(self, text, x, y, color=(255, 255, 255)):
        image = self.font.render(text, True, color)
        self.screen.blit(image, (x, y))

    # Draw game
    def draw(self):
        self.screen.fill((20, 20, 20))

        # Game border
        pygame.draw.rect(
            self.screen,
            (100, 100, 100),
            (
                GAME_LEFT,
                GAME_TOP,
                GAME_WIDTH,
                GAME_HEIGHT
            ),
            3
        )

        # Draw grid
        if self.settings.get("show_grid", True):

            for x in range(
                GAME_LEFT,
                GAME_LEFT + GAME_WIDTH,
                CELL_SIZE
            ):
                pygame.draw.line(
                    self.screen,
                    (45, 45, 45),
                    (x, GAME_TOP),
                    (x, GAME_TOP + GAME_HEIGHT)
                )

            for y in range(
                GAME_TOP,
                GAME_TOP + GAME_HEIGHT,
                CELL_SIZE
            ):
                pygame.draw.line(
                    self.screen,
                    (45, 45, 45),
                    (GAME_LEFT, y),
                    (GAME_LEFT + GAME_WIDTH, y)
                )

        # Draw obstacles
        for obstacle in self.obstacles:
            pygame.draw.rect(
                self.screen,
                (120, 120, 120),
                (
                    obstacle[0],
                    obstacle[1],
                    CELL_SIZE,
                    CELL_SIZE
                )
            )

        # Draw snake
        snake_color = tuple(
            self.settings.get(
                "snake_color",
                [40, 200, 70]
            )
        )

        for index, part in enumerate(self.snake):

            color = snake_color

            if index == 0 and self.shield:
                color = (255, 255, 255)

            pygame.draw.rect(
                self.screen,
                color,
                (
                    part[0],
                    part[1],
                    CELL_SIZE,
                    CELL_SIZE
                ),
                border_radius=4
            )

        # Draw normal food
        if self.food is not None:
            food_x, food_y = self.food["position"]

            pygame.draw.rect(
                self.screen,
                self.food["color"],
                (
                    food_x,
                    food_y,
                    CELL_SIZE,
                    CELL_SIZE
                ),
                border_radius=5
            )

            value_text = self.small_font.render(
                str(self.food["value"]),
                True,
                (255, 255, 255)
            )

            self.screen.blit(
                value_text,
                (food_x - 5, food_y - 20)
            )

            remaining_time = max(
                0,
                (
                    self.food["expires_at"]
                    - pygame.time.get_ticks()
                    + 999
                ) // 1000
            )

            self.draw_text(
                f"Food time: {remaining_time}s",
                100,
                5
            )

        # Draw poisonous food
        if self.poison is not None:
            pygame.draw.rect(
                self.screen,
                (170, 50, 220),
                (
                    self.poison[0],
                    self.poison[1],
                    CELL_SIZE,
                    CELL_SIZE
                ),
                border_radius=5
            )

        # Draw powerup
        if self.powerup is not None:

            colors = {
                "speed": (255, 220, 0),
                "slow": (0, 180, 255),
                "shield": (255, 255, 255)
            }

            pygame.draw.rect(
                self.screen,
                colors[self.powerup_type],
                (
                    self.powerup[0],
                    self.powerup[1],
                    CELL_SIZE,
                    CELL_SIZE
                ),
                border_radius=5
            )

        # Draw score
        self.draw_text(
            f"Score: {self.score}",
            300,
            5
        )

        # Draw level
        self.draw_text(
            f"Level: {self.level}",
            480,
            5,
            (255, 220, 0)
        )

        # Draw snake length
        self.draw_text(
            f"Length: {len(self.snake)}",
            650,
            5
        )

        # Draw active powerup
        if self.shield:
            self.draw_text(
                "Shield: ON",
                620,
                615
            )

        elif self.powerup_end_time > pygame.time.get_ticks():

            remaining = (
                self.powerup_end_time
                - pygame.time.get_ticks()
                + 999
            ) // 1000

            self.draw_text(
                f"Power: {remaining}s",
                620,
                615
            )
