from enum import IntEnum, auto

import pyglet

from Backend.tile_type import PLANT_TYPE, TILE_TYPE
from Frontend.dialog.scalabeLabel import ScalableLabel
from Frontend.map.tile_size import TILE_SIZE
from Frontend.map.plant_atlas import PLANT_ATLAS, Atlas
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

    def update_plant_display(self, plant_type:PLANT_TYPE, growth_stage:int):
        atlas = PLANT_ATLAS.get(plant_type)
        if atlas is None:
            atlas = Atlas(0, 0, 1, 1)
        else:
            atlas = atlas.get_atlas(growth_stage)
        region = self.texture.get_region(atlas.x * TILE_SIZE, atlas.y * TILE_SIZE, atlas.size_x, atlas.size_y)
        self.sprite.image = region
        make_gl_nearest()
        self.sprite.scale_x = TILE_SIZE / atlas.size_x
        self.sprite.scale_y = TILE_SIZE / atlas.size_y

    def render(self, window):
        self.sprite.draw()


class NumberField:

    def __init__(self, title, v, low:int, high:int):
        self.value = v
        self.low = low
        self.high = high

        self.x = 0
        self.y = 0
        self.scale_x = 1.0
        self.scale_y = 1.0

        self.label_title = ScalableLabel(
            title,
            font_name="VHS Gothic",
            font_size=16,
            x=0, y=0,
            anchor_x="left", anchor_y="bottom",
            color=(66, 30, 2, 255),
        )

        self.label_value = ScalableLabel(
            str(v),
            font_name="VHS Gothic",
            font_size=16,
            x=0, y=0,
            anchor_x="left", anchor_y="bottom",
            color=(66, 30, 2, 255),
        )

        self.btn_up = pyglet.shapes.Box(
            x=0, y=0,
            width=16, height=16,
            color=(255, 255, 255),
        )
        self.btn_down = pyglet.shapes.Box(
            x=0, y=0,
            width=16, height=16,
            color=(255, 255, 255),
        )

    def set_position(self, x, y):
        self.x = x
        self.y = y
        self._update_pos()

    def set_scale(self, scale):
        self.scale_x = scale
        self.scale_y = scale
        self._update_pos()

    def _update_pos(self):
        RECT = 8
        self.label_title.x = self.x + RECT * self.scale_x
        self.label_title.y = self.y
        self.label_title.set_scale(self.scale_x * 0.2)

        self.label_value.x = self.label_title.x + self.label_title.content_width * self.scale_x/10
        self.label_value.y = self.y - 6 * self.scale_y
        self.label_value.set_scale(self.scale_x * 0.2)

        self.btn_up.x = self.label_title.x + self.label_title.content_width * self.scale_x/5
        self.btn_up.y = self.y - 6 * self.scale_y
        self.btn_up.width = RECT * self.scale_x
        self.btn_up.height = RECT * self.scale_y
        self.btn_up.thickness = self.scale_x

        self.btn_down.x = self.x
        self.btn_down.y = self.y - 6 * self.scale_y
        self.btn_down.width = RECT * self.scale_x
        self.btn_down.height = RECT * self.scale_y
        self.btn_down.thickness = self.scale_x


    def up_click(self, mouse_x, mouse_y, view:View):
        # check if mouse is in box
        world_x, world_y = view.screen_to_world(mouse_x, mouse_y)
        if (self.btn_up.x <= world_x <= self.btn_up.x + self.btn_up.width and
            self.btn_up.y <= world_y <= self.btn_up.y + self.btn_up.height):
            self.add(1)
            self.label_value.text = str(self.value)
            return True
        return False

    def down_click(self, mouse_x, mouse_y, view:View):
        # check if mouse is in box
        world_x, world_y = view.screen_to_world(mouse_x, mouse_y)
        if (self.btn_down.x <= world_x <= self.btn_down.x + self.btn_down.width and
            self.btn_down.y <= world_y <= self.btn_down.y + self.btn_down.height):
            self.add(-1)
            self.label_value.text = str(self.value)
            return True
        return False


    def get_value(self):
        return self.value

    def add(self, delta:int):
        self.value += delta
        if self.value < self.low:
            self.value = self.low
        if self.value > self.high:
            self.value = self.high

    def render(self, window):
        self.label_title.draw()
        self.label_value.draw()
        self.btn_up.draw()
        self.btn_down.draw()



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
            Item(TILE_TYPE.HOUSE, (0, 0, 96, 80), InventoryMode(INV_MODE.TILE)),
            Item(TILE_TYPE.PLANT, (16*5, 16*20, 16, 16), InventoryMode(INV_MODE.TILE)),
        ]
        self.selected_item_index = 1
        self.selector_rect = pyglet.shapes.Box(
            x=0, y=0,
            width=16, height=16,
            color=(255, 255, 0),
        )

        self.plant_type_field = NumberField("Plant Type", PLANT_TYPE.CABBAGE, PLANT_TYPE.NONE, PLANT_TYPE.PINEAPPLE)
        self.growth_stage_field = NumberField("Growth Stage", 0, 0, 4)

        self.hidden = False

    def hide(self):
        self.hidden = True


    def init(self, view:View):
        self.update_position(view)

    @hidden(False)
    def on_mouse_press(self, x, y, view:View):

        if self.hidden:
            return False


        item = self.items[self.selected_item_index]
        if item.mode.tile_type == TILE_TYPE.PLANT:
            if self.plant_type_field.up_click(x, y, view):
                plant_type = self.plant_type_field.get_value()
                plant_stage = self.growth_stage_field.get_value()
                item.update_plant_display(plant_type, plant_stage)
                return True
            if self.plant_type_field.down_click(x, y, view):
                plant_type = self.plant_type_field.get_value()
                plant_stage = self.growth_stage_field.get_value()
                item.update_plant_display(plant_type, plant_stage)
                return True
            if self.growth_stage_field.up_click(x, y, view):
                plant_type = self.plant_type_field.get_value()
                plant_stage = self.growth_stage_field.get_value()
                item.update_plant_display(plant_type, plant_stage)
                return True
            if self.growth_stage_field.down_click(x, y, view):
                plant_type = self.plant_type_field.get_value()
                plant_stage = self.growth_stage_field.get_value()
                item.update_plant_display(plant_type, plant_stage)
                return True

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

        self.plant_type_field.set_position(view.center[0] - view.size[0] / 2, view.center[1])
        self.plant_type_field.set_scale(factor)
        self.growth_stage_field.set_position(view.center[0] - view.size[0] / 2, view.center[1]+20*factor)
        self.growth_stage_field.set_scale(factor)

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

        if self.items[self.selected_item_index].mode.tile_type == TILE_TYPE.PLANT:
            self.plant_type_field.render(window)
            self.growth_stage_field.render(window)

    @hidden
    def get_mode(self) -> InventoryMode:
        if self.selected_item_index < len(self.items):
            return self.items[self.selected_item_index].mode
        return None


    def get_additional_data(self):
        # if selected item is a plant, return {"plant_type": TILE_TYPE.PLANT, "growth_stage": 0}
        # otherwise, return {}

        selected_item = self.items[self.selected_item_index]
        if selected_item.mode.tile_type == TILE_TYPE.PLANT:
            plant_type = self.plant_type_field.get_value()
            growth_stage = self.growth_stage_field.get_value()
            return {"plant_type": plant_type, "growth_stage": growth_stage}
        return {}