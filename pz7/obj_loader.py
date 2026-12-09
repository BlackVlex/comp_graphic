"""Загрузка и нормализация полигональных OBJ-моделей с помощью trimesh."""

import math
from pathlib import Path
import numpy as np
import trimesh

from geometry import MeshModel, edges_from_faces


class ObjLoadError(Exception):
    """Ошибка загрузки или валидации OBJ-модели."""


def normalize_vertices_bbox(vertices: np.ndarray, target_extent: float = 2.0) -> np.ndarray:
    """Центрировать модель по bounding box и нормировать максимальный размер к target_extent."""
    pts = np.asarray(vertices, dtype=float)
    if pts.ndim != 2 or pts.shape[1] != 3 or pts.shape[0] == 0:
        raise ObjLoadError("Вырожденная модель: отсутствуют корректные 3D-вершины.")
    if not np.all(np.isfinite(pts)):
        raise ObjLoadError("Модель содержит некорректные (NaN/Inf) координаты вершин.")

    v_min = pts.min(axis=0)
    v_max = pts.max(axis=0)
    center = (v_min + v_max) / 2.0
    extent = float(np.ptp(pts, axis=0).max())
    if not math.isfinite(extent) or extent <= 1e-9:
        raise ObjLoadError("Вырожденная модель: нулевой габаритный размер.")

    return target_extent * (pts - center) / extent


def load_obj_model(
    obj_path: str | Path,
    name: str | None = None,
    target_extent: float = 2.0,
) -> MeshModel:
    """Загрузить OBJ-файл через trimesh, проверить корректность и нормализовать размер."""
    path = Path(obj_path)
    if not path.is_file():
        raise ObjLoadError(f"Файл не найден: {path}")

    try:
        loaded = trimesh.load(path, force="mesh", process=False)
    except Exception as exc:
        raise ObjLoadError(f"Ошибка чтения OBJ ({path.name}): {exc}") from exc

    if isinstance(loaded, trimesh.Scene):
        if len(loaded.geometry) == 0:
            raise ObjLoadError("Вырожденная модель: сцена не содержит геометрии.")
        loaded = trimesh.util.concatenate(tuple(loaded.geometry.values()))

    if not hasattr(loaded, "vertices") or not hasattr(loaded, "faces"):
        raise ObjLoadError("Загруженный объект не является полигональной сеткой.")

    raw_vertices = np.asarray(loaded.vertices, dtype=float)
    raw_faces = np.asarray(loaded.faces, dtype=int)

    if raw_vertices.ndim != 2 or raw_vertices.shape[1] != 3 or len(raw_vertices) == 0:
        raise ObjLoadError("Вырожденная модель: нет вершин.")
    if raw_faces.ndim != 2 or raw_faces.shape[1] != 3 or len(raw_faces) == 0:
        raise ObjLoadError("Вырожденная модель: нет треугольных граней.")

    normalized_vertices = normalize_vertices_bbox(raw_vertices, target_extent=target_extent)
    edges = edges_from_faces(raw_faces)
    model_name = name or path.stem

    try:
        return MeshModel(
            name=model_name,
            vertices=normalized_vertices,
            edges=edges,
            faces=raw_faces,
        )
    except ValueError as exc:
        raise ObjLoadError(f"Некорректная топология модели: {exc}") from exc
