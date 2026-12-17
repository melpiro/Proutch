from enum import IntEnum, auto

import pyglet

from Backend.tile_type import TILE_TYPE
from Frontend.map.config import TILE_SIZE
from Frontend.utils import make_gl_nearest
from Frontend.utils.hidden_decorator import hidden
from Frontend.utils.view import View

class INV_MODE(IntEnum):
    TILE = auto()
    CHARACTER = auto()

class InventoryMode:
    def __init__(self, mode:INV_MODE, tile_type:TILE_TYPE=None):
        self.mode = mode
        self.tile_type = tile_type


class Item:
    def __init__(self, tile_type:TILE_TYPE|str, texture_coords:tuple[int,int,int,int], mode:InventoryMode):
        if isinstance(tile_type, TILE_TYPE):
            texture_path = f"./_resources/Tilesets/{tile_type.to_string()}.png"
            mode.tile_type = tile_type
        else:
            texture_path = tile_type

        self.texture = pyglet.image.load(texture_path)
        region = self.texture.get_region(*texture_coords)
        self.sprite = pyglet.sprite.Sprite(region)
        self.texture_scale = TILE_SIZE / texture_coords[2]
        self.sprite.scale_x = self.texture_scale
        self.sprite.scale_y = self.texture_scale

        make_gl_nearest()

        self.mode = mode

    def render(self, window):
        self.sprite.draw()



class Inventory:
    def __init__(self):
        self.items = [
            Item(TILE_TYPE.COLIDER, (0, 0, 16, 16), InventoryMode(INV_MODE.TILE)),
            Item(TILE_TYPE.GRASS, (16*3, 16*3, 16, 16), InventoryMode(INV_MODE.TILE)),
            Item(TILE_TYPE.DIRT, (16*3, 16*3, 16, 16), InventoryMode(INV_MODE.TILE)),
            Item(TILE_TYPE.FARMLAND, (0, 0, 16, 16), InventoryMode(INV_MODE.TILE)),
            Item(TILE_TYPE.BRIDGE, (16*3, 16*2, 16, 16), InventoryMode(INV_MODE.TILE)),
            Item(TILE_TYPE.PATH, (0, 16*2, 16, 16), InventoryMode(INV_MODE.TILE)),
            Item("./_resources/Character/Basic.png", (0+16, 48*3+16, 16, 16), InventoryMode(INV_MODE.CHARACTER)),
            Item(TILE_TYPE.MAILBOX, (0, 0, 24, 48), InventoryMode(INV_MODE.TILE)),
            Item(TILE_TYPE.CHEST, (0+16, 48*1+16, 16, 16), InventoryMode(INV_MODE.TILE)),
            Item(TILE_TYPE.HOUSE, (0, 0, 96, 80), InventoryMode(INV_MODE.TILE))
        ]
        self.selected_item_index = 1
        self.selector_rect = pyglet.shapes.Box(
            x=0, y=0,
            width=16, height=16,
            color=(255, 255, 0),
        )
        self.hidden = False

    def hide(self):
        self.hidden = True


    def init(self, view:View):
        self.update_position(view)

    @hidden(False)
    def on_mouse_press(self, x, y, view:View):
        world_x, world_y = view.screen_to_world(x, y)
        for i, item in enumerate(self.items):
            if (item.sprite.x <= world_x <= item.sprite.x + item.sprite.width and
                item.sprite.y <= world_y <= item.sprite.y + item.sprite.height):
                self.selected_item_index = i
                self._update_selector_position(view)

                return True  # Item selected
        return False  # No item selected

    @hidden
    def update_position(self, view:View):
        # put the inventory at the bottom of the screen
        factor = view.size[0] / view.window.width / 0.2
        for i, item in enumerate(self.items):
            item.sprite.x = view.center[0] + factor * ((i - len(self.items) / 2) * 16)
            item.sprite.y = view.center[1] - view.size[1] / 2
            item.sprite.scale_x = item.texture_scale * factor
            item.sprite.scale_y = item.texture_scale * factor
        self._update_selector_position(view)

    @hidden
    def _update_selector_position(self, view:View):
        factor = view.size[0] / view.window.width / 0.2
        self.selector_rect.x = self.items[self.selected_item_index].sprite.x
        self.selector_rect.y = self.items[self.selected_item_index].sprite.y
        self.selector_rect.width = 16 * factor
        self.selector_rect.height = 16 * factor
        # update tickness of the selector rectangle based on the zoom factor
        # self.selector_rect.border = max(1, 2 * factor)

    @hidden
    def render(self, window):
        for i, item in enumerate(self.items):
            item.render(window)
        self.selector_rect.draw()

    @hidden
    def get_mode(self) -> InventoryMode:
        if self.selected_item_index < len(self.items):
            return self.items[self.selected_item_index].mode
        return None

