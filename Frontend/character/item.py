


import pyglet

from Backend.item import Item as ItemBackend, ITEM_TYPE
from Backend.map import Map as MapBackend
from Frontend.utils.utils import make_gl_nearest

class Item:
    def __init__(self, backend:ItemBackend):
        self.backend = backend

        path = f"./_resources/Items/{ITEM_TYPE.get_texture(self.backend.type)}.png"
        texture = pyglet.image.load(path)
        atlas_x, atlas_y = ITEM_TYPE.get_atlas(self.backend.type)
        self.texture = texture.get_region(atlas_x * 16, texture.height - (atlas_y * 16 + 16), 16, 16)
        self.sprite = pyglet.sprite.Sprite(self.texture)
        make_gl_nearest()
        self.hidden = False

    def hide(self, hide:bool):
        self.hidden = hide


    def set_position(self, x:int, y:int):
        self.sprite.x = x - self.texture.width / 2.0 * self.sprite.scale_x
        self.sprite.y = y - self.texture.height / 2.0 * self.sprite.scale_y

    def set_scale(self, scale:float):
        self.sprite.scale_x = scale
        self.sprite.scale_y = scale

    def render(self):
        if not self.hidden:
            self.sprite.draw()


class ItemManager:
    def __init__(self):
        self.items:"dict[ItemBackend, Item]" = {}
        self.map_backend:MapBackend = None


    def _clear(self):
        self.items.clear()
        self.map_backend = None


    def init(self, map_backend:MapBackend):
        self._clear()
        self.map_backend = map_backend

        self.items = {}
        for item_backend in self.map_backend.get_all_items():
            item = Item(item_backend)
            item.hide(True)
            self.items[item_backend] = item

    def get_item(self, item_backend:ItemBackend) -> Item:
        res =  self.items.get(item_backend)
        return res

    def render(self, window):
        for item in self.items.values():
            item.render()