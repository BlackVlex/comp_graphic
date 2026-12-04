"""Чистая математика аффинных преобразований (без PyGame)."""
import math
import numpy as np


# ---------- Базовые матрицы 3×3 ----------

def translation(tx, ty):
    return np.array([
        [1.0, 0.0, float(tx)],
        [0.0, 1.0, float(ty)],
        [0.0, 0.0, 1.0],
    ], dtype=float)


def scale(sx, sy):
    return np.array([
        [float(sx), 0.0, 0.0],
        [0.0, float(sy), 0.0],
        [0.0, 0.0, 1.0],
    ], dtype=float)


def rotation(angle_degrees):
    a = math.radians(angle_degrees)
    c, s = math.cos(a), math.sin(a)
    return np.array([
        [c, -s, 0.0],
        [s,  c, 0.0],
        [0.0, 0.0, 1.0],
    ], dtype=float)


def reflection(axis):
    """axis='x' — отражение относительно вертикальной оси (flip x).
       axis='y' — отражение относительно горизонтальной оси (flip y)."""
    if axis == 'x':
        return np.array([
            [-1.0, 0.0, 0.0],
            [0.0, 1.0, 0.0],
            [0.0, 0.0, 1.0],
        ], dtype=float)
    if axis == 'y':
        return np.array([
            [1.0, 0.0, 0.0],
            [0.0, -1.0, 0.0],
            [0.0, 0.0, 1.0],
        ], dtype=float)
    return np.eye(3, dtype=float)


def shear(kx, ky):
    return np.array([
        [1.0, float(kx), 0.0],
        [float(ky), 1.0, 0.0],
        [0.0, 0.0, 1.0],
    ], dtype=float)


# ---------- Композиция вокруг pivot ----------

def around_pivot(transform_matrix, pivot):
    """M = T(p) @ A @ T(-p)."""
    px, py = pivot
    return translation(px, py) @ transform_matrix @ translation(-px, -py)


# ---------- Работа с массивами вершин N×2 ----------

def transform_points(points, matrix):
    pts = np.asarray(points, dtype=float)
    ones = np.ones((len(pts), 1), dtype=float)
    pts_h = np.hstack((pts, ones))
    out = (matrix @ pts_h.T).T
    return out[:, :2]


# ---------- Hit-test (ray casting) ----------

def point_in_polygon(point, polygon):
    px, py = float(point[0]), float(point[1])
    poly = np.asarray(polygon, dtype=float)
    n = len(poly)
    inside = False
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > py) != (yj > py):
            x_cross = xi + (py - yi) * (xj - xi) / (yj - yi)
            if px < x_cross:
                inside = not inside
        j = i
    return inside