"""Настройки окна, цветов, ограничений и скоростей."""

WIDTH, HEIGHT = 1100, 720
FPS = 60

PANEL_WIDTH = 340
WORK_WIDTH = WIDTH - PANEL_WIDTH
WORK_HEIGHT = HEIGHT

ORIGIN_X = WORK_WIDTH // 2          # экранное начало мировой системы
ORIGIN_Y = WORK_HEIGHT // 2 + 40
ORIGIN = (ORIGIN_X, ORIGIN_Y)

GRID_STEP = 40

# --- Цвета ---
BG              = (26, 30, 38)
WORK_BG         = (34, 40, 50)
PANEL_BG        = (22, 26, 33)
GRID_COLOR      = (44, 52, 65)
GRID_AXIS_COLOR = (100, 120, 150)
AXIS_X_COLOR    = (200, 90, 90)
AXIS_Y_COLOR    = (90, 200, 110)
TEXT_COLOR      = (220, 225, 235)
MUTED_TEXT      = (140, 150, 170)
ACCENT          = (100, 180, 255)
WARN_COLOR      = (255, 100, 100)
OUTLINE_COLOR   = (120, 140, 170)
PIVOT_COLOR     = (255, 190, 70)
SELECTED_OUTLINE = (255, 230, 100)

BODY_COLOR = (80, 140, 210)
ROOF_COLOR = (200, 90, 90)
DOOR_COLOR = (180, 160, 80)

# --- Ограничения параметров ---
MIN_SCALE = 0.2
MAX_SCALE = 4.0
MIN_SHEAR = -0.8
MAX_SHEAR = 0.8
MIN_DET   = 1e-9        # ниже — считаем матрицу вырожденной

# --- Скорости (единицы в секунду, с учётом dt) ---
MOVE_SPEED  = 160.0     # px / s
ROT_SPEED   = 90.0      # deg / s
SCALE_SPEED = 1.0       # unit / s
SHEAR_SPEED = 0.8       # unit / s