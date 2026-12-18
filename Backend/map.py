
from Backend.item import Item
from Backend.stats import Statistics
from Backend.updates import Update
from Backend.tile_type import PLANT_TYPE, TILE_TYPE



class ActivationCondition():
    def __init__(self, after: int):
        self.after = after
        self.filled = False


    @staticmethod
    def from_json(json_object):
        """load activation condition data from json_object."""
        return ActivationCondition(after=json_object["after"])

    def to_json(self):
        """save activation condition data to json_object."""
        return {
            "after": self.after
        }

class Tile:
    def __init__(self, type:TILE_TYPE, x:int, y:int, plant_type=None, growth_stage=None):
        self.type = type
        self.plant_type = PLANT_TYPE(plant_type) if plant_type else None
        self.growth_stage = growth_stage
        self.x = x
        self.y = y
        self.activation_condition = None
        self.active = False
        self.opened = False
        self.message = None
        self.content: Item = None
        self.has_been_opened = False  # Track if the tile has been opened at least once
        self.walked = False # Track if the tile has been walked on at least once

    def dig(self):
        if self.type == TILE_TYPE.DIRT or self.type == TILE_TYPE.GRASS or self.type == TILE_TYPE.FARMLAND:
            self.type = TILE_TYPE.FARMLAND
            return True
        return False

    @staticmethod
    def from_json(json_object):
        """load tile data from json_object."""
        tile = Tile(
            type=TILE_TYPE(json_object["type"]),
            x=json_object["x"],
            y=json_object["y"]
        )
        if "plant_type" in json_object:
            tile.plant_type = PLANT_TYPE(json_object["plant_type"])
        if "growth_stage" in json_object:
            tile.growth_stage = json_object["growth_stage"]
        if "activation_condition" in json_object:
            tile.activation_condition = ActivationCondition.from_json(json_object["activation_condition"])
        if "active" in json_object:
            tile.active = json_object["active"]
        if "opened" in json_object:
            tile.opened = json_object["opened"]
        if "message" in json_object:
            tile.message = json_object["message"]
        if "content" in json_object:
            tile.content = Item.from_json(json_object["content"])
        return tile

    def to_json(self):
        """save tile data to json_object."""
        data = {
            "x": int(self.x),
            "y": int(self.y),
            "type": int(self.type),
        }
        if self.plant_type:
            data["plant_type"] = int(self.plant_type)
        if self.growth_stage is not None:
            data["growth_stage"] = self.growth_stage
        if self.activation_condition:
            data["activation_condition"] = self.activation_condition.to_json()
        if self.active:
            data["active"] = self.active
        if self.opened:
            data["opened"] = self.opened
        if self.message:
            data["message"] = self.message
        if self.content:
            data["content"] = self.content.to_json()
        return data

    def can_activate(self, step:int):
        """Check if the tile can be activated based on the current step."""
        if self.active:
            return False
        if self.activation_condition is None:
            return False
        if self.activation_condition.filled:
            return False
        if step >= self.activation_condition.after:
            self.activation_condition.filled = True
            return True
        return False

    def activate(self):
        self.active = True

    def deactivate(self):
        if self.active:
            self.active = False
            return True
        return False

    def open(self):
        if self.active:
            self.opened = True
            return self.deactivate()

        if not self.opened:
            self.opened = True
            return True
        return False

    def close(self):
        if self.opened:
            self.has_been_opened = True
            self.opened = False
            return True
        return False

    def is_active(self):
        return self.active

    def get_content(self):
        if self.has_been_opened:
            return None
        return self.content


class Layer:
    def __init__(self):
        self.tiles: dict[tuple[int, int], Tile] = {}

    def add(self, x, y, type, additional_data=None):
        self.tiles[(x, y)] = Tile(type, x, y, **additional_data)

    def remove(self, x, y):
        self.tiles.pop((x, y), None)

    # --------------------------------------------------------
    # Saving and loading methods
    # --------------------------------------------------------

    @staticmethod
    def from_json(json_object):
        """load layer data from json_object."""
        layer_instance = Layer()
        layer_instance.tiles = {(tile_data["x"], tile_data["y"]): Tile.from_json(tile_data) for tile_data in json_object["tiles"]}
        return layer_instance

    def to_json(self):
        """save layer data to json_object."""
        return {
            "tiles": [tile.to_json() for tile in self.tiles.values()]
        }


class Map:
    def __init__(self):
        self.layers: dict[str, Layer] = {
            "Floor": Layer(),
            "Obstacles": Layer()
        }

    def add_tile(self, type:TILE_TYPE, x, y, additional_data):
        layer_name = type.get_layer()
        self.layers[layer_name].add(x, y, type, additional_data)

    def get_tile(self, layer_name, x, y) -> Tile:
        if layer_name in self.layers:
            return self.layers[layer_name].tiles.get((x, y))
        return None

    def remove_tile(self, layer_name, x, y):
        if layer_name in self.layers:
            self.layers[layer_name].remove(x, y)

    def set_tile_walked(self, x, y, walked=True):
        tile = self.get_tile("Floor", x, y)
        if tile:
            tile.walked = walked

    def collides(self, x, y):
        """Check if the position (x, y) collides with any tile in the map."""
        return bool((x, y) not in self.layers["Floor"].tiles) or \
                bool((x, y) in self.layers["Obstacles"].tiles)

    def update(self, stats:Statistics):
        """Update the map state based on the current step."""
        updated_elements = []
        for layer in self.layers.values():
            for tile in layer.tiles.values():
                if tile.can_activate(stats.total_actions):
                    tile.activate()
                    updated_elements.append(Update(
                        x=tile.x,
                        y=tile.y,
                        tile_type=tile.type,
                        activated=True
                    ))
        return updated_elements

    def get_all_items(self) -> list[Item]:
        """Get all items present in the map."""
        items = []
        for layer in self.layers.values():
            for tile in layer.tiles.values():
                if tile.content is not None:
                    items.append(tile.content)
        return items


    # --------------------------------------------------------
    # Saving and loading methods
    # --------------------------------------------------------

    @staticmethod
    def from_json(json_object):
        """load map data from json_object."""
        map_instance = Map()
        for name, layer in json_object["layers"].items():
            layer = Layer.from_json(layer)
            map_instance.layers[name] = layer
        return map_instance

    def to_json(self):
        """save map data to json_object."""
        return {
            "layers": {name: layer.to_json() for name, layer in self.layers.items()}
        }



