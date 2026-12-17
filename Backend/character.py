
from Backend.directions import N, E, S, W
class Character:
    def __init__(self, x, y, d=S):
        self.x = x
        self.y = y
        self.last_x = x
        self.last_y = y
        self.direction = d

        self.bump = False

    def face(self, d):
        self.direction = d

    def move(self, dx, dy):
        if dx == 0 and dy == 0:
            return

        if dx > 0:
            self.direction = E
        elif dx < 0:
            self.direction = W
        elif dy > 0:
            self.direction = N
        elif dy < 0:
            self.direction = S

        self.bump = False
        self.bump_x = self.x
        self.bump_y = self.y
        self.last_x = self.x
        self.last_y = self.y
        self.x += dx
        self.y += dy

    def reset_move(self):
        self.bump = True
        self.bump_x = self.x
        self.bump_y = self.y
        self.x = self.last_x
        self.y = self.last_y

    def face_tile(self):
        if self.direction == N:
            return self.x, self.y + 1
        elif self.direction == E:
            return self.x + 1, self.y
        elif self.direction == S:
            return self.x, self.y - 1
        elif self.direction == W:
            return self.x - 1, self.y

    # --------------------------------------------------------
    # Saving and loading methods
    # --------------------------------------------------------

    @staticmethod
    def from_json(json_object):
        """load character data from json_object."""
        return Character(
            x=json_object["x"],
            y=json_object["y"],
            d=json_object["direction"]
        )

    def to_json(self):
        """save character data to json_object."""
        return {
            "x": self.x,
            "y": self.y,
            "direction": self.direction
        }