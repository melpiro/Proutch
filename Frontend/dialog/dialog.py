
import pyglet

from Frontend.dialog.scalabeLabel import ScalableLabel, Button
from Frontend.utils.view import View
from Frontend.utils import make_gl_nearest
import time


class Dialog:
    def __init__(self, font_size: int = 12):
        self.text = ""
        self.font_size = font_size

        self.title_scale = 1.0 / 2.0
        self.text_scale = 1.0 / 3.0
        self.padding = 15

        # Typewriter animation
        self.typing_start = 0
        self.typing_speed = 100 # characters per second
        self.is_open = False

        path = "./_resources/Ui/dialog.png"
        self.texture = pyglet.image.load(path)
        self.sprite = pyglet.sprite.Sprite(self.texture)

        make_gl_nearest()

        self.texture_width = self.texture.width
        self.texture_height = self.texture.height


        self.title = ScalableLabel(
            "Courrier :",
            font_name="VHS Gothic",
            font_size=self.font_size,
            x=0,
            y=0,
            anchor_x="left",
            anchor_y="top",
            multiline=True,
            color=(66, 30, 2, 255),
            width=self.texture_width / self.title_scale - 2 * self.padding
        )

        self.label = ScalableLabel(
            self.text,
            font_name="VHS Gothic",
            font_size=self.font_size,
            x=0,
            y=0,
            anchor_x="left",
            anchor_y="top",
            multiline=True,
            color=(66, 30, 2, 255),
            width=self.texture_width / self.text_scale - 2 * self.padding
        )
        self.shadow_x = 1.5
        self.shadow_y = -1.5

        # Store the complete dialogue height.
        self.text_width = self.label.content_width
        self.text_height = self.label.content_height


        letter_texture = pyglet.image.load("./_resources/Ui/letter.png")
        self.letter_sprite = pyglet.sprite.Sprite(letter_texture)
        make_gl_nearest()


        self.button = Button("Continuer", "./_resources/Ui/button.png")

    def init(self, view: View):
        self.view = view
        self.update_position(view)

    def mouse_moved(self, x: float, y: float):
        if not self.is_open:
            return False
        return self.button.contains(x, y)

    def mouse_left_press(self, x: float, y: float):
        if not self.is_open:
            return
        return self.button.press(x, y)

    def mouse_left_release(self, button, x: float, y: float):
        if not self.is_open:
            return
        if button != 1:
            return
        return self.button.release(x, y)

    def update_position(self, view):
        self.view = view
        factor = view.size[0] / view.window.width / 0.2

        self.sprite.update(
            x=view.center[0] - self.texture_width * factor / 2,
            y=view.center[1] - self.texture_height * factor / 2,
        )
        self.sprite.scale_x = factor
        self.sprite.scale_y = factor


        self.title.set_scale(factor * self.title_scale)
        self.title.x = view.center[0] - (self.title.content_width - 30) * factor * self.title_scale / 2
        self.title.y = view.center[1] + (self.texture_height / 2.0 - self.padding / 2.0) * factor

        self.label.set_scale(factor * self.text_scale)

        scaled_width = self.text_width * factor * self.text_scale
        scaled_height = self.text_height * factor * self.text_scale

        self.label.x = view.center[0] - scaled_width / 2
        self.label.y = view.center[1] + scaled_height / 2

        self.letter_sprite.x = view.center[0] - (self.texture_width / 2 - 8) * factor
        self.letter_sprite.y = view.center[1] - (20 - self.texture_height / 2) * factor
        self.letter_sprite.scale_x = factor
        self.letter_sprite.scale_y = factor

        self.button.set_scale(factor * 0.5)
        self.button.set_position(
            view.center[0] - self.button.width / 2 * factor * 0.5,
            view.center[1] - (self.texture_height / 2 - 4) * factor
        )



    def update(self, dt):
        if self.is_open and self.typing_start > 0 and len(self.label.text) < len(self.text):
            self.update_typing(dt)

    def open(self, text: str):
        self.text = text
        # Store the complete dialogue height.
        self.label.text = self.text
        self.text_width = self.label.content_width
        self.text_height = self.label.content_height
        self.update_position(self.view)
        self.label.text = ""

        self.typing_start = time.time()
        self.is_open = True

    def close(self):
        self.typing_start = 0
        self.is_open = False

    def update_typing(self, dt):
        char_index = int((time.time() - self.typing_start) * self.typing_speed)
        char_index = min(char_index, len(self.text))
        self.label.text = self.text[:char_index]


    def render(self, window: pyglet.window.Window):
        if self.is_open:
            self.sprite.draw()
            self.title.draw()
            self.letter_sprite.draw()
            self.label.draw()
            self.button.draw()