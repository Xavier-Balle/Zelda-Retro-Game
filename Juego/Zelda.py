import pygame
import sys

pygame.init()
pygame.mixer.init()

WIDTH, HEIGHT = 1280, 720
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Zelda Retro 2D")
clock = pygame.time.Clock()

PLAYER_START_X = 200
PLAYER_START_Y = 520

# ================= IMÁGENES =================
player_img = pygame.image.load("assets/images/player.png").convert_alpha()
enemy_img = pygame.image.load("assets/images/enemy.png").convert_alpha()
menu_bg = pygame.image.load("assets/images/menu_bg.png").convert()
controls_bg = pygame.image.load("assets/images/controls_bg.png").convert()
selector_img = pygame.image.load("assets/images/selector.png").convert_alpha()

map1_img = pygame.image.load("assets/images/map1.png").convert()
map2_img = pygame.image.load("assets/images/map2.png").convert()

victory_img = pygame.image.load("assets/images/nivel_completado.png").convert_alpha()
lose_img = pygame.image.load("assets/images/perdiste.png").convert_alpha()

menu_bg = pygame.transform.scale(menu_bg, (WIDTH, HEIGHT))
controls_bg = pygame.transform.scale(controls_bg, (WIDTH, HEIGHT))
map1_img = pygame.transform.scale(map1_img, (WIDTH, HEIGHT))
map2_img = pygame.transform.scale(map2_img, (WIDTH, HEIGHT))

player_img = pygame.transform.scale(player_img, (90, 90))
enemy_img = pygame.transform.scale(enemy_img, (90, 90))
selector_img = pygame.transform.scale(selector_img, (50, 50))
victory_img = pygame.transform.scale(victory_img, (700, 250))
lose_img = pygame.transform.scale(lose_img, (750, 260))

# ================= FUENTES =================
font_menu = pygame.font.SysFont("Press Start 2P", 28)

# ================= NIVELES =================
LEVELS = [
    {
        "enemies": [(620,200),(300,260),(900,300),(520,420),(750,520)],
        "map": map1_img,
        "exit": pygame.Rect(880, 520, 120, 80)
    },
    {
        "enemies": [(200,180),(500,220),(800,260),(400,420),(700,500),(950,350)],
        "map": map2_img,
        # PUERTA DEL PORTAL ROJO (nivel 2)
        "exit": pygame.Rect(1080, 260, 120, 160)
    }
]


# ================= CLASES =================
class Player:
    def __init__(self):
        self.rect = pygame.Rect(PLAYER_START_X, PLAYER_START_Y, 40, 40)
        self.speed = 4

    def move(self, keys):
        if keys[pygame.K_LEFT]: self.rect.x -= self.speed
        if keys[pygame.K_RIGHT]: self.rect.x += self.speed
        if keys[pygame.K_UP]: self.rect.y -= self.speed
        if keys[pygame.K_DOWN]: self.rect.y += self.speed
        self.rect.clamp_ip(screen.get_rect())

    def draw(self):
        screen.blit(player_img, self.rect)

class Enemy:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 40, 40)

    def draw(self):
        screen.blit(enemy_img, self.rect)

# ================= MENÚ =================

def menu():
    options = ["START", "CONTROLES", "SALIR"]
    selected = 0

    button_positions = [
        (640, 300),  # START
        (640, 370),  # CONTROLES
        (640, 440)   # SALIR
    ]

    SELECTOR_OFFSET_X = -210
    SELECTOR_OFFSET_Y = -80

    running = True
    while running:
        screen.blit(menu_bg, (0, 0))

        bx, by = button_positions[selected]
        screen.blit(
            selector_img,
            (bx + SELECTOR_OFFSET_X, by + SELECTOR_OFFSET_Y)
        )

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    selected = (selected - 1) % len(options)

                if event.key == pygame.K_DOWN:
                    selected = (selected + 1) % len(options)

                if event.key == pygame.K_RETURN:
                    if options[selected] == "START":
                        return

                    elif options[selected] == "CONTROLES":
                        controls_screen()

                    elif options[selected] == "SALIR":
                        pygame.quit()
                        sys.exit()

        pygame.display.flip()
        clock.tick(60)

# ================= Controles =================

def controls_screen():
    running = True
    while running:
        screen.blit(controls_bg, (0, 0))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

        pygame.display.flip()
        clock.tick(60)


# ================= JUEGO =================
def game():
    level_index = 0

    while level_index < len(LEVELS):

        # ===== INICIALIZAR NIVEL =====
        player = Player()
        enemies = [Enemy(x, y) for x, y in LEVELS[level_index]["enemies"]]

        game_over = False
        victory = False
        running_level = True

        # ===== LOOP DEL NIVEL =====
        while running_level:
            clock.tick(60)
            keys = pygame.key.get_pressed()

            # ===== EVENTOS =====
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if e.type == pygame.KEYDOWN:
                    if (game_over or victory) and e.key == pygame.K_SPACE:

                        # 🔴 PIERDE → MENÚ
                        if game_over:
                            return

                        # 🟢 GANA
                        if victory:
                            level_index += 1

                            # 🏁 SI ERA EL ÚLTIMO NIVEL → FIN DEL JUEGO
                            if level_index >= len(LEVELS):
                                return

                            # ➡️ PASAR AL SIGUIENTE NIVEL
                            running_level = False

            # ===== LÓGICA DEL JUEGO =====
            if not game_over and not victory:
                player.move(keys)

                # 1️⃣ COLISIÓN CON ENEMIGOS
                for enemy in enemies:
                    if player.rect.colliderect(enemy.rect):
                        game_over = True
                        break

                # 2️⃣ COLISIÓN CON SALIDA
                if not game_over and player.rect.colliderect(
                    LEVELS[level_index]["exit"]
                ):
                    victory = True

            # ===== DIBUJADO =====
            screen.blit(LEVELS[level_index]["map"], (0, 0))
            player.draw()

            for enemy in enemies:
                enemy.draw()

            lvl = font_menu.render(
                f"NIVEL {level_index + 1}", True, (255, 255, 0)
            )
            screen.blit(lvl, (30, 20))

            # ===== PANTALLAS =====
            if game_over:
                x = WIDTH // 2 - lose_img.get_width() // 2
                y = HEIGHT // 2 - lose_img.get_height() // 2
                screen.blit(lose_img, (x, y))

                msg = font_menu.render(
                    "PRESIONA ESPACIO", True, (255, 0, 0)
                )
                if pygame.time.get_ticks() % 1000 < 500:
                    screen.blit(
                        msg,
                        (WIDTH // 2 - msg.get_width() // 2, y + 270),
                    )

            if victory:
                x = WIDTH // 2 - victory_img.get_width() // 2
                y = HEIGHT // 2 - victory_img.get_height() // 2
                screen.blit(victory_img, (x, y))

                msg = font_menu.render(
                    "PRESIONA ESPACIO", True, (255, 0, 0)
                )
                if pygame.time.get_ticks() % 1000 < 500:
                    screen.blit(
                        msg,
                        (WIDTH // 2 - msg.get_width() // 2, y + 270),
                    )

            pygame.display.flip()


# ================= MAIN =================
while True:
    menu()
    game()