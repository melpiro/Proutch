import pyglet

from pyglet.math import Mat4, Vec3
from pyglet.text.layout import base as layout_base
from Frontend.utils import make_gl_nearest


class ScalableLabel(pyglet.text.Label):
    """Label with its own scale.

    The shader scales the position too: to place the label at a screen point,
    set x = screen_x / scale_factor and y = screen_y / scale_factor.
    Draw it with label.draw(), not through a shared Batch.
    """

    def __init__(self, *args, **kwargs):
        self.scale_factor = 1.0

        vertex_source = layout_base.layout_vertex_source
        fragment_source = layout_base.layout_fragment_source

        vertex_source = vertex_source.replace(
            "    void main()",
            "    uniform mat4 scale_transform;\n\n"
            "    void main()",
            1
        )
        vertex_source = vertex_source.replace(
            "m_rotation * vec4(position + view_translation + v_anchor, 1.0)",
            "m_rotation * scale_transform * "
            "vec4(position + view_translation + v_anchor, 1.0)",
            1
        )

        # pyglet caches programs: all the labels share this one.
        self._scale_program = pyglet.gl.current_context.create_program(
            (vertex_source, "vertex"),
            (fragment_source, "fragment")
        )
        kwargs["program"] = self._scale_program

        super().__init__(*args, **kwargs)

    def set_scale(self, scale_factor: float):
        self.scale_factor = float(scale_factor)

    def draw(self):
        # The program is shared, so set our scale just before drawing.
        self._scale_program["scale_transform"] = Mat4.from_scale(
            Vec3(self.scale_factor, self.scale_factor, 1.0)
        )
        super().draw()




class Button():

    def __init__(self, text: str, sprite_path: str):
        self.text = text
        self.sprite_path = sprite_path

        self.texture = pyglet.image.load(sprite_path)
        self.texture_clicked = self.texture.get_region(self.texture.width // 2, 0, self.texture.width // 2, self.texture.height)
        make_gl_nearest()
        self.texture_unclicked = self.texture.get_region(0, 0, self.texture.width // 2, self.texture.height)
        make_gl_nearest()
        self.sprite = pyglet.sprite.Sprite(self.texture_unclicked)


        self.label = ScalableLabel(
            text,
            font_name="VHS Gothic",
            font_size=12,
            x=0,
            y=0,
            anchor_x="center",
            anchor_y="center",
            color=(66, 30, 2, 255),
        )

        self.x = 0
        self.y = 0
        self.width = self.sprite.width
        self.height = self.sprite.height
        self.hover = False
        self.pressed = False

    def contains(self, x: float, y: float) -> bool:
        if (self.x <= x <= self.x + self.sprite.width and
                self.y <= y <= self.y + self.sprite.height):
            self.hover = True
            return True
        else:
            self.hover = False
            self.pressed = False
            self.sprite.image = self.texture_unclicked
            self._update_pos()
            return False

    def press(self, x: float, y: float) -> bool:
        if self.contains(x, y):
            self.sprite.image = self.texture_clicked
            self.pressed = True
            self._update_pos()
            return True
        else:
            self.sprite.image = self.texture_unclicked
            self.pressed = False
            self._update_pos()
            return False

    def release(self, x: float, y: float) -> bool:
        if self.contains(x, y):
            self.sprite.image = self.texture_unclicked
            self.pressed = False
            self._update_pos()
            return True
        else:
            self.sprite.image = self.texture_unclicked
            self.pressed = False
            self._update_pos()
            return False

    def set_position(self, x: float, y: float):
        self.x = x
        self.y = y
        self.sprite.x = x
        self.sprite.y = y
        self._update_pos()

    def set_scale(self, scale_factor: float):
        self.sprite.scale_x = scale_factor
        self.sprite.scale_y = scale_factor
        self._update_pos()

        self.label.set_scale(scale_factor * 0.7)
        self._update_pos()


    def _update_pos(self):
        shift_y = 0
        if not self.pressed:
            shift_y = 3 * self.sprite.scale_y

        self.label.x = self.sprite.x + self.texture_clicked.width *  self.sprite.scale_x / 2
        self.label.y = self.sprite.y + self.texture_clicked.height *  self.sprite.scale_x / 2 + shift_y


    def draw(self):
        self.sprite.draw()
        self.label.draw()