"""Виртуальная орбитальная камера, базис (right, up, forward) и координаты камеры."""

import math
from dataclasses import dataclass, field
from typing import Tuple
import numpy as np

from settings import (
    DEFAULT_PITCH_DEG,
    DEFAULT_RADIUS,
    DEFAULT_YAW_DEG,
    MAX_PITCH_DEG,
    MAX_RADIUS,
    MIN_PITCH_DEG,
    MIN_RADIUS,
)


def clamp(value: float, low: float, high: float) -> float:
    """Ограничить значение диапазоном [low, high]."""
    return max(low, min(high, float(value)))


def compute_camera_basis(
    eye: np.ndarray,
    target: np.ndarray,
    world_up: np.ndarray | None = None,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Вычислить ортонормированный базис камеры (right, up, forward).

    Обрабатывает вырождение направления взгляда и коллинеарность с world_up.
    """
    eye_vec = np.asarray(eye, dtype=float)
    target_vec = np.asarray(target, dtype=float)
    up_ref = np.array([0.0, 1.0, 0.0], dtype=float) if world_up is None else np.asarray(world_up, dtype=float)

    forward_raw = target_vec - eye_vec
    forward_norm = float(np.linalg.norm(forward_raw))
    if not math.isfinite(forward_norm) or forward_norm <= 1e-9:
        raise ValueError("Вырожденное направление камеры: eye совпадает с target.")
    forward = forward_raw / forward_norm

    up_norm = float(np.linalg.norm(up_ref))
    if not math.isfinite(up_norm) or up_norm <= 1e-9:
        up_ref = np.array([0.0, 1.0, 0.0], dtype=float)
    else:
        up_ref = up_ref / up_norm

    right_raw = np.cross(forward, up_ref)
    right_norm = float(np.linalg.norm(right_raw))
    if right_norm <= 1e-6:
        # Запасной вектор вверх, если направление взгляда почти параллельно world_up
        fallback_up = np.array([0.0, 0.0, -1.0], dtype=float) if abs(forward[1]) > 0.9 else np.array([0.0, 1.0, 0.0], dtype=float)
        right_raw = np.cross(forward, fallback_up)
        right_norm = float(np.linalg.norm(right_raw))
        if right_norm <= 1e-9:
            raise ValueError("Не удалось построить ортогональный базис камеры.")

    right = right_raw / right_norm
    up = np.cross(right, forward)
    up_vec_norm = float(np.linalg.norm(up))
    if up_vec_norm <= 1e-9:
        raise ValueError("Вырожденный вектор up камеры.")
    up = up / up_vec_norm

    return right, up, forward


@dataclass
class OrbitCamera:
    """Камера, вращающаяся вокруг цели (по умолчанию — (0, 0, 0))."""

    yaw_deg: float = DEFAULT_YAW_DEG
    pitch_deg: float = DEFAULT_PITCH_DEG
    radius: float = DEFAULT_RADIUS
    target: np.ndarray = field(default_factory=lambda: np.array([0.0, 0.0, 0.0], dtype=float))

    def __post_init__(self) -> None:
        self.target = np.asarray(self.target, dtype=float)
        if self.target.shape != (3,):
            raise ValueError("target должен быть 3D-вектором.")
        self._apply_constraints()

    def _apply_constraints(self) -> None:
        self.yaw_deg = float(self.yaw_deg) % 360.0
        self.pitch_deg = clamp(self.pitch_deg, MIN_PITCH_DEG, MAX_PITCH_DEG)
        self.radius = clamp(self.radius, MIN_RADIUS, MAX_RADIUS)

    def rotate(self, delta_yaw_deg: float, delta_pitch_deg: float) -> None:
        """Изменить углы yaw и pitch с соблюдением допустимых границ."""
        self.yaw_deg = (self.yaw_deg + float(delta_yaw_deg)) % 360.0
        self.pitch_deg = clamp(self.pitch_deg + float(delta_pitch_deg), MIN_PITCH_DEG, MAX_PITCH_DEG)

    def zoom(self, delta_radius: float) -> None:
        """Изменить расстояние до цели с ограничением [MIN_RADIUS, MAX_RADIUS]."""
        self.radius = clamp(self.radius + float(delta_radius), MIN_RADIUS, MAX_RADIUS)

    def reset(self) -> None:
        """Сбросить параметры камеры в значения по умолчанию."""
        self.yaw_deg = DEFAULT_YAW_DEG
        self.pitch_deg = DEFAULT_PITCH_DEG
        self.radius = DEFAULT_RADIUS
        self._apply_constraints()

    def get_eye_position(self) -> np.ndarray:
        """Вычислить мировое положение камеры (eye) из yaw, pitch и radius."""
        yaw = math.radians(self.yaw_deg)
        pitch = math.radians(self.pitch_deg)
        cos_pitch = math.cos(pitch)
        offset = np.array(
            [
                self.radius * math.sin(yaw) * cos_pitch,
                self.radius * math.sin(pitch),
                self.radius * math.cos(yaw) * cos_pitch,
            ],
            dtype=float,
        )
        return self.target + offset

    def get_basis(self) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Вернуть ортонормированный базис (right, up, forward)."""
        return compute_camera_basis(self.get_eye_position(), self.target)


def world_to_camera(points: np.ndarray, camera: OrbitCamera) -> np.ndarray:
    """Перевести мировые 3D-точки в систему координат камеры: (x_cam, y_cam, depth)."""
    pts = np.asarray(points, dtype=float)
    single_point = pts.ndim == 1
    if single_point:
        if pts.shape != (3,):
            raise ValueError("Ожидался вектор длины 3.")
        pts = pts.reshape(1, 3)
    elif pts.ndim != 2 or pts.shape[1] != 3:
        raise ValueError("Ожидался массив точек размера N x 3.")

    eye = camera.get_eye_position()
    right, up, forward = camera.get_basis()

    relative = pts - eye
    x_cam = relative @ right
    y_cam = relative @ up
    depth = relative @ forward

    result = np.column_stack((x_cam, y_cam, depth))
    return result[0] if single_point else result
