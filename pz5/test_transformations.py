"""Автотесты (Задание 10). Запускается без PyGame."""
import numpy as np
from transformations import (
    translation, scale, rotation, shear, reflection, around_pivot,
    transform_points, point_in_polygon,
)


def approx(a, b, tol=1e-9):
    return np.allclose(a, b, atol=tol)


def run_tests():
    # 1. Перенос
    p = np.array([20.0, 10.0, 1.0])
    assert approx(translation(120, 60) @ p, [140, 70, 1])

    # 2. Масштаб
    assert approx(scale(2, 0.5) @ p, [40, 5, 1])

    # 3. Поворот +90° (Y вниз)
    assert approx(rotation(90) @ np.array([20, 0, 1.0]), [0, 20, 1])
    assert approx(rotation(180) @ np.array([10, 0, 1.0]), [-10, 0, 1])
    assert approx(rotation(360) @ np.array([10, 0, 1.0]), [10, 0, 1])

    # 4. Shear X
    assert approx(shear(0.5, 0) @ np.array([20, 40, 1.0]), [40, 40, 1])
    # Shear Y
    assert approx(shear(0, 0.5) @ np.array([20, 40, 1.0]), [20, 50, 1])

    # 5. Порядок композиции (проверочный пример)
    T = translation(120, 60)
    R = rotation(90)
    p20 = np.array([20.0, 0.0, 1.0])
    assert approx((T @ R) @ p20, [120, 80, 1])
    assert approx((R @ T) @ p20, [-60, 140, 1])

    # 6. Вращение вокруг pivot
    pivot = (100.0, 100.0)
    Mp = around_pivot(rotation(90), pivot)
    assert approx(Mp @ np.array([140, 100, 1.0]), [100, 140, 1])
    # pivot неподвижен
    assert approx(Mp @ np.array([100, 100, 1.0]), [100, 100, 1])

    # 7. Обратная матрица
    M = translation(50, 30) @ rotation(30) @ scale(2, 0.5)
    orig = np.array([12.5, -8.0, 1.0])
    tr = M @ orig
    rec = np.linalg.inv(M) @ tr
    assert approx(rec, orig)

    # 8. Двойное отражение = тождество
    p8 = np.array([13.0, 7.0, 1.0])
    Fx = reflection('x')
    Fy = reflection('y')
    assert approx(Fx @ Fx @ p8, p8)
    assert approx(Fy @ Fy @ p8, p8)

    # 9. transform_points (N×2)
    pts = np.array([[0, 0], [10, 0], [10, 10]], dtype=float)
    out = transform_points(pts, translation(5, 7))
    assert approx(out, [[5, 7], [15, 7], [15, 17]])

    # 10. Hit-test полигона
    square = np.array([[0, 0], [10, 0], [10, 10], [0, 10]], dtype=float)
    assert point_in_polygon((5, 5), square)
    assert not point_in_polygon((15, 5), square)
    assert not point_in_polygon((-1, 5), square)
    assert not point_in_polygon((5, 15), square)

    print("All tests passed.")


if __name__ == "__main__":
    run_tests()