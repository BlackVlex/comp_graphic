"""Нормали граней, back-face culling, flat shading и сортировка глубины (алгоритм художника)."""

import math
from typing import List, Optional, Sequence, Tuple
import numpy as np


RGBColor = Tuple[int, int, int]
ScreenTriangle = Tuple[Tuple[int, int], Tuple[int, int], Tuple[int, int]]
RenderFaceItem = Tuple[float, ScreenTriangle, RGBColor]


def normalize_vector(vec: Sequence[float] | np.ndarray) -> np.ndarray:
    """Нормировать 3D-вектор в единичный вектор."""
    arr = np.asarray(vec, dtype=float)
    if arr.shape != (3,):
        raise ValueError("Ожидался 3D-вектор.")
    norm = float(np.linalg.norm(arr))
    if not math.isfinite(norm) or norm <= 1e-12:
        raise ValueError("Невозможно нормировать нулевой вектор.")
    return arr / norm


def compute_face_normal(a: np.ndarray, b: np.ndarray, c: np.ndarray) -> Optional[np.ndarray]:
    """Вычислить единичную нормаль треугольника ABC. Возвращает None при нулевой площади."""
    ab = np.asarray(b, dtype=float) - np.asarray(a, dtype=float)
    ac = np.asarray(c, dtype=float) - np.asarray(a, dtype=float)
    cross = np.cross(ab, ac)
    norm = float(np.linalg.norm(cross))
    if not math.isfinite(norm) or norm <= 1e-9:
        return None
    return cross / norm


def is_face_visible(normal: np.ndarray, face_center: np.ndarray, camera_eye: np.ndarray) -> bool:
    """Проверить видимость грани (back-face culling): грань повернута к камере."""
    to_camera = np.asarray(camera_eye, dtype=float) - np.asarray(face_center, dtype=float)
    return float(np.dot(normal, to_camera)) > 0.0


def compute_flat_intensity(
    normal: np.ndarray,
    to_light: np.ndarray,
    ambient: float = 0.25,
) -> float:
    """Вычислить яркость flat shading: ambient + (1 - ambient) * max(0, dot(n, l))."""
    if not (0.0 <= ambient <= 1.0):
        raise ValueError("ambient должен находиться в диапазоне [0, 1].")
    light_norm = float(np.linalg.norm(to_light))
    if not math.isfinite(light_norm) or light_norm <= 1e-12:
        return ambient
    light_dir = np.asarray(to_light, dtype=float) / light_norm
    ndotl = max(0.0, float(np.dot(normal, light_dir)))
    return ambient + (1.0 - ambient) * ndotl


def shade_color(base_color: RGBColor, intensity: float) -> RGBColor:
    """Умножить базовый цвет RGB на яркость и ограничить каналы диапазоном [0; 255]."""
    return (
        max(0, min(255, int(round(base_color[0] * intensity)))),
        max(0, min(255, int(round(base_color[1] * intensity)))),
        max(0, min(255, int(round(base_color[2] * intensity)))),
    )


def prepare_render_faces(
    world_vertices: np.ndarray,
    cam_coords: np.ndarray,
    projected_points: Sequence[Optional[Tuple[int, int]]],
    faces: np.ndarray,
    camera_eye: np.ndarray,
    base_color: RGBColor,
    to_light: np.ndarray,
    ambient: float = 0.25,
    culling_enabled: bool = True,
    shading_enabled: bool = True,
    min_depth: float = 0.2,
) -> List[RenderFaceItem]:
    """Подготовить список видимых треугольников, отсортированный от дальних к ближним."""
    light_dir = normalize_vector(to_light)
    render_queue: List[RenderFaceItem] = []

    for i0, i1, i2 in faces:
        p0 = projected_points[i0]
        p1 = projected_points[i1]
        p2 = projected_points[i2]
        if p0 is None or p1 is None or p2 is None:
            continue

        d0 = float(cam_coords[i0, 2])
        d1 = float(cam_coords[i1, 2])
        d2 = float(cam_coords[i2, 2])
        if not (math.isfinite(d0) and math.isfinite(d1) and math.isfinite(d2)):
            continue
        if d0 <= min_depth or d1 <= min_depth or d2 <= min_depth:
            continue

        v0 = world_vertices[i0]
        v1 = world_vertices[i1]
        v2 = world_vertices[i2]
        normal = compute_face_normal(v0, v1, v2)
        if normal is None:
            continue

        center = (v0 + v1 + v2) / 3.0
        if culling_enabled and not is_face_visible(normal, center, camera_eye):
            continue

        # Пропуск вырожденных 2D-треугольников нулевой площади
        area2 = (p1[0] - p0[0]) * (p2[1] - p0[1]) - (p2[0] - p0[0]) * (p1[1] - p0[1])
        if area2 == 0:
            continue

        if shading_enabled:
            intensity = compute_flat_intensity(normal, light_dir, ambient=ambient)
            face_color = shade_color(base_color, intensity)
        else:
            face_color = base_color

        mean_depth = (d0 + d1 + d2) / 3.0
        render_queue.append((mean_depth, (p0, p1, p2), face_color))

    render_queue.sort(key=lambda item: item[0], reverse=True)
    return render_queue
