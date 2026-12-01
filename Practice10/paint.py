
import pygame
import sys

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

font = pygame.font.SysFont("Arial", 20)

# Создаём холст для рисования
canvas = pygame.Surface((WIDTH, HEIGHT - TOOLBAR_HEIGHT))
canvas.fill(WHITE)

# Доступные цвета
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

# Доступные инструменты
tools = ["Pencil", "Rectangle", "Circle", "Eraser"]
current_tool = "Pencil"

drawing = False
start_pos = None
last_pos = None

# Рисуем панель инструментов
def draw_toolbar():
    pygame.draw.rect(
        screen,
        GRAY,
        (0, 0, WIDTH, TOOLBAR_HEIGHT)
    )

    # Кнопки инструментов
    for index, tool in enumerate(tools):
        x = 10 + index * 115
        button = pygame.Rect(x, 10, 105, 35)

        if current_tool == tool:
            pygame.draw.rect(screen, YELLOW, button)
        else:
            pygame.draw.rect(screen, WHITE, button)

        pygame.draw.rect(screen, BLACK, button, 2)

        text = font.render(tool, True, BLACK)
        screen.blit(text, (x + 8, 17))

    # Палитра цветов
    for index, color in enumerate(colors):
        x = 15 + index * 45
        color_rect = pygame.Rect(x, 60, 30, 30)

        pygame.draw.rect(screen, color, color_rect)

        if current_color == color:
            pygame.draw.rect(screen, WHITE, color_rect, 4)
            pygame.draw.rect(screen, BLACK, color_rect, 2)
        else:
            pygame.draw.rect(screen, BLACK, color_rect, 1)

    # Кнопки очистки и сохранения
    clear_button = pygame.Rect(850, 10, 65, 35)
    save_button = pygame.Rect(925, 10, 65, 35)

    pygame.draw.rect(screen, RED, clear_button)
    pygame.draw.rect(screen, GREEN, save_button)

    clear_text = font.render("Clear", True, WHITE)
    save_text = font.render("Save", True, WHITE)

    screen.blit(clear_text, (857, 17))
    screen.blit(save_text, (934, 17))

# Основной игровой цикл
running = True

while running:
    clock.tick(60)

    # Показываем холст
    screen.blit(canvas, (0, TOOLBAR_HEIGHT))

    # Рисуем панель инструментов
    draw_toolbar()

    # Обработка событий
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        # Нажатие клавиш
        if event.type == pygame.KEYDOWN:

            # Сохранение через Ctrl + S
            if event.key == pygame.K_s and pygame.key.get_mods() & pygame.KMOD_CTRL:
                pygame.image.save(canvas, "my_drawing.png")
                print("Drawing saved!")

        # Нажатие мыши
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

            mouse_x, mouse_y = event.pos

            # Проверяем нажатие на панель инструментов
            if mouse_y < TOOLBAR_HEIGHT:

                # Выбор инструмента
                for index, tool in enumerate(tools):
                    x = 10 + index * 115
                    button = pygame.Rect(x, 10, 105, 35)

                    if button.collidepoint(event.pos):
                        current_tool = tool

                # Выбор цвета
                for index, color in enumerate(colors):
                    x = 15 + index * 45
                    color_rect = pygame.Rect(x, 60, 30, 30)

                    if color_rect.collidepoint(event.pos):
                        current_color = color

                # Очистка холста
                clear_button = pygame.Rect(850, 10, 65, 35)

                if clear_button.collidepoint(event.pos):
                    canvas.fill(WHITE)

                # Сохранение рисунка
                save_button = pygame.Rect(925, 10, 65, 35)

                if save_button.collidepoint(event.pos):
                    pygame.image.save(canvas, "my_drawing.png")
                    print("Drawing saved!")

            else:
                # Начинаем рисование только на холсте
                drawing = True

                start_pos = (
                    mouse_x,
                    mouse_y - TOOLBAR_HEIGHT
                )

                last_pos = start_pos

        # Движение мыши
        if event.type == pygame.MOUSEMOTION and drawing:

            mouse_x, mouse_y = event.pos

            if mouse_y >= TOOLBAR_HEIGHT:

                current_pos = (
                    mouse_x,
                    mouse_y - TOOLBAR_HEIGHT
                )

                # Свободное рисование
                if current_tool == "Pencil":
                    pygame.draw.line(
                        canvas,
                        current_color,
                        last_pos,
                        current_pos,
                        4
                    )

                    last_pos = current_pos

                # Ластик
                elif current_tool == "Eraser":
                    pygame.draw.line(
                        canvas,
                        WHITE,
                        last_pos,
                        current_pos,
                        20
                    )

                    last_pos = current_pos

        # Отпускание мыши
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:

            if drawing:
                mouse_x, mouse_y = event.pos

                end_pos = (
                    max(0, min(WIDTH, mouse_x)),
                    max(0, min(HEIGHT - TOOLBAR_HEIGHT, mouse_y - TOOLBAR_HEIGHT))
                )

                # Рисуем прямоугольник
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

                # Рисуем круг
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

            drawing = False
            start_pos = None
            last_pos = None

    # Обновляем экран
    screen.blit(canvas, (0, TOOLBAR_HEIGHT))
    draw_toolbar()

    pygame.display.update()

pygame.quit()
sys.exit()
