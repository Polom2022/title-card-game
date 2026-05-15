import pygame
# Initialize Pygame.init()

# Screen dimensions
WIDTH = 1000
HEIGHT = 500
FPS = 60

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
BLUE = (30, 144, 255)
GOLD = (255, 215, 0)
GREEN = (47, 125, 50)
DARK_GREEN = (31, 93, 32)
GRAY = (68, 68, 68)
SKIN = (245, 200, 154)

# Setup display
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Invincible Runner")
clock = pygame.time.Clock()
font_large = pygame.font.Font(None, 48)
font_medium = pygame.font.Font(None, 30)
font_title = pygame.font.Font(None, 60)

class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.x = 120
        self.y = 330
        self.width = 60
        self.height = 100
        self.vel_y = 0
        self.jumping = False
        self.gravity = 0.8
        
    def jump(self):
        if not self.jumping:
            self.vel_y = -16
            self.jumping = True
    
    def update(self):
        # Apply gravity
        self.vel_y += self.gravity
        self.y += self.vel_y
        
        # Floor collision
        if self.y >= 330:
            self.y = 330
            self.jumping = False
    
    def draw(self, surface):
        # Cape
        pygame.draw.rect(surface, GOLD, (self.x - 15, self.y + 10, 20, 70))
        
        # Body
        pygame.draw.rect(surface, BLUE, (self.x, self.y, self.width, self.height))
        
        # Goggles
        pygame.draw.rect(surface, GOLD, (self.x + 8, self.y + 15, 44, 18))
        
        # Head
        pygame.draw.circle(surface, SKIN, (int(self.x + 30), int(self.y - 10)), 25)
        
        # Boots
        pygame.draw.rect(surface, GOLD, (self.x + 5, self.y + 85, 18, 15))
        pygame.draw.rect(surface, GOLD, (self.x + 37, self.y + 85, 18, 15))
    
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

class Rock(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.size = 40 + random.random() * 30
        self.x = WIDTH + 50
        self.y = 430 - self.size
        self.width = self.size
        self.height = self.size
    
    def update(self, speed):
        self.x -= speed
    
    def draw(self, surface):
        # Draw rock as triangle
        points = [
            (self.x, self.y + self.height),
            (self.x + self.width / 2, self.y),
            (self.x + self.width, self.y + self.height)
        ]
        pygame.draw.polygon(surface, (100, 100, 100), points)
    
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

def draw_ground(surface, bg_x):
    # Ground
    pygame.draw.rect(surface, GREEN, (0, 430, WIDTH, 70))
    
    # Scrolling lines
    for i in range(20):
        x = (i * 80 + bg_x) % WIDTH
        pygame.draw.rect(surface, DARK_GREEN, (x, 450, 40, 6))

def draw_city(surface, bg_x):
    for i in range(15):
        x = (i * 150 + bg_x * 0.5) % (WIDTH + 200) - 100
        height = 120 + (i % 3) * 40
        
        # Building
        pygame.draw.rect(surface, GRAY, (x, 430 - height, 80, height))
        
        # Windows
        for wy in range(10, int(height - 20), 20):
            for wx in range(0, 60, 20):
                pygame.draw.rect(surface, GOLD, (x + 10 + wx, 430 - height + wy, 8, 8))

def draw_sky(surface):
    # Gradient effect (simplified)
    for y in range(430):
        ratio = y / 430
        r = int(58 + (135 - 58) * ratio)
        g = int(95 + (206 - 95) * ratio)
        b = int(168 + (235 - 168) * ratio)
        pygame.draw.line(surface, (r, g, b), (0, y), (WIDTH, y))

def main():
    player = Player()
    rocks = []
    score = 0
    game_speed = 6
    game_over = False
    bg_x = 0
    spawn_timer = 0
    spawn_interval = 90  # frames (1500ms at 60 FPS)
    
    running = True
    while running:
        clock.tick(FPS)
        
        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE or event.key == pygame.K_UP:
                    if not game_over:
                        player.jump()
                if event.key == pygame.K_r and game_over:
                    # Restart game
                    player = Player()
                    rocks = []
                    score = 0
                    game_speed = 6
                    game_over = False
                    bg_x = 0
                    spawn_timer = 0
        
        if not game_over:
            # Spawn rocks
            spawn_timer += 1
            if spawn_timer >= spawn_interval:
                rocks.append(Rock())
                spawn_timer = 0
            
            # Update
            bg_x -= game_speed
            player.update()
            
            for rock in rocks[:]:
                rock.update(game_speed)
                
                # Collision detection
                if player.get_rect().colliderect(rock.get_rect()):
                    game_over = True
                
                # Remove off-screen rocks and add score
                if rock.x + rock.width < 0:
                    rocks.remove(rock)
                    score += 1
                    
                    # Increase speed every 5 points
                    if score % 5 == 0:
                        game_speed += 0.5
        
        # Draw
        draw_sky(screen)
        draw_city(screen, bg_x)
        draw_ground(screen, bg_x)
        player.draw(screen)
        
        for rock in rocks:
            rock.draw(screen)
        
        # Draw UI
        score_text = font_large.render(f"Score: {score}", True, WHITE)
        screen.blit(score_text, (10, 10))
        
        title_text = font_title.render("INVINCIBLE RUNNER", True, GOLD)
        screen.blit(title_text, (260, 30))
        
        if game_over:
            # Semi-transparent overlay
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(180)
            overlay.fill(BLACK)
            screen.blit(overlay, (0, 0))
            
            game_over_text = font_title.render("GAME OVER", True, (255, 50, 50))
            restart_text = font_medium.render("Press R to Restart", True, WHITE)
            
            screen.blit(game_over_text, (300, 180))
            screen.blit(restart_text, (350, 260))
        
        pygame.display.flip()
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
