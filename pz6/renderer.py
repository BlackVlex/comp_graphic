"""Отрисовка 3D-осей, каркаса модели и информационной панели в PyGame."""

from typing import Optional
import numpy as np
import pygame

from camera import OrbitCamera, world_to_camera
from geometry import MeshModel
from projection import (
    PROJECTION_ORTHOGRAPHIC,
    PROJECTION_PERSPECTIVE,
    project_points,
)
from settings import (
    ACCENT_COLOR,
    AXIS_LENGTH,
    AXIS_X_COLOR,
    AXIS_Y_COLOR,
    AXIS_Z_COLOR,
    BG_COLOR,
    INFO_PANEL_WIDTH,
    MIN_DEPTH,
    ORTHO_SCALE,
    PANEL_BG_COLOR,
    PANEL_BORDER_COLOR,
    PERSPECTIVE_FOCAL,
    TEXT_PRIMARY_COLOR,
    TEXT_SECONDARY_COLOR,
    VERTEX_COLOR,
    VIEWPORT_CENTER_X,
    VIEWPORT_CENTER_Y,
    VIEWPORT_HEIGHT,
    VIEWPORT_WIDTH,
    WIREFRAME_COLOR,
)


def _load_font(size: int, bold: bool = False, mono: bool = False) -> pygame.font.Font:
    """Подобрать системный шрифт с поддержкой кириллицы, с откатом к стандартному."""
    candidates = (
        ["dejavusansmono", "consolas", "freemono", "liberationmono", "couriernew"]
        if mono
        else ["freesans", "dejavusans", "segoeui", "arial", "liberationsans", "noto"]
    )
    for name in candidates:
        matched = pygame.font.match_font(name, bold=bold)
        if matched:
            return pygame.font.Font(matched, size)
    return pygame.font.Font(None, size)


