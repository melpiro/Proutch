

from enum import IntEnum, auto
class TILE_TYPE(IntEnum):
    NONE = -1
    COLIDER = 0
    GRASS = 1
    DIRT = 2
    BRIDGE = 3
    PATH = 7
    MAILBOX = 4
    CHEST = 5
    HOUSE = 6
    FARMLAND = 8


    def to_string(tile_type):
        if tile_type == TILE_TYPE.NONE:
            return "None"
        if tile_type == TILE_TYPE.COLIDER:
            return "Collider"
        if tile_type == TILE_TYPE.GRASS:
            return "Grass"
        if tile_type == TILE_TYPE.DIRT:
            return "Dirt"
        if tile_type == TILE_TYPE.BRIDGE:
            return "Bridge"
        if tile_type == TILE_TYPE.PATH:
            return "Path"
        if tile_type == TILE_TYPE.MAILBOX:
            return "Mailbox"
        if tile_type == TILE_TYPE.CHEST:
            return "Chest"
        if tile_type == TILE_TYPE.HOUSE:
            return "House"
        if tile_type == TILE_TYPE.FARMLAND:
            return "Farmland"
        raise ValueError(f"Unknown tile type: {tile_type}")

    def get_layer(tile_type):
        if tile_type == TILE_TYPE.NONE:
            return "Floor"
        if tile_type == TILE_TYPE.COLIDER:
            return "Obstacles"
        if tile_type == TILE_TYPE.GRASS:
            return "Floor"
        if tile_type == TILE_TYPE.DIRT:
            return "Floor"
        if tile_type == TILE_TYPE.BRIDGE:
            return "Floor"
        if tile_type == TILE_TYPE.PATH:
            return "Floor"
        if tile_type == TILE_TYPE.FARMLAND:
            return "Floor"
        if tile_type == TILE_TYPE.MAILBOX:
            return "Obstacles"
        if tile_type == TILE_TYPE.CHEST:
            return "Obstacles"
        if tile_type == TILE_TYPE.HOUSE:
            return "Obstacles"
        raise ValueError(f"Unknown tile type: {tile_type}")

    def is_openable(tile_type):
        if tile_type == TILE_TYPE.MAILBOX:
            return True
        if tile_type == TILE_TYPE.CHEST:
            return True
        return False