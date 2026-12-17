import time

from Backend.tile_type import TILE_TYPE

def nb_frames(atlas_from, atlas_to):
    """Calculate the number of frames in the animation based on atlas coordinates."""
    return (abs(atlas_to[0] - atlas_from[0]) + 1) * (abs(atlas_to[1] - atlas_from[1]) + 1)

class AnimeConfig:
    def __init__(self, atlas_from, atlas_to, fps=None, loop=False):
        self.atlas_from = atlas_from
        self.atlas_to = atlas_to

        self.fps = fps
        if self.fps is None:
            self.fps = nb_frames(atlas_from, atlas_to)

        self.start_time = None
        self.loop = loop
        self.running = False
        self.on_end = None  # Callback function to be called when the animation ends

    def get_step(self):
        """Get the current step of the animation based on elapsed time."""
        if (self.start_time is None):
            raise ValueError("Animation has not been started. Call start() before get_step().")

        elapsed_time = time.time() - self.start_time

        total_frames = nb_frames(self.atlas_from, self.atlas_to)
        if self.loop:
            current_frame = int((elapsed_time * self.fps * self.moves_per_second) % total_frames)
        else:
            current_frame = int(elapsed_time * self.fps * self.moves_per_second)
            if current_frame >= total_frames:
                current_frame = total_frames - 1  # Clamp to the last frame
                self.running = False  # Stop the animation if it's not looping

        dir_x = self.atlas_to[0] - self.atlas_from[0]
        dir_y = self.atlas_to[1] - self.atlas_from[1]
        dir_x = dir_x // abs(dir_x) if dir_x != 0 else 0
        dir_y = dir_y // abs(dir_y) if dir_y != 0 else 0

        curr_x = current_frame % (abs(self.atlas_to[0] - self.atlas_from[0]) + 1)
        curr_y = current_frame // (abs(self.atlas_to[0] - self.atlas_from[0]) + 1)

        atlas_x = self.atlas_from[0] + dir_x * curr_x
        atlas_y = self.atlas_from[1] + dir_y * curr_y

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
MAIL_BOX_ACTIVATED = AnimeConfig(atlas_from=(0, 2), atlas_to=(1, 2), loop=True)
MAIL_BOX_DEACTIVATION = AnimeConfig(atlas_from=(0, 3), atlas_to=(4, 3), fps=2)
MAIL_BOX_OPENING = AnimeConfig(atlas_from=(0, 4), atlas_to=(4, 4))
MAIL_BOX_CLOSING = AnimeConfig(atlas_from=(0, 6), atlas_to=(2, 6))

CHEST_OPENING = AnimeConfig(atlas_from=(0, 0), atlas_to=(4, 0))
CHEST_CLOSING = AnimeConfig(atlas_from=(4, 0), atlas_to=(0, 0))


ACTIVATION = {
    TILE_TYPE.MAILBOX: MAIL_BOX_ACTIVATION,
}
DEACTIVATION = {
    TILE_TYPE.MAILBOX: MAIL_BOX_DEACTIVATION,
}
ACTIVATED = {
    TILE_TYPE.MAILBOX: MAIL_BOX_ACTIVATED,
}
OPENING = {
    TILE_TYPE.MAILBOX: MAIL_BOX_OPENING,
    TILE_TYPE.CHEST: CHEST_OPENING,
}
CLOSING = {
    TILE_TYPE.MAILBOX: MAIL_BOX_CLOSING,
    TILE_TYPE.CHEST: CHEST_CLOSING,
}

def activation(tile_type: TILE_TYPE) -> AnimeConfig:
    return ACTIVATION.get(tile_type, None)

def deactivation(tile_type: TILE_TYPE) -> AnimeConfig:
    return DEACTIVATION.get(tile_type, None)

def activated(tile_type: TILE_TYPE) -> AnimeConfig:
    return ACTIVATED.get(tile_type, None)

def opening(tile_type: TILE_TYPE) -> AnimeConfig:
    return OPENING.get(tile_type, None)

def closing(tile_type: TILE_TYPE) -> AnimeConfig:
    return CLOSING.get(tile_type, None)
