import sys
import pygame
from settings import *
from grid import Grid
from visualizer import Visualizer
import algorithms

class App:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Pathfinding Visualizer (BFS, Dijkstra, A*)")
        self.clock = pygame.time.Clock()
        
        self.grid = Grid()
        self.vis = Visualizer(self.screen)
        
        self.algo_index = 2 # 0: BFS, 1: Dijkstra, 2: A*
        self.algos = ["BFS", "Dijkstra", "A*"]
        
        self.search_gen = None
        self.is_running = False
        self.step_timer = 0.0
        self.step_interval = DEFAULT_STEP_INTERVAL
        
        self.stats = {"status": "Idle", "visited": 0, "path_len": 0, "cost": 0, "steps": 0}

    def get_mouse_node(self):
        x, y = pygame.mouse.get_pos()
        c = x // CELL_SIZE
        r = y // CELL_SIZE
        if 0 <= r < self.grid.rows and 0 <= c < self.grid.cols:
            return (r, c)
        return None

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
                
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                elif event.key == pygame.K_SPACE:
                    if self.search_gen is None:
                        self.start_search()
                    else:
                        self.is_running = not self.is_running
                elif event.key == pygame.K_n:
                    if self.search_gen:
                        self.do_step()
                elif event.key == pygame.K_r:
                    self.reset_search()
                elif event.key == pygame.K_c:
                    self.reset_search()
                    self.grid.clear_map()
                elif event.key == pygame.K_UP:
                    self.step_interval = max(MIN_STEP_INTERVAL, self.step_interval / 1.5)
                elif event.key == pygame.K_DOWN:
                    self.step_interval = min(MAX_STEP_INTERVAL, self.step_interval * 1.5)
                elif event.key == pygame.K_1: self.switch_algo(0)
                elif event.key == pygame.K_2: self.switch_algo(1)
                elif event.key == pygame.K_3: self.switch_algo(2)

            if event.type == pygame.MOUSEBUTTONDOWN:
                node = self.get_mouse_node()
                if node:
                    keys = pygame.key.get_pressed()
                    if event.button == 1: # ЛКМ
                        if keys[pygame.K_s]: self.grid.set_start(node)
                        elif keys[pygame.K_g]: self.grid.set_goal(node)
                        elif keys[pygame.K_w]: self.grid.set_weight(node, True)
                        else: self.grid.set_wall(node, True)
                        self.reset_search()
                    elif event.button == 3: # ПКМ
                        self.grid.set_wall(node, False)
                        self.grid.set_weight(node, False)
                        self.reset_search()

    def switch_algo(self, idx):
        self.algo_index = idx
        self.reset_search()

    def start_search(self):
        self.reset_search()
        self.is_running = True
        self.stats["status"] = "Searching..."
        
        if self.algo_index == 0:
            self.search_gen = algorithms.bfs_steps(self.grid, self.grid.start, self.grid.goal)
        elif self.algo_index == 1:
            self.search_gen = algorithms.dijkstra_steps(self.grid, self.grid.start, self.grid.goal)
        else:
            self.search_gen = algorithms.astar_steps(self.grid, self.grid.start, self.grid.goal)

    def reset_search(self):
        self.is_running = False
        self.search_gen = None
        self.grid.reset_search()
        self.stats = {"status": "Idle", "visited": 0, "path_len": 0, "cost": 0, "steps": 0}

    def do_step(self):
        if not self.search_gen: return
        try:
            result = next(self.search_gen)
            self.stats["steps"] += 1
            if "visited" in result: self.stats["visited"] += result["visited"]
            if "found" in result:
                self.stats["found"] = result["found"]
                if result["found"]:
                    self.stats["path_len"] = result["path_len"]
                    self.stats["cost"] = result["cost"]
                self.is_running = False
                self.search_gen = None
        except StopIteration:
            self.is_running = False
            self.search_gen = None

    def run(self):
        while True:
            dt = self.clock.tick(60) / 1000.0
            self.handle_events()
            
            if self.is_running and self.search_gen:
                self.step_timer += dt
                while self.step_timer >= self.step_interval:
                    self.step_timer -= self.step_interval
                    self.do_step()
                    if not self.is_running: break

            self.screen.fill(COLOR_BG)
            self.vis.draw_grid(self.grid)
            self.vis.draw_ui(self.stats, self.algos[self.algo_index], self.is_running)
            pygame.display.flip()

if __name__ == "__main__":
    app = App()
    app.run()