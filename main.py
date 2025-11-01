import pygame
import sys
import random
pygame.init()

# ---------- Налаштування ----------
WIDTH, HEIGHT = 900, 600
FPS = 60
WHITE = (255, 255, 255)
BLACK = (10, 10, 10)
PADDLE_WIDTH, PADDLE_HEIGHT = 12, 100
BALL_SIZE = 18
PADDLE_SPEED = 6
BALL_SPEED_START = 5
BALL_SPEED_INC = 0.5
BALL_SPEED_MAX = 14
WIN_SCORE = 15  # до скількох граємо

# ---------- Звук ----------
pygame.mixer.init()
hit_sound = pygame.mixer.Sound("hit.mp3")  # короткий звук удару
pygame.mixer.music.load("music.mp3")       # фоновий трек
pygame.mixer.music.set_volume(0.3)
pygame.mixer.music.play(-1)  # грає безкінечно

# ---------- Ініціалізація ----------
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("PONG до 15")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 36)
small_font = pygame.font.SysFont("Arial", 20)

# ---------- Фонова картинка ----------
# Збережи у папці з грою файл, наприклад background.jpg
try:
    background = pygame.image.load("pingpong.png")
    background = pygame.transform.scale(background, (WIDTH, HEIGHT))
except:
    background = None  # якщо фон не знайдено — залишиться чорний екран

# ---------- Ігрові класи ----------
class Paddle:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, PADDLE_WIDTH, PADDLE_HEIGHT)
        self.speed = PADDLE_SPEED

    def move(self, dy):
        self.rect.y += dy
        if self.rect.top < 0:
            self.rect.top = 0
        if self.rect.bottom > HEIGHT:
            self.rect.bottom = HEIGHT

    def draw(self):
        pygame.draw.rect(screen, WHITE, self.rect, border_radius=4)

class Ball:
    def __init__(self):
        self.rect = pygame.Rect(WIDTH // 2 - BALL_SIZE // 2, HEIGHT // 2 - BALL_SIZE // 2, BALL_SIZE, BALL_SIZE)
        self.reset()

    def reset(self, direction=None):
        self.rect.center = (WIDTH // 2, HEIGHT // 2)
        angle = random.uniform(-0.4, 0.4)
        dir_choice = random.choice([-1, 1]) if direction is None else direction
        self.speed = BALL_SPEED_START
        self.vx = dir_choice * self.speed
        self.vy = self.speed * angle * 2

    def update(self, left_paddle, right_paddle):
        self.rect.x += int(self.vx)
        self.rect.y += int(self.vy)

        # верх/низ
        if self.rect.top <= 0:
            self.rect.top = 0
            self.vy = -self.vy
        if self.rect.bottom >= HEIGHT:
            self.rect.bottom = HEIGHT
            self.vy = -self.vy

        # зіткнення
        if self.rect.colliderect(left_paddle.rect) and self.vx < 0:
            self._bounce(left_paddle)
        if self.rect.colliderect(right_paddle.rect) and self.vx > 0:
            self._bounce(right_paddle)

    def _bounce(self, paddle):
        paddle_center = paddle.rect.centery
        offset = (self.rect.centery - paddle_center) / (PADDLE_HEIGHT / 2)
        offset = max(-1, min(1, offset))
        self.vx = -self.vx
        self.speed = min(BALL_SPEED_MAX, self.speed + BALL_SPEED_INC)
        sign_x = 1 if self.vx > 0 else -1
        self.vx = sign_x * self.speed
        self.vy = offset * self.speed * 0.9
        hit_sound.play()

    def draw(self):
        pygame.draw.ellipse(screen, WHITE, self.rect)

# ---------- Об'єкти ----------
left_paddle = Paddle(20, HEIGHT // 2 - PADDLE_HEIGHT // 2)
right_paddle = Paddle(WIDTH - 20 - PADDLE_WIDTH, HEIGHT // 2 - PADDLE_HEIGHT // 2)
ball = Ball()
score_left = 0
score_right = 0
ai_on = False
game_over = False

# ---------- Функції ----------
def draw_center_line():
    for y in range(0, HEIGHT, 20):
        pygame.draw.rect(screen, (80, 80, 80), (WIDTH // 2 - 2, y, 4, 12))

def draw_scores():
    score_surf = font.render(f"{score_left}    {score_right}", True, WHITE)
    rect = score_surf.get_rect(center=(WIDTH // 2, 40))
    screen.blit(score_surf, rect)

def draw_info():
    info = small_font.render("W/S — ліво | ↑/↓ — право | SPACE — AI | R — reset | ESC — quit", True, (200, 200, 200))
    screen.blit(info, (WIDTH // 2 - info.get_width() // 2, HEIGHT - 30))
    ai_status = small_font.render(f"AI (право): {'ON' if ai_on else 'OFF'}", True, (255, 255, 0) if ai_on else (180, 180, 180))
    screen.blit(ai_status, (WIDTH - ai_status.get_width() - 16, 8))

def ai_move(paddle, ball):
    target = ball.rect.centery
    if abs(paddle.rect.centery - target) > 10:
        if paddle.rect.centery < target:
            paddle.move(paddle.speed)
        else:
            paddle.move(-paddle.speed)

def show_winner(winner):
    text = font.render(f"🏆 Переміг {winner} гравець! 🏆", True, WHITE)
    tip = small_font.render("Натисни R, щоб почати спочатку", True, (200, 200, 200))
    screen.blit(text, (WIDTH // 2 - text.get_width() // 2, HEIGHT // 2 - 40))
    screen.blit(tip, (WIDTH // 2 - tip.get_width() // 2, HEIGHT // 2 + 20))

# ---------- Основний цикл ----------
running = True
while running:
    dt = clock.tick(FPS)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            elif event.key == pygame.K_r:
                # reset
                score_left = 0
                score_right = 0
                game_over = False
                ball.reset()
                pygame.mixer.music.play(-1)
            elif event.key == pygame.K_SPACE:
                ai_on = not ai_on

    keys = pygame.key.get_pressed()

    if not game_over:
        # керування
        if keys[pygame.K_w]:
            left_paddle.move(-left_paddle.speed)
        if keys[pygame.K_s]:
            left_paddle.move(left_paddle.speed)

        if not ai_on:
            if keys[pygame.K_UP]:
                right_paddle.move(-right_paddle.speed)
            if keys[pygame.K_DOWN]:
                right_paddle.move(right_paddle.speed)
        else:
            ai_move(right_paddle, ball)

        # рух м’яча
        ball.update(left_paddle, right_paddle)

        # рахунок
        if ball.rect.left <= 0:
            score_right += 1
            ball.reset(direction=1)
        if ball.rect.right >= WIDTH:
            score_left += 1
            ball.reset(direction=-1)

        # перевірка перемоги
        if score_left >= WIN_SCORE or score_right >= WIN_SCORE:
            game_over = True
            pygame.mixer.music.stop()

    # малювання
    if background:
        screen.blit(background, (0, 0))
    else:
        screen.fill(BLACK)

    draw_center_line()
    left_paddle.draw()
    right_paddle.draw()
    ball.draw()
    draw_scores()
    draw_info()

    if game_over:
        winner = "лівий" if score_left >= WIN_SCORE else "правий"
        show_winner(winner)

    pygame.display.flip()

pygame.quit()
sys.exit()
