"""Ортографическая и перспективная проекции без использования сторонних 3D-движков."""

import math
from typing import List, Optional, Tuple
import numpy as np

from settings import MIN_DEPTH, ORTHO_SCALE, PERSPECTIVE_FOCAL


PROJECTION_PERSPECTIVE = "perspective"
PROJECTION_ORTHOGRAPHIC = "orthographic"

ScreenPointFloat = Tuple[float, float]
ScreenPointInt = Tuple[int, int]


def project_perspective(
    x_cam: float,
    y_cam: float,
    depth: float,
    cx: float,
    cy: float,
    focal: float = PERSPECTIVE_FOCAL,
    min_depth: float = MIN_DEPTH,
) -> Optional[ScreenPointFloat]:
    """Перспективная проекция точки камеры в экранные координаты (u, v).

    Возвращает None при неположительной, слишком малой или некорректной глубине.
    """
    if not (math.isfinite(x_cam) and math.isfinite(y_cam) and math.isfinite(depth)):
        return None
    if depth <= min_depth or min_depth <= 0.0:
        return None

    u = cx + focal * (x_cam / depth)
    v = cy - focal * (y_cam / depth)  # 3D Y вверх -> экранная Y вниз
    return (u, v)


def project_orthographic(
    x_cam: float,
    y_cam: float,
    depth: float,
    cx: float,
    cy: float,
    scale: float = ORTHO_SCALE,
    min_depth: float = MIN_DEPTH,
) -> Optional[ScreenPointFloat]:
    """Ортографическая проекция точки камеры в экранные координаты (u, v).

    Размер изображения не зависит от расстояния (depth).
    """
    if not (math.isfinite(x_cam) and math.isfinite(y_cam) and math.isfinite(depth)):
        return None
    if depth <= min_depth:
        return None

    u = cx + scale * x_cam
    v = cy - scale * y_cam  # 3D Y вверх -> экранная Y вниз
    return (u, v)


def project_point(
    x_cam: float,
    y_cam: float,
    depth: float,
    mode: str,
    cx: float,
    cy: float,
    focal: float = PERSPECTIVE_FOCAL,
    ortho_scale: float = ORTHO_SCALE,
    min_depth: float = MIN_DEPTH,
) -> Optional[ScreenPointFloat]:
    """Спроецировать точку в зависимости от выбранного режима ('perspective' / 'orthographic')."""
    if mode == PROJECTION_PERSPECTIVE:
        return project_perspective(x_cam, y_cam, depth, cx, cy, focal=focal, min_depth=min_depth)
    if mode == PROJECTION_ORTHOGRAPHIC:
        return project_orthographic(x_cam, y_cam, depth, cx, cy, scale=ortho_scale, min_depth=min_depth)
    raise ValueError(f"Неизвестный режим проекции: {mode!r}")


def project_points(
    cam_coords: np.ndarray,
    mode: str,
    cx: float,
    cy: float,
    focal: float = PERSPECTIVE_FOCAL,
    ortho_scale: float = ORTHO_SCALE,
    min_depth: float = MIN_DEPTH,
) -> List[Optional[ScreenPointInt]]:
    """Спроецировать массив точек камеры (N x 3) в целочисленные пиксели экрана."""
    coords = np.asarray(cam_coords, dtype=float)
    if coords.ndim != 2 or coords.shape[1] != 3:
        raise ValueError("cam_coords должен иметь размер N x 3.")

    projected: List[Optional[ScreenPointInt]] = []
    for x_cam, y_cam, depth in coords:
        pt = project_point(
            float(x_cam),
            float(y_cam),
            float(depth),
            mode=mode,
            cx=cx,
            cy=cy,
            focal=focal,
            ortho_scale=ortho_scale,
            min_depth=min_depth,
        )
        if pt is None:
            projected.append(None)
        else:
            projected.append((int(round(pt[0])), int(round(pt[1]))))
    return projected
