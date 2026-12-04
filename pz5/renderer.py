"""Отрисовка сетки, объекта, pivot и информационной панели."""
import numpy as np
import pygame

from settings import (
    WORK_WIDTH, WORK_HEIGHT, PANEL_WIDTH, WIDTH, HEIGHT, ORIGIN, GRID_STEP,
    WORK_BG, PANEL_BG, GRID_COLOR, GRID_AXIS_COLOR,
    AXIS_X_COLOR, AXIS_Y_COLOR, TEXT_COLOR, MUTED_TEXT, ACCENT, WARN_COLOR,
    OUTLINE_COLOR, PIVOT_COLOR, SELECTED_OUTLINE, MIN_DET,
)
from transformations import translation, transform_points


def draw_grid(surface):
    surface.fill(WORK_BG)

    # Вертикальные линии
    start_x = ORIGIN[0] % GRID_STEP
    for x in range(start_x, WORK_WIDTH, GRID_STEP):
        if x == ORIGIN[0]:
            continue
        pygame.draw.line(surface, GRID_COLOR, (x, 0), (x, WORK_HEIGHT), 1)

    # Горизонтальные линии
    start_y = ORIGIN[1] % GRID_STEP
    for y in range(start_y, WORK_HEIGHT, GRID_STEP):
        if y == ORIGIN[1]:
            continue
        pygame.draw.line(surface, GRID_COLOR, (0, y), (WORK_WIDTH, y), 1)

    # Оси
    pygame.draw.line(surface, AXIS_X_COLOR,
                     (0, ORIGIN[1]), (WORK_WIDTH, ORIGIN[1]), 2)
    pygame.draw.line(surface, AXIS_Y_COLOR,
                     (ORIGIN[0], 0), (ORIGIN[0], WORK_HEIGHT), 2)


def draw_scene(surface, house, params, M):
    V = translation(ORIGIN[0], ORIGIN[1])
    VM = V @ M

    # Исходный контур
    for poly in house.polygons:
        pts = transform_points(poly["points"], V)
        screen_pts = [(int(round(x)), int(round(y))) for x, y in pts]
        pygame.draw.polygon(surface, OUTLINE_COLOR, screen_pts, 1)

    # Преобразованный объект
    outline = SELECTED_OUTLINE if house.selected else (20, 25, 35)
    for poly in house.polygons:
        pts = transform_points(poly["points"], VM)
        screen_pts = [(int(round(x)), int(round(y))) for x, y in pts]
        pygame.draw.polygon(surface, poly["color"], screen_pts)
        pygame.draw.polygon(surface, outline, screen_pts, 2)

    # Маркер pivot
    pivot_pt = transform_points(
        np.array([[params.pivot[0], params.pivot[1]]], dtype=float), VM
    )[0]
    px, py = int(round(pivot_pt[0])), int(round(pivot_pt[1]))
    pygame.draw.circle(surface, PIVOT_COLOR, (px, py), 9)
    pygame.draw.circle(surface, (0, 0, 0), (px, py), 9, 2)
    pygame.draw.line(surface, (0, 0, 0), (px - 13, py), (px + 13, py), 1)
    pygame.draw.line(surface, (0, 0, 0), (px, py - 13), (px, py + 13), 1)


def draw_panel(surface, fonts, params, M, house, p_held):
    pygame.draw.rect(surface, PANEL_BG,
                     (WORK_WIDTH, 0, PANEL_WIDTH, HEIGHT))
    pygame.draw.line(surface, GRID_AXIS_COLOR,
                     (WORK_WIDTH, 0), (WORK_WIDTH, HEIGHT), 2)

    x = WORK_WIDTH + 16
    y = 14

    def text(s, color=TEXT_COLOR, font=None):
        nonlocal y
        surf = (font or fonts["med"]).render(s, True, color)
        surface.blit(surf, (x, y))
        y += surf.get_height() + 3

    # Заголовок
    text("AFFINE TRANSFORM STUDIO", ACCENT, fonts["big"])
    y += 6

    mode_label = "T @ R  (rotate → translate)" if params.mode == 'A' \
                 else "R @ T  (translate → rotate)"
    text(f"Mode: {mode_label}", ACCENT, fonts["small"])
    y += 4

    text(f"Position:  tx={params.tx:+8.2f}  ty={params.ty:+8.2f}")
    text(f"Rotation:  {params.angle:+8.2f}°")
    text(f"Scale:     sx={params.sx:5.2f}  sy={params.sy:5.2f}")
    text(f"Shear:     kx={params.kx:+5.2f}  ky={params.ky:+5.2f}")
    text(f"Reflect:   X={int(params.reflect_x)}   Y={int(params.reflect_y)}")
    text(f"Pivot:     ({params.pivot[0]:+7.2f}, {params.pivot[1]:+7.2f})")
    sel_color = SELECTED_OUTLINE if house.selected else MUTED_TEXT
    text(f"Selected:  {house.selected}", sel_color)
    if p_held:
        text("● P — click to set pivot", PIVOT_COLOR, fonts["small"])
    y += 8

    # Матрица
    text("MATRIX 3×3 (world)", ACCENT, fonts["small"])
    for r in range(3):
        row = "  ".join(f"{M[r, c]:8.3f}" for c in range(3))
        text(row, TEXT_COLOR, fonts["mono"])

    y += 4
    det = float(np.linalg.det(M))
    det_color = WARN_COLOR if abs(det) < MIN_DET else MUTED_TEXT
    text(f"det(M) = {det:+.5f}", det_color, fonts["small"])
    y += 8

    # Управление
    text("CONTROLS", ACCENT, fonts["small"])
    controls = [
        "Arrows  — move",
        "Q / E   — rotate",
        "Z / X   — scale X",
        "A / D   — scale Y",
        "J / L   — shear X",
        "U / O   — shear Y",
        "H / V   — reflect X / Y",
        "M       — composition mode",
        "P + LMB — set pivot",
        "LMB     — select object",
        "R       — reset",
        "Esc     — quit",
    ]
    for line in controls:
        text(line, MUTED_TEXT, fonts["small"])