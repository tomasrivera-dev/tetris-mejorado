import pygame
import random
import sys

pygame.init()

screen_width = 400
screen_height = 600
screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption('Esquivar Tetris Mejorado')

WHITE = (255, 255, 255)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
BLACK = (0, 0, 0)
GRAY = (169, 169, 169)
GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)

clock = pygame.time.Clock()

player_width = 50
player_height = 50
player_x = screen_width // 2 - player_width // 2
player_y = screen_height - player_height - 10
player_speed = 7

block_width = 30
block_height = 30

score = 0
level = 1
base_block_speed = 5
block_speed = base_block_speed
lives = 3

font = pygame.font.SysFont(None, 36)

# Estados de power-up
powerup_active = False
powerup_timer = 0
powerup_duration = 5000  # 5 segundos

# Diferentes tipos de bloques con propiedades
block_types = [
    {"color": BLUE, "speed_multiplier": 1, "size": (30, 30)},
    {"color": ORANGE, "speed_multiplier": 1.5, "size": (40, 40)},
    {"color": GREEN, "speed_multiplier": 0.7, "size": (25, 25)},
]

blocks = []
powerups = []


def show_text(text, font, color, y_offset=0):
    text_surface = font.render(text, True, color)
    text_rect = text_surface.get_rect(center=(screen_width // 2, screen_height // 2 + y_offset))
    screen.blit(text_surface, text_rect)


def display_score():
    score_text = font.render(f"Puntuación: {score}", True, BLACK)
    screen.blit(score_text, [10, 10])


def display_level():
    level_text = font.render(f"Nivel: {level}", True, BLACK)
    screen.blit(level_text, [screen_width - 120, 10])


def display_lives():
    lives_text = font.render(f"Vidas: {lives}", True, RED)
    screen.blit(lives_text, [10, 40])


def create_block():
    btype = random.choice(block_types)
    block_w, block_h = btype["size"]
    block_x = random.randint(0, screen_width - block_w)
    block_y = -block_h
    rect = pygame.Rect(block_x, block_y, block_w, block_h)
    blocks.append({"rect": rect, "color": btype["color"], "speed_mult": btype["speed_multiplier"]})


def create_powerup():
    # Power-up que ralentiza bloques
    size = 30
    x = random.randint(0, screen_width - size)
    y = -size
    rect = pygame.Rect(x, y, size, size)
    powerups.append(rect)


def move_player(keys):
    global player_x
    if keys[pygame.K_LEFT] and player_x > 0:
        player_x -= player_speed
    if keys[pygame.K_RIGHT] and player_x < screen_width - player_width:
        player_x += player_speed


def update_blocks(delta_time):
    global score, block_speed, level, lives, powerup_active, powerup_timer
    for block in blocks[:]:
        block["rect"].y += block_speed * block["speed_mult"] * delta_time

        if block["rect"].y > screen_height:
            blocks.remove(block)
            score += 1
            if score % 10 == 0:
                level += 1
                block_speed += 0.5

        if block["rect"].colliderect(pygame.Rect(player_x, player_y, player_width, player_height)):
            lives -= 1
            blocks.remove(block)
            if lives <= 0:
                return True  # Game Over
    return False


def update_powerups(delta_time):
    global powerup_active, powerup_timer, block_speed
    for powerup in powerups[:]:
        powerup.y += 3 * delta_time
        if powerup.y > screen_height:
            powerups.remove(powerup)
        if powerup.colliderect(pygame.Rect(player_x, player_y, player_width, player_height)):
            powerups.remove(powerup)
            powerup_active = True
            powerup_timer = pygame.time.get_ticks()
            # Reduce la velocidad temporalmente
            block_speed = base_block_speed / 2
            return True
    return False


def draw_shadow(rect, color):
    shadow_offset = 5
    shadow_rect = rect.move(shadow_offset, shadow_offset)
    pygame.draw.rect(screen, GRAY, shadow_rect)


def game_over():
    show_text("¡GAME OVER!", font, RED, y_offset=-40)
    show_text(f"Puntuación Final: {score}", font, BLACK, y_offset=40)


def game_loop():
    global player_x, blocks, score, block_speed, level, lives, powerup_active, powerup_timer

    player_x = screen_width // 2 - player_width // 2
    blocks.clear()
    powerups.clear()
    score = 0
    level = 1
    lives = 3
    block_speed = base_block_speed
    powerup_active = False
    powerup_timer = 0

    game_running = True
    while game_running:
        delta_time = clock.tick(60) / 16  # Normalizamos para que velocidad sea consistente

        screen.fill(WHITE)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        keys = pygame.key.get_pressed()
        move_player(keys)

        if random.random() < 0.05:
            create_block()

        if random.random() < 0.002:
            create_powerup()

        # Si powerup activo, ralentizamos bloques
        current_time = pygame.time.get_ticks()
        if powerup_active:
            if current_time - powerup_timer > powerup_duration:
                powerup_active = False
                block_speed = base_block_speed
            # No incrementamos más la velocidad de bloques cuando el powerup está activo
        else:
            block_speed = base_block_speed + (level - 1) * 0.5

        if update_blocks(delta_time):
            game_over()
            display_score()
            display_level()
            display_lives()
            pygame.display.flip()
            pygame.time.wait(2000)
            break

        update_powerups(delta_time)

        # Dibujar jugador y sombra
        draw_shadow(pygame.Rect(player_x, player_y, player_width, player_height), RED)
        pygame.draw.rect(screen, RED, (player_x, player_y, player_width, player_height))

        # Dibujar bloques y sombras
        for block in blocks:
            draw_shadow(block["rect"], block["color"])
            pygame.draw.rect(screen, block["color"], block["rect"])

        # Dibujar powerups
        for powerup in powerups:
            pygame.draw.ellipse(screen, YELLOW, powerup)
            pygame.draw.ellipse(screen, (255, 255, 150), powerup.inflate(-10, -10))

        display_score()
        display_level()
        display_lives()

        pygame.display.flip()


def main_menu():
    menu_running = True
    options = ["Jugar", "Salir"]
    selected = 0  # Opción seleccionada

    while menu_running:
        screen.fill((30, 30, 30))  # Fondo oscuro más moderno

        title_font = pygame.font.SysFont(None, 48)
        option_font = pygame.font.SysFont(None, 36)

        # Título
        title_surface = title_font.render("Esquivar Tetris Mejorado", True, WHITE)
        title_rect = title_surface.get_rect(center=(screen_width // 2, 100))
        screen.blit(title_surface, title_rect)

        # Mostrar opciones y resaltar la seleccionada
        for i, option in enumerate(options):
            if i == selected:
                color = YELLOW
                prefix = "> "
            else:
                color = WHITE
                prefix = "  "
            option_surface = option_font.render(prefix + option, True, color)
            option_rect = option_surface.get_rect(center=(screen_width // 2, 200 + i * 50))
            screen.blit(option_surface, option_rect)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    selected = (selected - 1) % len(options)
                elif event.key == pygame.K_DOWN:
                    selected = (selected + 1) % len(options)
                elif event.key == pygame.K_RETURN or event.key == pygame.K_j:
                    if options[selected] == "Jugar":
                        game_loop()
                    elif options[selected] == "Salir":
                        pygame.quit()
                        sys.exit()

        pygame.display.flip()
        clock.tick(60)


main_menu()
