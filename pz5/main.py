"""Affine Transform Studio — главное приложение."""
import sys
import numpy as np
import pygame

from settings import (
    WIDTH, HEIGHT, FPS, WORK_WIDTH, PANEL_BG, ORIGIN,
    MOVE_SPEED, ROT_SPEED, SCALE_SPEED, SHEAR_SPEED,
    MIN_SCALE, MAX_SCALE, MIN_SHEAR, MAX_SHEAR, MIN_DET,
)
from objects import HouseObject, Params
from renderer import draw_grid, draw_scene, draw_panel
from transformations import translation


def _load_fonts():
    names = "consolas,dejavusansmono,couriernew,monospace"
    return {
        "big":   pygame.font.SysFont(names, 20, bold=True),
        "med":   pygame.font.SysFont(names, 15),
        "small": pygame.font.SysFont(names, 12),
        "mono":  pygame.font.SysFont(names, 14),
    }


def _safe_inverse(matrix):
    if abs(float(np.linalg.det(matrix))) < MIN_DET:
        return None
    try:
        return np.linalg.inv(matrix)
    except np.linalg.LinAlgError:
        return None


def _handle_click(pos, p_held, house, params):
    if not (0 <= pos[0] < WORK_WIDTH and 0 <= pos[1] < HEIGHT):
        return
    V = translation(ORIGIN[0], ORIGIN[1])
    M = params.world_matrix()
    inv = _safe_inverse(V @ M)
    if inv is None:
        house.selected = False
        return
    screen_h = np.array([pos[0], pos[1], 1.0])
    local_h = inv @ screen_h
    local_pt = (float(local_h[0]), float(local_h[1]))

    if p_held:
        params.pivot = local_pt
    else:
        house.selected = house.hit_test_local(local_pt)


def _update_continuous(params, dt, keys):
    if keys[pygame.K_LEFT]:
        params.tx -= MOVE_SPEED * dt
    if keys[pygame.K_RIGHT]:
        params.tx += MOVE_SPEED * dt
    if keys[pygame.K_UP]:
        params.ty -= MOVE_SPEED * dt
    if keys[pygame.K_DOWN]:
        params.ty += MOVE_SPEED * dt

    if keys[pygame.K_q]:
        params.angle -= ROT_SPEED * dt
    if keys[pygame.K_e]:
        params.angle += ROT_SPEED * dt

    if keys[pygame.K_z]:
        params.sx = max(MIN_SCALE, params.sx - SCALE_SPEED * dt)
    if keys[pygame.K_x]:
        params.sx = min(MAX_SCALE, params.sx + SCALE_SPEED * dt)
    if keys[pygame.K_a]:
        params.sy = max(MIN_SCALE, params.sy - SCALE_SPEED * dt)
    if keys[pygame.K_d]:
        params.sy = min(MAX_SCALE, params.sy + SCALE_SPEED * dt)

    if keys[pygame.K_j]:
        params.kx = max(MIN_SHEAR, params.kx - SHEAR_SPEED * dt)
    if keys[pygame.K_l]:
        params.kx = min(MAX_SHEAR, params.kx + SHEAR_SPEED * dt)
    if keys[pygame.K_u]:
        params.ky = max(MIN_SHEAR, params.ky - SHEAR_SPEED * dt)
    if keys[pygame.K_o]:
        params.ky = min(MAX_SHEAR, params.ky + SHEAR_SPEED * dt)


def main():
    pygame.init()
    pygame.display.set_caption("Affine Transform Studio")
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock()
    fonts = _load_fonts()

    house = HouseObject()
    params = Params()
    p_held = False
    running = True

    while running:
        dt = clock.tick(FPS) / 1000.0

        # ---------- события ----------
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r:
                    params.reset()
                    house.selected = False
                elif event.key == pygame.K_m:
                    params.mode = 'B' if params.mode == 'A' else 'A'
                elif event.key == pygame.K_h:
                    params.reflect_x = not params.reflect_x
                elif event.key == pygame.K_v:
                    params.reflect_y = not params.reflect_y
                elif event.key == pygame.K_p:
                    p_held = True
            elif event.type == pygame.KEYUP:
                if event.key == pygame.K_p:
                    p_held = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                _handle_click(event.pos, p_held, house, params)

        # ---------- непрерывный ввод ----------
        _update_continuous(params, dt, pygame.key.get_pressed())

        # ---------- отрисовка ----------
        draw_grid(screen)

        old_clip = screen.get_clip()
        screen.set_clip(pygame.Rect(0, 0, WORK_WIDTH, HEIGHT))
        M = params.world_matrix()
        draw_scene(screen, house, params, M)
        screen.set_clip(old_clip)

        draw_panel(screen, fonts, params, M, house, p_held)

        pygame.display.flip()

    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    main()