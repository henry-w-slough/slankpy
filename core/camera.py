
import math

import numpy
import pygame

from .transform import Quaternion, Transform


class Camera:

    def __init__(self, transform: Transform = Transform(), field_of_view: float = 60.0, aspect_ratio: float = 1.0, near: float = 0.1, far: float = 100.0) -> None:
        self.transform = transform
        self.field_of_view = 60.0
        self._aspect_ratio = 1.0
        self._near = 0.1
        self._far = 100.0

        self._view_matrix = numpy.identity(4, dtype=numpy.float32)
        self._projection_matrix = numpy.identity(4, dtype=numpy.float32)
        self._projection_view_matrix = numpy.identity(4, dtype=numpy.float32)

        self.field_of_view = field_of_view
        self.aspect_ratio = aspect_ratio
        self.far = far
        self.near = near
        self._update_projection_view_matrix()


    @property
    def aspect_ratio(self) -> float:
        return self._aspect_ratio


    @aspect_ratio.setter
    def aspect_ratio(self, aspect_ratio: float) -> None:
        aspect_ratio = float(aspect_ratio)
        if aspect_ratio <= 0.0:
            raise ValueError("aspect_ratio must be greater than zero")
        self._aspect_ratio = aspect_ratio


    @property
    def near(self) -> float:
        return self._near


    @near.setter
    def near(self, near: float) -> None:
        near = float(near)
        if near <= 0.0:
            raise ValueError("near must be greater than zero")
        if hasattr(self, "_far") and near >= self._far:
            raise ValueError("near must be less than far")
        self._near = near


    @property
    def far(self) -> float:
        return self._far


    @far.setter
    def far(self, far: float) -> None:
        far = float(far)
        if far <= 0.0:
            raise ValueError("far must be greater than zero")
        if hasattr(self, "_near") and far <= self._near:
            raise ValueError("far must be greater than near")
        self._far = far


    @property
    def view_matrix(self) -> numpy.ndarray:
        return self._view_matrix


    @property
    def projection_matrix(self) -> numpy.ndarray:
        return self._projection_matrix


    @property
    def projection_view_matrix(self) -> numpy.ndarray:
        return self._projection_view_matrix


    def update(self) -> None:
        self._update_projection_view_matrix()


    def _calculate_view_matrix(self) -> numpy.ndarray:
        return numpy.ascontiguousarray(
            numpy.linalg.inv(self.transform.model_matrix),
            dtype=numpy.float32,
        )


    def _calculate_projection_matrix(self) -> numpy.ndarray:

        field_of_view = math.radians(self.field_of_view)
        focal_length = 1.0 / math.tan(field_of_view / 2.0)

        return numpy.ascontiguousarray(
            numpy.array(
                (
                    (focal_length / self._aspect_ratio, 0.0, 0.0, 0.0),
                    (0.0, focal_length, 0.0, 0.0),
                    (0.0, 0.0, (self._far + self._near) / (self._near - self._far), (2.0 * self._far * self._near) / (self._near - self._far)),
                    (0.0, 0.0, -1.0, 0.0),
                ),
                dtype=numpy.float32,
            )
        )


    def _update_projection_view_matrix(self) -> None:
        self._view_matrix = self._calculate_view_matrix()
        self._projection_matrix = self._calculate_projection_matrix()
        self._projection_view_matrix = numpy.ascontiguousarray(
            self._projection_matrix @ self._view_matrix,
            dtype=numpy.float32,
        )