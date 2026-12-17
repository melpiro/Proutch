

import math

import pyglet

from Backend.updates import Update
from Frontend.dialog.scalabeLabel import ScalableLabel
from Frontend.utils.view import View
from Frontend.utils import make_gl_nearest
from pyglet.gl import glGetError
import time

from Backend.stats import StarRule, Statistics

def ease_out_bounce(t: float) -> float:
    n, d = 7.5625, 2.75
    if t < 1 / d:                              # initial fall
        return n * t * t
    if t < 2 / d:                              # 1st bounce
        return n * (t - 1.5 / d) ** 2 + 0.75
    if t < 2.5 / d:                            # 2nd bounce
        return n * (t - 2.25 / d) ** 2 + 0.9375
    return n * (t - 2.625 / d) ** 2 + 0.984375  # 3rd bounce

def ease_out_quad(t: float) -> float:
    return -t * (t - 2)

def bump(t: float, peak: float = 1.2, width: float = 0.4) -> float:
    d = abs(t - 0.5) / (width / 2)  # 0 at the centre, 1 at the edges
    if d >= 1:
        return 1.0
    return 1.0 + (peak - 1.0) * 0.5 * (1 + math.cos(math.pi * d))


class StarsScreen:
    def __init__(self):
        self.text_scale = 1.0 / 3.0
        self.objectives_scale = 1.0 / 4.0
        self.padding = 15

        path = "./_resources/Ui/dialog.png"
        self.texture = pyglet.image.load(path)
        self.sprite = pyglet.sprite.Sprite(self.texture)
        make_gl_nearest()

        self.texture_width = self.texture.width
        self.texture_height = self.texture.height

        font_path = "./_resources/vhs-gothic.ttf"
        pyglet.font.add_file(font_path)

        self.is_open = False

        self.level_complete = ScalableLabel(
            "Niveau terminé !",
            font_name="VHS Gothic",
            font_size=16,
            x=0,
            y=0,
            anchor_x="left",
            anchor_y="top",
            multiline=True,
            color=(66, 30, 2, 255),
            width=self.texture_width / self.text_scale - 2 * self.padding
        )

        star_texture = pyglet.image.load("./_resources/Ui/star.png")
        self.grid = pyglet.image.ImageGrid(star_texture, 1, 2, item_width=16, item_height=16)
        self.star_textures = self.grid.get_texture_sequence()
        self.STAR_SIZE = 16
        make_gl_nearest()

        self.objective_title = ScalableLabel(
            "Objectifs :",
            font_name="VHS Gothic",
            font_size=16,
            x=0,
            y=0,
            anchor_x="left",
            anchor_y="top",
            color=(66, 30, 2, 255),
        )


        # self.stars_top = [pyglet.sprite.Sprite(self.failed_star_texture) for _ in range(3)]
        self.background_scale = 0.0
        self.stars_top = [None for _ in range(3)]
        self.stars_top_scale = [1.0 for _ in range(3)]
        self.stars_bullet = [None for _ in range(3)]
        self.stars_bullet_scale = [0.0 for _ in range(3)]
        self.objectives_text = [None for _ in range(3)]
        self.objectives_opacity = [0.0 for _ in range(3)]


        for i in range(3):
            self.stars_top[i] = pyglet.sprite.Sprite(self.star_textures[0])
            self.stars_top[i].x = 0
            self.stars_top[i].y = 0

            self.stars_bullet[i] = pyglet.sprite.Sprite(self.star_textures[0])
            self.stars_bullet[i].x = 0
            self.stars_bullet[i].y = 0

            self.objectives_text[i] = ScalableLabel(
                "",
                x=0,
                y=0,
                font_name="VHS Gothic",
                font_size=16,
                anchor_x="left",
                anchor_y="center",
                multiline=True,
                color=(66, 30, 2, 255),
                width=self.texture_width / self.objectives_scale - self.STAR_SIZE - 7 * self.padding
            )

        self.background_bullet = pyglet.shapes.Rectangle(
            x=0, y=0,
            width=16, height=16,
            color=(214, 178, 129),
        )
        self.opened_time = 0.0



    def init(self, view: View):
        self.view = view
        self.update_position(view)


    def update_position(self, view):
        self.view = view

        factor = view.size[0] / view.window.width / 0.2

        self.sprite.x = view.center[0] - self.texture_width * self.background_scale * factor / 2
        self.sprite.y = view.center[1] - self.texture_height * self.background_scale * factor / 2
        self.sprite.scale_x = factor * self.background_scale
        self.sprite.scale_y = factor * self.background_scale

        self.level_complete.x = self.view.center[0] - (self.level_complete.content_width * factor * self.text_scale) / 2
        self.level_complete.y = self.view.center[1] + (self.texture_height / 2.0 - 4) * factor
        self.level_complete.set_scale(factor * self.text_scale)
        self.level_complete.color = (66, 30, 2, int(255 * self.background_scale))

        self.objective_title.x = self.view.center[0] - (self.texture_width / 2.0 - 8) * factor
        self.objective_title.y = self.view.center[1] + (self.texture_height / 2.0 - self.STAR_SIZE * 2 - 9) * factor
        self.objective_title.set_scale(factor * self.objectives_scale * 1.1)
        self.objective_title.color = (66, 30, 2, int(255 * self.objectives_opacity[0]))

        for i in range(3):
            size = self.STAR_SIZE * self.stars_top_scale[i]
            self.stars_top[i].x = self.view.center[0] + (self.STAR_SIZE * (i - 1) - size / 2) * factor
            self.stars_top[i].y = self.view.center[1] + (self.texture_height / 2.0 - self.STAR_SIZE * 1.5 - 3*(i-1)**2 - size / 2) * factor
            self.stars_top[i].scale_x = factor * self.stars_top_scale[i]
            self.stars_top[i].scale_y = factor * self.stars_top_scale[i]

            size = self.STAR_SIZE * self.stars_bullet_scale[i]
            self.stars_bullet[i].x = self.view.center[0] - (self.texture_width / 2.0 - self.STAR_SIZE + size / 2) * factor
            self.stars_bullet[i].y = self.view.center[1] - (self.STAR_SIZE * (i*1.4) - 4 + size / 2) * factor
            self.stars_bullet[i].scale_x = factor * 0.8 * self.stars_bullet_scale[i]
            self.stars_bullet[i].scale_y = factor * 0.8 * self.stars_bullet_scale[i]

            self.objectives_text[i].x = self.view.center[0] - (self.texture_width / 2.0 - self.STAR_SIZE - 10) * factor
            self.objectives_text[i].y = self.stars_bullet[i].y + self.STAR_SIZE * 0.8 / 2 * factor
            self.objectives_text[i].set_scale(factor * self.objectives_scale)
            self.objectives_text[i].color = (66, 30, 2, int(255 * self.objectives_opacity[i]))

        self.background_bullet.width = (self.texture_width - 6 * 2) * factor * self.background_scale
        self.background_bullet.height = (self.STAR_SIZE * (3*1.4) + 10) * factor * self.background_scale
        self.background_bullet.x = self.view.center[0] - self.background_bullet.width / 2
        self.background_bullet.y = self.view.center[1] - self.background_bullet.height / 2 - (self.STAR_SIZE) * factor * self.background_scale


    def update(self, dt):
        if self.is_open:
            elapsed_time = time.time() - self.opened_time

            t = min(max(0.0, elapsed_time * 2.0), 1.0)
            self.background_scale = ease_out_bounce(t)

            # make the stars scale up and bounce a bit when the screen is opened
            for i in range(3):
                t = min(max(0.0, elapsed_time - i * 0.1), 1.0)
                scale_factor = ease_out_bounce(t)
                self.stars_top_scale[i] = scale_factor

            if elapsed_time > 0.8:
                for i in range(3):
                    t = min(max(0.0, (elapsed_time - 0.8) * 2.0 - i * 0.5), 1.0)
                    scale_factor = ease_out_bounce(t)
                    opacity = ease_out_bounce(t)
                    self.stars_bullet_scale[i] = scale_factor
                    self.objectives_opacity[i] = opacity

            if elapsed_time > 2.0:
                for i in range(3):
                    t = (elapsed_time * 0.5 + 0.1 - i * 0.2) % 1.0
                    scale_factor = bump(t)
                    self.stars_top_scale[i] = scale_factor



            self.update_position(self.view)



    def open(self, stars:list[StarRule], game_end_data:Update, statistics:Statistics):
        self.is_open = True
        self.opened_time = time.time()

        if game_end_data.completed:
            self.level_complete.text = "Niveau terminé !"
        else:
            self.level_complete.text = "Dommage ..."

        for i, valid in enumerate(game_end_data.stars):

            if valid and game_end_data.completed:
                self.stars_top[i].image = self.star_textures[1]
                self.stars_bullet[i].image = self.star_textures[1]
            else:
                self.stars_top[i].image = self.star_textures[0]
                self.stars_bullet[i].image = self.star_textures[0]

            text = stars[i].label if stars[i].label is not None else ""
            if (stars[i].max_actions is not None):
                text += f"\n  {statistics.total_actions} / {stars[i].max_actions}"
            if (stars[i].max_bumps is not None):
                text += f"\n  {statistics.total_bumps} / {stars[i].max_bumps}"

            self.objectives_text[i].text = text

    def close(self):
        self.is_open = False

    def render(self, window: pyglet.window.Window):
        if self.is_open:
            self.sprite.draw()
            self.background_bullet.draw()
            self.level_complete.draw()
            self.objective_title.draw()

            for i in range(3):
                self.stars_top[i].draw()
                self.stars_bullet[i].draw()
                self.objectives_text[i].draw()