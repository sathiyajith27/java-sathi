"""
Dino Runner (2D) - Single-file pygame implementation

How to use:
1. Install pygame: pip install pygame
2. Run: python dino_game.py

Controls:
- Space / Up arrow: Jump
- Down arrow / S: Duck (hold)
- P: Pause
- R: Restart after game over
- Esc / Close window: Quit

Features:
- Smooth jump physics and ducking
- Obstacles (cacti) with random gaps and sizes
- Flying enemies (pterodactyl) at higher scores
- Parallax scrolling ground and background (clouds)
- Score, high score saved locally (dino_highscore.txt)
- Increasing speed / difficulty over time
- Simple sprite animation (two-frame run)
- Sound placeholders (optional) — commented out (add your own .wav files if desired)

This file uses no external assets and draws everything procedurally so it runs out of the box.
"""

import pygame
import random
import math
import os

# ------------------------- Configuration -------------------------
WIDTH, HEIGHT = 900, 350
FPS = 60
GROUND_Y = HEIGHT - 70
GRAVITY = 0.9
BASE_SPEED = 6
SPEED_INCREASE_EVERY = 100  # points
MAX_SPEED = 20
HIGH_SCORE_FILE = "dino_highscore.txt"

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
SKY = (235, 245, 255)
GROUND_COLOR = (83, 83, 83)

# Initialize
pygame.init()
pygame.display.set_caption("Dino Runner — Python (no assets)")
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()
font = pygame.font.SysFont("consolas", 20)
big_font = pygame.font.SysFont("consolas", 36)

# Optional sounds: uncomment and provide wav files in same folder
# jump_sound = pygame.mixer.Sound('jump.wav')
# hit_sound = pygame.mixer.Sound('hit.wav')
# score_sound = pygame.mixer.Sound('score.wav')

# ------------------------- Utilities -------------------------

def load_highscore():
    try:
        with open(HIGH_SCORE_FILE, 'r') as f:
            return int(f.read().strip() or 0)
    except Exception:
        return 0


def save_highscore(score):
    try:
        with open(HIGH_SCORE_FILE, 'w') as f:
            f.write(str(int(score)))
    except Exception:
        pass


# ------------------------- Game Objects -------------------------
class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 44
        self.height = 40
        self.duck_height = 26
        self.vel_y = 0
        self.on_ground = True
        self.jumping = False
        self.ducking = False
        self.run_anim_timer = 0
        self.run_frame = 0
        self.rect = pygame.Rect(self.x, self.y - self.height, self.width, self.height)

    def jump(self):
        if self.on_ground and not self.ducking:
            self.vel_y = -14
            self.on_ground = False
            self.jumping = True
            # jump_sound.play()

    def duck(self, enable=True):
        if enable and self.on_ground:
            self.ducking = True
            self.height = self.duck_height
        else:
            self.ducking = False
            self.height = 40

    def update(self):
        # physics
        self.vel_y += GRAVITY
        self.y += self.vel_y
        if self.y >= GROUND_Y:
            self.y = GROUND_Y
            self.vel_y = 0
            self.on_ground = True
            self.jumping = False

        # animation timer
        if self.on_ground and not self.ducking:
            self.run_anim_timer += 1
            if self.run_anim_timer > 8:
                self.run_frame = (self.run_frame + 1) % 2
                self.run_anim_timer = 0
        else:
            self.run_frame = 0

        # update rect
        self.rect = pygame.Rect(self.x, self.y - self.height, self.width, self.height)

    def draw(self, surface):
        # body
        body = pygame.Rect(self.rect)
        pygame.draw.rect(surface, BLACK, body, border_radius=6)

        # eye
        eye_x = self.rect.x + (30 if not self.ducking else 22)
        eye_y = self.rect.y + 10
        pygame.draw.circle(surface, WHITE, (eye_x, eye_y), 4)

        # legs (two frame run)
        if self.on_ground and not self.ducking:
            if self.run_frame == 0:
                pygame.draw.line(surface, BLACK, (self.rect.x + 12, self.rect.y + self.rect.h), (self.rect.x + 12, self.rect.y + self.rect.h + 12), 4)
                pygame.draw.line(surface, BLACK, (self.rect.x + 32, self.rect.y + self.rect.h), (self.rect.x + 32, self.rect.y + self.rect.h + 6), 4)
            else:
                pygame.draw.line(surface, BLACK, (self.rect.x + 12, self.rect.y + self.rect.h), (self.rect.x + 12, self.rect.y + self.rect.h + 6), 4)
                pygame.draw.line(surface, BLACK, (self.rect.x + 32, self.rect.y + self.rect.h), (self.rect.x + 32, self.rect.y + self.rect.h + 12), 4)
        elif self.ducking:
            # little tail when ducking
            pygame.draw.line(surface, BLACK, (self.rect.x + self.rect.w - 6, self.rect.y + self.rect.h - 6), (self.rect.x + self.rect.w + 6, self.rect.y + self.rect.h - 2), 3)


