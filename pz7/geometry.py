"""Описание трёхмерных полигональных моделей: вершины, рёбра и треугольные грани."""

from dataclasses import dataclass
from typing import Iterable, Tuple
import numpy as np


Edge = Tuple[int, int]


def edges_from_faces(faces: np.ndarray) -> Tuple[Edge, ...]:
    """Получить уникальный набор рёбер из треугольных граней размера M x 3."""
    faces_arr = np.asarray(faces, dtype=int)
    unique_edges: set[Edge] = set()
    for i0, i1, i2 in faces_arr:
        for a, b in ((int(i0), int(i1)), (int(i1), int(i2)), (int(i2), int(i0))):
            if a != b:
                edge = (a, b) if a < b else (b, a)
                unique_edges.add(edge)
    return tuple(sorted(unique_edges))


@dataclass(frozen=True)
class MeshModel:
    """3D-модель: вершины (N x 3), рёбра и треугольные грани (M x 3)."""

    name: str
    vertices: np.ndarray
    edges: Tuple[Edge, ...]
    faces: np.ndarray

    def __post_init__(self) -> None:
        verts = np.asarray(self.vertices, dtype=float)
        if verts.ndim != 2 or verts.shape[1] != 3 or verts.shape[0] == 0:
            raise ValueError("vertices должен быть непустым массивом размера N x 3.")
        verts.setflags(write=False)
        object.__setattr__(self, "vertices", verts)

        faces_arr = np.asarray(self.faces, dtype=int)
        if faces_arr.ndim != 2 or faces_arr.shape[1] != 3 or faces_arr.shape[0] == 0:
            raise ValueError("faces должен быть непустым массивом размера M x 3.")

        num_verts = verts.shape[0]
        for i0, i1, i2 in faces_arr:
            if not (0 <= i0 < num_verts and 0 <= i1 < num_verts and 0 <= i2 < num_verts):
                raise ValueError(f"Некорректные индексы грани: ({i0}, {i1}, {i2}).")
            if len({int(i0), int(i1), int(i2)}) < 3:
                raise ValueError(f"Вырожденная грань с повторяющимися вершинами: ({i0}, {i1}, {i2}).")
        faces_arr.setflags(write=False)
        object.__setattr__(self, "faces", faces_arr)

        for i, j in self.edges:
            if not (0 <= i < num_verts and 0 <= j < num_verts):
                raise ValueError(f"Некорректные индексы ребра: ({i}, {j}).")
            if i == j:
                raise ValueError(f"Вырожденное ребро: ({i}, {j}).")


def create_cube() -> MeshModel:
    """Создать куб (8 вершин, 12 рёбер, 12 треугольных граней с внешними нормалями)."""
    vertices = np.array(
        [
            [-1.0, -1.0, -1.0],  # 0
            [1.0, -1.0, -1.0],   # 1
            [1.0, 1.0, -1.0],    # 2
            [-1.0, 1.0, -1.0],   # 3
            [-1.0, -1.0, 1.0],   # 4
            [1.0, -1.0, 1.0],    # 5
            [1.0, 1.0, 1.0],     # 6
            [-1.0, 1.0, 1.0],    # 7
        ],
        dtype=float,
    )
    edges = (
        (0, 1), (1, 2), (2, 3), (3, 0),
        (4, 5), (5, 6), (6, 7), (7, 4),
        (0, 4), (1, 5), (2, 6), (3, 7),
    )
    # Порядок вершин против часовой стрелки при взгляде снаружи (правая система)
    faces = np.array(
        [
            [4, 5, 6], [4, 6, 7],  # Передняя (z = +1)
            [1, 0, 3], [1, 3, 2],  # Задняя (z = -1)
            [5, 1, 2], [5, 2, 6],  # Правая (x = +1)
            [0, 4, 7], [0, 7, 3],  # Левая (x = -1)
            [7, 6, 2], [7, 2, 3],  # Верхняя (y = +1)
            [0, 1, 5], [0, 5, 4],  # Нижняя (y = -1)
        ],
        dtype=int,
    )
    return MeshModel(name="Куб", vertices=vertices, edges=edges, faces=faces)


def create_pyramid() -> MeshModel:
    """Создать пирамиду с квадратным основанием (5 вершин, 8 рёбер, 6 граней)."""
    vertices = np.array(
        [
            [-1.0, -1.0, -1.0],  # 0: основание
            [1.0, -1.0, -1.0],   # 1: основание
            [1.0, -1.0, 1.0],    # 2: основание
            [-1.0, -1.0, 1.0],   # 3: основание
            [0.0, 1.0, 0.0],     # 4: вершина пирамиды
        ],
        dtype=float,
    )
    edges = (
        (0, 1), (1, 2), (2, 3), (3, 0),
        (0, 4), (1, 4), (2, 4), (3, 4),
    )
    faces = np.array(
        [
            [0, 1, 2], [0, 2, 3],  # Нижнее основание (-Y)
            [3, 2, 4],             # Передняя грань (+Z)
            [2, 1, 4],             # Правая грань (+X)
            [1, 0, 4],             # Задняя грань (-Z)
            [0, 3, 4],             # Левая грань (-X)
        ],
        dtype=int,
    )
    return MeshModel(name="Пирамида", vertices=vertices, edges=edges, faces=faces)


def get_models(extra_models: Iterable[MeshModel] = ()) -> dict[str, MeshModel]:
    """Вернуть словарь встроенных моделей (и при необходимости дополнительных)."""
    models = {
        "cube": create_cube(),
        "pyramid": create_pyramid(),
    }
    for model in extra_models:
        models[model.name] = model
    return models
