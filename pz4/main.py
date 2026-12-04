import pygame
from settings import *
from grid import Grid
from visualizer import Visualizer
from algorithms import bfs_steps, dijkstra_steps, a_star_steps


def reset_stats(stats):
    stats["visited"] = 0
    stats["path_len"] = "-"
    stats["cost"] = "-"
    stats["steps"] = 0
    stats["frontier"] = 0
    stats["status"] = "Idle"
    stats["found"] = None
    stats["speed"] = 0


def advance_step(search_gen, grid, stats):
    try:
        step = next(search_gen)
    except StopIteration:
        return False

    stats["steps"] += 1
    st = step["type"]

    if "frontier" in step:
        stats["frontier"] = step["frontier"]
    if "visited" in step:
        stats["visited"] = step["visited"]

    if st == "visit":
        node = step["node"]
        if node != grid.start and node != grid.goal:
            grid.cells[node[0]][node[1]] = CellState.CLOSED
    elif st == "open":
        node = step["node"]
        if node != grid.start and node != grid.goal:
            cur = grid.cells[node[0]][node[1]]
            if cur in (CellState.EMPTY, CellState.WEIGHTED):
                grid.cells[node[0]][node[1]] = CellState.OPEN
    elif st == "found":
        for node in step["path"]:
            if node != grid.start and node != grid.goal:
                grid.cells[node[0]][node[1]] = CellState.PATH
        stats["path_len"] = len(step["path"]) - 1
        stats["cost"] = step.get("cost", "-")
        stats["found"] = True
        stats["status"] = "Path found"
        return False
    elif st == "not_found":
        stats["found"] = False
        stats["status"] = "Path not found"
        return False

    return True


def main():
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Pathfinding Visualizer")
    clock = pygame.time.Clock()

    grid = Grid(GRID_ROWS, GRID_COLS)
    viz = Visualizer(screen)

    algo_names = {"bfs": "BFS", "dijkstra": "Dijkstra", "astar": "A*"}
    algo_funcs = {"bfs": bfs_steps, "dijkstra": dijkstra_steps, "astar": a_star_steps}
    current_algo = "bfs"

    search_gen = None
    searching = False
    search_finished = False
    step_interval = DEFAULT_STEP_INTERVAL
    step_timer = 0.0

    # Явное отслеживание клавиш-модификаторов
    mod_keys = {"s": False, "g": False, "w": False}

    stats = {}
    reset_stats(stats)

    def clear_search_and_stop():
        nonlocal search_gen, searching, search_finished, step_timer
        grid.clear_search()
        search_gen = None
        searching = False
        search_finished = False
        step_timer = 0.0
        reset_stats(stats)

    def start_new_search(run_auto):
        nonlocal search_gen, searching, search_finished, step_timer
        grid.clear_search()
        reset_stats(stats)
        search_gen = algo_funcs[current_algo](grid, grid.start, grid.goal)
        searching = run_auto
        search_finished = False
        step_timer = 0.0

    running = True
    while running:
        dt = clock.tick(60) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_s:
                    mod_keys["s"] = True
                elif event.key == pygame.K_g:
                    mod_keys["g"] = True
                elif event.key == pygame.K_w:
                    mod_keys["w"] = True
                elif event.key == pygame.K_SPACE:
                    if search_gen is None or search_finished:
                        start_new_search(True)
                    else:
                        searching = not searching
                elif event.key == pygame.K_n:
                    if search_gen is None or search_finished:
                        start_new_search(False)
                    searching = False
                    if not advance_step(search_gen, grid, stats):
                        search_finished = True
                        searching = False
                elif event.key == pygame.K_r:
                    clear_search_and_stop()
                elif event.key == pygame.K_c:
                    grid.clear_map()
                    clear_search_and_stop()
                elif event.key == pygame.K_1:
                    current_algo = "bfs"
                    clear_search_and_stop()
                elif event.key == pygame.K_2:
                    current_algo = "dijkstra"
                    clear_search_and_stop()
                elif event.key == pygame.K_3:
                    current_algo = "astar"
                    clear_search_and_stop()
                elif event.key == pygame.K_UP:
                    step_interval = max(MIN_STEP_INTERVAL, step_interval - 0.01)
                elif event.key == pygame.K_DOWN:
                    step_interval = min(MAX_STEP_INTERVAL, step_interval + 0.01)

            elif event.type == pygame.KEYUP:
                if event.key == pygame.K_s:
                    mod_keys["s"] = False
                elif event.key == pygame.K_g:
                    mod_keys["g"] = False
                elif event.key == pygame.K_w:
                    mod_keys["w"] = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                x, y = event.pos
                if x >= GRID_COLS * CELL_SIZE or y >= GRID_ROWS * CELL_SIZE:
                    continue
                col = x // CELL_SIZE
                row = y // CELL_SIZE
                if not (0 <= row < grid.rows and 0 <= col < grid.cols):
                    continue
                node = (row, col)
                changed = False

                if mod_keys["s"]:
                    if node != grid.goal and grid.cells[row][col] != CellState.WALL:
                        grid.set_start(node)
                        changed = True
                elif mod_keys["g"]:
                    if node != grid.start and grid.cells[row][col] != CellState.WALL:
                        grid.set_goal(node)
                        changed = True
                elif mod_keys["w"]:
                    if node != grid.start and node != grid.goal:
                        if grid.cells[row][col] == CellState.EMPTY:
                            grid.cells[row][col] = CellState.WEIGHTED
                            changed = True
                elif event.button == 1:
                    if node != grid.start and node != grid.goal:
                        grid.toggle_wall(node)
                        changed = True
                elif event.button == 3:
                    if (node != grid.start and node != grid.goal
                            and grid.cells[row][col] == CellState.WALL):
                        grid.cells[row][col] = CellState.EMPTY
                        changed = True

                if changed:
                    clear_search_and_stop()

        if searching and search_gen is not None:
            step_timer += dt
            while step_timer >= step_interval:
                step_timer -= step_interval
                if not advance_step(search_gen, grid, stats):
                    searching = False
                    search_finished = True
                    break

        stats["speed"] = 1.0 / step_interval if step_interval > 0 else 0

        screen.fill(COLOR_BG)
        viz.draw_grid(grid)
        viz.draw_ui(stats, algo_names[current_algo], searching)
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()