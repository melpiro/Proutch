
from pathlib import Path
from Backend.directions import N, E, S, W
CHARACTER_FRAME_SIZE = 16
CHARACTER_SIZE = 32

MOTION_SPEED = 0.5  # seconds per tile
WALK_SPEED = 0.12      # Seconds per frame

CHARACTER_FRAMES = {
    S: [(0, 0), (1, 0), (2, 0), (3, 0)],
    N: [(0, 1), (1, 1), (2, 1), (3, 1)],
    W: [(0, 2), (1, 2), (2, 2), (3, 2)],
    E: [(0, 3), (1, 3), (2, 3), (3, 3)],
}
