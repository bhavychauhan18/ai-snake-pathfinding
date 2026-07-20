import pygame
from random import randint
from numpy import sqrt

# --- Initialization ---
pygame.init()

# --- Constants ---
# Colors
WHITE = (255, 255, 255)
BLUE = (30, 144, 255)
RED = (220, 20, 60)
GREEN = (50, 205, 50)
YELLOW = (255, 215, 0)
GRAY = (40, 40, 40)
DARK_GRAY = (50, 50, 50)
LIGHT_GRAY = (60, 60, 60)
WALL_COLOR = (25, 25, 35) # UPDATED: Darker color for walls
TRANSPARENT_BLACK = (0, 0, 0, 180)

# Grid settings
cols = 25
rows = 25
width = 600
height = 600
wr = width / cols
hr = height / rows

# --- Screen & Clock ---
screen = pygame.display.set_mode([width, height])
pygame.display.set_caption("Snake Game - Manual & AI with Accuracy")
clock = pygame.time.Clock()

# --- Fonts ---
font_big = pygame.font.SysFont("Arial", 40, bold=True)
font_small = pygame.font.SysFont("Arial", 24, bold=True)
font_menu = pygame.font.SysFont("Arial", 30, bold=True)
font_pause = pygame.font.SysFont("Arial", 50, bold=True)

# --- Classes ---
class Spot:
    def __init__(self, x, y):
        self.x, self.y = x, y
        self.f, self.g, self.h = 0, 0, 0
        self.neighbors, self.camefrom = [], None
        self.is_wall = False

    def show(self, color, head=False):
        if self.is_wall:
            pygame.draw.rect(screen, WALL_COLOR, pygame.Rect(self.x * hr, self.y * wr, hr, wr))
        else:
            rect = pygame.Rect(self.x * hr + 2, self.y * wr + 2, hr - 4, wr - 4)
            if head: pygame.draw.ellipse(screen, color, rect)
            else: pygame.draw.rect(screen, color, rect, border_radius=6)

    def add_neighbors(self, grid):
        if self.x > 0: self.neighbors.append(grid[self.x - 1][self.y])
        if self.y > 0: self.neighbors.append(grid[self.x][self.y - 1])
        if self.x < rows - 1: self.neighbors.append(grid[self.x + 1][self.y])
        if self.y < cols - 1: self.neighbors.append(grid[self.x][self.y + 1])

# --- Grid and Wall Setup ---
grid = [[Spot(i, j) for j in range(cols)] for i in range(rows)]
for r in grid:
    for spot in r:
        spot.add_neighbors(grid)

def create_walls():
    for r in grid:
        for spot in r:
            spot.is_wall = False
    wall_coords = [
        (4, 4), (4, 5), (5, 4), (5, 5), (4, cols-5), (4, cols-6), (5, cols-5), (5, cols-6),
        (rows-5, 4), (rows-5, 5), (rows-6, 4), (rows-6, 5), (rows-5, cols-5), (rows-5, cols-6),
        (rows-6, cols-5), (rows-6, cols-6), (12, 8), (12, 9), (12, 10), (12, 11), (12, 12),
        (12, 13), (12, 14), (12, 15), (12, 16)
    ]
    for x, y in wall_coords:
        if 0 <= x < rows and 0 <= y < cols:
            grid[x][y].is_wall = True

# --- Functions ---
def getpath(food, snake):
    for r in grid:
        for spot in r: spot.camefrom, spot.f, spot.g, spot.h = None, 0, 0, 0
    start_node = snake[-1]
    openset, closedset = [start_node], []
    while openset:
        current = min(openset, key=lambda x: x.f)
        if current == food:
            path = []; temp = current
            while temp: path.append(temp); temp = temp.camefrom
            return path[::-1]
        openset.remove(current); closedset.append(current)
        for neighbor in current.neighbors:
            if neighbor in closedset or neighbor in snake[:-1] or neighbor.is_wall:
                continue
            tempg = current.g + 1; new_path = False
            if neighbor in openset:
                if tempg < neighbor.g: neighbor.g = tempg; new_path = True
            else: neighbor.g = tempg; new_path = True; openset.append(neighbor)
            if new_path:
                neighbor.h = sqrt((neighbor.x-food.x)**2 + (neighbor.y-food.y)**2)
                neighbor.f = neighbor.g + neighbor.h; neighbor.camefrom = current
    return []

