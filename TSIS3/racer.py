
import pygame
import random
import time


WIDTH = 800
HEIGHT = 600

ROAD_LEFT = 170
ROAD_RIGHT = 630

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (90, 90, 90)
DARK = (40, 40, 40)
YELLOW = (255, 220, 0)
RED = (220, 40, 40)
BLUE = (40, 100, 255)
GREEN = (30, 200, 80)
ORANGE = (255, 140, 0)


class RacerGame:

    def __init__(self, settings):
        self.settings = settings

        colors = {
            "blue": BLUE,
            "red": RED,
            "green": GREEN,
            "yellow": YELLOW
        }

        self.player_color = colors.get(
            settings.get("car_color", "blue"), BLUE
        )

        self.player = pygame.Rect(378, 490, 45, 75)

        self.enemies = []
        self.coins = []
        self.obstacles = []
        self.powerups = []

        self.road_lines = list(range(-100, 700, 100))

        self.score = 0
        self.coins_collected = 0
        self.distance = 0

        self.game_over = False
        self.finished = False

        self.active_power = None
        self.power_end = 0

        self.shield = False
        self.repair = False

        self.speed = 5

        multipliers = {
            "easy": 0.8,
            "normal": 1.0,
            "hard": 1.3
        }

        self.multiplier = multipliers.get(
            settings.get("difficulty", "normal"), 1.0
        )

        now = pygame.time.get_ticks()

        self.enemy_timer = now
        self.coin_timer = now
        self.obstacle_timer = now
        self.power_timer = now
        self.event_timer = now

        self.road_event = None

    def difficulty_level(self):
        return 1 + int(self.distance // 1000)

    def current_speed(self):
        speed = (
            self.speed
            + self.coins_collected // 5
            + int(self.distance // 1000)
        ) * self.multiplier

        if self.active_power == "nitro":
            if time.time() < self.power_end:
                speed *= 1.7
            else:
                self.active_power = None

        return speed

    def final_score(self):
        return int(self.score + self.distance * 0.5)

    def collision(self):
        if self.shield:
            self.shield = False
            self.active_power = None
            return

        if self.repair:
            self.repair = False
            self.active_power = None
            return

        self.game_over = True

    def spawn_enemy(self):
        now = pygame.time.get_ticks()

        interval = max(
            450, 1300 - self.difficulty_level() * 100
        )

        if now - self.enemy_timer < interval:
            return

        lanes = [247, 400, 553]
        random.shuffle(lanes)

        for lane in lanes:
            safe = all(
                abs(enemy["rect"].centerx - lane) > 60
                or enemy["rect"].y > 150
                for enemy in self.enemies
            )

            if safe:
                rect = pygame.Rect(
                    lane - 22, -80, 45, 75
                )

                self.enemies.append({
                    "rect": rect,
                    "color": random.choice([
                        RED, BLUE, ORANGE, GREEN
                    ])
                })

                self.enemy_timer = now
                return

    def spawn_coin(self):
        now = pygame.time.get_ticks()

        if now - self.coin_timer < 1100:
            return

        lane = random.choice([247, 400, 553])

        value = random.choices(
            [1, 3, 5],
            weights=[50, 30, 20]
        )[0]

        self.coins.append({
            "x": lane,
            "y": -30,
            "value": value
        })

        self.coin_timer = now

    def spawn_obstacle(self):
        now = pygame.time.get_ticks()

        interval = max(
            800, 2800 - self.difficulty_level() * 180
        )

        if now - self.obstacle_timer < interval:
            return

        lane = random.choice([247, 400, 553])

        for obj in self.obstacles + self.enemies:
            rect = obj["rect"]

            if abs(rect.centerx - lane) < 60 and rect.y < 170:
                return

        kind = random.choice([
            "oil", "pothole", "barrier"
        ])

        self.obstacles.append({
            "rect": pygame.Rect(
                lane - 25, -50, 50, 45
            ),
            "type": kind
        })

        self.obstacle_timer = now

    def spawn_powerup(self):
        now = pygame.time.get_ticks()

        if now - self.power_timer < 8500:
            return

        if self.active_power is not None or self.powerups:
            return

        lane = random.choice([247, 400, 553])

        kind = random.choice([
            "nitro", "shield", "repair"
        ])

        self.powerups.append({
            "x": lane,
            "y": -40,
            "type": kind,
            "created": now
        })

        self.power_timer = now

    def spawn_event(self):
        now = pygame.time.get_ticks()

        if self.road_event is not None:
            return

        if now - self.event_timer < 14000:
            return

        kind = random.choice([
            "moving_barrier", "nitro_strip"
        ])

        self.road_event = {
            "type": kind,
            "x": random.choice([247, 400, 553]),
            "y": -50,
            "direction": 1
        }

        self.event_timer = now

    def collect_powerup(self, kind):
        self.active_power = kind

        if kind == "nitro":
            self.power_end = time.time() + 4

        elif kind == "shield":
            self.shield = True

        elif kind == "repair":
            self.repair = True

            if self.obstacles:
                nearest = max(
                    self.obstacles,
                    key=lambda obj: obj["rect"].y
                )

                self.obstacles.remove(nearest)

            self.score += 100

    def update(self):

        if self.game_over or self.finished:
            return

        keys = pygame.key.get_pressed()

        if keys[pygame.K_LEFT]:
            self.player.x -= 7

        if keys[pygame.K_RIGHT]:
            self.player.x += 7

        if keys[pygame.K_UP]:
            self.player.y -= 7

        if keys[pygame.K_DOWN]:
            self.player.y += 7

        self.player.clamp_ip(
            pygame.Rect(
                ROAD_LEFT + 10,
                0,
                440,
                HEIGHT
            )
        )

        speed = self.current_speed()

        # Distance calculation
        self.distance += speed / 15

        if self.distance >= 3000:
            self.distance = 3000
            self.finished = True
            return

        # Road movement
        for i in range(len(self.road_lines)):
            self.road_lines[i] += speed

            if self.road_lines[i] > HEIGHT:
                self.road_lines[i] = -100

        # Spawn objects
        self.spawn_enemy()
        self.spawn_coin()
        self.spawn_obstacle()
        self.spawn_powerup()
        self.spawn_event()

        # Enemy collisions
        for enemy in self.enemies[:]:

            enemy["rect"].y += speed

            if enemy["rect"].top > HEIGHT:
                self.enemies.remove(enemy)
                self.score += 50

            elif self.player.colliderect(enemy["rect"]):
                self.enemies.remove(enemy)
                self.collision()

                if self.game_over:
                    return

        # Coin collection
        for coin in self.coins[:]:

            coin["y"] += speed

            rect = pygame.Rect(
                coin["x"] - 15,
                int(coin["y"]) - 15,
                30,
                30
            )

            if self.player.colliderect(rect):
                self.score += coin["value"]
                self.coins_collected += 1
                self.coins.remove(coin)

            elif coin["y"] > HEIGHT:
                self.coins.remove(coin)

        # Obstacles
        for obstacle in self.obstacles[:]:

            rect = obstacle["rect"]
            rect.y += speed

            if rect.top > HEIGHT:
                self.obstacles.remove(obstacle)

            elif self.player.colliderect(rect):

                if obstacle["type"] == "oil":
                    self.player.x += random.choice([-35, 35])

                    self.player.clamp_ip(
                        pygame.Rect(180, 0, 440, HEIGHT)
                    )

                else:
                    self.collision()

                    if self.game_over:
                        self.obstacles.remove(obstacle)
                        return

                self.obstacles.remove(obstacle)

        # Powerups
        now = pygame.time.get_ticks()

        for power in self.powerups[:]:

            power["y"] += speed

            if now - power["created"] > 7000:
                self.powerups.remove(power)
                continue

            rect = pygame.Rect(
                power["x"] - 18,
                int(power["y"]) - 18,
                36,
                36
            )

            if self.player.colliderect(rect):
                self.collect_powerup(power["type"])
                self.powerups.remove(power)

        # Dynamic road events
        if self.road_event is not None:

            event = self.road_event
            event["y"] += speed

            if event["type"] == "moving_barrier":

                event["x"] += event["direction"] * 2

                if event["x"] < 205 or event["x"] > 595:
                    event["direction"] *= -1

                rect = pygame.Rect(
                    event["x"] - 35,
                    event["y"],
                    70,
                    30
                )

                if self.player.colliderect(rect):
                    self.road_event = None
                    self.collision()

                    if self.game_over:
                        return

            else:

                rect = pygame.Rect(
                    event["x"] - 35,
                    event["y"],
                    70,
                    50
                )

                if self.player.colliderect(rect):
                    self.score += 100
                    self.road_event = None

            if (
                self.road_event is not None
                and event["y"] > HEIGHT
            ):
                self.road_event = None

    def draw(self, screen):

        screen.fill(GREEN)

        # Road
        pygame.draw.rect(
            screen,
            DARK,
            (ROAD_LEFT, 0, 460, HEIGHT)
        )

        pygame.draw.rect(
            screen,
            WHITE,
            (ROAD_LEFT, 0, 5, HEIGHT)
        )

        pygame.draw.rect(
            screen,
            WHITE,
            (ROAD_RIGHT - 5, 0, 5, HEIGHT)
        )

        # Road lines
        for y in self.road_lines:

            pygame.draw.rect(
                screen,
                YELLOW,
                (320, y, 5, 55)
            )

            pygame.draw.rect(
                screen,
                YELLOW,
                (475, y, 5, 55)
            )

        # Enemy cars
        for enemy in self.enemies:

            pygame.draw.rect(
                screen,
                enemy["color"],
                enemy["rect"],
                border_radius=8
            )

        # Coins
        for coin in self.coins:

            color = (
                YELLOW if coin["value"] == 1
                else ORANGE
            )

            pygame.draw.circle(
                screen,
                color,
                (coin["x"], int(coin["y"])),
                14
            )

            font = pygame.font.Font(None, 20)

            label = font.render(
                str(coin["value"]),
                True,
                BLACK
            )

            screen.blit(
                label,
                (coin["x"] - 5, int(coin["y"]) - 7)
            )

        # Obstacles
        for obstacle in self.obstacles:

            rect = obstacle["rect"]
            kind = obstacle["type"]

            if kind == "oil":

                pygame.draw.ellipse(
                    screen, BLACK, rect
                )

            elif kind == "pothole":

                pygame.draw.ellipse(
                    screen, BLACK, rect
                )

                pygame.draw.ellipse(
                    screen, GRAY, rect, 3
                )

            else:

                pygame.draw.rect(
                    screen, RED, rect,
                    border_radius=4
                )

                pygame.draw.line(
                    screen,
                    WHITE,
                    rect.topleft,
                    rect.bottomright,
                    4
                )

        # Powerups
        for power in self.powerups:

            colors = {
                "nitro": BLUE,
                "shield": GREEN,
                "repair": ORANGE
            }

            letters = {
                "nitro": "N",
                "shield": "S",
                "repair": "R"
            }

            pygame.draw.circle(
                screen,
                colors[power["type"]],
                (power["x"], int(power["y"])),
                18
            )

            font = pygame.font.Font(None, 24)

            label = font.render(
                letters[power["type"]],
                True,
                WHITE
            )

            screen.blit(
                label,
                (power["x"] - 6, int(power["y"]) - 9)
            )

        # Road events
        if self.road_event is not None:

            event = self.road_event

            if event["type"] == "moving_barrier":

                pygame.draw.rect(
                    screen,
                    ORANGE,
                    (
                        event["x"] - 35,
                        event["y"],
                        70,
                        30
                    )
                )

            else:

                pygame.draw.rect(
                    screen,
                    BLUE,
                    (
                        event["x"] - 35,
                        event["y"],
                        70,
                        50
                    )
                )

        # Player car
        pygame.draw.rect(
            screen,
            self.player_color,
            self.player,
            border_radius=8
        )

        pygame.draw.rect(
            screen,
            WHITE,
            (
                self.player.x + 8,
                self.player.y + 10,
                29,
                15
            ),
            border_radius=4
        )

        # Shield visual effect
        if self.shield:

            pygame.draw.rect(
                screen,
                GREEN,
                self.player.inflate(12, 12),
                3,
                border_radius=12
            )

        # Information
        font = pygame.font.Font(None, 28)
        small = pygame.font.Font(None, 24)

        information = [
            f"Coins: {self.coins_collected}",
            f"Score: {self.final_score()}",
            f"Distance: {int(self.distance)} / 3000 m",
            f"Level: {self.difficulty_level()}"
        ]

        for i, text in enumerate(information):

            screen.blit(
                font.render(text, True, WHITE),
                (10, 12 + i * 32)
            )

        # Active powerup
        if self.active_power:

            if self.active_power == "nitro":

                remaining = max(
                    0,
                    self.power_end - time.time()
                )

                status = f"NITRO: {remaining:.1f}s"

            elif self.active_power == "shield":

                status = "SHIELD: 1 HIT"

            else:

                status = "REPAIR: 1 HIT"

            screen.blit(
                small.render(status, True, YELLOW),
                (10, 150)
            )
