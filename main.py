import pygame
import random
import sys

WIDTH, HEIGHT = 600, 700
FPS = 60

BG = (15, 23, 42)
PLAYER_COLOR = (56, 189, 248)
ORB_GREEN = (34, 197, 94)
ORB_GOLD = (250, 204, 21)
METEOR_RED = (239, 68, 68)
WHITE = (255, 255, 255)
GRAY = (148, 163, 184)


class Player:
    def __init__(self):
        self.rect = pygame.Rect(WIDTH // 2 - 35, HEIGHT - 65, 70, 20)
        self.speed = 8

    def move(self, keys):
        if keys[pygame.K_LEFT] and self.rect.left > 0:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT] and self.rect.right < WIDTH:
            self.rect.x += self.speed

    def draw(self, screen):
        pygame.draw.rect(screen, PLAYER_COLOR, self.rect, border_radius=8)


class FallingObject:
    def __init__(self, kind, speed_bonus=0):
        self.kind = kind
        size = 24 if kind != "meteor" else 28
        self.rect = pygame.Rect(random.randint(20, WIDTH - 48), -size, size, size)
        base_speed = 5 if kind == "green" else (6 if kind == "gold" else 7)
        self.speed = base_speed + speed_bonus

    def update(self):
        self.rect.y += self.speed

    def draw(self, screen):
        color = ORB_GREEN if self.kind == "green" else (ORB_GOLD if self.kind == "gold" else METEOR_RED)
        pygame.draw.ellipse(screen, color, self.rect)


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Space Collector - v3 Final")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont(None, 34)
        self.big_font = pygame.font.SysFont(None, 60)
        self.high_score = 0
        self.reset()

    def reset(self):
        self.player = Player()
        self.objects = []
        self.score = 0
        self.lives = 3
        self.spawn_timer = 0
        self.game_over = False

    def spawn_object(self):
        roll = random.random()
        speed_bonus = min(self.score // 15, 5)
        if roll < 0.50:
            kind = "green"
        elif roll < 0.68:
            kind = "gold"
        else:
            kind = "meteor"
        self.objects.append(FallingObject(kind, speed_bonus))

    def update(self):
        if self.game_over:
            return

        keys = pygame.key.get_pressed()
        self.player.move(keys)

        self.spawn_timer += 1
        spawn_rate = max(18, 32 - (self.score // 20))
        if self.spawn_timer >= spawn_rate:
            self.spawn_object()
            self.spawn_timer = 0

        for obj in self.objects[:]:
            obj.update()
            if obj.rect.colliderect(self.player.rect):
                if obj.kind == "green":
                    self.score += 1
                elif obj.kind == "gold":
                    self.score += 5
                elif obj.kind == "meteor":
                    self.lives -= 1
                self.objects.remove(obj)
            elif obj.rect.top > HEIGHT:
                if obj.kind == "green":
                    self.lives -= 1
                self.objects.remove(obj)

        if self.lives <= 0:
            self.game_over = True
            if self.score > self.high_score:
                self.high_score = self.score

    def draw(self):
        self.screen.fill(BG)
        self.player.draw(self.screen)
        for obj in self.objects:
            obj.draw(self.screen)

        score_surf = self.font.render(f"Score: {self.score}", True, WHITE)
        lives_surf = self.font.render(f"Lives: {self.lives}", True, METEOR_RED)
        high_surf = self.font.render(f"Best: {self.high_score}", True, ORB_GOLD)

        self.screen.blit(score_surf, (15, 15))
        self.screen.blit(lives_surf, (15, 50))
        self.screen.blit(high_surf, (WIDTH - 140, 15))

        if self.game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 160))
            self.screen.blit(overlay, (0, 0))

            go_text = self.big_font.render("GAME OVER", True, WHITE)
            info_text = self.font.render("Press R to Restart  |  ESC to Quit", True, GRAY)
            self.screen.blit(go_text, (WIDTH // 2 - go_text.get_width() // 2, HEIGHT // 2 - 40))
            self.screen.blit(info_text, (WIDTH // 2 - info_text.get_width() // 2, HEIGHT // 2 + 25))

        pygame.display.flip()

    def run(self):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if self.game_over and event.key == pygame.K_r:
                        self.reset()
                    elif event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        sys.exit()

            self.update()
            self.draw()
            self.clock.tick(FPS)


if __name__ == "__main__":
    Game().run()