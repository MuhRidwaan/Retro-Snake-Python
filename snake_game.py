import pygame
import sys

# -- GLOBALS --
# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)

# Set the width and height of each snake segment
segment_width = 15
segment_height = 15
# Margin between each segment
segment_margin = 3

# Set initial speed
x_change = segment_width + segment_margin
y_change = 0

class Segment(pygame.sprite.Sprite):
    # -- Methods
    # Constructor function
    def __init__(self, x, y):
        # Call the parent's constructor
        super().__init__()
        
        # Set height, width
        self.image = pygame.Surface([segment_width, segment_height])
        self.image.fill(GREEN)
        
        # Make our top-left corner the passed-in location
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

class Obstacle(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface([segment_width, segment_height])
        self.image.fill(RED)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

# Call this function so the Pygame library can initialize itself
pygame.init()

# Create an 800x600 sized screen
screen = pygame.display.set_mode([800, 600])

# Set the title of the window
pygame.display.set_caption('Snake Example')

allspriteslist = pygame.sprite.Group()

# Create border
borders_objects = []
borders_coor = []

# Membuat border horizontal (atas/bawah)
for i in range(45):
    x = 800 - (segment_width + segment_margin) * i
    y1 = 0
    y2 = 576
    
    # Border atas
    obstacle = Obstacle(x, y1)
    borders_objects.append(obstacle)
    borders_coor.append([x, y1])
    allspriteslist.add(obstacle)
    
    # Border bawah
    obstacle = Obstacle(x, y2)
    borders_objects.append(obstacle)
    borders_coor.append([x, y2])
    allspriteslist.add(obstacle)

# Membuat border vertikal (kiri/kanan)
for i in range(32):
    y = 576 - (segment_width + segment_margin) * i
    x1 = 782
    x2 = 8
    
    # Border kanan
    obstacle = Obstacle(x1, y)
    borders_objects.append(obstacle)
    borders_coor.append([x1, y])
    allspriteslist.add(obstacle)
    
    # Border kiri
    obstacle = Obstacle(x2, y)
    borders_objects.append(obstacle)
    borders_coor.append([x2, y])
    allspriteslist.add(obstacle)


# Create an initial Snake
snake_segments = []
for i in range(15):
    x = 296 - (segment_width + segment_margin) * i
    y = 36
    segment = Segment(x, y)
    snake_segments.append(segment)
    allspriteslist.add(segment)

clock = pygame.time.Clock()
done = False
collision = False

while not done and not collision:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            done = True

        # Set the speed based on the key pressed
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_LEFT:
                x_change = (segment_width + segment_margin) * -1
                y_change = 0
            if event.key == pygame.K_RIGHT:
                x_change = (segment_width + segment_margin)
                y_change = 0
            if event.key == pygame.K_UP:
                x_change = 0
                y_change = (segment_width + segment_margin) * -1
            if event.key == pygame.K_DOWN:
                x_change = 0
                y_change = (segment_width + segment_margin)

    # Get rid of last segment of the snake
    # .pop() command removes last item in list
    old_segment = snake_segments.pop()
    allspriteslist.remove(old_segment)

    # Figure out where new segment will be
    x = snake_segments[0].rect.x + x_change
    y = snake_segments[0].rect.y + y_change
    
    segment = Segment(x, y)

    # Cek Tabrakan dengan tembok
    # Kita cek apakah koordinat [x, y] ada di dalam daftar koordinat border
    # Catatan: Logika ini sedikit simpel dan rentan bug jika pixel tidak pas, 
    # tapi disesuaikan dengan modul.
    hit_wall = False
    for b_coor in borders_coor:
        # Menggunakan toleransi jarak karena floating point/posisi sprite
        if abs(x - b_coor[0]) < 5 and abs(y - b_coor[1]) < 5:
            hit_wall = True
            break
            
    if hit_wall:
        print("You hit a wall")
        collision = True
        pygame.time.wait(2000)
        pygame.quit() 

    # Insert new segment into the list
    snake_segments.insert(0, segment)
    
    # Cek tabrakan dengan diri sendiri (opsional, ada di logika umum snake tapi tidak eksplisit di teks modul yang terpotong)
    if snake_segments[0] in snake_segments[1:]:
        break
        print("You hit yourself")
        collision = True
        
    allspriteslist.add(segment)

    # Draw everything
    screen.fill(BLACK)
    allspriteslist.draw(screen)

    # Flip screen
    pygame.display.flip()

    # Pause (Speed control)
    clock.tick(5)

pygame.quit()
sys.exit()