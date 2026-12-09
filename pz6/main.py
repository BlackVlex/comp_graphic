"""Главный модуль приложения 3D Geometry Viewer: цикл PyGame, события и состояние."""

from dataclasses import dataclass, field
import pygame

from camera import OrbitCamera
from geometry import get_models
from projection import PROJECTION_ORTHOGRAPHIC, PROJECTION_PERSPECTIVE
from renderer import SceneRenderer
from settings import (
    CAMERA_KEY_ROTATION_SPEED_DEG,
    DEFAULT_MODEL_ANGLE_DEG,
    DEFAULT_MODEL_KEY,
    DEFAULT_PROJECTION_MODE,
    MODEL_ROTATION_SPEED_DEG,
    MOUSE_SENSITIVITY_DEG,
    TARGET_FPS,
    VIEWPORT_WIDTH,
    WINDOW_HEIGHT,
    WINDOW_TITLE,
    WINDOW_WIDTH,
    ZOOM_STEP,
)
from transforms3d import rotation_y_matrix, transform_vertices


@dataclass
class ViewerState:
    """Текущее состояние интерактивного 3D-просмотрщика."""

    model_key: str = DEFAULT_MODEL_KEY
    projection_mode: str = DEFAULT_PROJECTION_MODE
    model_angle_deg: float = DEFAULT_MODEL_ANGLE_DEG
    camera: OrbitCamera = field(default_factory=OrbitCamera)
    dragging: bool = False

    def reset(self) -> None:
        """Сбросить параметры сцены и камеры в исходное состояние."""
        self.model_key = DEFAULT_MODEL_KEY
        self.projection_mode = DEFAULT_PROJECTION_MODE
        self.model_angle_deg = DEFAULT_MODEL_ANGLE_DEG
        self.camera.reset()
        self.dragging = False

    def toggle_projection(self) -> None:
        """Переключить тип проекции между перспективной и ортографической."""
        if self.projection_mode == PROJECTION_PERSPECTIVE:
            self.projection_mode = PROJECTION_ORTHOGRAPHIC
        else:
            self.projection_mode = PROJECTION_PERSPECTIVE


def handle_event(event: pygame.event.Event, state: ViewerState) -> bool:
    """Обработать одно событие PyGame. Возвращает False при завершении работы."""
    if event.type == pygame.QUIT:
        return False

    if event.type == pygame.KEYDOWN:
        if event.key == pygame.K_ESCAPE:
            return False
        if event.key == pygame.K_1:
            state.model_key = "cube"
        elif event.key == pygame.K_2:
            state.model_key = "pyramid"
        elif event.key == pygame.K_p:
            state.toggle_projection()
        elif event.key == pygame.K_r:
            state.reset()

    elif event.type == pygame.MOUSEBUTTONDOWN:
        if event.button == 1 and event.pos[0] < VIEWPORT_WIDTH:
            state.dragging = True
        elif event.button == 4:
            state.camera.zoom(-ZOOM_STEP)
        elif event.button == 5:
            state.camera.zoom(ZOOM_STEP)

    elif event.type == pygame.MOUSEBUTTONUP:
        if event.button == 1:
            state.dragging = False

    elif event.type == pygame.MOUSEMOTION:
        if state.dragging:
            dx, dy = event.rel
            state.camera.rotate(
                delta_yaw_deg=-dx * MOUSE_SENSITIVITY_DEG,
                delta_pitch_deg=dy * MOUSE_SENSITIVITY_DEG,
            )

    elif event.type == pygame.MOUSEWHEEL:
        if event.y != 0:
            state.camera.zoom(-event.y * ZOOM_STEP)

    return True


def update_continuous_controls(state: ViewerState, pressed_keys: pygame.key.ScancodeWrapper, dt: float) -> None:
    """Обновить непрерывное вращение модели и камеры по удержанию клавиш."""
    if dt <= 0.0:
        return

    if pressed_keys[pygame.K_a]:
        state.model_angle_deg = (state.model_angle_deg - MODEL_ROTATION_SPEED_DEG * dt) % 360.0
    if pressed_keys[pygame.K_d]:
        state.model_angle_deg = (state.model_angle_deg + MODEL_ROTATION_SPEED_DEG * dt) % 360.0

    delta_yaw = 0.0
    delta_pitch = 0.0
    if pressed_keys[pygame.K_LEFT]:
        delta_yaw -= CAMERA_KEY_ROTATION_SPEED_DEG * dt
    if pressed_keys[pygame.K_RIGHT]:
        delta_yaw += CAMERA_KEY_ROTATION_SPEED_DEG * dt
    if pressed_keys[pygame.K_UP]:
        delta_pitch += CAMERA_KEY_ROTATION_SPEED_DEG * dt
    if pressed_keys[pygame.K_DOWN]:
        delta_pitch -= CAMERA_KEY_ROTATION_SPEED_DEG * dt

    if delta_yaw != 0.0 or delta_pitch != 0.0:
        state.camera.rotate(delta_yaw, delta_pitch)


def compute_world_vertices(model_vertices, model_angle_deg: float):
    """Вычислить мировые координаты вершин из исходных данных и матрицы 4x4."""
    model_matrix = rotation_y_matrix(model_angle_deg)
    return transform_vertices(model_vertices, model_matrix)


def main() -> None:
    """Точка входа интерактивного приложения 3D Geometry Viewer."""
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption(WINDOW_TITLE)
    clock = pygame.time.Clock()

    models = get_models()
    state = ViewerState()
    renderer = SceneRenderer()

    running = True
    while running:
        dt = clock.tick(TARGET_FPS) / 1000.0

        for event in pygame.event.get():
            if not handle_event(event, state):
                running = False
                break

        if not running:
            break

        pressed_keys = pygame.key.get_pressed()
        update_continuous_controls(state, pressed_keys, dt)

        active_model = models[state.model_key]
        world_vertices = compute_world_vertices(active_model.vertices, state.model_angle_deg)

        renderer.render(
            screen=screen,
            model=active_model,
            world_vertices=world_vertices,
            camera=state.camera,
            projection_mode=state.projection_mode,
            model_angle_deg=state.model_angle_deg,
            fps=clock.get_fps(),
        )
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