def get_dir_from_path(path):
    dir_array = []
    if len(path) < 2: return []
    for i in range(len(path) - 1):
        c, p = path[i+1], path[i]
        if c.y < p.y: dir_array.append(2)
        elif c.y > p.y: dir_array.append(0)
        elif c.x < p.x: dir_array.append(3)
        elif c.x > p.x: dir_array.append(1)
    return dir_array

def spawn_food(snake):
    while True:
        f = grid[randint(0, rows-1)][randint(0, cols-1)]
        if f not in snake and not f.is_wall:
            return f

def draw_background():
    screen.fill(GRAY)
    for i in range(rows):
        for j in range(cols):
            rect = pygame.Rect(i*hr, j*wr, hr, wr)
            pygame.draw.rect(screen, DARK_GRAY if (i+j)%2==0 else LIGHT_GRAY, rect)

def start_screen():
    menu_state = "select_player_mode"
    mode = "manual"
    with_walls = False # False for Classic (no walls), True for Arcade (with walls)
    while True:
        draw_background()
        title = font_big.render("Snake Game", True, GREEN)
        screen.blit(title, title.get_rect(center=(width/2, height/4)))
        indicator = font_menu.render(">", True, GREEN)
        instruction = font_small.render("Use UP/DOWN Arrows & Press ENTER", True, WHITE)
        screen.blit(instruction, instruction.get_rect(center=(width/2, height-50)))

        if menu_state == "select_player_mode":
            header = font_menu.render("Choose Player Type", True, WHITE)
            screen.blit(header, header.get_rect(center=(width/2, height/2-50)))
            manual_text = font_menu.render("Play Manually", True, WHITE)
            ai_text = font_menu.render("Play with AI", True, WHITE)
            manual_rect = manual_text.get_rect(center=(width/2, height/2+20))
            ai_rect = ai_text.get_rect(center=(width/2, height/2+70))
            screen.blit(indicator, indicator.get_rect(midright=(manual_rect.midleft if mode == "manual" else ai_rect.midleft)))
            screen.blit(manual_text, manual_rect); screen.blit(ai_text, ai_rect)
        elif menu_state == "select_style_mode":
            header = font_menu.render("Choose Game Style", True, WHITE)
            screen.blit(header, header.get_rect(center=(width/2, height/2-50)))
            classic_text = font_menu.render("Classic (No Walls)", True, YELLOW)
            arcade_text = font_menu.render("Arcade (With Walls)", True, RED)
            classic_rect = classic_text.get_rect(center=(width/2, height/2+20))
            arcade_rect = arcade_text.get_rect(center=(width/2, height/2+70))
            screen.blit(indicator, indicator.get_rect(midright=(arcade_rect.midleft if with_walls else classic_rect.midleft)))
            screen.blit(classic_text, classic_rect); screen.blit(arcade_text, arcade_rect)
        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT: return None, None
            if event.type == pygame.KEYDOWN:
                if menu_state == "select_player_mode":
                    if event.key in [pygame.K_UP, pygame.K_DOWN]: mode = "auto" if mode == "manual" else "manual"
                    if event.key == pygame.K_RETURN: menu_state = "select_style_mode"
                elif menu_state == "select_style_mode":
                    if event.key in [pygame.K_UP, pygame.K_DOWN]: with_walls = not with_walls
                    if event.key == pygame.K_RETURN: return mode, with_walls

def pause_screen():
    overlay = pygame.Surface((width, height), pygame.SRCALPHA); overlay.fill(TRANSPARENT_BLACK); screen.blit(overlay, (0, 0))
    paused_text = font_pause.render("PAUSED", True, WHITE); resume_text = font_small.render("Press ENTER to Resume", True, GREEN); quit_text = font_small.render("Press Q to Quit to Menu", True, YELLOW)
    screen.blit(paused_text, paused_text.get_rect(center=(width/2, height/2 - 50))); screen.blit(resume_text, resume_text.get_rect(center=(width/2, height/2 + 20))); screen.blit(quit_text, quit_text.get_rect(center=(width/2, height/2 + 60)))
    pygame.display.flip()
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN: return "resume"
                if event.key == pygame.K_q: return "quit"