class Obstacle:
    def __init__(self, x, kind='cactus', speed=BASE_SPEED):
        self.x = x
        self.kind = kind
        self.speed = speed
        if kind == 'cactus':
            self.w = random.choice([18, 24, 28])
            self.h = random.choice([34, 44, 54])
            self.y = GROUND_Y - 0
        elif kind == 'ptero':
            self.w = 46
            self.h = 24
            self.y = random.choice([GROUND_Y - 90, GROUND_Y - 120, GROUND_Y - 60])
        else:
            self.w = 20
            self.h = 40
            self.y = GROUND_Y - 0
        self.rect = pygame.Rect(self.x, self.y - self.h, self.w, self.h)
        self.pulse = 0

    def update(self, speed):
        self.x -= speed
        self.rect.x = int(self.x)
        # simple wing flapping for ptero
        if self.kind == 'ptero':
            self.pulse += 0.3

    def draw(self, surface):
        if self.kind == 'cactus':
            # draw 3 blocks stacked look
            segments = max(1, self.h // 18)
            seg_h = self.h // segments
            for i in range(segments):
                r = pygame.Rect(self.rect.x, self.rect.y + i * seg_h, self.w, seg_h)
                pygame.draw.rect(surface, BLACK, r, border_radius=4)
            # spikes
            pygame.draw.polygon(surface, BLACK, [(self.rect.x - 3, self.rect.y), (self.rect.x + 5, self.rect.y - 8), (self.rect.x + 13, self.rect.y)])
        elif self.kind == 'ptero':
            # body
            cx = self.rect.x + self.w // 2
            cy = self.rect.y + self.h // 2
            wing_offset = math.sin(self.pulse) * 8
            pygame.draw.polygon(surface, BLACK, [(cx - 22, cy), (cx - 8, cy - 8 + wing_offset), (cx + 20, cy - 6)])
            pygame.draw.circle(surface, BLACK, (cx + 8, cy), 8)


class Cloud:
    def __init__(self, x, y, speed):
        self.x = x
        self.y = y
        self.speed = speed

    def update(self, speed):
        self.x -= self.speed

    def draw(self, surface):
        # fluffy cloud made from circles
        pygame.draw.circle(surface, WHITE, (int(self.x), int(self.y)), 16)
        pygame.draw.circle(surface, WHITE, (int(self.x + 18), int(self.y + 4)), 14)
        pygame.draw.circle(surface, WHITE, (int(self.x + 34), int(self.y)), 12)


# ------------------------- Game Manager -------------------------
class Game:
    def __init__(self):
        self.running = True
        self.playing = True
        self.player = Player(70, GROUND_Y)
        self.obstacles = []
        self.clouds = [Cloud(300 + i * 220, 60 + (i % 3) * 20, speed=0.6 + (i % 2) * 0.2) for i in range(4)]
        self.scroll = 0
        self.speed = BASE_SPEED
        self.spawn_timer = 0
        self.score = 0
        self.highscore = load_highscore()
        self.pause = False
        self.game_over = False
        self.spawn_cooldown = 0

    def reset(self):
        self.__init__()

    def spawn_obstacle(self):
        kind = 'cactus'
        # occasionally spawn ptero after score threshold
        if self.score > 200 and random.random() < 0.18:
            kind = 'ptero'
        x = WIDTH + random.randint(10, 60)
        ob = Obstacle(x, kind=kind)
        self.obstacles.append(ob)

    def update(self):
        if not self.playing or self.pause or self.game_over:
            return

        # increase score
        self.score += 0.2
        int_score = int(self.score)

        # speed scaling
        self.speed = min(MAX_SPEED, BASE_SPEED + (int_score // SPEED_INCREASE_EVERY) * 0.5)

        # spawn logic
        self.spawn_timer += 1
        if self.spawn_timer > 60 - min(30, int(self.score // 10)):
            if len(self.obstacles) < 4:
                self.spawn_obstacle()
            self.spawn_timer = 0

        # update objects
        self.player.update()
        for ob in self.obstacles:
            ob.update(self.speed)
        for c in self.clouds:
            c.update(self.speed * 0.3)

        # remove off-screen obstacles
        self.obstacles = [o for o in self.obstacles if o.rect.right > -50]

        # collisions
        for ob in self.obstacles:
            if self.player.rect.colliderect(ob.rect):
                # give small forgiveness for ducking
                if self.player.ducking and ob.kind == 'cactus' and ob.h < 40:
                    continue
                self.game_over = True
                # hit_sound.play()
                if int_score > self.highscore:
                    self.highscore = int_score
                    save_highscore(self.highscore)
                break

    def draw_ground(self, surface):
        # draw ground line with repeating dashes for motion
        pygame.draw.rect(surface, GROUND_COLOR, (0, GROUND_Y, WIDTH, HEIGHT - GROUND_Y))
        dash_w = 25
        gap = 18
        offset = int((pygame.time.get_ticks() / 6) % (dash_w + gap))
        x = -offset
        while x < WIDTH:
            pygame.draw.rect(surface, (120, 120, 120), (x, GROUND_Y + 28, dash_w, 4), border_radius=3)
            x += dash_w + gap

    def draw(self):
        screen.fill(SKY)

        # clouds
        for c in self.clouds:
            c.draw(screen)

        # score
        score_surf = font.render(f"SCORE: {int(self.score)}", True, BLACK)
        screen.blit(score_surf, (WIDTH - 160, 12))
        hs_surf = font.render(f"HI: {self.highscore}", True, BLACK)
        screen.blit(hs_surf, (WIDTH - 280, 12))

        # objects
        for ob in self.obstacles:
            ob.draw(screen)
        self.draw_ground(screen)
        self.player.draw(screen)

        if self.pause:
            p = big_font.render("PAUSED", True, BLACK)
            screen.blit(p, (WIDTH // 2 - p.get_width() // 2, HEIGHT // 2 - 40))

        if self.game_over:
            go = big_font.render("GAME OVER", True, BLACK)
            screen.blit(go, (WIDTH // 2 - go.get_width() // 2, HEIGHT // 2 - 40))
            r = font.render("Press R to restart", True, BLACK)
            screen.blit(r, (WIDTH // 2 - r.get_width() // 2, HEIGHT // 2 + 10))

    def handle_event(self, e):
        if e.type == pygame.KEYDOWN:
            if e.key in (pygame.K_SPACE, pygame.K_UP):
                if self.game_over:
                    return
                self.player.jump()
            elif e.key in (pygame.K_DOWN, pygame.K_s):
                self.player.duck(True)
            elif e.key == pygame.K_p:
                self.pause = not self.pause
            elif e.key == pygame.K_r:
                if self.game_over:
                    self.reset()
            elif e.key == pygame.K_ESCAPE:
                self.running = False
        elif e.type == pygame.KEYUP:
            if e.key in (pygame.K_DOWN, pygame.K_s):
                self.player.duck(False)


# ------------------------- Main Loop -------------------------

def main():
    game = Game()

    while game.running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                game.running = False
            game.handle_event(event)

        game.update()
        game.draw()

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()


if __name__ == '__main__':
    main()
