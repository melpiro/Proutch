

from Backend.directions import N, NE, E, SE, S, SW, W, NW
from Backend.tile_type import TILE_TYPE
from Frontend.map.atlas import Atlas


def _s(*bits):
    """_s the given bit flags."""
    return sum(bits)

# -------------------------------------------------------------------------------------------------------
# GRASS
# -------------------------------------------------------------------------------------------------------

MASK = [
    # SQUARE 3x3 BLOCK (0..2, 0..2) ATLAS CELLS
    (_s(E, S, SE), (0, 6)),  # No neighbours
    (_s(W, E, SW, S, SE), (1, 6)),
    (_s(W, SW, S), (2, 6)),
    (_s(N, NE, E, S, SE), (0, 5)),
    (_s(NW, N, NE, W, E, SW, S, SE), (1, 5), (0, 1), (1, 1), (2, 1), (3, 1), (4, 1), (5, 1), (0, 0), (1, 0), (2, 0), (3, 0), (4, 0), (5, 0)),
    (_s(NW, N, W, SW, S), (2, 5)),
    (_s(N, NE, E), (0, 4)),
    (_s(NW, N, NE, W, E), (1, 4)),
    (_s(NW, N, W), (2, 4)),

    # VERTICAL LINE
    (_s(S), (3, 6)),
    (_s(N, S), (3, 5)),
    (_s(N), (3, 4)),

    # HORIZONTAL LINE
    (_s(E), (0, 3)),
    (_s(W, E), (1, 3)),
    (_s(W), (2, 3)),

    # EMPTY
    (_s(), (3, 3)),

    # OTHERS :
    (_s(E, S), (4, 6)),
    (_s(W, E, SW, S), (5, 6)),
    (_s(W, E, S, SE), (6, 6)),
    (_s(W, S), (7, 6)),

    (_s(N, NE, E, S), (4, 5)),
    (_s(NW, N, NE, W, E, SW, S), (5, 5)),
    (_s(NW, N, NE, W, E, S, SE), (6, 5)),
    (_s(NW, N, W, S), (7, 5)),

    (_s(N, E, S, SE), (4, 4)),
    (_s(NW, N, W, E, SW, S, SE), (5, 4)),
    (_s(N, NE, W, E, SW, S, SE), (6, 4)),
    (_s(N, W, SW, S), (7, 4)),

    (_s(N, E), (4, 3)),
    (_s(NW, N, W, E), (5, 3)),
    (_s(N, NE, W, E), (6, 3)),
    (_s(N, W), (7, 3)),

    (_s(W, E, S), (8, 6)),
    (_s(NE, N, NW, W, E, S), (8, 5)),
    (_s(N, W, E, SW, S, SE), (8, 4)),
    (_s(N, W, E), (8, 3)),

    (_s(N, E, S), (4, 2)),
    (_s(NW, N, W, E, SW, S), (5, 2)),
    (_s(N, NE, W, E, S, SE), (6, 2)),
    (_s(N, W, S), (7, 2)),

    (_s(N, W, E, S), (8, 2)),

    (_s(N, NE, W, E, SW, S), (9, 5)),
    (_s(NW, N, W, E, S, SE), (9, 6)),

    (_s(N, W, E, S, SE), (9, 4)),
    (_s(N, W, E, SW, S), (10, 4)),
    (_s(N, NE, W, E, S), (9, 3)),
    (_s(NW, N, W, E, S), (10, 3))
]

MASK_TO_ATLAS_DEFAULT = {m[0]: m[1:] for m in MASK}

# -------------------------------------------------------------------------------------------------------
# BRIDGE
# -------------------------------------------------------------------------------------------------------

MASK_BRIDGE = [
    (_s(W), (1, 2), (1, 1)),
    (_s(E), (0, 2), (0, 1)),
    (_s(W, E), (0, 0), (1, 0), (2, 2), (2, 1)),

    (_s(N), (3, 1)),
    (_s(S,), (3, 2)),
    (_s(N, S), (2, 0)),

    (_s(), (3, 0)),
]

SPECIAL_BRIDGES = {
    _s(W, E):{
        _s(W, E):1,
        _s(W):2,
        _s(E):3,
    },
    _s(W):{
        _s(W):1,
    },
    _s(E):{
        _s(E):1,
    },
}

MASK_TO_ATLAS_BRIDGE = {m[0]: m[1:] for m in MASK_BRIDGE}

# -------------------------------------------------------------------------------------------------------
# PATH
# -------------------------------------------------------------------------------------------------------


MASK_PATH = [
    (_s(N), (0, 1)),
    (_s(S,), (0, 3)),
    (_s(N, S), (0, 2)),

    (_s(W), (3, 0)),
    (_s(E), (1, 0)),
    (_s(W, E), (2, 0)),

    (_s(E, S), (1, 2)),
    (_s(W, S), (2, 2)),
    (_s(N, E), (1, 1)),
    (_s(N, W), (2, 1)),

    (_s(), (0, 2)),
]

MASK_TO_ATLAS_PATH = {m[0]: m[1:] for m in MASK_PATH}

# -------------------------------------------------------------------------------------------------------
# GLOBAL CONFIGS
# -------------------------------------------------------------------------------------------------------


MASKS = {
    TILE_TYPE.GRASS: MASK_TO_ATLAS_DEFAULT,
    TILE_TYPE.DIRT: MASK_TO_ATLAS_DEFAULT,
    TILE_TYPE.BRIDGE: MASK_TO_ATLAS_BRIDGE,
    TILE_TYPE.PATH: MASK_TO_ATLAS_PATH,
    # TILE_TYPE.WATER: {}
}

SPECIAL_MASKS = {
    TILE_TYPE.BRIDGE: SPECIAL_BRIDGES
}


INTERACT_LAYERS = {
    TILE_TYPE.GRASS: [TILE_TYPE.BRIDGE],
    TILE_TYPE.DIRT: [TILE_TYPE.BRIDGE],
    TILE_TYPE.BRIDGE: [TILE_TYPE.GRASS, TILE_TYPE.DIRT],
}

COMBINED_LAYERS = {
    TILE_TYPE.DIRT: [TILE_TYPE.GRASS],
    TILE_TYPE.PATH: [TILE_TYPE.GRASS],
    TILE_TYPE.FARMLAND: [TILE_TYPE.DIRT, TILE_TYPE.GRASS],
    TILE_TYPE.PLANT: [TILE_TYPE.DIRT, TILE_TYPE.GRASS],
    TILE_TYPE.PLANT_WATERED: [TILE_TYPE.DIRT, TILE_TYPE.GRASS],
}


class Config:
    def __init__(self, size, shift=(0, 0)):
        self.size = size
        self.shift = shift

TILE_ATLAS = {
    TILE_TYPE.DIRT: Atlas(shift_x=0, shift_y=2),
    TILE_TYPE.PLANT: Atlas(shift_x=0, shift_y=6),
    TILE_TYPE.FARMLAND: Atlas(shift_x=0, shift_y=2),

    TILE_TYPE.CHEST: Atlas(x = 0, y = 1, size_x=48, size_y=48, shift_x=-16, shift_y=-16 + 6),
    TILE_TYPE.MAILBOX: Atlas(x = 0, y = 6, size_x=32, size_y=48, shift_x=-4, shift_y=0),
    TILE_TYPE.HOUSE: Atlas(size_x=96, size_y=80, shift_x=-40, shift_y=-32),
}