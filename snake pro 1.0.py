
import pygame
import pygame.gfxdraw
import random
import math

try:
    import arabic_reshaper
    from bidi.algorithm import get_display

    def fa(text):
        return get_display(arabic_reshaper.reshape(text))
except ImportError:
    def fa(text):
        return text

pygame.init()

W, H = pygame.display.get_surface().get_size() if pygame.display.get_surface() else (720, 1280)
screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
W, H = screen.get_size()

pygame.display.set_caption("Snake Pro 6.1")
clock = pygame.time.Clock()

FPS = 144

BG = (7, 12, 19)
BOARD = (13, 23, 30)
GRID = (22, 36, 43)
WHITE = (245, 248, 250)
GREEN = (40, 175, 95)
LIGHT = (115, 225, 145)
DARK = (15, 85, 55)
RED = (220, 35, 40)
GOLD = (255, 190, 35)
PURPLE = (165, 75, 235)
ROTTEN = (110, 125, 45)
BLUE = (55, 150, 255)

font = pygame.font.SysFont(None, 38)
big_font = pygame.font.SysFont(None, 65)
fa_font = pygame.font.SysFont("Arial", 34)
fa_big_font = pygame.font.SysFont("Arial", 65)

CELL = max(15, min(30, (W - 32) // 20))
COLS = (W - 32) // CELL
CELL = (W - 32) // COLS
ROWS = COLS

BOARD_SIZE = COLS * CELL
BOARD_X = (W - BOARD_SIZE) // 2
BOARD_Y = 105

CONTROL_TOP = BOARD_Y + BOARD_SIZE + 12
CONTROL_BOTTOM = H - 12
CONTROL_HEIGHT = CONTROL_BOTTOM - CONTROL_TOP

TOP_HEIGHT = int(CONTROL_HEIGHT * 0.60)
BOTTOM_HEIGHT = int(CONTROL_HEIGHT * 0.60)
SIDE_WIDTH = int(W * 0.60)

BUTTONS = {
    "up": pygame.Rect(0, CONTROL_TOP, W, TOP_HEIGHT),
    "down": pygame.Rect(0, CONTROL_BOTTOM - BOTTOM_HEIGHT, W, BOTTOM_HEIGHT),
    "left": pygame.Rect(0, CONTROL_TOP, SIDE_WIDTH, CONTROL_HEIGHT),
    "right": pygame.Rect(W - SIDE_WIDTH, CONTROL_TOP, SIDE_WIDTH, CONTROL_HEIGHT)
}

DIRECTIONS = {
    "up": (0, -1),
    "down": (0, 1),
    "left": (-1, 0),
    "right": (1, 0)
}

ITEMS = {
    "apple": 1,
    "gold": 5,
    "rotten": -3,
    "crystal": -5
}

DURATIONS = {
    "apple": 9000,
    "gold": 5000,
    "rotten": 5000,
    "crystal": 6000
}

def circle(color, x, y, r):
    pygame.gfxdraw.filled_circle(
        screen, int(x), int(y), max(1, int(r)), color
    )
    pygame.gfxdraw.aacircle(
        screen, int(x), int(y), max(1, int(r)), color
    )

def new_item():
    free = [
        (x, y)
        for x in range(COLS)
        for y in range(ROWS)
        if (x, y) not in snake
    ]

    if not free:
        return None

    kind = random.choices(
        ["apple", "gold", "rotten", "crystal"],
        weights=[65, 12, 13, 10]
    )[0]

    now = pygame.time.get_ticks()

    return {
        "pos": random.choice(free),
        "kind": kind,
        "expires": now + DURATIONS[kind]
    }

def reset():
    global snake, direction, item
    global score, over, timer, previous_snake

    cx, cy = COLS // 2, ROWS // 2

    snake = [
        (cx, cy),
        (cx - 1, cy),
        (cx - 2, cy),
        (cx - 3, cy),
        (cx - 4, cy)
    ]

    previous_snake = snake.copy()
    direction = (1, 0)
    item = new_item()
    score = 0
    over = False
    timer = 0

def turn(name):
    global direction
    d = DIRECTIONS[name]

    if d != (-direction[0], -direction[1]):
        direction = d

def touch_direction(pos):
    x, y = pos

    if not (CONTROL_TOP <= y <= CONTROL_BOTTOM):
        return

    distances = {
        "up": (y - CONTROL_TOP) / CONTROL_HEIGHT,
        "down": (CONTROL_BOTTOM - y) / CONTROL_HEIGHT,
        "left": x / W,
        "right": (W - x) / W
    }

    name = min(distances, key=distances.get)
    turn(name)

def draw_board():
    pygame.draw.rect(
        screen, BOARD,
        (BOARD_X, BOARD_Y, BOARD_SIZE, BOARD_SIZE),
        border_radius=10
    )

    for x in range(COLS):
        for y in range(ROWS):
            pygame.draw.rect(
                screen, GRID,
                (
                    BOARD_X + x * CELL,
                    BOARD_Y + y * CELL,
                    CELL - 1,
                    CELL - 1
                )
            )

def draw_apple(x, y):
    r = CELL * 0.39

    circle((90, 15, 20), x, y + 3, r)
    circle((165, 20, 25), x, y, r)
    circle((220, 35, 38), x - 2, y - 1, r * .83)
    circle((255, 135, 120), x - r * .35, y - r * .4, r * .17)

    pygame.draw.line(
        screen, (95, 65, 35),
        (x, y - r * .7), (x + 2, y - r * 1.35), 3
    )

    pygame.draw.ellipse(
        screen, (55, 155, 65),
        (x + 1, y - r * 1.4, r * .75, r * .4)
    )

def draw_gold(x, y):
    r = CELL * .4
    circle((120, 75, 10), x, y + 3, r)
    circle(GOLD, x, y, r)
    circle((255, 225, 100), x - 3, y - 3, r * .55)
    circle(WHITE, x - 4, y - 5, r * .15)

    pygame.draw.line(
        screen, (100, 75, 25),
        (x, y - r), (x + 2, y - r * 1.5), 3
    )

def draw_rotten(x, y):
    r = CELL * .4
    circle((40, 55, 25), x, y + 3, r)
    circle(ROTTEN, x, y, r)
    circle((75, 95, 35), x - 2, y - 2, r * .55)
    circle((45, 50, 25), x + 5, y + 3, 3)

def draw_crystal(x, y):
    r = CELL * .42

    points = [
        (x, y-r),
        (x+r*.8, y-r*.2),
        (x+r*.5, y+r),
        (x-r*.5, y+r),
        (x-r*.8, y-r*.2)
    ]

    pygame.draw.polygon(screen, (80, 35, 150), points)
    pygame.draw.polygon(
        screen, PURPLE,
        [
            (x, y-r*.8),
            (x+r*.6, y-r*.1),
            (x, y+r*.65),
            (x-r*.3, y)
        ]
    )

    pygame.draw.line(
        screen, (220, 175, 255),
        (x, y-r*.7), (x, y+r*.5), 2
    )

def draw_item():
    if item is None:
        return

    now = pygame.time.get_ticks()
    remaining = item["expires"] - now

    if remaining <= 0:
        return

    if remaining < 1500 and (now // 150) % 2 == 0:
        return

    x = BOARD_X + item["pos"][0] * CELL + CELL // 2
    y = BOARD_Y + item["pos"][1] * CELL + CELL // 2

    kind = item["kind"]

    if kind == "apple":
        draw_apple(x, y)
    elif kind == "gold":
        draw_gold(x, y)
    elif kind == "rotten":
        draw_rotten(x, y)
    else:
        draw_crystal(x, y)

def draw_snake():
    progress = min(1, timer / interval)

    points = []

    for i, (x, y) in enumerate(snake):
        if i < len(previous_snake):
            ox, oy = previous_snake[i]

            dx = x - ox
            dy = y - oy

            if dx > COLS // 2:
                dx -= COLS
            elif dx < -COLS // 2:
                dx += COLS

            if dy > ROWS // 2:
                dy -= ROWS
            elif dy < -ROWS // 2:
                dy += ROWS

            x = (ox + dx * progress) % COLS
            y = (oy + dy * progress) % ROWS

        px = BOARD_X + x * CELL + CELL // 2
        py = BOARD_Y + y * CELL + CELL // 2

        points.append((px, py))

    if len(points) > 1:
        pygame.draw.lines(
            screen, (5, 35, 28), False, points, int(CELL * .91)
        )
        pygame.draw.lines(
            screen, DARK, False, points, int(CELL * .79)
        )
        pygame.draw.lines(
            screen, GREEN, False, points, int(CELL * .65)
        )

    for i, (x, y) in enumerate(points[1:], 1):
        r = CELL * .39
        circle(DARK, x, y, r)
        circle(GREEN, x, y, r * .78)

        for side in [-1, 1]:
            circle(
                LIGHT, x - 3,
                y + side * CELL * .15,
                CELL * .075
            )

    hx, hy = points[0]
    dx, dy = direction
    sx, sy = -dy, dx

    circle((5, 45, 25), hx, hy + 2, CELL * .45)
    circle(DARK, hx, hy, CELL * .43)
    circle(GREEN, hx, hy, CELL * .35)

    circle(LIGHT, hx - 3, hy - 4, CELL * .12)

    for side in [-1, 1]:
        ex = hx + dx * CELL * .15 + sx * side * CELL * .24
        ey = hy + dy * CELL * .15 + sy * side * CELL * .24

        circle((245, 235, 190), ex, ey, CELL * .14)
        circle((10, 15, 12), ex + dx * 2, ey + dy * 2, CELL * .07)

def move_snake():
    global snake, item, score, over, previous_snake

    hx, hy = snake[0]

    nx = (hx + direction[0]) % COLS
    ny = (hy + direction[1]) % ROWS

    head = (nx, ny)

    ate = item is not None and head == item["pos"]
    body = snake if ate else snake[:-1]

    if head in body:
        over = True
        return

    previous_snake = snake.copy()
    snake.insert(0, head)

    if ate:
        score = max(0, score + ITEMS[item["kind"]])
        item = new_item()
    else:
        snake.pop()

def draw_header():
    record_text = fa("رکورد: " + str(best))
    score_text = fa("امتیاز: " + str(score))

    b = fa_font.render(record_text, True, BLUE)
    a = fa_font.render(score_text, True, WHITE)

    screen.blit(b, (18, 30))
    screen.blit(a, (W - a.get_width() - 18, 30))

    pygame.draw.line(
        screen, (65, 85, 105),
        (10, 85), (W - 10, 85), 2
    )

best = 0
reset()

running = True
interval = 115

while running:
    dt = clock.tick(FPS)
    timer += dt

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False

        if event.type == pygame.FINGERDOWN:
            pos = (int(event.x * W), int(event.y * H))

            if over:
                reset()
            else:
                touch_direction(pos)

        if event.type == pygame.MOUSEBUTTONDOWN:
            if over:
                reset()
            else:
                touch_direction(event.pos)

    if item is not None:
        if pygame.time.get_ticks() >= item["expires"]:
            item = new_item()

    interval = max(65, 115 - score * 2)

    if not over and timer >= interval:
        timer -= interval
        move_snake()
        best = max(best, score)

    screen.fill(BG)

    draw_header()
    draw_board()
    draw_item()
    draw_snake()

    if over:
        shade = pygame.Surface((W, H), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 195))
        screen.blit(shade, (0, 0))

        msg = fa_big_font.render(fa("سقط شدی!"), True, RED)
        screen.blit(
            msg,
            msg.get_rect(center=(W//2, H//2-60))
        )

        msg = fa_font.render(
            fa("امتیاز: " + str(score)), True, WHITE
        )
        screen.blit(
            msg,
            msg.get_rect(center=(W//2, H//2))
        )

        msg = fa_font.render(
            fa("برای انتقام دوباره لمس کن"), True, BLUE
        )
        screen.blit(
            msg,
            msg.get_rect(center=(W//2, H//2+60))
        )

    pygame.display.flip()

pygame.quit()
