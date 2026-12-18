


import pyglet


from Backend import item
from Backend.character import Character as BackendCharacter
from Backend.directions import N, E, S, W
from Frontend.character.config import *
from Frontend.map.tile_size import TILE_SIZE
from Frontend.utils.utils import make_gl_nearest
import time
from enum import IntEnum, auto
from Frontend.character.item import Item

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


class ACTION_TYPE(IntEnum):
    NONE = auto()
    DIG = auto()
    WATER = auto()

ACTION_TEXTURE_INDEX = {
    ACTION_TYPE.DIG: {
        N: 2+2*4,
        E: 1+2*4,
        S: 3+2*4,
        W: 0+2*4
    },
    ACTION_TYPE.WATER: {
        N: 2+0*4,
        E: 1+0*4,
        S: 3+0*4,
        W: 0+0*4
    }
}



class ANIMATION_TYPE(IntEnum):
    STAY = auto()
    RUN = auto()
    BUMP = auto()
    ACTION = auto()
    CONTENT = auto()


class Character:
    SHIFT = (0, 7)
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
        self.action_type = ACTION_TYPE.NONE
        self.anime_start = time.time()
        self.action_percentage = 1.0 # 1 is action animation complete fully, 0 is at the start of the tile
        self.moves_per_second = 1.0

        self.anime_content_data:Item = None
        self.anime_content_is_running = False


    def update_position(self):
        # self.sprite.x = self.backend.x * TILE_SIZE + TILE_SIZE // 2 + self.SHIFT[0]
        # self.sprite.y = self.backend.y * TILE_SIZE + TILE_SIZE // 2 + self.SHIFT[1]
        self.anime_start = time.time()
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

    def action(self, action_type:ACTION_TYPE):
        self.anime_start = time.time()
        self.action_percentage = 0.0
        self.animation_type = ANIMATION_TYPE.ACTION
        self.action_type = action_type



    def _update_anim_precentage(self, dt: float):
        self.action_percentage = (time.time() - self.anime_start) * self.moves_per_second

        if self.action_percentage > 1.0:
            self.action_percentage = 1.0
            self.animation_type = ANIMATION_TYPE.STAY
            return True
        return False

    def anime_content(self, item:Item):
        """[!] called from backend thread !!!"""
        self.anime_content_data = item
        self.anime_content_data.hide(False)
        self.anime_content_data.set_scale(0)
        self.anime_content_data.set_position(self.sprite.x, self.sprite.y + item.texture.height)
        self.anime_content_is_running = True
        self.anime_start = time.time()
        self.animation_type = ANIMATION_TYPE.CONTENT

    def anime_content_running(self):
        """[!] called from backend thread !!!"""
        return self.anime_content_is_running


    def update(self, dt: float):

        if self.animation_type == ANIMATION_TYPE.RUN:
            ANIMATION_SPEED = 10  # frames per second
            self._update_anim_precentage(dt)

            # Calculate the position based on the action percentage
            dx = self.backend.x - self.backend.last_x
            dy = self.backend.y - self.backend.last_y
            self.sprite.x = (self.backend.last_x + dx * self.action_percentage) * TILE_SIZE + TILE_SIZE // 2 + self.SHIFT[0]
            self.sprite.y = (self.backend.last_y + dy * self.action_percentage) * TILE_SIZE + TILE_SIZE // 2 + self.SHIFT[1]

            anime_frame = int((time.time() * ANIMATION_SPEED * self.moves_per_second) % ANIMATION_LENGTH)
            tex_i = RUN_TEXTURE_INDEX.get(self.backend.direction, S) * ANIMATION_LENGTH + anime_frame


        elif self.animation_type == ANIMATION_TYPE.BUMP:
            ANIMATION_SPEED = 10  # frames per second
            self._update_anim_precentage(dt)
            if (self.action_percentage >= 0.33):
                self.action_percentage = 0
                self.animation_type = ANIMATION_TYPE.STAY

            # Calculate the position based on the action percentage
            dx = self.backend.bump_x - self.backend.last_x
            dy = self.backend.bump_y - self.backend.last_y
            self.sprite.x = (self.backend.last_x + dx * self.action_percentage) * TILE_SIZE + TILE_SIZE // 2 + self.SHIFT[0]
            self.sprite.y = (self.backend.last_y + dy * self.action_percentage) * TILE_SIZE + TILE_SIZE // 2 + self.SHIFT[1]

            anime_frame = int((time.time() * ANIMATION_SPEED * self.moves_per_second) % ANIMATION_LENGTH)
            tex_i = RUN_TEXTURE_INDEX.get(self.backend.direction, S) * ANIMATION_LENGTH + anime_frame
        elif self.animation_type == ANIMATION_TYPE.ACTION:
            self._update_anim_precentage(dt)
            anime_frame = int(self.action_percentage * (ANIMATION_LENGTH - 1))
            texture_index = ACTION_TEXTURE_INDEX.get(self.action_type, {})
            tex_i = texture_index.get(self.backend.direction, S) * ANIMATION_LENGTH + anime_frame
        elif self.animation_type == ANIMATION_TYPE.CONTENT:
            if self._update_anim_precentage(dt):
                self.anime_start = time.time()
                self.anime_content_is_running = False
                self.anime_content_data.hide(True)
                self.anime_content_data = None
            else:
                t = min(self.action_percentage * 8.0, 1.0)
                self.anime_content_data.set_scale(t*1.5)
                self.anime_content_data.set_position(self.sprite.x, self.sprite.y + self.anime_content_data.texture.height * t)
            frame = 5 # frame 5 is hands up
            tex_i = RUN_TEXTURE_INDEX.get(S, S) * ANIMATION_LENGTH + frame

        else:
            STAY_ANIMATION_SPEED = 8  # frames per second
            self.sprite.x = self.backend.x * TILE_SIZE + TILE_SIZE // 2 + self.SHIFT[0]
            self.sprite.y = self.backend.y * TILE_SIZE + TILE_SIZE // 2 + self.SHIFT[1]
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

    def anime_content(self, i, item:Item):
        """[!] called from backend thread !!!"""
        if i < len(self.characters):
            self.characters[i].anime_content(item)

    def anime_content_running(self):
        """[!] called from backend thread !!!"""
        for character in self.characters:
            if character.anime_content_running():
                return True
        return False