import numpy
import moderngl


class Mesh: 

    #as for other methods of loading vertices, they should be
    #loaded in a classmethod decorated function with the logic
    #all converting data to self._vertices numpy array.

    def __init__(self, context: moderngl.Context, vertices: numpy.typing.NDArray, indices: numpy.typing.NDArray | None = None) -> None:

        self._vertices = numpy.ascontiguousarray(vertices, dtype=numpy.float32)
        self._indices: numpy.typing.NDArray | None = None

        #for future, this should be changed for a generally more efficient way
        #of vbo organization
        self._vbo = context.buffer(self._vertices.tobytes())

        self._ibo: moderngl.Buffer | None = None
        if indices is not None:
            self._indices = numpy.ascontiguousarray(indices, dtype=numpy.uint32)
            self._ibo = context.buffer(self._indices.tobytes())


    @property
    def index_element_size(self) -> int:
        if self._indices is None:
            return 0
        #the size of an element in the array = the size of the element in the buffer
        return int(self._indices.dtype.itemsize)


    @property
    def ibo(self) -> moderngl.Buffer | None:
        return self._ibo


    @property
    def vbo(self) -> moderngl.Buffer:
        return self._vbo




    