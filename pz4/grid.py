from settings import CellState, COST_NORMAL, COST_WEIGHTED, GRID_ROWS, GRID_COLS

class Grid:
    def __init__(self):
        self.rows = GRID_ROWS
        self.cols = GRID_COLS
        self.cells = [[CellState.EMPTY for _ in range(self.cols)] for _ in range(self.rows)]
        self.start = (self.rows // 2, 5)
        self.goal = (self.rows // 2, self.cols - 6)
        self.cells[self.start[0]][self.start[1]] = CellState.START
        self.cells[self.goal[0]][self.goal[1]] = CellState.GOAL

    def in_bounds(self, node):
        r, c = node
        return 0 <= r < self.rows and 0 <= c < self.cols

    def passable(self, node):
        return self.cells[node[0]][node[1]] != CellState.WALL

    def get_neighbors(self, node):
        r, c = node
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        neighbors = []
        for dr, dc in directions:
            nxt = (r + dr, c + dc)
            if self.in_bounds(nxt) and self.passable(nxt):
                neighbors.append(nxt)
        return neighbors

    def get_cost(self, node):
        if self.cells[node[0]][node[1]] == CellState.WEIGHTED:
            return COST_WEIGHTED
        return COST_NORMAL

    def set_wall(self, node, value):
        if self.cells[node[0]][node[1]] in (CellState.START, CellState.GOAL):
            return
        self.cells[node[0]][node[1]] = CellState.WALL if value else CellState.EMPTY

    def set_weight(self, node, value):
        if self.cells[node[0]][node[1]] in (CellState.START, CellState.GOAL, CellState.WALL):
            return
        self.cells[node[0]][node[1]] = CellState.WEIGHTED if value else CellState.EMPTY

    def set_start(self, node):
        if self.cells[node[0]][node[1]] == CellState.WALL: return
        self.cells[self.start[0]][self.start[1]] = CellState.EMPTY
        self.start = node
        self.cells[node[0]][node[1]] = CellState.START

    def set_goal(self, node):
        if self.cells[node[0]][node[1]] == CellState.WALL: return
        self.cells[self.goal[0]][self.goal[1]] = CellState.EMPTY
        self.goal = node
        self.cells[node[0]][node[1]] = CellState.GOAL

    def reset_search(self):
        for r in range(self.rows):
            for c in range(self.cols):
                if self.cells[r][c] in (CellState.OPEN, CellState.CLOSED, CellState.PATH):
                    if (r, c) == self.start:
                        self.cells[r][c] = CellState.START
                    elif (r, c) == self.goal:
                        self.cells[r][c] = CellState.GOAL
                    else:
                        self.cells[r][c] = CellState.EMPTY

    def clear_map(self):
        self.cells = [[CellState.EMPTY for _ in range(self.cols)] for _ in range(self.rows)]
        self.set_start((self.rows // 2, 5))
        self.set_goal((self.rows // 2, self.cols - 6))

    def mark_open(self, node):
        if self.cells[node[0]][node[1]] == CellState.EMPTY:
            self.cells[node[0]][node[1]] = CellState.OPEN

    def mark_closed(self, node):
        if self.cells[node[0]][node[1]] == CellState.OPEN:
            self.cells[node[0]][node[1]] = CellState.CLOSED

    def mark_path(self, path):
        for node in path:
            if (node != self.start) and (node != self.goal):
                self.cells[node[0]][node[1]] = CellState.PATH