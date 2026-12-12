import pygame
import sys
import random
import math

# --- Inicialización ---
pygame.init()
pygame.mixer.init()

# Configuración de pantalla
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Python Brick Breaker Neón - Con Multicapa")
clock = pygame.time.Clock()

# Colores Neón
NEON_BLUE = (0, 255, 255)
NEON_PINK = (255, 0, 255)
NEON_GREEN = (0, 255, 0)
NEON_YELLOW = (255, 255, 0)
NEON_RED = (255, 50, 50)
NEON_PURPLE = (150, 0, 255)
WHITE = (255, 255, 255)
BLACK = (10, 10, 20)
NEON_ORANGE = (255, 165, 0)

# --- Carga de Sonidos ---
def load_sound(path):
    try:
        return pygame.mixer.Sound(path)
    except:
        return None

sound_hit = load_sound("sounds/hit.wav")
sound_explosion = load_sound("sounds/explosion.wav")
sound_powerup = load_sound("sounds/powerup.wav")

# --- Clases ---
class Paddle:
    def __init__(self):
        self.width = 120
        self.height = 20
        self.x = WIDTH // 2 - self.width // 2
        self.y = HEIGHT - 40
        self.speed = 8
        self.color = NEON_BLUE
        self.shrink_timer = 0

    def move(self, keys):
        # CORREGIDO: Movimiento izquierda y derecha independiente
        if keys[pygame.K_LEFT] and self.x > 0:
            self.x -= self.speed
        if keys[pygame.K_RIGHT] and self.x < WIDTH - self.width:
            self.x += self.speed

    def draw(self, surface):
        pygame.draw.rect(surface, self.color, (self.x, self.y, self.width, self.height), border_radius=10)

class Ball:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.dx = 5 * random.choice((1, -1))
        self.dy = -5
        self.radius = 8
        self.color = NEON_PINK
        # Atributos para el premio Multicapa (Perforadora)
        self.piercing = False
        self.piercing_timer = 0

    def move(self):
        self.x += self.dx
        self.y += self.dy

        # Rebotes en paredes
        if self.x <= 0 or self.x >= WIDTH:
            self.dx *= -1
        if self.y <= 0:
            self.dy *= -1

    def draw(self, surface):
        # Efecto de brillo según si es multicapa
        glow_color = NEON_BLUE if self.piercing else WHITE
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(surface, glow_color, (int(self.x), int(self.y)), self.radius // 2)

class Brick:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.width = 100
        self.height = 30
        self.color = color
        self.rect = pygame.Rect(x, y, self.width, self.height)

    def draw(self, surface):
        pygame.draw.rect(surface, self.color, self.rect, border_radius=5)
        pygame.draw.rect(surface, WHITE, self.rect, 2, border_radius=5)

class Particle:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.vx = random.uniform(-5, 5)
        self.vy = random.uniform(-5, 5)
        self.life = random.randint(20, 40)
        self.color = color
        self.size = random.randint(2, 5)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1
        self.size = max(0, self.size - 0.1)

    def draw(self, surface):
        if self.life > 0:
            pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), int(self.size))

class PowerUp:
    def __init__(self, x, y, p_type):
        self.x = x
        self.y = y
        self.type = p_type  # "expand", "shrink", "multiball", "multicapa"
        self.width = 30
        self.height = 30
        self.speed = 3
        
        # Asignar colores a los premios
        if p_type == "expand": self.color = NEON_GREEN
        elif p_type == "shrink": self.color = NEON_PURPLE
        elif p_type == "multiball": self.color = NEON_YELLOW
        elif p_type == "multicapa": self.color = NEON_BLUE
            
        self.rect = pygame.Rect(x, y, self.width, self.height)

    def update(self):
        self.y += self.speed
        self.rect.y = self.y

    def draw(self, surface):
        pygame.draw.rect(surface, self.color, self.rect, border_radius=15)
        font = pygame.font.Font(None, 24)
        
        # Símbolos de los premios
        if self.type == "expand": text = "+"
        elif self.type == "shrink": text = "-"
        elif self.type == "multiball": text = "M"
        elif self.type == "multicapa": text = "L" # L de Layer (Capa)
            
        text_surf = font.render(text, True, BLACK)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)

