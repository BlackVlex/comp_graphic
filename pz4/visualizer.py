import pygame
from settings import *

class Visualizer:
    def __init__(self, screen):
        self.screen = screen
        self.font = pygame.font.SysFont("consolas", 18)
        self.title_font = pygame.font.SysFont("consolas", 24, bold=True)

    def draw_grid(self, grid):
        offset_x = 0
        offset_y = 0
        for r in range(grid.rows):
            for c in range(grid.cols):
                rect = pygame.Rect(offset_x + c * CELL_SIZE, offset_y + r * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                state = grid.cells[r][c]
                
                color = COLOR_EMPTY
                if state == CellState.WALL: color = COLOR_WALL
                elif state == CellState.START: color = COLOR_START
                elif state == CellState.GOAL: color = COLOR_GOAL
                elif state == CellState.OPEN: color = COLOR_OPEN
                elif state == CellState.CLOSED: color = COLOR_CLOSED
                elif state == CellState.PATH: color = COLOR_PATH
                elif state == CellState.WEIGHTED: color = COLOR_WEIGHTED
                
                pygame.draw.rect(self.screen, color, rect)
                pygame.draw.rect(self.screen, COLOR_GRID_LINE, rect, 1)

    def draw_ui(self, stats, algo_name, is_running):
        panel_x = GRID_COLS * CELL_SIZE + 20
        y = 30
        
        # Заголовок
        title = self.title_font.render(f"Algorithm: {algo_name}", True, COLOR_HIGHLIGHT)
        self.screen.blit(title, (panel_x, y))
        y += 50

        # Статистика
        status_text = "Searching..." if is_running else stats.get("status", "Idle")
        if stats.get("found") == False: status_text = "Path not found!"
        if stats.get("found") == True: status_text = "Path found!"
        
        lines = [
            f"Status: {status_text}",
            f"Visited nodes: {stats.get('visited', 0)}",
            f"Path length: {stats.get('path_len', '-')}",
            f"Path cost: {stats.get('cost', '-')}",
            f"Steps: {stats.get('steps', 0)}",
            f"Frontier size: {stats.get('frontier', '-')}"
        ]
        
        for line in lines:
            surf = self.font.render(line, True, COLOR_TEXT)
            self.screen.blit(surf, (panel_x, y))
            y += 25
            
        y += 30
        # Легенда
        legend = [
            (COLOR_START, "Start (S+LMB)"),
            (COLOR_GOAL, "Goal (G+LMB)"),
            (COLOR_WALL, "Wall (LMB/RMB)"),
            (COLOR_WEIGHTED, "Weighted (W+LMB)"),
            (COLOR_OPEN, "Open (Frontier)"),
            (COLOR_CLOSED, "Closed (Visited)"),
            (COLOR_PATH, "Final Path")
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
            "UP/DOWN: Speed",
            "Esc: Exit"
        ]
        for text in controls:
            surf = self.font.render(text, True, COLOR_TEXT if "Controls" not in text else COLOR_HIGHLIGHT)
            self.screen.blit(surf, (panel_x, y))
            y += 22