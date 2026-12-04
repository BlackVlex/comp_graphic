from settings import CellState, COST_NORMAL, COST_WEIGHTED

DIRECTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1)]


class Grid:
    def __init__(self, rows, cols):
        self.rows = rows
        self.cols = cols
        self.cells = [[CellState.EMPTY for _ in range(cols)] for _ in range(rows)]
        self.start = (1, 1)
        self.goal = (rows - 2, cols - 2)
        self.cells[self.start[0]][self.start[1]] = CellState.START
        self.cells[self.goal[0]][self.goal[1]] = CellState.GOAL

    def in_bounds(self, node):
        r, c = node
        return 0 <= r < self.rows and 0 <= c < self.cols

    def get_neighbors(self, node):
        r, c = node
        result = []
        for dr, dc in DIRECTIONS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < self.rows and 0 <= nc < self.cols:
                if self.cells[nr][nc] != CellState.WALL:
                    result.append((nr, nc))
        return result

    def movement_cost(self, node):
        r, c = node
        if self.cells[r][c] == CellState.WEIGHTED:
            return COST_WEIGHTED
        return COST_NORMAL

    def set_start(self, node):
        r, c = self.start
        if self.cells[r][c] == CellState.START:
            self.cells[r][c] = CellState.EMPTY
        self.start = node
        self.cells[node[0]][node[1]] = CellState.START

    def set_goal(self, node):
        r, c = self.goal
        if self.cells[r][c] == CellState.GOAL:
            self.cells[r][c] = CellState.EMPTY
        self.goal = node
        self.cells[node[0]][node[1]] = CellState.GOAL

    def toggle_wall(self, node):
        r, c = node
        if self.cells[r][c] == CellState.WALL:
            self.cells[r][c] = CellState.EMPTY
        elif self.cells[r][c] == CellState.EMPTY:
            self.cells[r][c] = CellState.WALL
        elif self.cells[r][c] == CellState.WEIGHTED:
            self.cells[r][c] = CellState.WALL

    def clear_search(self):
        for r in range(self.rows):
            for c in range(self.cols):
                if self.cells[r][c] in (CellState.OPEN, CellState.CLOSED, CellState.PATH):
                    self.cells[r][c] = CellState.EMPTY

    def clear_map(self):
        self.cells = [[CellState.EMPTY for _ in range(self.cols)] for _ in range(self.rows)]
        self.start = (1, 1)
        self.goal = (self.rows - 2, self.cols - 2)
        self.cells[self.start[0]][self.start[1]] = CellState.START
        self.cells[self.goal[0]][self.goal[1]] = CellState.GOAL