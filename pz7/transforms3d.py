"""Матрицы 4x4 и преобразования вершин в однородных координатах."""

import math
import numpy as np


def rotation_x_matrix(angle_deg: float) -> np.ndarray:
    """Матрица поворота 4x4 вокруг оси X на angle_deg градусов."""
    rad = math.radians(angle_deg)
    c, s = math.cos(rad), math.sin(rad)
    return np.array(
        [
            [1.0, 0.0, 0.0, 0.0],
            [0.0, c, -s, 0.0],
            [0.0, s, c, 0.0],
            [0.0, 0.0, 0.0, 1.0],
        ],
        dtype=float,
    )


def rotation_y_matrix(angle_deg: float) -> np.ndarray:
    """Матрица поворота 4x4 вокруг оси Y на angle_deg градусов."""
    rad = math.radians(angle_deg)
    c, s = math.cos(rad), math.sin(rad)
    return np.array(
        [
            [c, 0.0, s, 0.0],
            [0.0, 1.0, 0.0, 0.0],
            [-s, 0.0, c, 0.0],
            [0.0, 0.0, 0.0, 1.0],
        ],
        dtype=float,
    )


def rotation_z_matrix(angle_deg: float) -> np.ndarray:
    """Матрица поворота 4x4 вокруг оси Z на angle_deg градусов."""
    rad = math.radians(angle_deg)
    c, s = math.cos(rad), math.sin(rad)
    return np.array(
        [
            [c, -s, 0.0, 0.0],
            [s, c, 0.0, 0.0],
            [0.0, 0.0, 1.0, 0.0],
            [0.0, 0.0, 0.0, 1.0],
        ],
        dtype=float,
    )


def translation_matrix(tx: float, ty: float, tz: float) -> np.ndarray:
    """Матрица переноса 4x4 на вектор (tx, ty, tz)."""
    return np.array(
        [
            [1.0, 0.0, 0.0, float(tx)],
            [0.0, 1.0, 0.0, float(ty)],
            [0.0, 0.0, 1.0, float(tz)],
            [0.0, 0.0, 0.0, 1.0],
        ],
        dtype=float,
    )


def scale_matrix(sx: float, sy: float, sz: float) -> np.ndarray:
    """Матрица масштабирования 4x4."""
    return np.array(
        [
            [float(sx), 0.0, 0.0, 0.0],
            [0.0, float(sy), 0.0, 0.0],
            [0.0, 0.0, float(sz), 0.0],
            [0.0, 0.0, 0.0, 1.0],
        ],
        dtype=float,
    )


def to_homogeneous(vertices: np.ndarray) -> np.ndarray:
    """Преобразовать массив вершин N x 3 в однородные координаты N x 4 (w = 1)."""
    pts = np.asarray(vertices, dtype=float)
    if pts.ndim != 2 or pts.shape[1] != 3:
        raise ValueError("Ожидался массив вершин размера N x 3.")
    ones = np.ones((pts.shape[0], 1), dtype=float)
    return np.hstack((pts, ones))


def transform_vertices(vertices: np.ndarray, matrix: np.ndarray) -> np.ndarray:
    """Применить матрицу 4x4 к вершинам N x 3 без изменения исходного массива."""
    mat = np.asarray(matrix, dtype=float)
    if mat.shape != (4, 4):
        raise ValueError("Матрица преобразования должна иметь размер 4 x 4.")

    pts_h = to_homogeneous(vertices)
    transformed_h = pts_h @ mat.T

    w = transformed_h[:, 3:4]
    if np.any(np.abs(w) <= 1e-12):
        raise ZeroDivisionError("Нулевая однородная координата w при преобразовании вершин.")

    return np.array(transformed_h[:, :3] / w, dtype=float, copy=True)
