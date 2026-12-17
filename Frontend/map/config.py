

from Backend.directions import N, NE, E, SE, S, SW, W, NW
from Backend.tile_type import TILE_TYPE

TILE_SIZE = 16

def _s(*bits):
    """_s the given bit flags."""
    return sum(bits)

# -------------------------------------------------------------------------------------------------------
# GRASS
# -------------------------------------------------------------------------------------------------------

MASK = [
    # SQUARE 3x3 BLOCK (0..2, 0..2) ATLAS CELLS
    (_s(E, S, SE), (0, 0)),  # No neighbours
    (_s(W, E, SW, S, SE), (1, 0)),
    (_s(W, SW, S), (2, 0)),
    (_s(N, NE, E, S, SE), (0, 1)),
    (_s(NW, N, NE, W, E, SW, S, SE), (1, 1), (0, 5), (1, 5), (2, 5), (3, 5), (4, 5), (5, 5), (0, 6), (1, 6), (2, 6), (3, 6), (4, 6), (5, 6)),
    (_s(NW, N, W, SW, S), (2, 1)),
    (_s(N, NE, E), (0, 2)),
    (_s(NW, N, NE, W, E), (1, 2)),
    (_s(NW, N, W), (2, 2)),

    # VERTICAL LINE
    (_s(S), (3, 0)),
    (_s(N, S), (3, 1)),
    (_s(N), (3, 2)),

    # HORIZONTAL LINE
    (_s(E), (0, 3)),
    (_s(W, E), (1, 3)),
    (_s(W), (2, 3)),

    # EMPTY
    (_s(), (3, 3)),

    # OTHERS :
    (_s(E, S), (4, 0)),
    (_s(W, E, SW, S), (5, 0)),
    (_s(W, E, S, SE), (6, 0)),
    (_s(W, S), (7, 0)),

    (_s(N, NE, E, S), (4, 1)),
    (_s(NW, N, NE, W, E, SW, S), (5, 1)),
    (_s(NW, N, NE, W, E, S, SE), (6, 1)),
    (_s(NW, N, W, S), (7, 1)),

    (_s(N, E, S, SE), (4, 2)),
    (_s(NW, N, W, E, SW, S, SE), (5, 2)),
    (_s(N, NE, W, E, SW, S, SE), (6, 2)),
    (_s(N, W, SW, S), (7, 2)),

    (_s(N, E), (4, 3)),
    (_s(NW, N, W, E), (5, 3)),
    (_s(N, NE, W, E), (6, 3)),
    (_s(N, W), (7, 3)),

    (_s(W, E, S), (8, 0)),
    (_s(NE, N, NW, W, E, S), (8, 1)),
    (_s(N, W, E, SW, S, SE), (8, 2)),
    (_s(N, W, E), (8, 3)),

    (_s(N, E, S), (4, 4)),
    (_s(NW, N, W, E, SW, S), (5, 4)),
    (_s(N, NE, W, E, S, SE), (6, 4)),
    (_s(N, W, S), (7, 4)),

    (_s(N, W, E, S), (8, 4)),

    (_s(N, NE, W, E, SW, S), (9, 0)),
    (_s(NW, N, W, E, S, SE), (9, 1)),

    (_s(N, W, E, S, SE), (9, 2)),
    (_s(N, W, E, SW, S), (10, 2)),
    (_s(N, NE, W, E, S), (9, 3)),
    (_s(NW, N, W, E, S), (10, 3))
]

MASK_TO_ATLAS_DEFAULT = {m[0]: m[1:] for m in MASK}

# -------------------------------------------------------------------------------------------------------
# BRIDGE
# -------------------------------------------------------------------------------------------------------

MASK_BRIDGE = [
    (_s(W), (1, 0), (1, 1)),
    (_s(E), (0, 0), (0, 1)),
    (_s(W, E), (0, 2), (1, 2), (2, 0), (2, 1)),

    (_s(N), (3, 1)),
    (_s(S,), (3, 0)),
    (_s(N, S), (2, 2)),

    (_s(), (3, 2)),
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
    (_s(N), (0, 2)),
    (_s(S,), (0, 0)),
    (_s(N, S), (0, 1)),

    (_s(W), (3, 3)),
    (_s(E), (1, 3)),
    (_s(W, E), (2, 3)),

    (_s(E, S), (1, 1)),
    (_s(W, S), (2, 1)),
    (_s(N, E), (1, 2)),
    (_s(N, W), (2, 2)),

    (_s(), (0, 1)),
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
}


class Config:
    def __init__(self, size, shift=(0, 0)):
        self.size = size
        self.shift = shift

SPECIAL_TILE_CONFIG = {
    TILE_TYPE.CHEST: Config((48, 48), shift=(0, 6)),
    TILE_TYPE.MAILBOX: Config((32, 48), shift=(4, 16)),
    TILE_TYPE.HOUSE: Config((96, 80), shift=(0, 0)),
}