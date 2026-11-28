import pygame
import random

# Initialise Pygame
pygame.init()

# Screen dimensions
WIDTH = 800
HEIGHT = 600

# Create the display window
screen = pygame.display.set_mode((WIDTH, HEIGHT))

# Set the window title
pygame.display.set_caption("Colour Match Game")

# Create a clock to control the frame rate
clock = pygame.time.Clock()

# Defining the colours
RED = (255, 0, 0)
BLUE = (0, 0, 255)
GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREY = (40, 40, 40)

COLOURS = [RED, BLUE, GREEN, YELLOW]

# Fonts
FONT = pygame.font.SysFont("arial", 28)
BIG_FONT = pygame.font.SysFont("arial", 60)

# Player Variables
player_x = 150
player_y = 300
player_size = 40
player_colour = random.choice(COLOURS)
player_speed = 12

# Wall Variables
wall_width = 30
wall_speed = 4
walls = []
wall_spawn_interval = 2200
last_wall_spawn = pygame.time.get_ticks()

score = 0
game_over = False

# Colour switching timer - decreases the time interval as difficulty increases
colour_switch_interval = 3000*2 
last_switch_time = pygame.time.get_ticks()


# defining features
# create a wall that is shuffled to a random colour. Player must enter wall that matches their avatar's colour
def make_wall():
    strips = COLOURS.copy()
    random.shuffle(strips)
    strip_height = HEIGHT // len(strips)
    return {"x": WIDTH, "strips": strips, "strip_height": strip_height, "scored": False}


# defining the stickman
def draw_stickman(x, y, colour, size):
    head_radius = size // 4
    head_centre = (x, y - size // 2)
    pygame.draw.circle(screen, colour, head_centre, head_radius)

    body_top = (x, y - size // 2 + head_radius)
    body_bottom = (x, y + size // 4)
    pygame.draw.line(screen, colour, body_top, body_bottom, 4)

    # arms
    pygame.draw.line(screen, colour, (x - size // 3, y), (x + size // 3, y), 4)

    # legs
    pygame.draw.line(screen, colour, body_bottom, (x - size // 4, y + size // 2), 4)
    pygame.draw.line(screen, colour, body_bottom, (x + size // 4, y + size // 2), 4)


# defining the wall
def draw_wall(wall):
    for i, colour in enumerate(wall["strips"]):
        rect = pygame.Rect(wall["x"], i * wall["strip_height"], wall_width, wall["strip_height"])
        pygame.draw.rect(screen, colour, rect)

    # a separator between the strips
    for i in range(len(wall["strips"]) + 1):
        y = i * wall["strip_height"]
        pygame.draw.line(screen, BLACK, (wall["x"], y), (wall["x"] + wall_width, y), 2)


# defining the strip colours
def get_strip_colour(wall, y):
    index = int(y // wall["strip_height"])
    index = max(0, min(index, len(wall["strips"]) - 1))
    return wall["strips"][index]


# defining the reset_game
def reset_game():
    global player_y, player_colour, walls, score, wall_speed
    global colour_switch_interval, wall_spawn_interval, game_over
    global last_switch_time, last_wall_spawn

    # reset code addition
    player_y = 300
    player_colour = random.choice(COLOURS)
    walls = []
    score = 0
    wall_speed = 4
    colour_switch_interval = 3000
    wall_spawn_interval = 2200
    game_over = False
    last_switch_time = pygame.time.get_ticks()
    last_wall_spawn = pygame.time.get_ticks()


# main game loop
running = True
while running:
    clock.tick(60)
    now = pygame.time.get_ticks()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r and game_over:
                reset_game()

    if not game_over:
        keys = pygame.key.get_pressed()
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            player_y -= player_speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            player_y += player_speed
        player_y = max(player_size // 2, min(HEIGHT - player_size // 2, player_y))

        # switching the avatar's colour with a timer in mind
        if now - last_switch_time >= colour_switch_interval:
            player_colour = random.choice([c for c in COLOURS if c != player_colour])
            last_switch_time = now

        # spawn new walls periodically
        if now - last_wall_spawn >= wall_spawn_interval:
            walls.append(make_wall())
            last_wall_spawn = now

        # move walls and check for scores
        for wall in walls[:]:
            wall["x"] -= wall_speed

            # check collision while wall and player position overlap
            if wall["x"] <= player_x + player_size // 2 and wall["x"] + wall_width >= player_x - player_size // 2:
                strip_colour = get_strip_colour(wall, player_y)
                if strip_colour != player_colour:
                    game_over = True

            # award a point to the player if successful
            if not wall["scored"] and wall["x"] + wall_width < player_x - player_size // 2:
                wall["scored"] = True
                score += 1

                # increase difficulty
                wall_speed += 0.3
                colour_switch_interval = max(800, colour_switch_interval - 100)
                wall_spawn_interval = max(1000, wall_spawn_interval - 50)

            if wall["x"] < -wall_width:
                walls.remove(wall)

    # draw everything
    screen.fill(GREY)

    for wall in walls:
        draw_wall(wall)

    draw_stickman(player_x, player_y, player_colour, player_size)

    score_text = FONT.render(f"Score: {score}", True, WHITE)
    screen.blit(score_text, (10, 10))

    if game_over:
        over_text = BIG_FONT.render("GAME OVER", True, WHITE)
        restart_text = FONT.render("Press R to restart", True, WHITE)
        screen.blit(over_text, (WIDTH // 2 - over_text.get_width() // 2, HEIGHT // 2 - 60))
        screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2 + 10))

    pygame.display.flip()

pygame.quit()