# --- Configuración del juego ---
paddle = Paddle()
balls = [Ball(WIDTH // 2, HEIGHT - 60)]
bricks = []
particles = []
powerups = []
score = 0
combo = 1
combo_timer = 0
game_over = False
started = False

# Crear ladrillos coloridos
colors = [NEON_BLUE, NEON_PINK, NEON_GREEN, NEON_YELLOW, NEON_RED, NEON_PURPLE]
for row in range(4):
    for col in range(7):
        brick_x = col * 105 + 40
        brick_y = row * 40 + 60
        bricks.append(Brick(brick_x, brick_y, colors[row % len(colors)]))

# --- Bucle Principal ---
running = True
while running:
    screen.fill(BLACK)
    dt = clock.tick(60)
    
    # Fondo cuadriculado neón
    for i in range(0, WIDTH, 40):
        pygame.draw.line(screen, (20, 20, 40), (i, 0), (i, HEIGHT))
    for i in range(0, HEIGHT, 40):
        pygame.draw.line(screen, (20, 20, 40), (0, i), (WIDTH, i))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            started = True

    if game_over:
        font = pygame.font.Font(None, 74)
        text = font.render("GAME OVER", True, NEON_RED)
        screen.blit(text, (WIDTH // 2 - text.get_width() // 2, HEIGHT // 2))
        pygame.display.flip()
        continue

    keys = pygame.key.get_pressed()
    if not started:
        paddle.move(keys)
        balls[0].x = paddle.x + paddle.width // 2
        balls[0].y = paddle.y - balls[0].radius
        balls[0].draw(screen)
        paddle.draw(screen)
        for brick in bricks:
            brick.draw(screen)

        font = pygame.font.Font(None, 48)
        start_text = font.render("PRESIONA ESPACIO PARA INICIAR", True, NEON_YELLOW)
        screen.blit(start_text, (WIDTH // 2 - start_text.get_width() // 2, HEIGHT // 2))
        pygame.display.flip()
        continue

    paddle.move(keys)

    # Lógica de Power-ups (Temporizadores de la base)
    if paddle.shrink_timer > 0:
        paddle.shrink_timer -= 1
        if paddle.shrink_timer == 0:
            paddle.width = 120
            paddle.color = NEON_BLUE

    # Actualizar y dibujar bolas
    for ball in balls[:]:
        ball.move()
        
        # Temporizador de la bola Multicapa
        if ball.piercing_timer > 0:
            ball.piercing_timer -= 1
            if ball.piercing_timer == 0:
                ball.piercing = False
                ball.color = NEON_PINK # Volver a la normalidad
                
        ball.draw(screen)

        # Colisión con la base
        if ball.y + ball.radius >= paddle.y and ball.x >= paddle.x and ball.x <= paddle.x + paddle.width:
            ball.dy = -abs(ball.dy)
            ball.dx += random.uniform(-2, 2)
            if sound_hit: sound_hit.play()
            for _ in range(5):
                particles.append(Particle(ball.x, ball.y, NEON_BLUE))

        # Colisión con ladrillos
        for brick in bricks[:]:
            if brick.rect.collidepoint(ball.x, ball.y):
                bricks.remove(brick)
                score += 100 * combo
                combo += 1
                combo_timer = 60
                
                if sound_explosion: sound_explosion.play()
                
                for _ in range(15):
                    particles.append(Particle(brick.rect.centerx, brick.rect.centery, brick.color))
                
                # Probabilidad de soltar Power-Up (ahora incluye multicapa)
                if random.random() < 0.25:
                    p_type = random.choice(["expand", "shrink", "multiball", "multicapa"])
                    powerups.append(PowerUp(brick.rect.centerx, brick.rect.centery, p_type))
                
                # ¡Lógica Multicapa! Si es perforadora, no rebota y sigue de largo
                if not ball.piercing:
                    ball.dy *= -1
                
                break

        # Si la bola cae
        if ball.y > HEIGHT:
            balls.remove(ball)
            if len(balls) == 0:
                game_over = True

    # Lógica del Combo
    if combo_timer > 0:
        combo_timer -= 1
        if combo_timer == 0:
            combo = 1

    # Actualizar y dibujar Power-ups
    for p in powerups[:]:
        p.update()
        p.draw(screen)
        
        if p.rect.colliderect(pygame.Rect(paddle.x, paddle.y, paddle.width, paddle.height)):
            powerups.remove(p)
            if sound_powerup: sound_powerup.play()
            
            if p.type == "expand":
                paddle.width = min(paddle.width + 40, 250)
            elif p.type == "shrink":
                paddle.width = max(paddle.width - 40, 60)
                paddle.color = NEON_RED
                paddle.shrink_timer = 300
            elif p.type == "multiball":
                new_ball = Ball(paddle.x + paddle.width // 2, paddle.y - 20)
                new_ball.dx = random.choice([-4, 4])
                new_ball.dy = -5
                balls.append(new_ball)
            elif p.type == "multicapa":
                # Activar modo Multicapa (Perforadora)
                for b in balls:
                    b.piercing = True
                    b.piercing_timer = 300 # 5 segundos a 60 FPS
                    b.color = NEON_BLUE
                    b.radius = 10 # Hacerla un poco más grande

        if p.y > HEIGHT:
            powerups.remove(p)

    # Actualizar y dibujar Partículas
    for part in particles[:]:
        part.update()
        part.draw(screen)
        if part.life <= 0:
            particles.remove(part)

    # Dibujar base y ladrillos
    paddle.draw(screen)
    for brick in bricks:
        brick.draw(screen)

    # UI (Puntuación y Combo)
    font = pygame.font.Font(None, 36)
    score_text = font.render(f"Score: {score}", True, WHITE)
    combo_text = font.render(f"Combo: x{combo}", True, NEON_YELLOW if combo > 1 else WHITE)
    
    # Indicador de estado de la bola
    if balls and balls[0].piercing:
        status_text = font.render("¡MULTICAPA ACTIVO!", True, NEON_BLUE)
        screen.blit(status_text, (WIDTH // 2 - status_text.get_width() // 2, 10))
        
    screen.blit(score_text, (10, 10))
    screen.blit(combo_text, (WIDTH - 150, 10))

    if len(bricks) == 0:
        font_big = pygame.font.Font(None, 74)
        win_text = font_big.render("¡GANASTE!", True, NEON_GREEN)
        screen.blit(win_text, (WIDTH // 2 - win_text.get_width() // 2, HEIGHT // 2))
        pygame.display.flip()
        pygame.time.wait(3000)
        running = False

    pygame.display.flip()

pygame.quit()
sys.exit()