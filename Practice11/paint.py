
import pygame
import sys
import math

pygame.init()

WIDTH = 1000
HEIGHT = 700
TOOLBAR_HEIGHT = 100

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Paint Application")

clock = pygame.time.Clock()

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 180, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 220, 0)
ORANGE = (255, 140, 0)
PURPLE = (150, 0, 200)
GRAY = (200, 200, 200)

font = pygame.font.SysFont("Arial", 16)

# Create drawing canvas
canvas = pygame.Surface((WIDTH, HEIGHT - TOOLBAR_HEIGHT))
canvas.fill(WHITE)

# Available colors
colors = [
    BLACK,
    RED,
    GREEN,
    BLUE,
    YELLOW,
    ORANGE,
    PURPLE
]

current_color = BLACK

# Available drawing tools
tools = [
    "Pencil",
    "Rectangle",
    "Circle",
    "Eraser",
    "Square",
    "Right Tri",
    "Equilateral",
    "Diamond"
]

current_tool = "Pencil"

drawing = False
start_pos = None
last_pos = None


# Draw toolbar
def draw_toolbar():
    pygame.draw.rect(
        screen,
        GRAY,
        (0, 0, WIDTH, TOOLBAR_HEIGHT)
    )

    # Draw tool buttons
    for index, tool in enumerate(tools):
        x = 10 + index * 100
        button = pygame.Rect(x, 10, 95, 35)

        if current_tool == tool:
            pygame.draw.rect(screen, YELLOW, button)
        else:
            pygame.draw.rect(screen, WHITE, button)

        pygame.draw.rect(screen, BLACK, button, 2)

        text = font.render(tool, True, BLACK)
        screen.blit(
            text,
            (
                x + (95 - text.get_width()) // 2,
                20
            )
        )

    # Draw color palette
    for index, color in enumerate(colors):
        x = 15 + index * 45
        color_rect = pygame.Rect(x, 60, 30, 30)

        pygame.draw.rect(screen, color, color_rect)

        if current_color == color:
            pygame.draw.rect(screen, WHITE, color_rect, 4)
            pygame.draw.rect(screen, BLACK, color_rect, 2)
        else:
            pygame.draw.rect(screen, BLACK, color_rect, 1)

    # Clear and Save buttons
    clear_button = pygame.Rect(850, 10, 65, 35)
    save_button = pygame.Rect(925, 10, 65, 35)

    pygame.draw.rect(screen, RED, clear_button)
    pygame.draw.rect(screen, GREEN, save_button)

    clear_text = font.render("Clear", True, WHITE)
    save_text = font.render("Save", True, WHITE)

    screen.blit(clear_text, (857, 17))
    screen.blit(save_text, (934, 17))


# Draw a square
def draw_square(start, end):
    rect = pygame.Rect(
        start[0],
        start[1],
        end[0] - start[0],
        end[1] - start[1]
    )

    rect.normalize()

    side = min(rect.width, rect.height)

    square = pygame.Rect(
        rect.x,
        rect.y,
        side,
        side
    )

    pygame.draw.rect(
        canvas,
        current_color,
        square,
        3
    )


# Draw a right triangle
def draw_right_triangle(start, end):
    points = [
        start,
        (end[0], start[1]),
        end
    ]

    pygame.draw.polygon(
        canvas,
        current_color,
        points,
        3
    )


# Draw an equilateral triangle
def draw_equilateral_triangle(start, end):
    left = min(start[0], end[0])
    right = max(start[0], end[0])
    top = min(start[1], end[1])
    bottom = max(start[1], end[1])

    width = right - left
    height = bottom - top

    # Calculate triangle dimensions
    side = min(width, height * 2 / math.sqrt(3))
    triangle_height = side * math.sqrt(3) / 2

    center_x = (left + right) // 2
    center_y = (top + bottom) // 2

    points = [
        (center_x, center_y - triangle_height / 2),
        (center_x - side / 2, center_y + triangle_height / 2),
        (center_x + side / 2, center_y + triangle_height / 2)
    ]

    pygame.draw.polygon(
        canvas,
        current_color,
        points,
        3
    )


# Draw a diamond
def draw_diamond(start, end):
    left = min(start[0], end[0])
    right = max(start[0], end[0])
    top = min(start[1], end[1])
    bottom = max(start[1], end[1])

    center_x = (left + right) // 2
    center_y = (top + bottom) // 2

    points = [
        (center_x, top),
        (right, center_y),
        (center_x, bottom),
        (left, center_y)
    ]

    pygame.draw.polygon(
        canvas,
        current_color,
        points,
        3
    )


