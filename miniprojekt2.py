import pygame
import random
import heapq


# --- Indstillinger ---

# --- Farver ---
GREEN_GRASS_COLOR = (120, 200, 90)     # grøn
BLACK_WALL_COLOR = (40, 40, 40)        # næsten sort
BLUE_WATER_COLOR = (80, 150, 220)     # blå
GREY_MOUNTAIN_COLOR = (140, 140, 140) # grå
RED_START_COLOR = (220, 40, 40)      # rød
PURPLE_GOAL_COLOR = (200, 50, 200)      # lilla/magenta
RED_PATH_COLOR = (220, 40, 40)       # rød
BLACK_TEXT_COLOR = (0, 0, 0)        # sort
WHITE_TEXT_COLOR = (255, 255, 255)    # hvid

# --- Størrelser ---
TILE_SIZE = 20
GRID_SIZE = 20
PATH_WIDTH = 3
TEXT_MARGIN = 10

# --- Terræntyper ---
GRASS = 0
WALL = 1
WATER = 2
MOUNTAIN = 3

# --- Terræntyper KOST ---
GRASS_COST = 1
WATER_COST = 5
MOUNTAIN_COST = 10


# --- Kortet ---
def random_tile():
    number = random.random()
    if number < 0.10:
        tile = WALL
    elif number < 0.25:
        tile = WATER
    elif number < 0.35:
        tile = MOUNTAIN
    else:
        tile = GRASS
    return tile

def random_row():
    row = []
    for i in range(GRID_SIZE):
        row.append(random_tile())
    return row

def random_grid():
    grid = []
    for i in range(GRID_SIZE):
        grid.append(random_row())
    return grid

# --- Vejfinding ---

class Queue:
    def __init__(self):
        self.elements = []

    def put(self, item):
        self.elements.append(item)

    def get(self):
        return self.elements.pop(0)

    def empty(self):
        if len(self.elements) == 0:
            return True
        else:
            return False

class PriorityQueue(Queue):

    def put(self, item, priority):
        heapq.heappush(self.elements, (priority, item))

    def get(self):
        pair = heapq.heappop(self.elements)
        return pair[1]


def get_neighbors(grid, position):
    row, col = position
    candidates = [(row - 1, col), (row + 1, col), (row, col - 1), (row, col + 1)]
    neighbors = []
    for candidate in candidates:
        if in_bounds(candidate) and is_walkable(grid, candidate):
            neighbors.append(candidate)
    return neighbors

def in_bounds(position):
    row, col = position
    return row >= 0 and row < GRID_SIZE and col >= 0 and col < GRID_SIZE

def is_walkable(grid, position):
    row, col = position
    if grid[row][col] != WALL:
        return True
    else:
        return False

def get_cost(grid, position):
    row, col = position
    if grid[row][col] == GRASS:
        return GRASS_COST
    elif grid[row][col] == WATER:
        return WATER_COST
    elif grid[row][col] == MOUNTAIN:
        return MOUNTAIN_COST

def heuristic(a, b):
    a_row, a_col = a
    b_row, b_col = b
    return abs(a_row - b_row) + abs(a_col - b_col)

def a_star(grid, start, goal):
    frontier = PriorityQueue()
    frontier.put(start, 0)
    came_from = {}
    cost_so_far = {}
    came_from[start] = None
    cost_so_far[start] = 0
    while not frontier.empty():
        current = frontier.get()
        if current == goal:
            break
        for next_tile in get_neighbors(grid, current):
            new_cost = cost_so_far[current] + get_cost(grid, next_tile)
            if next_tile not in cost_so_far or new_cost < cost_so_far[next_tile]:
                cost_so_far[next_tile] = new_cost
                priority = new_cost + heuristic(goal, next_tile)
                frontier.put(next_tile, priority)
                came_from[next_tile] = current
    return came_from, cost_so_far

def reconstruct_path(came_from, start, goal):
    current = goal
    path = []
    while current != start:
        path.append(current)
        current = came_from[current]
    path.append(start)
    path.reverse()
    return path

def find_path(grid, start, goal):
    came_from, cost_so_far = a_star(grid, start, goal)
    if goal in came_from:
        path = reconstruct_path(came_from, start, goal)
        return path, cost_so_far[goal]
    else:
        return [], None

# --- Tegning ---

def draw_grid(screen, grid):
    for col in range(GRID_SIZE):
        for row in range(GRID_SIZE):
            x = col * TILE_SIZE
            y = row * TILE_SIZE
            if grid[row][col] == WALL:
                color = BLACK_WALL_COLOR
            elif grid[row][col] == WATER:
                color = BLUE_WATER_COLOR
            elif grid[row][col] == MOUNTAIN:
                color = GREY_MOUNTAIN_COLOR
            else:
                color = GREEN_GRASS_COLOR
            pygame.draw.rect(screen, color, (x, y, TILE_SIZE, TILE_SIZE))

def draw_tile(screen, position, color):
    row, col = position
    x = col * TILE_SIZE 
    y = row * TILE_SIZE 
    pygame.draw.rect(screen, color, (x, y, TILE_SIZE, TILE_SIZE))

def tile_center(position):
    row, col = position
    x = col * TILE_SIZE + TILE_SIZE // 2
    y = row * TILE_SIZE + TILE_SIZE // 2
    return (x,y)

def pixel_to_tile(pixel):
    x, y = pixel
    row = y // TILE_SIZE
    col =  x // TILE_SIZE
    return (row, col)

# funktion der tegner stien

def draw_path(screen, path):
    points = []
    if len(path) < 2:
        return
    for path_tile in path:
        points.append(tile_center(path_tile))
    pygame.draw.lines(screen, RED_PATH_COLOR, False, points, PATH_WIDTH)

def draw_cost_on_screen(screen, font, cost):
    if cost is None:
        message = "No path"
    else:
        message = f"Cost: {cost}"
    text = font.render(message, True, BLACK_TEXT_COLOR)
    x = screen.get_width() - text.get_width() - TEXT_MARGIN
    y = TEXT_MARGIN
    screen.blit(text, (x, y))

# cost on screen


# --- main ---
# din boilerplate: lav kort, find sti, tegn i loopet




def main():

    start = (0, 0)
    goal = (GRID_SIZE-1, GRID_SIZE-1)


    pygame.init()
    screen_size = (GRID_SIZE*TILE_SIZE, GRID_SIZE*TILE_SIZE)
    screen = pygame.display.set_mode(screen_size)
    font = pygame.font.SysFont(None, 28, bold = True)



    grid = random_grid()
    start_row, start_col = start
    grid[start_row][start_col] = GRASS

    goal_row, goal_col = goal
    grid[goal_row][goal_col] = GRASS
    for row in grid:
        print(row)

    path, total_cost = find_path(grid, start, goal)

    dragging = False

    while True:
        screen.fill((255,255,255))

        draw_grid(screen,grid)
        draw_path(screen, path)
        draw_tile(screen, start, RED_START_COLOR)
        draw_tile(screen, goal, PURPLE_GOAL_COLOR)
        draw_cost_on_screen(screen, font, total_cost)


        pygame.display.flip()

        for event in pygame.event.get():
            if (event.type == pygame.QUIT or
            event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                pygame.quit()
                exit()

            if (event.type == pygame.MOUSEBUTTONDOWN and pixel_to_tile(event.pos) == goal):
                dragging = True
            if (event.type == pygame.MOUSEBUTTONUP):
                dragging = False
            if (event.type == pygame.MOUSEMOTION and dragging):
                goal = pixel_to_tile(event.pos)
                path, total_cost = find_path(grid, start, goal)

            


if __name__ == "__main__":
    main()