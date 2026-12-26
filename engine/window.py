import pygame
from pathlib import Path
import moderngl

from .. import log


class Window:


    def update(self) -> None:

        #polling the event loop
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.is_running = False
        
        pygame.display.flip()
        self._clock.tick(self._max_fps)


    def __init__(self, width: int, height: int, max_fps: int = 60, vsync: bool = False, log: log.Log = log.Log("SlankPy::Window")) -> None:
        
        self._log = log

        pygame.init()

        pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MAJOR_VERSION, 3)
        pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MINOR_VERSION, 3)
        pygame.display.gl_set_attribute(
            pygame.GL_CONTEXT_PROFILE_MASK,
            pygame.GL_CONTEXT_PROFILE_CORE,
        )

        #flags are necessary for gl use
        self._screen = pygame.display.set_mode((width, height), pygame.OPENGL | pygame.DOUBLEBUF, vsync=vsync)
        self._width: int = width
        self._height: int = height

        self._clock = pygame.time.Clock()
        self._max_fps: int = max_fps

        self.is_running = True

        self._context = moderngl.create_context(require=330)


    @property
    def context(self) -> moderngl.Context:
        return self._context


    def set_icon(self, icon_path: str) -> None:
        path = Path(icon_path)

        if not path.is_file():
            self._log.new(
                f"Attempted to set icon image to nonexistent path: '{icon_path}'",
                log.Severity.ERROR
            )
            return

        try:
            icon = pygame.image.load(str(path))
        except (pygame.error, OSError):
            self._log.new(
                f"Attempted to set icon to invalid image path: '{icon_path}'",
                log.Severity.ERROR
            )
            return

        pygame.display.set_icon(icon)


    @property
    def fps(self) -> float:
        return self._clock.get_fps()


    @property
    def caption(self) -> str:
        return pygame.display.get_caption()[0]


    @caption.setter 
    def caption(self, caption: str) -> None:
        pygame.display.set_caption(caption)


    @property
    def max_fps(self) -> int:
        return self._max_fps


    @max_fps.setter
    def max_fps(self, max_fps: int) -> None:
        self._max_fps = max_fps


    @property
    def width(self) -> int:
        return self._width


    @property
    def height(self) -> int:
        return self._height