# Main game loop
running = True

while running:
    clock.tick(60)

    # Show canvas
    screen.blit(canvas, (0, TOOLBAR_HEIGHT))

    # Draw toolbar
    draw_toolbar()

    # Handle events
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        # Keyboard events
        if event.type == pygame.KEYDOWN:

            # Save drawing with Ctrl + S
            if event.key == pygame.K_s and pygame.key.get_mods() & pygame.KMOD_CTRL:
                pygame.image.save(canvas, "my_drawing.png")
                print("Drawing saved!")

        # Mouse button pressed
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

            mouse_x, mouse_y = event.pos

            # Check toolbar clicks
            if mouse_y < TOOLBAR_HEIGHT:

                # Select drawing tool
                for index, tool in enumerate(tools):
                    x = 10 + index * 100
                    button = pygame.Rect(x, 10, 95, 35)

                    if button.collidepoint(event.pos):
                        current_tool = tool

                # Select color
                for index, color in enumerate(colors):
                    x = 15 + index * 45
                    color_rect = pygame.Rect(x, 60, 30, 30)

                    if color_rect.collidepoint(event.pos):
                        current_color = color

                # Clear canvas
                clear_button = pygame.Rect(850, 10, 65, 35)

                if clear_button.collidepoint(event.pos):
                    canvas.fill(WHITE)

                # Save drawing
                save_button = pygame.Rect(925, 10, 65, 35)

                if save_button.collidepoint(event.pos):
                    pygame.image.save(canvas, "my_drawing.png")
                    print("Drawing saved!")

            else:
                # Start drawing on canvas
                drawing = True

                start_pos = (
                    mouse_x,
                    mouse_y - TOOLBAR_HEIGHT
                )

                last_pos = start_pos

        # Mouse movement
        if event.type == pygame.MOUSEMOTION and drawing:

            mouse_x, mouse_y = event.pos

            if mouse_y >= TOOLBAR_HEIGHT:

                current_pos = (
                    mouse_x,
                    min(HEIGHT - TOOLBAR_HEIGHT, mouse_y - TOOLBAR_HEIGHT)
                )

                # Freehand drawing
                if current_tool == "Pencil":
                    pygame.draw.line(
                        canvas,
                        current_color,
                        last_pos,
                        current_pos,
                        4
                    )

                    last_pos = current_pos

                # Eraser
                elif current_tool == "Eraser":
                    pygame.draw.line(
                        canvas,
                        WHITE,
                        last_pos,
                        current_pos,
                        20
                    )

                    last_pos = current_pos

        # Mouse button released
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:

            if drawing:
                mouse_x, mouse_y = event.pos

                end_pos = (
                    max(0, min(WIDTH, mouse_x)),
                    max(
                        0,
                        min(
                            HEIGHT - TOOLBAR_HEIGHT,
                            mouse_y - TOOLBAR_HEIGHT
                        )
                    )
                )

                # Draw rectangle
                if current_tool == "Rectangle":
                    rect = pygame.Rect(
                        start_pos[0],
                        start_pos[1],
                        end_pos[0] - start_pos[0],
                        end_pos[1] - start_pos[1]
                    )

                    rect.normalize()

                    pygame.draw.rect(
                        canvas,
                        current_color,
                        rect,
                        3
                    )

                # Draw circle
                elif current_tool == "Circle":
                    center_x = (start_pos[0] + end_pos[0]) // 2
                    center_y = (start_pos[1] + end_pos[1]) // 2

                    radius_x = abs(end_pos[0] - start_pos[0]) // 2
                    radius_y = abs(end_pos[1] - start_pos[1]) // 2

                    pygame.draw.ellipse(
                        canvas,
                        current_color,
                        (
                            center_x - radius_x,
                            center_y - radius_y,
                            radius_x * 2,
                            radius_y * 2
                        ),
                        3
                    )

                # Draw square
                elif current_tool == "Square":
                    draw_square(start_pos, end_pos)

                # Draw right triangle
                elif current_tool == "Right Tri":
                    draw_right_triangle(start_pos, end_pos)

                # Draw equilateral triangle
                elif current_tool == "Equilateral":
                    draw_equilateral_triangle(start_pos, end_pos)

                # Draw diamond
                elif current_tool == "Diamond":
                    draw_diamond(start_pos, end_pos)

            drawing = False
            start_pos = None
            last_pos = None

    # Update screen
    screen.blit(canvas, (0, TOOLBAR_HEIGHT))
    draw_toolbar()

    pygame.display.update()

pygame.quit()
sys.exit()
