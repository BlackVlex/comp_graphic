"""Отрисовка 3D-осей, каркасных и закрашенных моделей и информационной панели в PyGame."""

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
    AMBIENT_LIGHT,
    AXIS_LENGTH,
    AXIS_X_COLOR,
    AXIS_Y_COLOR,
    AXIS_Z_COLOR,
    BG_COLOR,
    ERROR_COLOR,
    FACE_BASE_COLOR,
    FACE_OUTLINE_COLOR,
    INFO_PANEL_WIDTH,
    LIGHT_DIRECTION,
    MIN_DEPTH,
    ORTHO_SCALE,
    PANEL_BG_COLOR,
    PANEL_BORDER_COLOR,
    PERSPECTIVE_FOCAL,
    RENDER_MODE_SOLID,
    TEXT_PRIMARY_COLOR,
    TEXT_SECONDARY_COLOR,
    VERTEX_COLOR,
    VIEWPORT_CENTER_X,
    VIEWPORT_CENTER_Y,
    VIEWPORT_HEIGHT,
    VIEWPORT_WIDTH,
    WIREFRAME_COLOR,
)
from shading import prepare_render_faces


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
        self.font_title = _load_font(21, bold=True)
        self.font_section = _load_font(15, bold=True)
        self.font_body = _load_font(14)
        self.font_mono = _load_font(14, mono=True)
        self.font_axis = _load_font(15, bold=True)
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
        render_mode: str,
        culling_enabled: bool,
        shading_enabled: bool,
    ) -> None:
        """Отрисовать модель в каркасном режиме или закрашенными треугольниками."""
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

        if render_mode == RENDER_MODE_SOLID:
            render_queue = prepare_render_faces(
                world_vertices=world_vertices,
                cam_coords=cam_coords,
                projected_points=projected,
                faces=model.faces,
                camera_eye=camera.get_eye_position(),
                base_color=FACE_BASE_COLOR,
                to_light=np.array(LIGHT_DIRECTION, dtype=float),
                ambient=AMBIENT_LIGHT,
                culling_enabled=culling_enabled,
                shading_enabled=shading_enabled,
                min_depth=MIN_DEPTH,
            )
            for _, points_2d, face_color in render_queue:
                pygame.draw.polygon(screen, face_color, points_2d)
                pygame.draw.polygon(screen, FACE_OUTLINE_COLOR, points_2d, width=1)
        else:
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
        model: MeshModel,
        projection_mode: str,
        render_mode: str,
        culling_enabled: bool,
        shading_enabled: bool,
        camera: OrbitCamera,
        model_angle_deg: float,
        fps: float,
    ) -> None:
        """Отрисовать информационную панель с параметрами сцены и легендой управления."""
        pygame.draw.rect(screen, PANEL_BG_COLOR, self.panel_rect)
        pygame.draw.line(
            screen,
            PANEL_BORDER_COLOR,
            (VIEWPORT_WIDTH, 0),
            (VIEWPORT_WIDTH, VIEWPORT_HEIGHT),
            2,
        )

        x = VIEWPORT_WIDTH + 20
        right_edge = VIEWPORT_WIDTH + INFO_PANEL_WIDTH - 20
        val_x = x + 150
        y = 18

        title_surf = self.font_title.render("3D Geometry Viewer", True, TEXT_PRIMARY_COLOR)
        screen.blit(title_surf, (x, y))
        y += 32

        pygame.draw.line(screen, PANEL_BORDER_COLOR, (x, y), (right_edge, y), 1)
        y += 12

        projection_label = (
            "Перспективная"
            if projection_mode == PROJECTION_PERSPECTIVE
            else "Ортографическая"
            if projection_mode == PROJECTION_ORTHOGRAPHIC
            else projection_mode
        )
        render_label = "Закраска" if render_mode == RENDER_MODE_SOLID else "Каркас"
        culling_label = "Вкл" if culling_enabled else "Выкл"
        shading_label = "Вкл" if shading_enabled else "Выкл"

        section1 = self.font_section.render("Состояние сцены", True, ACCENT_COLOR)
        screen.blit(section1, (x, y))
        y += 24

        rows = [
            ("Модель:", model.name),
            ("Вершин / Граней:", f"{len(model.vertices)} / {len(model.faces)}"),
            ("Отображение:", render_label),
            ("Проекция:", projection_label),
            ("Back-face culling:", culling_label),
            ("Flat shading:", shading_label),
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
            screen.blit(val_surf, (val_x, y))
            y += 23

        y += 8
        pygame.draw.line(screen, PANEL_BORDER_COLOR, (x, y), (right_edge, y), 1)
        y += 12

        section2 = self.font_section.render("Оси координат", True, ACCENT_COLOR)
        screen.blit(section2, (x, y))
        y += 23

        axis_legend = [
            ("X — ось вправо", AXIS_X_COLOR),
            ("Y — ось вверх", AXIS_Y_COLOR),
            ("Z — ось к наблюдателю", AXIS_Z_COLOR),
        ]
        for text, color in axis_legend:
            pygame.draw.rect(screen, color, pygame.Rect(x, y + 4, 11, 11))
            surf = self.font_body.render(text, True, TEXT_PRIMARY_COLOR)
            screen.blit(surf, (x + 18, y))
            y += 21

        y += 8
        pygame.draw.line(screen, PANEL_BORDER_COLOR, (x, y), (right_edge, y), 1)
        y += 12

        section3 = self.font_section.render("Управление", True, ACCENT_COLOR)
        screen.blit(section3, (x, y))
        y += 24

        controls = [
            ("1 / 2", "Куб / OBJ-модель"),
            ("W", "Каркас / Закраска"),
            ("C", "Back-face culling"),
            ("L", "Flat shading (свет)"),
            ("P", "Смена проекции"),
            ("ЛКМ + мышь", "Вращение камеры"),
            ("Колесо мыши", "Масштаб (radius)"),
            ("A / D", "Поворот модели Y"),
            ("Стрелки", "Поворот камеры"),
            ("R", "Сброс состояния"),
            ("Esc", "Выход"),
        ]
        for key_text, desc_text in controls:
            key_surf = self.font_mono.render(key_text, True, ACCENT_COLOR)
            desc_surf = self.font_body.render(desc_text, True, TEXT_PRIMARY_COLOR)
            screen.blit(key_surf, (x, y))
            screen.blit(desc_surf, (x + 118, y))
            y += 22

    def render(
        self,
        screen: pygame.Surface,
        model: MeshModel,
        world_vertices: np.ndarray,
        camera: OrbitCamera,
        projection_mode: str,
        render_mode: str,
        culling_enabled: bool,
        shading_enabled: bool,
        model_angle_deg: float,
        fps: float,
        status_message: str = "",
    ) -> None:
        """Отрисовать полный кадр: область 3D-визуализации и панель состояния."""
        screen.fill(BG_COLOR)

        screen.set_clip(self.viewport_rect)
        self.draw_axes(screen, camera, projection_mode)
        self.draw_model(
            screen=screen,
            model=model,
            world_vertices=world_vertices,
            camera=camera,
            projection_mode=projection_mode,
            render_mode=render_mode,
            culling_enabled=culling_enabled,
            shading_enabled=shading_enabled,
        )
        if status_message:
            msg_surf = self.font_body.render(status_message, True, ERROR_COLOR)
            screen.blit(msg_surf, (20, VIEWPORT_HEIGHT - 34))
        screen.set_clip(None)

        self.draw_info_panel(
            screen=screen,
            model=model,
            projection_mode=projection_mode,
            render_mode=render_mode,
            culling_enabled=culling_enabled,
            shading_enabled=shading_enabled,
            camera=camera,
            model_angle_deg=model_angle_deg,
            fps=fps,
        )
