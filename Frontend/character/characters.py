


import pyglet


from Backend.character import Character as BackendCharacter
from Backend.directions import N, E, S, W
from Frontend.character.config import *
from Frontend.map.config import TILE_SIZE
from Frontend.utils.utils import make_gl_nearest
import time
from enum import IntEnum, auto


TEXTURE_SIZE = 48
ANIMATION_LENGTH = 8

STAY_TEXTURE_INDEX = {
    N: 2+5*4,
    E: 1+5*4,
    S: 3+5*4,
    W: 0+5*4
}
RUN_TEXTURE_INDEX = {
    N: 2+3*4,
    E: 1+3*4,
    S: 3+3*4,
    W: 0+3*4
}

class ANIMATION_TYPE(IntEnum):
    STAY = auto()
    RUN = auto()
    BUMP = auto()


class Character:
    SHIFT = (0, 9)
    def __init__(self, backend:BackendCharacter):
        self.backend = backend

        image = pyglet.image.load("./_resources/Character/Premium Charakter Spritesheet.png")
        self.grid = pyglet.image.ImageGrid(image, 24, ANIMATION_LENGTH, item_width=TEXTURE_SIZE, item_height=TEXTURE_SIZE)
        self.textures = self.grid.get_texture_sequence()
        for texture in self.textures:
            texture.anchor_x = TEXTURE_SIZE // 2
            texture.anchor_y = TEXTURE_SIZE // 2
        make_gl_nearest()

        self.sprite = pyglet.sprite.Sprite(self.textures[0])
        self.sprite.scale_x = TILE_SIZE / TEXTURE_SIZE * 3.0
        self.sprite.scale_y = TILE_SIZE / TEXTURE_SIZE * 3.0

        # animation params
        self.animation_type = ANIMATION_TYPE.STAY
        self.action_percentage = 1.0 # 1 is action animation complete fully, 0 is at the start of the tile
        self.moves_per_second = 1.0


    def update_position(self):
        # self.sprite.x = self.backend.x * TILE_SIZE + TILE_SIZE // 2 + self.SHIFT[0]
        # self.sprite.y = self.backend.y * TILE_SIZE + TILE_SIZE // 2 + self.SHIFT[1]
        self.action_percentage = 0.0
        if (self.backend.bump):
            self.animation_type = ANIMATION_TYPE.BUMP
        elif (self.backend.x != self.backend.last_x or self.backend.y != self.backend.last_y):
            self.animation_type = ANIMATION_TYPE.RUN
        else:
            self.animation_type = ANIMATION_TYPE.STAY
            self.action_percentage = 1.0
            self.sprite.x = self.backend.x * TILE_SIZE + TILE_SIZE // 2 + self.SHIFT[0]
            self.sprite.y = self.backend.y * TILE_SIZE + TILE_SIZE // 2 + self.SHIFT[1]

    def _update_anim_precentage(self, dt: float):
        self.action_percentage += self.moves_per_second * dt
        if self.action_percentage > 1.0:
            self.action_percentage = 1.0
            self.animation_type = ANIMATION_TYPE.STAY
            self.animation_type = ANIMATION_TYPE.STAY


    def update(self, dt: float):

        if self.animation_type == ANIMATION_TYPE.RUN:
            RUN_ANIMATION_SPEED = 10  # frames per second
            self._update_anim_precentage(dt)

            # Calculate the position based on the action percentage
            dx = self.backend.x - self.backend.last_x
            dy = self.backend.y - self.backend.last_y
            self.sprite.x = (self.backend.last_x + dx * self.action_percentage) * TILE_SIZE + TILE_SIZE // 2 + self.SHIFT[0]
            self.sprite.y = (self.backend.last_y + dy * self.action_percentage) * TILE_SIZE + TILE_SIZE // 2 + self.SHIFT[1]

            anime_frame = int((time.time() * RUN_ANIMATION_SPEED * self.moves_per_second) % ANIMATION_LENGTH)
            tex_i = RUN_TEXTURE_INDEX.get(self.backend.direction, S) * ANIMATION_LENGTH + anime_frame


        elif self.animation_type == ANIMATION_TYPE.BUMP:
            RUN_ANIMATION_SPEED = 10  # frames per second
            self._update_anim_precentage(dt)
            if (self.action_percentage >= 0.33):
                self.action_percentage = 0
                self.animation_type = ANIMATION_TYPE.STAY

            # Calculate the position based on the action percentage
            dx = self.backend.bump_x - self.backend.last_x
            dy = self.backend.bump_y - self.backend.last_y
            self.sprite.x = (self.backend.last_x + dx * self.action_percentage) * TILE_SIZE + TILE_SIZE // 2 + self.SHIFT[0]
            self.sprite.y = (self.backend.last_y + dy * self.action_percentage) * TILE_SIZE + TILE_SIZE // 2 + self.SHIFT[1]

            anime_frame = int((time.time() * RUN_ANIMATION_SPEED * self.moves_per_second) % ANIMATION_LENGTH)
            tex_i = RUN_TEXTURE_INDEX.get(self.backend.direction, S) * ANIMATION_LENGTH + anime_frame
        else:
            STAY_ANIMATION_SPEED = 8  # frames per second
            anime_frame = int((time.time() * STAY_ANIMATION_SPEED) % ANIMATION_LENGTH)
            tex_i = STAY_TEXTURE_INDEX.get(self.backend.direction, S) * ANIMATION_LENGTH + anime_frame

        self.sprite.image = self.textures[tex_i]


    def render(self):
        self.sprite.draw()



class Characters:
    def __init__(self, backend:"list[BackendCharacter]"):
        self.backend = backend
        self.characters = [Character(c) for c in backend]


    def init(self, view):
        pass

    def add_character(self, x, y, direction):
        self.backend.append(BackendCharacter(x, y, direction))
        self.characters.append(Character(self.backend[-1]))
        self.characters[-1].update_position()
        print(f"Added character at ({x}, {y}) facing {direction}")

    def remove_character_at(self, x, y):

        for i, character in enumerate(self.characters):
            if character.backend.x == x and character.backend.y == y:
                self.characters.pop(i)
                self.backend.pop(i)
                return
        print(f"No character found at ({x}, {y}) to remove.")

    def set_moves_per_second(self, moves_per_second):
        for character in self.characters:
            character.moves_per_second = moves_per_second

    def update(self, dt: float):
        for character in self.characters:
            character.update(dt)

    def update_backend(self, backend:"list[BackendCharacter]"):
        self.backend = backend
        self.characters = [Character(c) for c in backend]
        for character in self.characters:
            character.update_position()

    def render(self):
        for character in self.characters:
            character.render()