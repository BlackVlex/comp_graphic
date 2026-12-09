"""Описание трёхмерных каркасных моделей (куб и пирамида с квадратным основанием)."""

from dataclasses import dataclass
from typing import Tuple
import numpy as np


Edge = Tuple[int, int]


@dataclass(frozen=True)
class MeshModel:
    """Каркасная 3D-модель: вершины (N x 3) и пары индексов рёбер."""

    name: str
    vertices: np.ndarray
    edges: Tuple[Edge, ...]

    def __post_init__(self) -> None:
        verts = np.asarray(self.vertices, dtype=float)
        if verts.ndim != 2 or verts.shape[1] != 3 or verts.shape[0] == 0:
            raise ValueError("vertices должен быть непустым массивом размера N x 3.")
        verts.setflags(write=False)
        object.__setattr__(self, "vertices", verts)

        num_verts = verts.shape[0]
        for i, j in self.edges:
            if not (0 <= i < num_verts and 0 <= j < num_verts):
                raise ValueError(f"Некорректные индексы ребра: ({i}, {j}).")
            if i == j:
                raise ValueError(f"Вырожденное ребро: ({i}, {j}).")


def create_cube() -> MeshModel:
    """Создать куб (8 вершин, 12 рёбер) вокруг (0, 0, 0) радиусом <= 2."""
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
        # Задняя грань (z = -1)
        (0, 1), (1, 2), (2, 3), (3, 0),
        # Передняя грань (z = +1)
        (4, 5), (5, 6), (6, 7), (7, 4),
        # Соединяющие рёбра по оси Z
        (0, 4), (1, 5), (2, 6), (3, 7),
    )
    return MeshModel(name="Куб", vertices=vertices, edges=edges)


def create_pyramid() -> MeshModel:
    """Создать пирамиду с квадратным основанием (5 вершин, 8 рёбер) радиусом <= 2."""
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
        # Рёбра квадратного основания
        (0, 1), (1, 2), (2, 3), (3, 0),
        # Боковые рёбра к вершине
        (0, 4), (1, 4), (2, 4), (3, 4),
    )
    return MeshModel(name="Пирамида", vertices=vertices, edges=edges)


def get_models() -> dict[str, MeshModel]:
    """Вернуть словарь доступных моделей по ключам 'cube' и 'pyramid'."""
    return {
        "cube": create_cube(),
        "pyramid": create_pyramid(),
    }