class SceneRenderer:
    """Рендерер области 3D-отрисовки и правой информационной панели."""

    def __init__(self) -> None:
        self.font_title = _load_font(22, bold=True)
        self.font_section = _load_font(16, bold=True)
        self.font_body = _load_font(15)
        self.font_mono = _load_font(15, mono=True)
        self.font_axis = _load_font(16, bold=True)
        self.viewport_rect = pygame.Rect(0, 0, VIEWPORT_WIDTH, VIEWPORT_HEIGHT)
        self.panel_rect = pygame.Rect(VIEWPORT_WIDTH, 0, INFO_PANEL_WIDTH, VIEWPORT_HEIGHT)

    def draw_axes(
        self,
        screen: pygame.Surface,
        camera: OrbitCamera,
        projection_mode: str,
    ) -> None:
        """Отрисовать мировые оси X, Y, Z через общую камеру и проекцию."""
        axis_points = np.array(
            [
                [0.0, 0.0, 0.0],
                [AXIS_LENGTH, 0.0, 0.0],
                [0.0, AXIS_LENGTH, 0.0],
                [0.0, 0.0, AXIS_LENGTH],
            ],
            dtype=float,
        )
        cam_coords = world_to_camera(axis_points, camera)
        projected = project_points(
            cam_coords,
            mode=projection_mode,
            cx=VIEWPORT_CENTER_X,
            cy=VIEWPORT_CENTER_Y,
            focal=PERSPECTIVE_FOCAL,
            ortho_scale=ORTHO_SCALE,
            min_depth=MIN_DEPTH,
        )
        origin = projected[0]
        if origin is None:
            return

        axes_meta = (
            (1, AXIS_X_COLOR, "X"),
            (2, AXIS_Y_COLOR, "Y"),
            (3, AXIS_Z_COLOR, "Z"),
        )
        for idx, color, label in axes_meta:
            end = projected[idx]
            if end is None:
                continue
            pygame.draw.line(screen, color, origin, end, 2)
            pygame.draw.circle(screen, color, end, 3)

            dx = end[0] - origin[0]
            dy = end[1] - origin[1]
            length = float(np.hypot(dx, dy))
            if length > 1e-3:
                offset_x = int(round(end[0] + 15.0 * dx / length))
                offset_y = int(round(end[1] + 15.0 * dy / length))
            else:
                offset_x, offset_y = end[0] + 12, end[1] - 12

            label_surf = self.font_axis.render(label, True, color)
            label_rect = label_surf.get_rect(center=(offset_x, offset_y))
            screen.blit(label_surf, label_rect)

    def draw_model(
        self,
        screen: pygame.Surface,
        model: MeshModel,
        world_vertices: np.ndarray,
        camera: OrbitCamera,
        projection_mode: str,
    ) -> None:
        """Отрисовать каркас модели (рёбра через pygame.draw.line)."""
        cam_coords = world_to_camera(world_vertices, camera)
        projected = project_points(
            cam_coords,
            mode=projection_mode,
            cx=VIEWPORT_CENTER_X,
            cy=VIEWPORT_CENTER_Y,
            focal=PERSPECTIVE_FOCAL,
            ortho_scale=ORTHO_SCALE,
            min_depth=MIN_DEPTH,
        )

        for i, j in model.edges:
            p1: Optional[tuple[int, int]] = projected[i]
            p2: Optional[tuple[int, int]] = projected[j]
            if p1 is not None and p2 is not None:
                pygame.draw.line(screen, WIREFRAME_COLOR, p1, p2, 2)

        for pt in projected:
            if pt is not None:
                pygame.draw.circle(screen, VERTEX_COLOR, pt, 3)

    def draw_info_panel(
        self,
        screen: pygame.Surface,
        model_name: str,
        projection_mode: str,
        camera: OrbitCamera,
        model_angle_deg: float,
        fps: float,
    ) -> None:
        """Отрисовать информационную панель с параметрами и легендой управления."""
        pygame.draw.rect(screen, PANEL_BG_COLOR, self.panel_rect)
        pygame.draw.line(
            screen,
            PANEL_BORDER_COLOR,
            (VIEWPORT_WIDTH, 0),
            (VIEWPORT_WIDTH, VIEWPORT_HEIGHT),
            2,
        )

        x = VIEWPORT_WIDTH + 22
        y = 24

        title_surf = self.font_title.render("3D Geometry Viewer", True, TEXT_PRIMARY_COLOR)
        screen.blit(title_surf, (x, y))
        y += 38

        pygame.draw.line(screen, PANEL_BORDER_COLOR, (x, y), (VIEWPORT_WIDTH + INFO_PANEL_WIDTH - 22, y), 1)
        y += 18

        projection_label = (
            "Перспективная"
            if projection_mode == PROJECTION_PERSPECTIVE
            else "Ортографическая"
            if projection_mode == PROJECTION_ORTHOGRAPHIC
            else projection_mode
        )

        section1 = self.font_section.render("Состояние сцены", True, ACCENT_COLOR)
        screen.blit(section1, (x, y))
        y += 28

        rows = [
            ("Объект:", model_name),
            ("Проекция:", projection_label),
            ("Yaw:", f"{camera.yaw_deg:6.1f}°"),
            ("Pitch:", f"{camera.pitch_deg:6.1f}°"),
            ("Radius:", f"{camera.radius:6.2f}"),
            ("Поворот Y:", f"{model_angle_deg:6.1f}°"),
            ("FPS:", f"{fps:6.1f}"),
        ]
        for label, value in rows:
            lbl_surf = self.font_body.render(label, True, TEXT_SECONDARY_COLOR)
            val_surf = self.font_mono.render(value, True, TEXT_PRIMARY_COLOR)
            screen.blit(lbl_surf, (x, y))
            screen.blit(val_surf, (x + 112, y))
            y += 28

        y += 14
        pygame.draw.line(screen, PANEL_BORDER_COLOR, (x, y), (VIEWPORT_WIDTH + INFO_PANEL_WIDTH - 22, y), 1)
        y += 18

        section2 = self.font_section.render("Оси координат", True, ACCENT_COLOR)
        screen.blit(section2, (x, y))
        y += 26

        axis_legend = [
            ("X — ось вправо", AXIS_X_COLOR),
            ("Y — ось вверх", AXIS_Y_COLOR),
            ("Z — ось к наблюдателю", AXIS_Z_COLOR),
        ]
        for text, color in axis_legend:
            pygame.draw.rect(screen, color, pygame.Rect(x, y + 5, 12, 12))
            surf = self.font_body.render(text, True, TEXT_PRIMARY_COLOR)
            screen.blit(surf, (x + 20, y))
            y += 24

        y += 14
        pygame.draw.line(screen, PANEL_BORDER_COLOR, (x, y), (VIEWPORT_WIDTH + INFO_PANEL_WIDTH - 22, y), 1)
        y += 18

        section3 = self.font_section.render("Управление", True, ACCENT_COLOR)
        screen.blit(section3, (x, y))
        y += 28

        controls = [
            ("1 / 2", "Куб / Пирамида"),
            ("ЛКМ + мышь", "Вращение камеры"),
            ("Стрелки", "Поворот камеры"),
            ("Колесо мыши", "Масштаб (radius)"),
            ("A / D", "Поворот модели Y"),
            ("P", "Смена проекции"),
            ("R", "Сброс состояния"),
            ("Esc", "Выход"),
        ]
        for key_text, desc_text in controls:
            key_surf = self.font_mono.render(key_text, True, ACCENT_COLOR)
            desc_surf = self.font_body.render(desc_text, True, TEXT_PRIMARY_COLOR)
            screen.blit(key_surf, (x, y))
            screen.blit(desc_surf, (x + 124, y))
            y += 26

    def render(
        self,
        screen: pygame.Surface,
        model: MeshModel,
        world_vertices: np.ndarray,
        camera: OrbitCamera,
        projection_mode: str,
        model_angle_deg: float,
        fps: float,
    ) -> None:
        """Отрисовать полный кадр: область 3D-визуализации и панель состояния."""
        screen.fill(BG_COLOR)

        screen.set_clip(self.viewport_rect)
        self.draw_axes(screen, camera, projection_mode)
        self.draw_model(screen, model, world_vertices, camera, projection_mode)
        screen.set_clip(None)

        self.draw_info_panel(
            screen,
            model_name=model.name,
            projection_mode=projection_mode,
            camera=camera,
            model_angle_deg=model_angle_deg,
            fps=fps,
        )