def game_over_screen(score, accuracy=None):
    while True:
        draw_background(); over_text = font_big.render("GAME OVER", True, RED); score_text = font_small.render(f"Final Score: {score}", True, WHITE)
        retry = font_small.render("Press ENTER to Restart", True, GREEN); quit_text = font_small.render("Press Q to Quit", True, YELLOW)
        screen.blit(over_text, over_text.get_rect(center=(width/2, height/3))); screen.blit(score_text, score_text.get_rect(center=(width/2, height/2)))
        offset = 40
        if accuracy is not None:
            acc_text = font_small.render(f"Accuracy: {accuracy:.1f}%", True, WHITE)
            screen.blit(acc_text, acc_text.get_rect(center=(width/2, height/2 + offset))); offset += 40
        screen.blit(retry, retry.get_rect(center=(width/2, height/2 + offset))); screen.blit(quit_text, quit_text.get_rect(center=(width/2, height/2 + offset + 40)))
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT: return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN: return True
                if event.key == pygame.K_q: return False

def main():
    while True:
        res = start_screen()
        if res is None: break
        mode, with_walls = res
        if with_walls: create_walls()
        else: # Clear any walls from a previous game
            for r in grid:
                for spot in r: spot.is_wall = False

        snake = [grid[rows//2][cols//2]]; food = spawn_food(snake); score, speed, direction = 0, 7, 1
        manual_steps, optimal_steps = 0, 0
        path = getpath(food, snake); dir_array = get_dir_from_path(path) if mode == "auto" else []
        if mode == "manual" and path: optimal_steps = len(path) - 1

        running = True
        while running:
            clock.tick(speed)
            draw_background()

            if mode == "auto":
                if not dir_array:
                    path = getpath(food, snake)
                    if not path: running = False; break
                    dir_array = get_dir_from_path(path)
                if dir_array: direction = dir_array.pop(0)

            for event in pygame.event.get():
                if event.type == pygame.QUIT: pygame.quit(); return
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE: pygame.quit(); return
                    if event.key == pygame.K_p:
                        if pause_screen() == "quit": running = False
                    if mode == "manual":
                        if event.key in [pygame.K_DOWN, pygame.K_s] and direction != 2: direction = 0
                        elif event.key in [pygame.K_RIGHT, pygame.K_d] and direction != 3: direction = 1
                        elif event.key in [pygame.K_UP, pygame.K_w] and direction != 0: direction = 2
                        elif event.key in [pygame.K_LEFT, pygame.K_a] and direction != 1: direction = 3
            if not running: continue

            nx, ny = snake[-1].x, snake[-1].y
            if direction == 0: ny += 1
            elif direction == 1: nx += 1
            elif direction == 2: ny -= 1
            elif direction == 3: nx -= 1
            
            if with_walls: # Arcade Mode: Walls kill
                if not (0 <= nx < rows and 0 <= ny < cols): running = False; continue
            else: # Classic Mode: Walls wrap
                nx, ny = nx % rows, ny % cols
            
            new_cell = grid[nx][ny]
            if new_cell.is_wall or new_cell in snake: running = False; continue
            
            snake.append(new_cell)
            if new_cell == food:
                score += 1; food = spawn_food(snake)
                if score % 5 == 0: speed += 1
                path = getpath(food, snake)
                if mode == "auto": dir_array = get_dir_from_path(path)
                elif mode == "manual" and path: optimal_steps += len(path) - 1
            else: snake.pop(0)
            if mode == "manual": manual_steps += 1
            
            for r in grid:
                for spot in r:
                    if spot.is_wall: spot.show(WALL_COLOR)
            for spot in snake: spot.show(BLUE)
            snake[-1].show(GREEN, head=True); food.show(RED)
            score_text = font_small.render(f"Score: {score} Speed: {speed}", True, WHITE)
            screen.blit(score_text, [10, 10])
            if mode == "manual" and optimal_steps > 0:
                accuracy = (optimal_steps/manual_steps)*100 if manual_steps>0 else 0
                acc_text = font_small.render(f"Accuracy: {accuracy:.1f}%", True, YELLOW)
                screen.blit(acc_text, [10, 40])
            pygame.display.flip()
        
        if 'new_cell' in locals() and (new_cell.is_wall or new_cell in snake[:-1]):
            accuracy_val = (optimal_steps/manual_steps)*100 if mode=="manual" and manual_steps>0 else None
            if not game_over_screen(score, accuracy_val): break

if __name__ == "__main__":
    main()
    pygame.quit()