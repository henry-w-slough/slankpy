import moderngl
from enum import Enum
from typing import Any, cast
import numpy
import struct
from .. import log


#using enum for uniform values removes
#unnecessary magic string usage during program uniform setting
class Uniform(Enum):
    Color = "u_color"
    Model = "u_model"
    ProjectionView = "u_projection_view"



VERTEX_SHADER_TEMPLATE = """
    #version 330

    uniform mat4 u_model;
    uniform mat4 u_projection_view;

    in vec3 in_position;

    void main() {
        gl_Position = u_projection_view * u_model * vec4(in_position, 1.0);
    }
"""

FRAGMENT_SHADER_TEMPLATE = """
    #version 330

    uniform vec4 u_color;

    out vec4 frag_color;

    void main() {
        frag_color = u_color;
    }
"""


class Material:

    _fragment_shader = FRAGMENT_SHADER_TEMPLATE


    def __init__(self, context: moderngl.Context, fragment_shader: str = FRAGMENT_SHADER_TEMPLATE, vertex_shader: str = VERTEX_SHADER_TEMPLATE, log: log.Log = log.Log("SlankPy::Material")) -> None:

        self._log = log

        self._vertex_shader = vertex_shader
        self._fragment_shader = fragment_shader
        
        self._program = context.program(
            vertex_shader=self._vertex_shader,
            fragment_shader=self._fragment_shader,
        )
        self._program[Uniform.Color.value] = (1.0, 1.0, 1.0, 1.0)


    def get_uniform(self, name: str) -> moderngl.Uniform:

        try:
            uniform = self._program[name]

            if not isinstance(uniform, moderngl.Uniform):
                self._log.new(
                    f"A non-uniform value was found when attemping to get uniform of name '{name}'"
                )
                raise ValueError(f"A non-uniform value was found when attemping to get uniform of name '{name}'")
            
            return uniform
        
        except KeyError as exc:
            self._log.new(
                f"Uniform of name '{name}' does not exist: {exc}",
                log.Severity.ERROR
            )
            raise


    @property
    def program(self) -> moderngl.Program:
        return self._program


    def set_uniform(self, name: str, value: Any) -> None:

        try:
            if isinstance(value, numpy.ndarray) and value.size == 16:
                matrix = numpy.ascontiguousarray(value.reshape(4, 4).T, dtype=numpy.float32)
                self.get_uniform(name).write(matrix.tobytes())
            else:
                self._program[name] = value

        except KeyError as exc:
            self._log.new(
                f"Program received invalid uniform name of {name} while attemping to set it: {exc}",
                log.Severity.ERROR
            )
            raise
        except TypeError as exc:
            self._log.new(
                f"Uniform '{name}' received an incompatible data type for value {value}: {exc}",
                log.Severity.ERROR
            )
            raise
        except ValueError as exc:
            self._log.new(
                f"Uniform '{name}' received a value with an invalid length or dimensions: {value}: {exc}",
                log.Severity.ERROR
            )
            raise
        except struct.error as exc:
            self._log.new(
                f"Uniform '{name}' could not be packed for value {value}: {exc}",
                log.Severity.ERROR
            )
            raise


    def set_projection_view_matrix(self, value: numpy.ndarray) -> None:
        self.set_uniform(Uniform.ProjectionView.value, value)


    def set_model_matrix(self, value: numpy.ndarray) -> None:
        self.set_uniform(Uniform.Model.value, value)


    def set_color(self, value: tuple[float, float, float, float]) -> None:
        self.set_uniform(Uniform.Color.value, value)