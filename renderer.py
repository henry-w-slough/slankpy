import moderngl
from enum import Enum
from dataclasses import dataclass

from .core.material import Material
from .core.mesh import Mesh
from .core.transform import Transform
from .core.camera import Camera

from . import log


@dataclass(frozen=True, slots=True)
class VAOKey:
    vbo: int
    program: int
    ibo: int | None


class Mode(Enum):
    Point = moderngl.POINTS
    Line = moderngl.LINES
    LineLoop = moderngl.LINE_LOOP
    LineStrip = moderngl.LINE_STRIP
    Triangle = moderngl.TRIANGLES
    TriangleStrip = moderngl.TRIANGLE_STRIP
    TriangleFan = moderngl.TRIANGLE_FAN


class Renderer:


    def _create_vao(self, mesh: Mesh, material: Material) -> moderngl.VertexArray:

        content = [(mesh.vbo, "3f", "in_position")]

        if mesh.ibo is None:
            return self._context.vertex_array(
                material.program,
                content
            )

        return self._context.vertex_array(
            material.program,
            content,
            index_buffer=mesh.ibo,
            index_element_size=mesh.index_element_size
        )


    def clear_vaos(self) -> None:
        for vao in self._vao_cache.values():
            vao.release()
        self._vao_cache.clear()


    def clear(self) -> None:
        self._context.clear(
            self.background_color[0],
            self.background_color[1],
            self.background_color[2],
            depth=1.0,
        )


    def render(self, mesh: Mesh, material: Material, transform: Transform, camera: Camera, mode: Mode = Mode.Triangle) -> None:

        vao_key = VAOKey(
            vbo = int(mesh.vbo.glo),
            ibo = int(mesh.ibo.glo) if mesh.ibo is not None else None,
            program = int(material.program.glo)
        )

        vao = self._vao_cache.get(vao_key)
        if vao is None:
            vao = self._create_vao(mesh, material)
            self._vao_cache[vao_key] = vao

        material.set_model_matrix(transform.model_matrix)
        material.set_projection_view_matrix(camera.projection_view_matrix)

        vao.render(mode=mode.value)


    def __init__(self, log: log.Log = log.Log("SlankPy::Renderer")) -> None:

        self._log = log

        self._context = moderngl.get_context()

        self.background_color: tuple[float, float, float] = (0, 0, 0)
        self._context.enable(moderngl.DEPTH_TEST)

        self._vao_cache: dict[VAOKey, moderngl.VertexArray] = {}


    @property
    def context(self) -> moderngl.Context:
        return self._context