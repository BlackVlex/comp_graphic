"""Модель геометрического объекта и параметров трансформации."""
import numpy as np

from transformations import (
    translation, scale, rotation, shear, reflection,
    around_pivot, point_in_polygon,
)
from settings import BODY_COLOR, ROOF_COLOR, DOOR_COLOR


class HouseObject:
    """Составной асимметричный объект «домик» из трёх многоугольников."""

    def __init__(self):
        self.polygons = [
            {
                "name": "body",
                "color": BODY_COLOR,
                "points": np.array([
                    [-50.0, -25.0],
                    [ 50.0, -25.0],
                    [ 50.0,  45.0],
                    [-50.0,  45.0],
                ], dtype=float),
            },
            {
                "name": "roof",
                "color": ROOF_COLOR,
                "points": np.array([
                    [-55.0, -25.0],
                    [ 55.0, -25.0],
                    [  0.0, -75.0],
                ], dtype=float),
            },
            {
                "name": "door",
                "color": DOOR_COLOR,
                # дверь смещена вправо — объект асимметричен
                "points": np.array([
                    [ 25.0,   5.0],
                    [ 45.0,   5.0],
                    [ 45.0,  45.0],
                    [ 25.0,  45.0],
                ], dtype=float),
            },
        ]
        self.selected = False

    def hit_test_local(self, local_point):
        """Проверка попадания точки (в локальных координатах) в силуэт."""
        return any(point_in_polygon(local_point, p["points"]) for p in self.polygons)


class Params:
    """Текущее состояние аффинного преобразования."""

    def __init__(self):
        self.reset()

    def reset(self):
        self.tx = 0.0
        self.ty = 0.0
        self.angle = 0.0
        self.sx = 1.0
        self.sy = 1.0
        self.kx = 0.0
        self.ky = 0.0
        self.reflect_x = False
        self.reflect_y = False
        self.pivot = (0.0, 0.0)
        self.mode = 'A'          # 'A': T @ R ; 'B': R @ T

    # -------- матрицы --------

    def local_matrix(self):
        """L = T(p) @ R @ H @ S @ F @ T(-p)."""
        F = np.eye(3, dtype=float)
        if self.reflect_x:
            F = reflection('x') @ F
        if self.reflect_y:
            F = reflection('y') @ F
        S = scale(self.sx, self.sy)
        H = shear(self.kx, self.ky)
        R = rotation(self.angle)
        core = R @ H @ S @ F
        return around_pivot(core, self.pivot)

    def world_matrix(self):
        """M_world = T(tx,ty) @ L (режим A) или L @ T (режим B)."""
        L = self.local_matrix()
        T = translation(self.tx, self.ty)
        return T @ L if self.mode == 'A' else L @ T