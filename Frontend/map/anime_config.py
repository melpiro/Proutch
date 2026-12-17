import time

from Backend.tile_type import TILE_TYPE


class AnimeConfig:
    def __init__(self, atlas_from, atlas_to, fps=4, loop=False):
        self.atlas_from = atlas_from
        self.atlas_to = atlas_to
        self.fps = fps
        self.start_time = None
        self.loop = loop
        self.running = False
        self.on_end = None  # Callback function to be called when the animation ends

    def get_step(self):
        """Get the current step of the animation based on elapsed time."""
        if (self.start_time is None):
            raise ValueError("Animation has not been started. Call start() before get_step().")

        elapsed_time = time.time() - self.start_time

        total_frames = (self.atlas_to[0] - self.atlas_from[0] + 1) * (self.atlas_to[1] - self.atlas_from[1] + 1)
        if self.loop:
            current_frame = int((elapsed_time * self.fps * self.moves_per_second) % total_frames)
        else:
            current_frame = int(elapsed_time * self.fps * self.moves_per_second)
            if current_frame >= total_frames:
                current_frame = total_frames - 1  # Clamp to the last frame
                self.running = False  # Stop the animation if it's not looping

        atlas_x = self.atlas_from[0] + (current_frame % (self.atlas_to[0] - self.atlas_from[0] + 1))
        atlas_y = self.atlas_from[1] + (current_frame // (self.atlas_to[0] - self.atlas_from[0] + 1))
        return atlas_x, atlas_y

    def start(self, moves_per_second: float = 1.0):
        """Reset the animation to the starting frame."""
        self.start_time = time.time()
        self.running = True
        self.moves_per_second = moves_per_second

    def stop(self):
        """Stop the animation."""
        self.running = False
        self.start_time = None

    def copy(self):
        """Create a copy of the AnimeConfig."""
        return AnimeConfig(self.atlas_from, self.atlas_to, self.fps, self.loop)

    def is_running(self):
        """Check if the animation is currently running."""
        return self.running

MAIL_BOX_ACTIVATION = AnimeConfig(atlas_from=(0, 1), atlas_to=(3, 1), fps=2)
MAIL_BOX_ACTIVATED = AnimeConfig(atlas_from=(0, 2), atlas_to=(1, 2), fps=2, loop=True)
MAIL_BOX_DEACTIVATION = AnimeConfig(atlas_from=(0, 3), atlas_to=(4, 3), fps=2)

def activation(tile_type: TILE_TYPE) -> AnimeConfig:
    if tile_type == TILE_TYPE.MAILBOX:
        return MAIL_BOX_ACTIVATION
    return None

def deactivation(tile_type: TILE_TYPE) -> AnimeConfig:
    if tile_type == TILE_TYPE.MAILBOX:
        return MAIL_BOX_DEACTIVATION
    return None

def activated(tile_type: TILE_TYPE) -> AnimeConfig:
    if tile_type == TILE_TYPE.MAILBOX:
        return MAIL_BOX_ACTIVATED
    return None

def opening(tile_type: TILE_TYPE) -> AnimeConfig:
    return None

def closing(tile_type: TILE_TYPE) -> AnimeConfig:
    return None
