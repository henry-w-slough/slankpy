import moderngl
from enum import Enum

from .core.material import Material
from .core.mesh import Mesh
from .core.transform import Transform


class Mode(Enum):
    Point = moderngl.POINTS
    Line = moderngl.LINES
    LineLoop = moderngl.LINE_LOOP
    LineStrip = moderngl.LINE_STRIP
    Triangle = moderngl.TRIANGLES
    TriangleStrip = moderngl.TRIANGLE_STRIP
    TriangleFan = moderngl.TRIANGLE_FAN


class Renderer:


    def clear(self) -> None:
        self._context.clear(
            self.background_color[0],
            self.background_color[1],
            self.background_color[2]
        )


    def render(self, mesh: Mesh, material: Material, transform: Transform, mode: Mode = Mode.Triangle) -> None:

        #creating the vao either with indexing or default non-indexing
        if mesh.ibo is not None:    
            vao = self._context.vertex_array(
                material.program,
                #context for used vbos - buffer, attributes
                content=[(mesh.vbo, "3f", "in_position")],
                index_buffer=mesh.ibo,
                index_element_size=mesh.index_element_size
            )
        else:
            vao = self._context.vertex_array(
                material.program,
                content=[(mesh.vbo, "3f", "in_position")]
            )

        material.get_uniform("u_model").write(transform.model_matrix.T.tobytes())

        vao.render(mode=mode.value)


    def __init__(self) -> None:

        self._context = moderngl.get_context()

        self.background_color: tuple[int, int, int] = (0, 0, 0)


    @property
    def context(self) -> moderngl.Context:
        return self._context