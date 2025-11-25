import pygame
import random
import math

# Initialize Pygame
pygame.init()

# Constants
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
GRID_SIZE = 20
CELL_SIZE = WINDOW_WIDTH // GRID_SIZE

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (200, 200, 200)
DARK_GRAY = (100, 100, 100)
BLUE = (50, 150, 255)
GREEN = (100, 255, 100)
RED = (255, 100, 100)
YELLOW = (255, 255, 100)
DIRT_COLOR = (139, 90, 43)

class VacuumCleaner:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.direction = 0  # 0: right, 1: down, 2: left, 3: up
        self.battery = 300
        self.dirt_collected = 0
        self.path = []
        self.visited = set()
        self.visited.add((x, y))
        self.mode = "sweep"  # sweep or explore
        self.sweep_direction = 0  # 0: right, 2: left
        self.target_path = []
        
    def find_path_to_unvisited(self, room):
        """BFS to find path to nearest unvisited cell"""
        from collections import deque
        
        queue = deque([(self.x, self.y, [])])
        visited_bfs = {(self.x, self.y)}
        
        while queue:
            x, y, path = queue.popleft()
            
            # Check all 4 directions
            for dx, dy in [(1, 0), (0, 1), (-1, 0), (0, -1)]:
                nx, ny = x + dx, y + dy
                
                if (0 <= nx < GRID_SIZE and 0 <= ny < GRID_SIZE and 
                    (nx, ny) not in visited_bfs and 
                    not room.obstacles[ny][nx]):
                    
                    new_path = path + [(nx, ny)]
                    
                    # Found unvisited cell
                    if (nx, ny) not in self.visited:
                        return new_path
                    
                    visited_bfs.add((nx, ny))
                    queue.append((nx, ny, new_path))
        
        return []
    
    def move(self, room):
        """Move the vacuum cleaner with intelligent coverage"""
        moved = False
        
        # If we have a target path, follow it
        if self.target_path:
            next_pos = self.target_path.pop(0)
            self.x, self.y = next_pos
            self.visited.add((self.x, self.y))
            self.battery -= 0.04
            return True
        
        # Boustrophedon (zigzag) pattern for systematic coverage
        if self.mode == "sweep":
            # Try to move in current sweep direction (left or right)
            dx = 1 if self.sweep_direction == 0 else -1
            next_x = self.x + dx
            
            if (0 <= next_x < GRID_SIZE and 
                not room.obstacles[self.y][next_x]):
                self.x = next_x
                self.visited.add((self.x, self.y))
                self.direction = self.sweep_direction
                moved = True
            else:
                # Can't continue in this direction, try to move down
                next_y = self.y + 1
                if (0 <= next_y < GRID_SIZE and 
                    not room.obstacles[next_y][self.x]):
                    self.y = next_y
                    self.visited.add((self.x, self.y))
                    # Switch sweep direction
                    self.sweep_direction = 2 if self.sweep_direction == 0 else 0
                    self.direction = 1  # down
                    moved = True
                else:
                    # Can't move down, switch to explore mode
                    self.mode = "explore"
        
        # Explore mode: find unvisited areas
        if self.mode == "explore" or not moved:
            # Find path to nearest unvisited cell
            path = self.find_path_to_unvisited(room)
            
            if path:
                self.target_path = path
                next_pos = self.target_path.pop(0)
                self.x, self.y = next_pos
                self.visited.add((self.x, self.y))
                moved = True
                self.mode = "sweep"  # Return to sweep mode
            else:
                # Try random exploration if stuck
                for dx, dy, direction in [(1, 0, 0), (0, 1, 1), (-1, 0, 2), (0, -1, 3)]:
                    next_x = self.x + dx
                    next_y = self.y + dy
                    
                    if (0 <= next_x < GRID_SIZE and 0 <= next_y < GRID_SIZE and 
                        not room.obstacles[next_y][next_x]):
                        self.x = next_x
                        self.y = next_y
                        self.visited.add((self.x, self.y))
                        self.direction = direction
                        moved = True
                        break
        
        if moved:
            self.battery -= 0.04
            self.path.append((self.x, self.y))
        
        return moved
    
    def clean(self, room):
        """Clean dirt at current position"""
        if room.dirt[self.y][self.x]:
            room.dirt[self.y][self.x] = False
            self.dirt_collected += 1
            self.battery -= 0.02
            return True
        return False
    
    def draw(self, screen):
        """Draw the vacuum cleaner"""
        center_x = self.x * CELL_SIZE + CELL_SIZE // 2
        center_y = self.y * CELL_SIZE + CELL_SIZE // 2
        
        # Draw vacuum body (circle)
        pygame.draw.circle(screen, BLUE, (center_x, center_y), CELL_SIZE // 2 - 2)
        
        # Draw direction indicator
        angle = -self.direction * 90 * math.pi / 180
        indicator_x = center_x + math.cos(angle) * (CELL_SIZE // 3)
        indicator_y = center_y + math.sin(angle) * (CELL_SIZE // 3)
        pygame.draw.circle(screen, WHITE, (int(indicator_x), int(indicator_y)), 5)
        
        # Draw battery indicator
        battery_color = GREEN if self.battery > 50 else (YELLOW if self.battery > 20 else RED)
        pygame.draw.arc(screen, battery_color, 
                       (self.x * CELL_SIZE + 2, self.y * CELL_SIZE + 2, 
                        CELL_SIZE - 4, CELL_SIZE - 4),
                       0, 2 * math.pi * (self.battery / 100), 3)

class Room:
    def __init__(self):
        self.obstacles = [[False for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        self.dirt = [[False for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        self.cleaned = [[False for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        
        # Add some random obstacles
        for _ in range(15):
            x = random.randint(0, GRID_SIZE - 1)
            y = random.randint(0, GRID_SIZE - 1)
            if not (x == 0 and y == 0):  # Don't place obstacle at start
                self.obstacles[y][x] = True
        
        # Add random dirt
        for _ in range(80):
            x = random.randint(0, GRID_SIZE - 1)
            y = random.randint(0, GRID_SIZE - 1)
            if not self.obstacles[y][x]:
                self.dirt[y][x] = True
    
    def draw(self, screen):
        """Draw the room grid"""
        for y in range(GRID_SIZE):
            for x in range(GRID_SIZE):
                rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                
                # Draw cell background
                if self.obstacles[y][x]:
                    pygame.draw.rect(screen, DARK_GRAY, rect)
                elif self.cleaned[y][x]:
                    pygame.draw.rect(screen, WHITE, rect)
                else:
                    pygame.draw.rect(screen, GRAY, rect)
                
                # Draw dirt
                if self.dirt[y][x]:
                    pygame.draw.circle(screen, DIRT_COLOR, 
                                     (x * CELL_SIZE + CELL_SIZE // 2, 
                                      y * CELL_SIZE + CELL_SIZE // 2), 
                                     CELL_SIZE // 4)
                
                # Draw grid lines
                pygame.draw.rect(screen, BLACK, rect, 1)

def draw_ui(screen, vacuum, total_dirt, total_accessible, font):
    """Draw UI information"""
    ui_y = WINDOW_HEIGHT - 80
    pygame.draw.rect(screen, BLACK, (0, ui_y, WINDOW_WIDTH, 80))
    
    # Battery
    battery_text = font.render(f"Battery: {int(vacuum.battery)}%", True, WHITE)
    screen.blit(battery_text, (20, ui_y + 10))
    
    # Dirt collected
    dirt_text = font.render(f"Dirt Collected: {vacuum.dirt_collected}/{total_dirt}", True, WHITE)
    screen.blit(dirt_text, (20, ui_y + 40))
    
    # Coverage based on visited cells
    coverage = (len(vacuum.visited) / total_accessible * 100) if total_accessible > 0 else 0
    coverage_text = font.render(f"Coverage: {int(coverage)}%", True, WHITE)
    screen.blit(coverage_text, (300, ui_y + 10))
    
    # Cells visited
    cells_text = font.render(f"Cells: {len(vacuum.visited)}/{total_accessible}", True, WHITE)
    screen.blit(cells_text, (300, ui_y + 40))
    
    # Instructions
    instructions = font.render("SPACE: Pause/Resume | R: Reset | ESC: Quit", True, WHITE)
    screen.blit(instructions, (500, ui_y + 25))


def main():
    # Setup
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Smart Vacuum Cleaner Simulator")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 24)
    
    # Create room and vacuum
    room = Room()
    vacuum = VacuumCleaner(0, 0)
    
    # Count total dirt
    total_dirt = sum(sum(row) for row in room.dirt)
    
    # Count total accessible cells (non-obstacle cells)
    total_accessible = sum(1 for y in range(GRID_SIZE) for x in range(GRID_SIZE) if not room.obstacles[y][x])
    
    # Game state
    running = True
    paused = False
    auto_mode = True
    
    while running:
        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_SPACE:
                    paused = not paused
                elif event.key == pygame.K_r:
                    # Reset
                    room = Room()
                    vacuum = VacuumCleaner(0, 0)
                    total_dirt = sum(sum(row) for row in room.dirt)
                    total_accessible = sum(1 for y in range(GRID_SIZE) for x in range(GRID_SIZE) if not room.obstacles[y][x])
                elif event.key == pygame.K_UP:
                    auto_mode = False
                    vacuum.direction = 3
                    vacuum.move(room)
                elif event.key == pygame.K_DOWN:
                    auto_mode = False
                    vacuum.direction = 1
                    vacuum.move(room)
                elif event.key == pygame.K_LEFT:
                    auto_mode = False
                    vacuum.direction = 2
                    vacuum.move(room)
                elif event.key == pygame.K_RIGHT:
                    auto_mode = False
                    vacuum.direction = 0
                    vacuum.move(room)
                elif event.key == pygame.K_a:
                    auto_mode = True
        
        # Update
        if not paused and vacuum.battery > 0:
            # Clean current position
            if vacuum.clean(room):
                room.cleaned[vacuum.y][vacuum.x] = True
            
            # Auto movement
            if auto_mode:
                vacuum.move(room)
                room.cleaned[vacuum.y][vacuum.x] = True
        
        # Draw
        screen.fill(WHITE)
        room.draw(screen)
        vacuum.draw(screen)
        draw_ui(screen, vacuum, total_dirt, total_accessible, font)
        
        # Check if finished
        if vacuum.dirt_collected == total_dirt:
            finish_text = font.render("CLEANING COMPLETE!", True, GREEN)
            text_rect = finish_text.get_rect(center=(WINDOW_WIDTH // 2, 30))
            pygame.draw.rect(screen, BLACK, text_rect.inflate(20, 10))
            screen.blit(finish_text, text_rect)
        
        if vacuum.battery <= 0:
            battery_text = font.render("BATTERY DEPLETED!", True, RED)
            text_rect = battery_text.get_rect(center=(WINDOW_WIDTH // 2, 30))
            pygame.draw.rect(screen, BLACK, text_rect.inflate(20, 10))
            screen.blit(battery_text, text_rect)
        
        pygame.display.flip()
        clock.tick(10)  # 10 FPS for slower, visible movement
    
    pygame.quit()

if __name__ == "__main__":
    main()
