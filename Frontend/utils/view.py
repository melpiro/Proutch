
from pyglet.math import Mat4


class View:
    def __init__(self, window, center=(0.0, 0.0), size=(800.0, 600.0)):
        self.center = list(center)
        self.size = list(size)
        self.window = window

    def setCenter(self, x, y):
        self.center = [float(x), float(y)]

    def setSize(self, width, height):
        self.size = [float(width), float(height)]

    def move(self, x, y):
        self.center[0] += x
        self.center[1] += y

    def zoom(self, factor):
        if factor <= 0:
            raise ValueError("Zoom factor must be positive")

        self.size[0] *= factor
        self.size[1] *= factor

    def set_bounds(self, rect):
        left, bottom, width, height = rect

        self.center[0] = left + width / 2
        self.center[1] = bottom + height / 2

        window_width, window_height = self.window.get_size()

        window_ratio = window_width / window_height
        rect_ratio = width / height

        if rect_ratio > window_ratio:
            # Rectangle is wider: fit horizontally
            view_width = width
            view_height = width / window_ratio
        else:
            # Rectangle is taller: fit vertically
            view_height = height
            view_width = height * window_ratio

        self.setSize(view_width, view_height)


    def getProjection(self):
        cx, cy = self.center
        width, height = self.size

        left = cx - width / 2
        right = cx + width / 2
        bottom = cy - height / 2
        top = cy + height / 2

        return Mat4.orthogonal_projection(
            left, right,
            bottom, top,
            -1.0, 1.0
        )

    def apply(self):
        self.window.projection = self.getProjection()
        self.window.view = Mat4()

    def get_zoom_factor(self):
        """Get the zoom factor relative to the initial size (800x600)."""
        return self.size[0] / self.window.width

    def screen_to_world(self, x, y):
        """Convert Pyglet screen coordinates (bottom-left) to world coordinates."""
        window_width, window_height = self.window.get_size()

        world_x = self.center[0] + (
            x / window_width - 0.5
        ) * self.size[0]

        world_y = self.center[1] + (
            y / window_height - 0.5
        ) * self.size[1]

        return world_x, world_y

    def world_to_screen(self, x, y):
        """Convert world coordinates to Pyglet screen coordinates (bottom-left)."""
        window_width, window_height = self.window.get_size()

        screen_x = (
            (x - self.center[0]) / self.size[0] + 0.5
        ) * window_width

        screen_y = (
            (y - self.center[1]) / self.size[1] + 0.5
        ) * window_height

        return screen_x, screen_y
