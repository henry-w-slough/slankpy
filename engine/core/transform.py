import math
from dataclasses import dataclass
import pygame
import numpy


@dataclass(frozen=True)
class Quaternion:

    x: float = 0.0
    y: float = 0.0
    z: float = 0.0
    w: float = 1.0


    def euler(self) -> pygame.math.Vector3:
        #quaternion to euler angles
        sin_x_cos_y = 2.0 * (self.w * self.x + self.y * self.z)
        cos_x_cos_y = 1.0 - 2.0 * (self.x * self.x + self.y * self.y)
        x = math.atan2(sin_x_cos_y, cos_x_cos_y)

        sin_y = max(-1.0, min(1.0, 2.0 * (self.w * self.y - self.z * self.x)))
        y = math.asin(sin_y)

        sin_z_cos_y = 2.0 * (self.w * self.z + self.x * self.y)
        cos_z_cos_y = 1.0 - 2.0 * (self.y * self.y + self.z * self.z)
        z = math.atan2(sin_z_cos_y, cos_z_cos_y)

        return pygame.Vector3(math.degrees(x), math.degrees(y), math.degrees(z))


    def __mul__(self, other: "Quaternion") -> "Quaternion":
        #returns the multiplied Quaternion instance
        return Quaternion(
            self.w * other.x + self.x * other.w + self.y * other.z - self.z * other.y,
            self.w * other.y - self.x * other.z + self.y * other.w + self.z * other.x,
            self.w * other.z + self.x * other.y - self.y * other.x + self.z * other.w,
            self.w * other.w - self.x * other.x - self.y * other.y - self.z * other.z,
        )


class Transform:

    def __init__(self) -> None:
        
        self.position = pygame.Vector3()
        self.scale = pygame.Vector3(1, 1, 1)
        self.rotation = Quaternion()


    @property
    def model_matrix(self) -> numpy.ndarray:
        quaternion = self.rotation
        length_squared = (
            quaternion.x * quaternion.x
            + quaternion.y * quaternion.y
            + quaternion.z * quaternion.z
            + quaternion.w * quaternion.w
        )
        if length_squared == 0.0:
            quaternion = Quaternion()
            length_squared = 1.0

        inverse_length = 1.0 / math.sqrt(length_squared)
        x = quaternion.x * inverse_length
        y = quaternion.y * inverse_length
        z = quaternion.z * inverse_length
        w = quaternion.w * inverse_length

        x2 = x + x
        y2 = y + y
        z2 = z + z

        xx = x * x2
        xy = x * y2
        xz = x * z2
        yy = y * y2
        yz = y * z2
        zz = z * z2
        wx = w * x2
        wy = w * y2
        wz = w * z2

        scale_x = self.scale.x
        scale_y = self.scale.y
        scale_z = self.scale.z

        return numpy.array(
            [
                [(1.0 - (yy + zz)) * scale_x, (xy - wz) * scale_y, (xz + wy) * scale_z, self.position.x],
                [(xy + wz) * scale_x, (1.0 - (xx + zz)) * scale_y, (yz - wx) * scale_z, self.position.y],
                [(xz - wy) * scale_x, (yz + wx) * scale_y, (1.0 - (xx + yy)) * scale_z, self.position.z],
                [0.0, 0.0, 0.0, 1.0],
            ],
            dtype=numpy.float32,
        )