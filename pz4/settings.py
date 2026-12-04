import pygame

# Размеры окна и сетки
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 750
GRID_ROWS = 25
GRID_COLS = 35
CELL_SIZE = 25
UI_PANEL_WIDTH = WINDOW_WIDTH - (GRID_COLS * CELL_SIZE)

# Скорость алгоритма (шагов в секунду)
DEFAULT_STEP_INTERVAL = 0.05  # 50 мс (20 шагов/сек)
MIN_STEP_INTERVAL = 0.005
MAX_STEP_INTERVAL = 0.5

# Цвета
COLOR_BG = (30, 30, 30)
COLOR_GRID_LINE = (50, 50, 50)
COLOR_EMPTY = (40, 40, 40)
COLOR_WALL = (200, 200, 200)
COLOR_START = (0, 200, 0)
COLOR_GOAL = (200, 0, 0)
COLOR_OPEN = (100, 150, 255)   # Голубой (Frontier)
COLOR_CLOSED = (50, 80, 150)   # Синий (Visited)
COLOR_PATH = (255, 215, 0)     # Желтый
COLOR_WEIGHTED = (150, 50, 150) # Пурпурный
COLOR_UI_BG = (20, 20, 20)
COLOR_TEXT = (220, 220, 220)
COLOR_HIGHLIGHT = (255, 165, 0)

# Состояния клеток
class CellState:
    EMPTY = 0
    WALL = 1
    START = 2
    GOAL = 3
    OPEN = 4
    CLOSED = 5
    PATH = 6
    WEIGHTED = 7

# Стоимость прохода
COST_NORMAL = 1
COST_WEIGHTED = 5