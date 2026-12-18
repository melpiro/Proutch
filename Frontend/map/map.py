
from math import ceil, floor
import time

import pyglet
from pyglet.gl import (
    GL_NEAREST,
    GL_TEXTURE_2D,
    GL_TEXTURE_MAG_FILTER,
    GL_TEXTURE_MIN_FILTER,
    GL_TRIANGLES,
    glTexParameteri,
)

from Backend.directions import DIRECTIONS, NE, NW, SE, SW, E, N, S, W
from Backend.map import Map as BackendMap
from Backend.map import Layer as LayerBackend
from Backend.map import Tile as BackendTile
from Backend.tile_type import TILE_TYPE
from Backend.updates import Update as BackendUpdate
from Frontend.map.config import COMBINED_LAYERS, MASKS, SPECIAL_TILE_CONFIG, TILE_SIZE, INTERACT_LAYERS, SPECIAL_MASKS
from Frontend.utils.vertex_array import VertexArray, Vertex
import numpy as np
import Frontend.map.anime_config as Anime


class Tile:
    def __init__(self, i, backend:BackendTile):
        self.i = i
        self.backend = backend
        self.config = SPECIAL_TILE_CONFIG.get(backend.type)

        self.size_x, self.size_y = (TILE_SIZE, TILE_SIZE)
        self.shift_x, self.shift_y = (0, 0)
        if (self.config is not None):
            self.size_x, self.size_y = self.config.size
            self.shift_x, self.shift_y = self.config.shift
        self.texture_width = 1
        self.texture_height = 1

        self.vertices = [Vertex() for _ in range(4)]
        self._calculate_vertices()

        self.anime_config = None
        self.stay_anime_config = None

    def _calculate_vertices(self, shift=(0, 0)):
        tile_x = self.backend.x * TILE_SIZE + shift[0] + self.shift_x - (self.size_x - TILE_SIZE) // 2
        tile_y = self.backend.y * TILE_SIZE + shift[1] + self.shift_y - (self.size_y - TILE_SIZE) // 2
        self.vertices[0].position = (tile_x, tile_y)
        self.vertices[1].position = (tile_x + self.size_x, tile_y)
        self.vertices[2].position = (tile_x +  self.size_x, tile_y + self.size_y)
        self.vertices[3].position = (tile_x, tile_y + self.size_y)

    def get_vertex_array(self):
        return [
            self.vertices[0],
            self.vertices[1],
            self.vertices[2],
            self.vertices[2],
            self.vertices[3],
            self.vertices[0],
        ]

    def _init_uv(self, atlas_x, atlas_y, texture_width, texture_height):
        # UV coordinates, inset by half a texel
        self.texture_width = texture_width
        self.texture_height = texture_height

        u0 = (atlas_x * self.size_x) / texture_width
        u1 = ((atlas_x + 1) * self.size_x) / texture_width

        v1 = 1.0 - (atlas_y * self.size_y) / texture_height
        v0 = 1.0 - ((atlas_y + 1) * self.size_y) / texture_height

        # UVs
        self.vertices[0].uv = (u0, v0)
        self.vertices[1].uv = (u1, v0)
        self.vertices[2].uv = (u1, v1)
        self.vertices[3].uv = (u0, v1)

    def animate(self, update:BackendUpdate, speed, on_end=None):
        if update.activated is not None:
            if update.activated:
                self.startup_animation(Anime.activation(self.backend.type), speed, on_end=on_end)
                self.set_stay_animation(Anime.activated(self.backend.type))
            else:
                self.startup_animation(Anime.deactivation(self.backend.type), speed, on_end=on_end)
                self.set_stay_animation(None)

        elif update.opened is not None:
            if update.opened:
                self.startup_animation(Anime.opening(self.backend.type), speed, on_end=on_end)
            else:
                self.startup_animation(Anime.closing(self.backend.type), speed, on_end=on_end)

    def startup_animation(self, anime_config:Anime.AnimeConfig, moves_per_second: float, on_end=None):
        if anime_config is None:
            return

        self.anime_config = anime_config.copy()
        self.anime_config.start(moves_per_second)
        self.anime_config.on_end = on_end

    def set_stay_animation(self, anime_config:Anime.AnimeConfig):
        if anime_config is not None:
            self.stay_anime_config = anime_config.copy()
            self.stay_anime_config.start()
        else:
            self.stay_anime_config = None

    def update(self, dt):
        if self.anime_config is not None:
            if self.anime_config.is_running():
                atlas_x, atlas_y = self.anime_config.get_step()
                self._init_uv(atlas_x, atlas_y, self.texture_width, self.texture_height)
            else:
                if self.anime_config.on_end:
                    self.anime_config.on_end()
                self.anime_config = None

        elif self.stay_anime_config is not None:
            if self.stay_anime_config.is_running():
                atlas_x, atlas_y = self.stay_anime_config.get_step()
                self._init_uv(atlas_x, atlas_y, self.texture_width, self.texture_height)
            else:
                self.stay_anime_config = None




