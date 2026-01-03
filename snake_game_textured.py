import pygame
import sys
import random

# -- GLOBALS --
# Colors
BLACK = (20, 20, 20)
WHITE = (255, 255, 255)
RED = (200, 50, 50)
GREEN = (50, 200, 50)
BLUE = (50, 50, 200)
YELLOW = (255, 255, 0)
GRAY = (100, 100, 100)
LIGHT_GRAY = (150, 150, 150)
DARK_GRAY = (40, 40, 40)
CYAN = (0, 255, 255)

# Dimensions
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
UI_HEIGHT = 60 
SEGMENT_WIDTH = 20  
SEGMENT_HEIGHT = 20
SEGMENT_MARGIN = 2
GRID_SIZE = SEGMENT_WIDTH + SEGMENT_MARGIN

# Game Settings Defaults
INITIAL_LIVES = 3
DEFAULT_FPS = 10 

# -- HELPER FUNCTIONS FOR TEXTURES --
def create_texture(width, height, color, type="plain"):
    surface = pygame.Surface([width, height])
    surface.fill(color)
    
    if type == "scales": 
        for i in range(0, width, 4):
            for j in range(0, height, 4):
                c_val = (min(color[0]+30, 255), min(color[1]+30, 255), min(color[2]+30, 255))
                pygame.draw.circle(surface, c_val, (i, j), 2)
    
    elif type == "bricks": 
        line_color = (max(color[0]-40, 0), max(color[1]-40, 0), max(color[2]-40, 0))
        pygame.draw.rect(surface, line_color, [0, 0, width, height], 1)
        pygame.draw.line(surface, line_color, (0, height//2), (width, height//2))
        pygame.draw.line(surface, line_color, (width//2, 0), (width//2, height//2))
        pygame.draw.line(surface, line_color, (width//4, height//2), (width//4, height))
    
    elif type == "hazard": 
        # Base kuning
        pygame.draw.line(surface, BLACK, (0, 0), (width, height), 3)
        pygame.draw.line(surface, BLACK, (width, 0), (0, height), 3)
        pygame.draw.rect(surface, BLACK, [0, 0, width, height], 2)
        
    elif type == "food": 
        pygame.draw.circle(surface, (255, 100, 100), (width//2, height//2), width//3)
        pygame.draw.line(surface, GREEN, (width//2, height//2 - 5), (width//2, height//2 - 10), 2)
        
    return surface

# -- CLASSES --

class Segment(pygame.sprite.Sprite):
    def __init__(self, x, y, is_head=False):
        super().__init__()
        self.image = create_texture(SEGMENT_WIDTH, SEGMENT_HEIGHT, BLUE, "scales")
        if is_head:
            self.set_head()
            
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

    def set_head(self):
        self.image.fill(BLUE) 
        pygame.draw.circle(self.image, WHITE, (6, 6), 4)
        pygame.draw.circle(self.image, BLACK, (6, 6), 2)
        pygame.draw.circle(self.image, WHITE, (14, 6), 4)
        pygame.draw.circle(self.image, BLACK, (14, 6), 2)
        pygame.draw.line(self.image, RED, (10, 15), (10, 20), 2)

    def set_body(self):
        self.image = create_texture(SEGMENT_WIDTH, SEGMENT_HEIGHT, BLUE, "scales")

class Obstacle(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = create_texture(SEGMENT_WIDTH, SEGMENT_HEIGHT, (150, 50, 50), "bricks")
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

class Food(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = create_texture(SEGMENT_WIDTH, SEGMENT_HEIGHT, WHITE, "food")
        self.rect = self.image.get_rect()
        self.rect.x = -100
        self.rect.y = -100

    def respawn(self, blocked_positions):
        cols = SCREEN_WIDTH // GRID_SIZE
        rows = SCREEN_HEIGHT // GRID_SIZE
        start_row = (UI_HEIGHT // GRID_SIZE) + 1
        end_row = rows - 2 
        
        max_attempts = 100
        for _ in range(max_attempts):
            rand_col = random.randint(1, cols - 2)
            rand_row = random.randint(start_row, end_row)
            
            x = rand_col * GRID_SIZE
            y = rand_row * GRID_SIZE
            
            collision = False
            for pos in blocked_positions:
                if abs(x - pos[0]) < 5 and abs(y - pos[1]) < 5:
                    collision = True
                    break
            
            if not collision:
                self.rect.x = x
                self.rect.y = y
                return

class Bomb(pygame.sprite.Sprite):
    def __init__(self, blocked_positions):
        super().__init__()
        self.original_image = create_texture(SEGMENT_WIDTH, SEGMENT_HEIGHT, YELLOW, "hazard")
        self.image = self.original_image.copy()
        self.rect = self.image.get_rect()
        
        # Timer Setup (15 detik / 15000 ms sesuai request user)
        self.spawn_time = pygame.time.get_ticks()
        self.lifespan = 8000 # 8 Detik agar lebih menantang (15 detik terlalu lama)
        
        cols = SCREEN_WIDTH // GRID_SIZE
        rows = SCREEN_HEIGHT // GRID_SIZE
        start_row = (UI_HEIGHT // GRID_SIZE) + 1
        end_row = rows - 2
        
        found = False
        for _ in range(50):
            rand_col = random.randint(1, cols - 2)
            rand_row = random.randint(start_row, end_row)
            
            x = rand_col * GRID_SIZE
            y = rand_row * GRID_SIZE
            
            collision = False
            for pos in blocked_positions:
                if abs(x - pos[0]) < 5 and abs(y - pos[1]) < 5:
                    collision = True
                    break
            if not collision:
                self.rect.x = x
                self.rect.y = y
                found = True
                break
        
        if not found:
            self.rect.x = -100
            self.rect.y = -100
            self.kill() # Langsung hapus jika gagal spawn

    def update(self):
        current_time = pygame.time.get_ticks()
        elapsed = current_time - self.spawn_time
        remaining = self.lifespan - elapsed
        
        # Hapus jika waktu habis
        if remaining <= 0:
            self.kill()
            return

        # Efek Berkedip jika waktu tinggal < 2 detik
        if remaining < 2000:
            # Berkedip setiap 200ms
            if (current_time // 200) % 2 == 0:
                self.image.set_alpha(50) # Transparan
            else:
                self.image.set_alpha(255) # Muncul
        else:
            self.image.set_alpha(255)

# -- UI HELPERS --

def draw_button(screen, rect, text, is_hovered, selected=False):
    color = GREEN if selected else (GRAY if not is_hovered else LIGHT_GRAY)
    border_color = WHITE if selected else BLACK
    
    pygame.draw.rect(screen, color, rect, 0, 10)
    pygame.draw.rect(screen, border_color, rect, 3, 10)
    
    font = pygame.font.SysFont("Arial", 25, bold=True)
    text_surf = font.render(text, True, BLACK if is_hovered or selected else WHITE)
    text_rect = text_surf.get_rect(center=rect.center)
    screen.blit(text_surf, text_rect)

def draw_text_centered(screen, text, y, size=40, color=WHITE):
    font = pygame.font.SysFont("Arial", size, bold=True)
    surf = font.render(text, True, color)
    rect = surf.get_rect(center=(SCREEN_WIDTH//2, y))
    screen.blit(surf, rect)

# -- MENUS --

def main_menu(screen):
    running = True
    clock = pygame.time.Clock()
    
    # Button definitions
    btn_w, btn_h = 250, 60
    center_x = SCREEN_WIDTH // 2
    
    btn_play = pygame.Rect(center_x - btn_w//2, 250, btn_w, btn_h)
    btn_settings = pygame.Rect(center_x - btn_w//2, 330, btn_w, btn_h)
    btn_quit = pygame.Rect(center_x - btn_w//2, 410, btn_w, btn_h)
    
    while running:
        screen.fill(BLACK)
        
        # Title
        draw_text_centered(screen, "SNAKE ADVENTURE", 150, 60, CYAN)
        draw_text_centered(screen, "Texture & Hazards Edition", 200, 30, GRAY)
        
        mouse_pos = pygame.mouse.get_pos()
        click = False
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "QUIT"
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    click = True
        
        # Draw Buttons
        draw_button(screen, btn_play, "MULAI MAIN", btn_play.collidepoint(mouse_pos))
        draw_button(screen, btn_settings, "PENGATURAN", btn_settings.collidepoint(mouse_pos))
        draw_button(screen, btn_quit, "KELUAR", btn_quit.collidepoint(mouse_pos))
        
        # Logic
        if click:
            if btn_play.collidepoint(mouse_pos):
                return "PLAY"
            if btn_settings.collidepoint(mouse_pos):
                return "SETTINGS"
            if btn_quit.collidepoint(mouse_pos):
                return "QUIT"
        
        pygame.display.flip()
        clock.tick(30)

def settings_menu(screen, current_fps):
    running = True
    clock = pygame.time.Clock()
    
    # Button definitions
    btn_w, btn_h = 200, 50
    center_x = SCREEN_WIDTH // 2
    
    btn_slow = pygame.Rect(center_x - btn_w//2, 250, btn_w, btn_h)
    btn_normal = pygame.Rect(center_x - btn_w//2, 320, btn_w, btn_h)
    btn_fast = pygame.Rect(center_x - btn_w//2, 390, btn_w, btn_h)
    btn_extreme = pygame.Rect(center_x - btn_w//2, 460, btn_w, btn_h)
    
    btn_back = pygame.Rect(20, 20, 100, 40)
    
    while running:
        screen.fill(BLACK)
        
        draw_text_centered(screen, "PENGATURAN", 100, 50, WHITE)
        draw_text_centered(screen, "Pilih Kecepatan Ular:", 180, 30, LIGHT_GRAY)
        
        mouse_pos = pygame.mouse.get_pos()
        click = False
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return current_fps # Save nothing, just exit
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    click = True
                    
        # Logic & Draw Speed Buttons
        # Slow (5 FPS)
        draw_button(screen, btn_slow, "LAMBAT (5)", btn_slow.collidepoint(mouse_pos), current_fps == 5)
        if click and btn_slow.collidepoint(mouse_pos): current_fps = 5
            
        # Normal (10 FPS)
        draw_button(screen, btn_normal, "NORMAL (10)", btn_normal.collidepoint(mouse_pos), current_fps == 10)
        if click and btn_normal.collidepoint(mouse_pos): current_fps = 10
            
        # Fast (15 FPS)
        draw_button(screen, btn_fast, "CEPAT (15)", btn_fast.collidepoint(mouse_pos), current_fps == 15)
        if click and btn_fast.collidepoint(mouse_pos): current_fps = 15
        
        # Extreme (25 FPS)
        draw_button(screen, btn_extreme, "EKSTRIM (25)", btn_extreme.collidepoint(mouse_pos), current_fps == 25)
        if click and btn_extreme.collidepoint(mouse_pos): current_fps = 25
            
        # Back Button
        draw_button(screen, btn_back, "< KEMBALI", btn_back.collidepoint(mouse_pos))
        if click and btn_back.collidepoint(mouse_pos):
            running = False
            
        pygame.display.flip()
        clock.tick(30)
        
    return current_fps

# -- GAME MANAGER FUNCTIONS --

def draw_ui(screen, score, lives):
    pygame.draw.rect(screen, DARK_GRAY, [0, 0, SCREEN_WIDTH, UI_HEIGHT])
    pygame.draw.line(screen, WHITE, (0, UI_HEIGHT), (SCREEN_WIDTH, UI_HEIGHT), 2)
    font = pygame.font.SysFont("Arial", 24, bold=True)
    score_surf = font.render(f"SCORE: {score}", True, WHITE)
    screen.blit(score_surf, (20, 20))
    lives_label = font.render("LIVES:", True, RED)
    screen.blit(lives_label, (SCREEN_WIDTH - 150, 20))
    for i in range(lives):
        pygame.draw.circle(screen, RED, (SCREEN_WIDTH - 80 + (i*25), 32), 8)

def show_game_over_popup(screen, score):
    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    overlay.set_alpha(180)
    overlay.fill(BLACK)
    screen.blit(overlay, (0,0))
    
    box_width, box_height = 400, 250
    box_x = (SCREEN_WIDTH - box_width) // 2
    box_y = (SCREEN_HEIGHT - box_height) // 2
    
    pygame.draw.rect(screen, DARK_GRAY, [box_x, box_y, box_width, box_height], 0, 10)
    pygame.draw.rect(screen, WHITE, [box_x, box_y, box_width, box_height], 3, 10)
    
    font_title = pygame.font.SysFont("Arial", 40, bold=True)
    font_btn = pygame.font.SysFont("Arial", 25)
    
    title_surf = font_title.render("GAME OVER", True, RED)
    score_surf = font_btn.render(f"Final Score: {score}", True, WHITE)
    
    screen.blit(title_surf, (box_x + (box_width - title_surf.get_width())//2, box_y + 30))
    screen.blit(score_surf, (box_x + (box_width - score_surf.get_width())//2, box_y + 80))
    
    btn_w, btn_h = 160, 50
    btn1_rect = pygame.Rect(box_x + 30, box_y + 150, btn_w, btn_h)
    btn2_rect = pygame.Rect(box_x + 210, box_y + 150, btn_w, btn_h)
    
    mouse_pos = pygame.mouse.get_pos()
    click = pygame.mouse.get_pressed()
    
    action = None
    
    if btn1_rect.collidepoint(mouse_pos):
        pygame.draw.rect(screen, GREEN, btn1_rect, 0, 5)
        if click[0] == 1: action = "restart"
    else:
        pygame.draw.rect(screen, (34, 139, 34), btn1_rect, 0, 5)
    
    if btn2_rect.collidepoint(mouse_pos):
        pygame.draw.rect(screen, RED, btn2_rect, 0, 5)
        if click[0] == 1: action = "menu"
    else:
        pygame.draw.rect(screen, (139, 0, 0), btn2_rect, 0, 5)
        
    txt1 = font_btn.render("MAIN LAGI", True, WHITE)
    txt2 = font_btn.render("MENU", True, WHITE)
    
    screen.blit(txt1, (btn1_rect.centerx - txt1.get_width()//2, btn1_rect.centery - txt1.get_height()//2))
    screen.blit(txt2, (btn2_rect.centerx - txt2.get_width()//2, btn2_rect.centery - txt2.get_height()//2))
    
    pygame.display.flip()
    return action

# -- GAME LOOP --
def run_game(screen, clock, fps):
    # -- INIT GAME OBJECTS --
    all_sprites = pygame.sprite.Group()
    walls = pygame.sprite.Group()
    snake_group = pygame.sprite.Group()
    food_group = pygame.sprite.Group()
    bomb_group = pygame.sprite.Group()
    
    # Setup Walls
    wall_coords = []
    cols = SCREEN_WIDTH // GRID_SIZE
    rows = SCREEN_HEIGHT // GRID_SIZE
    
    # Horizontal Walls
    for c in range(cols):
        x = c * GRID_SIZE
        w_top = Obstacle(x, UI_HEIGHT)
        w_bot = Obstacle(x, (rows - 1) * GRID_SIZE)
        walls.add(w_top, w_bot)
        wall_coords.append([w_top.rect.x, w_top.rect.y])
        wall_coords.append([w_bot.rect.x, w_bot.rect.y])
        
    # Vertical Walls
    start_row_idx = (UI_HEIGHT // GRID_SIZE) + 1
    end_row_idx = rows - 1
    for r in range(start_row_idx, end_row_idx):
        y = r * GRID_SIZE
        w_left = Obstacle(0, y)
        w_right = Obstacle((cols - 1) * GRID_SIZE, y)
        walls.add(w_left, w_right)
        wall_coords.append([w_left.rect.x, w_left.rect.y])
        wall_coords.append([w_right.rect.x, w_right.rect.y])
    
    all_sprites.add(walls)

    # Game Vars
    score = 0
    lives = INITIAL_LIVES
    game_over = False
    
    # Snake Setup
    start_x = (cols // 2) * GRID_SIZE
    start_y = (rows // 2) * GRID_SIZE
    snake_segments = []
    
    for i in range(3):
        x = start_x - (i * GRID_SIZE)
        y = start_y
        seg = Segment(x, y, is_head=(i==0))
        snake_segments.append(seg)
        snake_group.add(seg)
        all_sprites.add(seg)
        
    x_change = GRID_SIZE
    y_change = 0
    
    # Initial Food
    food = Food()
    blocked_init = wall_coords + [[s.rect.x, s.rect.y] for s in snake_segments]
    food.respawn(blocked_init)
    food_group.add(food)
    all_sprites.add(food)
    
    # LOOP
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit_app"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT and x_change == 0:
                    x_change = -GRID_SIZE; y_change = 0
                elif event.key == pygame.K_RIGHT and x_change == 0:
                    x_change = GRID_SIZE; y_change = 0
                elif event.key == pygame.K_UP and y_change == 0:
                    x_change = 0; y_change = -GRID_SIZE
                elif event.key == pygame.K_DOWN and y_change == 0:
                    x_change = 0; y_change = GRID_SIZE
                    
        if not game_over:
            # 1. Update Game Logic
            bomb_group.update() # Check bomb timer
            
            tail = snake_segments.pop()
            snake_group.remove(tail)
            all_sprites.remove(tail)
            
            new_x = snake_segments[0].rect.x + x_change
            new_y = snake_segments[0].rect.y + y_change
            
            # 2. Collision Check
            hit = False
            hit_reason = ""
            
            # Wall
            for wx, wy in wall_coords:
                if abs(new_x - wx) < 5 and abs(new_y - wy) < 5:
                    hit = True; hit_reason = "Tembok"; break
            
            # Self
            if not hit:
                for s in snake_segments:
                    if s.rect.x == new_x and s.rect.y == new_y:
                        hit = True; hit_reason = "Diri Sendiri"; break
            
            # Bomb
            if not hit:
                for b in bomb_group:
                    if b.rect.x == new_x and b.rect.y == new_y:
                        hit = True; hit_reason = "Bom"; break
            
            # Handle Hit
            if hit:
                lives -= 1
                print(f"Mati karena: {hit_reason}. Sisa Nyawa: {lives}")
                
                if lives > 0:
                    pygame.time.wait(500)
                    for s in snake_segments: s.kill()
                    snake_segments.clear()
                    
                    # Respawn Center
                    for i in range(3):
                        x = start_x - (i * GRID_SIZE)
                        y = start_y
                        seg = Segment(x, y, is_head=(i==0))
                        snake_segments.append(seg)
                        snake_group.add(seg)
                        all_sprites.add(seg)
                    x_change = GRID_SIZE; y_change = 0
                    
                    for b in bomb_group: b.kill()
                    continue 
                else:
                    game_over = True
            
            # Move & Eat
            if not hit:
                snake_segments[0].set_body()
                new_head = Segment(new_x, new_y, is_head=True)
                snake_segments.insert(0, new_head)
                snake_group.add(new_head)
                all_sprites.add(new_head)
                
                if pygame.sprite.collide_rect(new_head, food):
                    score += 10
                    snake_segments.append(tail) # Add tail back (grow)
                    snake_group.add(tail)
                    all_sprites.add(tail)
                    
                    blocked = wall_coords + [[s.rect.x, s.rect.y] for s in snake_segments]
                    food.respawn(blocked)
                    
                    # Spawn Bomb (50% Chance)
                    if random.random() < 0.5:
                        bomb = Bomb(blocked)
                        if bomb.rect.x > 0:
                            bomb_group.add(bomb)
                            all_sprites.add(bomb)
        
        # Draw
        screen.fill(BLACK)
        all_sprites.draw(screen)
        draw_ui(screen, score, lives)
        
        if game_over:
            action = show_game_over_popup(screen, score)
            if action == "restart":
                return "restart"
            elif action == "menu":
                return "menu"
        
        pygame.display.flip()
        clock.tick(fps)

# -- MAIN ORCHESTRATOR --

def main():
    pygame.init()
    screen = pygame.display.set_mode([SCREEN_WIDTH, SCREEN_HEIGHT])
    pygame.display.set_caption('Snake Game: Textured Edition')
    
    current_fps = DEFAULT_FPS
    current_state = "MENU"
    
    while True:
        if current_state == "MENU":
            action = main_menu(screen)
            if action == "PLAY":
                current_state = "GAME"
            elif action == "SETTINGS":
                current_state = "SETTINGS"
            elif action == "QUIT":
                break
                
        elif current_state == "SETTINGS":
            current_fps = settings_menu(screen, current_fps)
            current_state = "MENU"
            
        elif current_state == "GAME":
            clock = pygame.time.Clock()
            result = run_game(screen, clock, current_fps)
            
            if result == "restart":
                pass # Loop again in GAME state
            elif result == "menu":
                current_state = "MENU"
            elif result == "quit_app":
                break

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()