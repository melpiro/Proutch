import json
import time
from turtle import update

import pyglet
from pyglet.window import mouse

from Backend.directions import E, N, S, W
from Backend.game import Game as Backend
from Backend.tile_type import TILE_TYPE
from Backend.updates import Update
from Frontend.character.characters import Characters
from Frontend.character.item import ItemManager
from Frontend.dialog.starsScreen import StarsScreen
from Frontend.inventory.inventory import INV_MODE, Inventory
from Frontend.map import Map
from Frontend.dialog import Dialog
from Frontend.utils.view import View

SCREEN_SIZE = (1280, 800)
FPS = 60

FOLDER = "./_artifacts/"

class Game:

    def __init__(self, backend: Backend, file=None):
        self.backend = backend

        self.running = False
        self.first_run = True

        self.edit_mode = True

        # Window
        self.window = pyglet.window.Window(
            width=SCREEN_SIZE[0],
            height=SCREEN_SIZE[1],
            caption="Sprout lab !",
            vsync=False
        )
        self.window.push_handlers(self)

        # Background
        pyglet.gl.glClearColor(0, 0, 0, 1)
        pyglet.clock.schedule_interval(self.update, 1 / FPS)

        # font
        font_path = "./_resources/vhs-gothic.ttf"
        pyglet.font.add_file(font_path)

        # Camera
        self.view = View(self.window, center=(0, 0), size=SCREEN_SIZE)
        self.view.zoom(0.2)

        # Camera interaction
        self.drag_start = None
        self.last_mouse_pos = None
        self.is_dragging = False
        self.drag_threshold = 3

        # Game elements
        self.map = Map(backend.map)
        self.inventory = Inventory()
        self.characters = Characters(backend.characters)
        self.dialogue_box = Dialog()
        self.end_screen = StarsScreen()
        self.item_manager = ItemManager()

        self.file = None
        if file is not None:
            self.file = file
            try:
                self.load(FOLDER + file)
            except FileNotFoundError:
                print("No last save found. Starting with an empty game.")

        self.map.init(self.view, self.dialogue_box)
        self.inventory.init(self.view)
        self.characters.init(self.view)
        self.dialogue_box.init(self.view)
        self.end_screen.init(self.view)
        self.item_manager.init(self.backend.map)

        self.dialogue_text = None
        self.dialogue_opened = False

        self.game_end_data:Update = None



    # --------------------------------------------------------
    # Events
    # --------------------------------------------------------

    def on_close(self):
        self.running = False
        self.dialogue_opened = False
        pyglet.clock.unschedule(self.update)
        pyglet.app.exit()
        if (self.edit_mode):
            self.save()


    def on_mouse_press(self, x, y, button, modifiers):
        world_x, world_y = self.view.screen_to_world(x, y)

        if button == mouse.LEFT:
            self.drag_start = (x, y)
            self.last_mouse_pos = (x, y)
            self.is_dragging = False

        elif button == mouse.RIGHT:
            tile_x, tile_y = self.map.px_to_tile(world_x, world_y)

            inv = self.inventory.get_mode()
            if inv.mode == INV_MODE.TILE:
                self.remove_tile(tile_x, tile_y, inv.tile_type.get_layer())
            elif inv.mode == INV_MODE.CHARACTER:
                self.characters.remove_character_at(tile_x, tile_y)

        if button == mouse.LEFT:
            self.dialogue_box.mouse_left_press(world_x, world_y)


    def on_mouse_drag(self, x, y, dx, dy, buttons, modifiers):

        real_x, real_y = self.view.screen_to_world(x, y)
        self.dialogue_box.mouse_moved(real_x, real_y)

        if not (buttons & mouse.LEFT):
            return

        if self.drag_start is None:
            return

        # Ignore tiny movements (mouse jitter).
        start_x, start_y = self.drag_start

        if not self.is_dragging:
            distance_squared = (x - start_x) ** 2 + (y - start_y) ** 2

            if distance_squared < self.drag_threshold ** 2:
                return

            self.is_dragging = True

        # Convert screen displacement to world displacement.
        window_width, window_height = self.window.get_size()

        world_dx = dx * self.view.size[0] / window_width
        world_dy = dy * self.view.size[1] / window_height

        # Move the camera opposite to the mouse horizontally.
        # World Y increases downwards.
        self.view.move(-world_dx, -world_dy)
        self.view_moved()


    def on_mouse_release(self, x, y, button, modifiers):
        if button != mouse.LEFT:
            return


        world_x, world_y = self.view.screen_to_world(x, y)

        # A click: the mouse was pressed and released without dragging.

        if self.dialogue_box.mouse_left_release(button, world_x, world_y):
            self.dialogue_box.close()

        elif not self.is_dragging and self.edit_mode:
            if not self.inventory.on_mouse_press(x, y, self.view):

                inv = self.inventory.get_mode()
                if inv.mode == INV_MODE.CHARACTER:
                    tile_x, tile_y = self.map.px_to_tile(world_x, world_y)
                    self.add_character(tile_x, tile_y, direction=S)
                elif inv.mode == INV_MODE.TILE:
                    tile_x, tile_y = self.map.px_to_tile(world_x, world_y, inv.tile_type)
                    additional_data = self.inventory.get_additional_data()
                    self.add_tile(tile_x, tile_y, inv.tile_type, additional_data)
            else:
                if self.inventory.get_mode().tile_type == TILE_TYPE.COLIDER:
                    self.map.show_colider(True)
                else:
                    self.map.show_colider(False)


        self.drag_start = None
        self.last_mouse_pos = None
        self.is_dragging = False

    def on_mouse_motion(self, x, y, dx, dy):
        real_x, real_y = self.view.screen_to_world(x, y)
        self.dialogue_box.mouse_moved(real_x, real_y)

    def add_tile(self, tile_x, tile_y, tile_type, additional_data):
        self.map.backend.add_tile(tile_type, tile_x, tile_y, additional_data)
        self.map.add_tile(tile_type, tile_x, tile_y)

    def remove_tile(self, tile_x, tile_y, group):
        self.map.backend.remove_tile(group, tile_x, tile_y)
        self.map.remove_tile(group, tile_x, tile_y)

    def add_character(self, x, y, direction):
        self.characters.add_character(x, y, direction)

    def update_character(self, i=0):
        self.characters.characters[i].update_position()
    def action_character(self, action_type, i=0):
        self.characters.characters[i].action(action_type)

    def on_mouse_scroll(self, x, y, scroll_x, scroll_y):
        if scroll_y == 0:
            return

        # Get the world position currently under the cursor.
        world_before = self.view.screen_to_world(x, y)

        # Zoom in/out.
        factor = 0.9 ** scroll_y
        self.view.zoom(factor)

        # Keep the same world position under the cursor.
        world_after = self.view.screen_to_world(x, y)

        self.view.move(
            world_before[0] - world_after[0],
            world_before[1] - world_after[1]
        )
        self.view_zoomed()

    # --------------------------------------------------------
    # Update
    # --------------------------------------------------------

    def view_moved(self):
        self.map.update_fullscreen_position(self.view)
        self.inventory.update_position(self.view)
        self.dialogue_box.update_position(self.view)
        self.end_screen.update_position(self.view)

    def view_zoomed(self):
        self.map.update_fullscreen_zoom(self.view)
        self.inventory.update_position(self.view)
        self.dialogue_box.update_position(self.view)
        self.end_screen.update_position(self.view)

    def match_view_to_map(self):
        self.view.set_bounds(self.map.get_bounds())
        if (self.view.get_zoom_factor() < 0.2):
            self.view.setSize(0.2 * self.window.width, 0.2 * self.window.height)
        else:
            self.view.zoom(1.2)
        self.map.update_fullscreen_zoom(self.view)
        self.inventory.update_position(self.view)

    def open_dialogue(self, text:str):
        """[!] called from backend thread !!!"""
        self.dialogue_text = text
        self.dialogue_opened = True

    def dialogue_is_open(self):
        return self.dialogue_opened

    def anime_content(self, i, item):
        """[!] called from backend thread !!!"""
        self.characters.anime_content(i, self.item_manager.get_item(item))

    def anime_content_running(self):
        """[!] called from backend thread !!!"""
        return self.characters.anime_content_running()

    def updated_elements(self, updated_elements):
        """[!] called from backend thread !!!"""
        self.map.updated_elements(updated_elements.get("map", []))
        if ("end" in updated_elements):
            self.game_end_data = updated_elements.get("end", None)

    def update(self, dt: float):
        if (self.first_run):
            self.first_run = False
            self.running = True

        if not self.running:
            return


        if self.dialogue_text is not None:
            self.dialogue_box.open(self.dialogue_text)
            self.dialogue_text = None


        if self.game_end_data is not None:
            self.end_screen.open(self.backend.stars, self.game_end_data[0], self.backend.stats)
            self.end_screen.update_position(self.view)
            self.game_end_data = None
        if self.dialogue_opened and not self.dialogue_box.is_open:
            self.dialogue_opened = False

        self.map.update(dt)
        self.characters.update(dt)
        self.dialogue_box.update(dt)
        self.end_screen.update(dt)


    # --------------------------------------------------------
    # Rendering
    # --------------------------------------------------------

    def on_draw(self):
        self.window.clear()
        self.view.apply()

        self.map.render(window=self.window)
        self.characters.render()
        self.inventory.render(window=self.window)
        self.dialogue_box.render(window=self.window)
        self.end_screen.render(window=self.window)
        self.item_manager.render(window=self.window)

    def set_moves_per_second(self, moves_per_second):
        self.moves_per_second = moves_per_second
        self.characters.set_moves_per_second(moves_per_second)
        self.map.set_moves_per_second(moves_per_second)

    # --------------------------------------------------------
    # Save / Load
    # --------------------------------------------------------

    def load(self, path:str=".last.json"):
        # if folder does not exist, create it
        import os
        if not os.path.exists(FOLDER):
            os.makedirs(FOLDER)

        self.file = path
        backend_loaded = self.backend.load(path)
        self.map.update_backend(self.backend.map)
        self.characters.update_backend(self.backend.characters)
        self.item_manager.init(self.backend.map)
        self.match_view_to_map()
        return backend_loaded


    def save(self, path:str=None):
        if path is None:
            path = self.file
        else:
            path = FOLDER + path
        self.backend.save(path)


    # --------------------------------------------------------
    # Main loop
    # --------------------------------------------------------

    def run_editor(self):
        self.edit_mode = True
        self.set_moves_per_second(1)
        pyglet.app.run()


    def run_game(self, moves_per_second):
        self.edit_mode = False
        self.inventory.hide()
        self.set_moves_per_second(moves_per_second)
        pyglet.app.run()

    def is_running(self):
        return self.running