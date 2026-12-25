import moderngl
from core.material import Material
from core.mesh import Mesh
from core.transform import Transform

class Renderer:


    def render(self) -> None:
        pass


    def __init__(self, context: moderngl.Context) -> None:

        self._context = context