class Layer:

    def __init__(self, tile_type: TILE_TYPE=None, backend: LayerBackend=None, shift=(0, 0)):
        self.tile_type = tile_type
        self.backend = backend
        self.vertex_array = VertexArray(0)
        self.fullscreen_mode = False
        self.fullscreen_columns = 0
        self.fullscreen_rows = 0
        self.shift = shift
        self.tiles: dict[tuple[int, int], Tile] = {}

        self.path = self.tile_type if isinstance(self.tile_type, str) else TILE_TYPE.to_string(self.tile_type)
        self.image = pyglet.image.load(
            f"./_resources/Tilesets/{self.path}.png"
        )
        self.texture = self.image.get_texture()

        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST)

        # Animation
        self.animation_steps = 1
        self.animation_speed = 1.0
        self.animation_timer = 0.0
        self.animation_index = 0

        # show hide
        self.hidden = False


    # --------------------------------------------------------
    # Settings
    # --------------------------------------------------------

    def fullscreen(self, enable=True):
        if self.fullscreen_mode != enable:
            self.fullscreen_mode = enable

    def animate(self, steps=1, speed=1.0):
        self.animation_steps = steps
        self.animation_speed = speed
        self.animation_timer = 0.0
        self.animation_index = 0

    def show(self):
        self.hidden = False

    def hide(self):
        self.hidden = True

    # --------------------------------------------------------
    # Tile conectivity management
    # --------------------------------------------------------

    def get_mask(self, has_tile, exclude_type=None):
        mask = 0

        for dx, dy, bit in DIRECTIONS:
            if dx == 0 or dy == 0:
                if has_tile[dx+1, dy+1] != -1 and (exclude_type is None or has_tile[dx+1, dy+1] != exclude_type):
                    mask |= bit

        diagonals = (
            (-1, 1, NW, N, W),
            ( 1, 1, NE, N, E),
            (-1, -1, SW, S, W),
            ( 1, -1, SE, S, E),
        )

        for dx, dy, diagonal, vertical, horizontal in diagonals:
            if (
                mask & vertical
                and mask & horizontal
                and has_tile[dx+1, dy+1] != -1
                and (exclude_type is None or has_tile[dx+1, dy+1] != exclude_type)
            ):
                mask |= diagonal

        return mask

    def get_atlas(self, has_tile, tile: Tile=None):
        mask = self.get_mask(has_tile)
        positions = MASKS.get(self.tile_type, {}).get(mask, [(0, 0)])


        if (isinstance(self.tile_type, str)):
            return positions[0]

        special_mask = SPECIAL_MASKS.get(self.tile_type)
        if (special_mask is None):
            # proba weightes are 80% the first one, remaining 20% are random
            if (len(positions) == 1):
                return positions[0]

            if (tile is None):
                return positions[0]
            if (tile.backend.type != self.tile_type):
                return positions[0]

            p = [0.6] + [0.4 / (len(positions) - 1)] * (len(positions) - 1)
            generator = np.random.default_rng(seed=hash(tile.backend.x*9.715+tile.backend.y*13.812+self.tile_type*100))
            random = generator.choice(positions, p=p)
            return random

        config = special_mask.get(mask)
        if (config is None):
            return positions[0]

        config_mask = self.get_mask(has_tile, exclude_type=self.tile_type)

        i = config.get(config_mask, 0)

        return positions[i]

    # --------------------------------------------------------
    # Vertex array management
    # --------------------------------------------------------

    def _gen_has_tile(self, x, y):
        has_tile = np.zeros((3, 3), dtype=bool) - 1
        if self.fullscreen_mode:
            return has_tile

        for dx, dy, _ in DIRECTIONS:
            tile = self.backend.tiles.get((x + dx, y + dy), None)
            if tile is None:
                continue

            tile_type = tile.type

            if (tile_type == self.tile_type):
                has_tile[dx+1, dy+1] = tile_type
            else:
                for type in COMBINED_LAYERS.get(tile_type, []):
                    if type == self.tile_type:
                        has_tile[dx+1, dy+1] = tile_type
                    if type in INTERACT_LAYERS.get(self.tile_type, []):
                        has_tile[dx+1, dy+1] = tile_type

                if tile_type == self.tile_type:
                    has_tile[dx+1, dy+1] = tile_type
                if tile_type in INTERACT_LAYERS.get(self.tile_type, []):
                    has_tile[dx+1, dy+1] = tile_type
        return has_tile

    def add_tile(self, x, y):
        if self.fullscreen_mode:
            return

        self._remove_tile(x, y)
        self._add_tile(x, y)
        self.update_neighborhood_atlas(x, y)

    def _add_tile(self, x, y):
        i = len(self.vertex_array) // 6
        tile = Tile(i, self.backend.tiles[(x, y)])
        self.tiles[(x, y)] = tile
        self.vertex_array.expand(6, tile.get_vertex_array())

    def remove_tile(self, x, y):
        self._remove_tile(x, y)
        self.update_neighborhood_atlas(x, y)

    def _remove_tile(self, x, y):
        if self.fullscreen_mode:
            return

        rm_tile = self.tiles.pop((x, y), None)
        if rm_tile is None:
            return


        self.vertex_array.splice(rm_tile.i * 6, 6)
        # Update the indices of tiles that were after the removed tile in the vertex array
        for (tx, ty), tile in self.tiles.items():
            if tile.i > rm_tile.i:
                tile.i = tile.i - 1


    def update_neighborhood_atlas(self, x, y):
        if self.hidden:
            return

        for dx in range(-1, 2):
            for dy in range(-1, 2):
                tile_x = x + dx
                tile_y = y + dy

                tile = self.tiles.get((tile_x, tile_y))
                if tile is not None:
                    has_tile = self._gen_has_tile(tile.backend.x, tile.backend.y)
                    atlas_x, atlas_y = self.get_atlas(has_tile, tile)
                    self._update_tile_atlas(tile_x, tile_y, atlas_x, atlas_y)

    def recompute_all_atlas(self):
        if self.hidden:
            return

        for (x, y), tile in self.tiles.items():
            has_tile = self._gen_has_tile(x, y)
            atlas_x, atlas_y = self.get_atlas(has_tile, tile)
            self._update_tile_atlas(x, y, atlas_x, atlas_y)

    def _update_tile_atlas(self, x, y, atlas_x, atlas_y):
        tile = self.tiles.get((x, y), None)
        if tile is None:
            raise ValueError(f"No tile at position ({x}, {y}) in layer '{self.tile_type}'.")

        tile._init_uv(atlas_x, atlas_y, self.texture.width, self.texture.height)


    def clear(self):
        self.tiles.clear()
        self.vertex_array.delete()
        self.vertex_array = VertexArray(0)


    def generate_vertex_array_fullscreen(self, view_zoom):
        if self.hidden:
            return
        width, height = view_zoom

        self.fullscreen_columns = ceil(width / TILE_SIZE) + 1
        self.fullscreen_rows = ceil(height / TILE_SIZE) + 1

        vertex_count = self.fullscreen_columns * self.fullscreen_rows * 6

        self.vertex_array.delete()
        self.vertex_array = VertexArray(vertex_count)

        for y in range(self.fullscreen_rows):
            for x in range(self.fullscreen_columns):

                has_tile = self._gen_has_tile(x, y)
                atlas_x, atlas_y = self.get_atlas(has_tile)

                u0 = (atlas_x * TILE_SIZE) / self.texture.width
                u1 = (atlas_x * TILE_SIZE + TILE_SIZE) / self.texture.width

                v0 = 1.0 - (atlas_y * TILE_SIZE) / self.texture.height
                v1 = 1.0 - (atlas_y * TILE_SIZE + TILE_SIZE) / self.texture.height

                positions = [
                    (0, 0),
                    (TILE_SIZE, 0),
                    (TILE_SIZE, TILE_SIZE),
                    (TILE_SIZE, TILE_SIZE),
                    (0, TILE_SIZE),
                    (0, 0),
                ]

                uvs = [
                    (u0, v0),
                    (u1, v0),
                    (u1, v1),
                    (u1, v1),
                    (u0, v1),
                    (u0, v0),
                ]

                index = (y * self.fullscreen_columns + x) * 6

                for j in range(6):
                    vertex = self.vertex_array[index + j]
                    vertex.position = positions[j]
                    vertex.uv = uvs[j]

    def update_position_vertex_array_fullscreen(self, view):
        if self.hidden:
            return
        if not self.fullscreen_mode:
            return

        cx, cy = view.center
        width, height = view.size

        # Visible world boundaries
        left = cx - width / 2
        top = cy - height / 2

        # Align the grid to tile boundaries
        start_x = floor(left / TILE_SIZE) * TILE_SIZE
        start_y = floor(top / TILE_SIZE) * TILE_SIZE

        for y in range(self.fullscreen_rows):
            for x in range(self.fullscreen_columns):

                tile_x = start_x + x * TILE_SIZE
                tile_y = start_y + y * TILE_SIZE

                index = (y * self.fullscreen_columns + x) * 6

                positions = [
                    (tile_x,              tile_y),
                    (tile_x + TILE_SIZE,  tile_y),
                    (tile_x + TILE_SIZE,  tile_y + TILE_SIZE),
                    (tile_x + TILE_SIZE,  tile_y + TILE_SIZE),
                    (tile_x,              tile_y + TILE_SIZE),
                    (tile_x,              tile_y),
                ]

                for j in range(6):
                    self.vertex_array[index + j].position = positions[j]

    # --------------------------------------------------------
    # Animation
    # --------------------------------------------------------

    def set_animation_frame(self, frame):
        delta = (
            (frame - self.animation_index)
            * TILE_SIZE
            / self.texture.width
        )

        if delta == 0:
            return

        for vertex in self.vertex_array:
            u, v = vertex.uv
            vertex.uv = (u + delta, v)

        self.animation_index = frame

    def update(self, dt):
        if self.hidden:
            return
        if self.animation_steps <= 1:
            for tile in self.tiles.values():
                tile.update(dt)
            return

        self.animation_timer += dt

        if self.animation_timer >= self.animation_speed:
            steps = int(self.animation_timer / self.animation_speed)
            self.animation_timer -= steps * self.animation_speed

            frame = (
                self.animation_index + steps
            ) % self.animation_steps

            self.set_animation_frame(frame)


    # --------------------------------------------------------
    # Rendering
    # --------------------------------------------------------

    def render(self, window):
        if self.hidden:
            return
        self.vertex_array.draw(window, self.texture, GL_TRIANGLES)




