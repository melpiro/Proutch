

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
    PLANT = 9
    PLANT_WATERED = 10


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
        if tile_type == TILE_TYPE.PLANT:
            return "Plant"
        if tile_type == TILE_TYPE.PLANT_WATERED:
            return "PlantWatered"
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
        if tile_type == TILE_TYPE.PLANT:
            return "Floor"
        if tile_type == TILE_TYPE.PLANT_WATERED:
            return "Floor"
        raise ValueError(f"Unknown tile type: {tile_type}")

    def is_openable(tile_type):
        if tile_type == TILE_TYPE.MAILBOX:
            return True
        if tile_type == TILE_TYPE.CHEST:
            return True
        return False


class PLANT_TYPE(IntEnum):
    NONE = 0
    MAIZE = 1
    CARROT = 2
    CABBAGE = 3
    BEETROOT = 4
    BAY = 5
    SALAD = 6
    WHEAT = 7
    PUMPKIN = 8
    TURNIP = 9
    STARFRUIT = 10
    ZUCCHINI = 11
    SUNFLOWER = 12
    WATERMELON = 13
    PINEAPPLE = 14