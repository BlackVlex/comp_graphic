import pygame
from settings import *


class Visualizer:
    def __init__(self, screen):
        self.screen = screen
        self.font = pygame.font.SysFont("consolas", 18)
        self.title_font = pygame.font.SysFont("consolas", 24, bold=True)

    def draw_grid(self, grid):
        for r in range(grid.rows):
            for c in range(grid.cols):
                rect = pygame.Rect(c * CELL_SIZE, r * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                state = grid.cells[r][c]

                if state == CellState.PATH:
                    color = COLOR_PATH
                elif state == CellState.START:
                    color = COLOR_START
                elif state == CellState.GOAL:
                    color = COLOR_GOAL
                elif state == CellState.WALL:
                    color = COLOR_WALL
                elif state == CellState.OPEN:
                    color = COLOR_OPEN
                elif state == CellState.CLOSED:
                    color = COLOR_CLOSED
                elif state == CellState.WEIGHTED:
                    color = COLOR_WEIGHTED
                else:
                    color = COLOR_EMPTY

                pygame.draw.rect(self.screen, color, rect)
                pygame.draw.rect(self.screen, COLOR_GRID_LINE, rect, 1)

    def draw_ui(self, stats, algo_name, is_running):
        panel_rect = pygame.Rect(GRID_COLS * CELL_SIZE, 0, UI_PANEL_WIDTH, WINDOW_HEIGHT)
        pygame.draw.rect(self.screen, COLOR_UI_BG, panel_rect)

        panel_x = GRID_COLS * CELL_SIZE + 20
        y = 30

        title = self.title_font.render(f"Algorithm: {algo_name}", True, COLOR_HIGHLIGHT)
        self.screen.blit(title, (panel_x, y))
        y += 50

        status_text = stats.get("status", "Idle")
        if is_running:
            status_text = "Searching..."
        if stats.get("found") is True:
            status_text = "Path found!"
        if stats.get("found") is False:
            status_text = "Path not found!"

        lines = [
            f"Status: {status_text}",
            f"Visited nodes: {stats.get('visited', 0)}",
            f"Path length: {stats.get('path_len', '-')}",
            f"Path cost: {stats.get('cost', '-')}",
            f"Steps: {stats.get('steps', 0)}",
            f"Frontier size: {stats.get('frontier', 0)}",
            f"Speed: {stats.get('speed', 0):.0f} steps/s",
        ]

        for line in lines:
            surf = self.font.render(line, True, COLOR_TEXT)
            self.screen.blit(surf, (panel_x, y))
            y += 25

        y += 30
        legend = [
            (COLOR_START, "Start (hold S + LMB)"),
            (COLOR_GOAL, "Goal (hold G + LMB)"),
            (COLOR_WALL, "Wall (LMB / RMB)"),
            (COLOR_WEIGHTED, "Weighted (hold W + LMB)"),
            (COLOR_OPEN, "Open (Frontier)"),
            (COLOR_CLOSED, "Closed (Visited)"),
            (COLOR_PATH, "Final Path"),
        ]
        for color, text in legend:
            pygame.draw.rect(self.screen, color, (panel_x, y, 20, 20))
            surf = self.font.render(text, True, COLOR_TEXT)
            self.screen.blit(surf, (panel_x + 30, y))
            y += 25

        y += 30
        controls = [
            "Controls:",
            "SPACE: Start/Pause",
            "N: Next Step",
            "R: Reset Search",
            "C: Clear Map",
            "1/2/3: BFS/Dijkstra/A*",
            "UP/DOWN: Speed",
            "Esc: Exit",
        ]
        for text in controls:
            color = COLOR_HIGHLIGHT if "Controls" in text else COLOR_TEXT
            surf = self.font.render(text, True, color)
            self.screen.blit(surf, (panel_x, y))
            y += 22