# ============================================================
# MAP
# ============================================================

class Map:

    def __init__(self, backend:BackendMap):
        self.backend = backend

        self.layer_groups = {
            "Background": {
                "Water": Layer("Water", self.backend.layers["Floor"]),
            },
            "Floor":{
                TILE_TYPE.GRASS: Layer(TILE_TYPE.GRASS, self.backend.layers["Floor"]),
                TILE_TYPE.BRIDGE: Layer(TILE_TYPE.BRIDGE, self.backend.layers["Floor"]),
                TILE_TYPE.DIRT: Layer(TILE_TYPE.DIRT, self.backend.layers["Floor"], shift=(0, 3)),
                TILE_TYPE.FARMLAND: Layer(TILE_TYPE.FARMLAND, self.backend.layers["Floor"], shift=(0, 3)),
                TILE_TYPE.PATH: Layer(TILE_TYPE.PATH, self.backend.layers["Floor"], shift=(0, 3)),
            },
            "Obstacles":{
                TILE_TYPE.COLIDER: Layer(TILE_TYPE.COLIDER, self.backend.layers["Obstacles"], shift=(0, 2)),
                TILE_TYPE.MAILBOX: Layer(TILE_TYPE.MAILBOX, self.backend.layers["Obstacles"], shift=(0, 2)),
                TILE_TYPE.CHEST: Layer(TILE_TYPE.CHEST, self.backend.layers["Obstacles"], shift=(0, 3)),
                TILE_TYPE.HOUSE: Layer(TILE_TYPE.HOUSE, self.backend.layers["Obstacles"], shift=(0, 3)),
            }
        }

        self.layer_groups["Background"]["Water"].fullscreen(True)
        self.layer_groups["Background"]["Water"].animate(steps=4, speed=0.5)

        self.moves_per_second = 1.0

        self.dialogue_box = None
        self.show_colider(False)

        self.update_stack = []

    def init(self, view, dialogue_box):
        self.dialogue_box = dialogue_box
        self.update_fullscreen_zoom(view)

    def show_colider(self, show=True):
        if show:
            self.layer_groups["Obstacles"][TILE_TYPE.COLIDER].show()
            self.layer_groups["Obstacles"][TILE_TYPE.COLIDER].recompute_all_atlas()
        else:
            self.layer_groups["Obstacles"][TILE_TYPE.COLIDER].hide()

    def update_backend(self, backend):
        self.backend = backend
        for group_name, group in self.layer_groups.items():
            backend = self.backend.layers.get(group_name, None)
            if backend is not None:
                for layer in group.values():
                    layer.backend = backend

        self.update_layer_display()

    def updated_elements(self, updated_elements:"list[BackendUpdate]"):
        for update in updated_elements:
            if update.tile_type.is_openable():
                tile_type = update.tile_type
                group = tile_type.get_layer()
                tile:Tile = self.layer_groups[group][tile_type].tiles.get((update.x, update.y))

                if tile is not None:
                    tile.animate(update, self.moves_per_second)

            if (update.new_tile_type is not None and update.tile_type != update.new_tile_type):
                if update.delay / self.moves_per_second > 1.0 / 60.0: # if there is more than one frame
                    self.update_stack.append((update, time.time() + update.delay / self.moves_per_second))
                else:
                    self.add_tile(update.new_tile_type, update.x, update.y)



    def add_tile(self, tile_type:TILE_TYPE, x, y):
        group = tile_type.get_layer()
        for layer_type, layer in self.layer_groups[group].items():
            if layer_type == tile_type or layer_type in COMBINED_LAYERS.get(tile_type, []) :
                layer.add_tile(x, y)
            else:
                layer.remove_tile(x, y)

    def remove_tile(self, group: str, x, y):
        layers = self.layer_groups.get(group, None)
        for layer_name, layer in layers.items():
            layers[layer_name].remove_tile(x, y)


    def clear(self):
        for group in self.layer_groups.values():
            for layer in group.values():
                layer.clear()

    def update_layer_display(self):
        filter_tile_type = None

        if (filter_tile_type is None):
            self.clear()

        for group_name in self.backend.layers:
            for (x, y), tile in self.backend.layers[group_name].tiles.items():
                self.add_tile(tile.type, x, y)


    def update_fullscreen_zoom(self, view):
        water_layer = self.layer_groups["Background"]["Water"]
        water_layer.generate_vertex_array_fullscreen(view.size)
        water_layer.update_position_vertex_array_fullscreen(view)

    def update_fullscreen_position(self, view):
        water_layer = self.layer_groups["Background"]["Water"]
        water_layer.update_position_vertex_array_fullscreen(view)

    def px_to_tile(self, px, py, layer_type=None):
        shift = (0, 0)
        if layer_type is not None:
            group = layer_type.get_layer()
            shift = self.layer_groups[group][layer_type].shift

        return (
            (px - shift[0]) // TILE_SIZE,
            (py - shift[1]) // TILE_SIZE
        )

    def tile_to_px(self, tile_x, tile_y, layer_type=None):
        shift = (0, 0)
        if layer_type is not None:
            group = layer_type.get_layer()
            shift = self.layer_groups[group][layer_type].shift
        return (
            tile_x * TILE_SIZE + shift[0],
            tile_y * TILE_SIZE + shift[1]
        )

    def set_moves_per_second(self, moves_per_second):
        self.moves_per_second = moves_per_second

    def update(self, dt):
        # consume updates from the stack if their delay has passed
        current_time = time.time()
        i = 0
        while i < len(self.update_stack):
            update, execute_time = self.update_stack[i]
            if current_time >= execute_time:
                self.add_tile(update.new_tile_type, update.x, update.y)
                self.update_stack.pop(i)
            else:
                i += 1

        for group in self.layer_groups.values():
            for layer in group.values():
                layer.update(dt)

    def render(self, window):
        for group in self.layer_groups.values():
            for layer in group.values():
                layer.render(window)

    def get_bounds(self):
        min_x = min_y = float('inf')
        max_x = max_y = float('-inf')

        for group in self.layer_groups.values():
            for layer in group.values():
                if layer.fullscreen_mode:
                    continue

                for x, y in layer.backend.tiles:
                    min_x = min(min_x, x)
                    min_y = min(min_y, y)
                    max_x = max(max_x, x + 1)
                    max_y = max(max_y, y + 1)

        if min_x == float('inf'):
            return (-8, -8, 8, 8)

        return (
            min_x * TILE_SIZE,
            min_y * TILE_SIZE,
            (max_x - min_x) * TILE_SIZE,
            (max_y - min_y) * TILE_SIZE
        )
