
import json

from Backend.tile_type import TILE_TYPE


class Statistics:
    def __init__(self):
        self.completed = False
        self.total_actions = 0
        self.total_bumps = 0
        self.total_failed_interactions = 0
        self.total_dig = 0
        self.total_failed_dig = 0

    def __repr__(self):
        return (
            f"""completed: {self.completed} """ +
            f"""total_actions: {self.total_actions} """ +
            f"""total_bumps: {self.total_bumps} """ +
            f"""total_failed_interactions: {self.total_failed_interactions} """
        )


def EQ(target, source):
    return target == source

def LE(target, source):
    return target <= source

def GE(target, source):
    return target >= source

def LT(target, source):
    return target < source

def GT(target, source):
    return target > source

def NE(target, source):
    return target != source



class WinRule:
    def __init__(self,
                 level_completed=None,
                 max_actions=None,
                 max_bumps=None,
                 max_failed_interactions=None,
                 max_dig=None,
                 max_failed_dig=None,
                 tile_status=None,
                 label=None):

        self.completed = level_completed
        self.max_actions = max_actions
        self.max_bumps = max_bumps
        self.max_failed_interactions = max_failed_interactions
        self.max_dig = max_dig
        self.max_failed_dig = max_failed_dig
        self.tile_status:list[TileStatus] = tile_status
        self.label = label

    @staticmethod
    def _check(source, operator: callable, target):
        if target is None:
            return True
        return operator(source, target)

    def _check_tile_status(self, map):
        if self.tile_status is None:
            return True

        for status in self.tile_status:
            if not status._check(map):
                return False
        return True

    def is_earned(self, stats:Statistics, map):
        """Check if the star rule is earned based on the provided statistics."""
        if not self._check(stats.completed, EQ, self.completed):
            return False
        if not self._check(stats.total_actions, LE, self.max_actions):
            return False
        if not self._check(stats.total_bumps, LE, self.max_bumps):
            return False
        if not self._check(stats.total_failed_interactions, LE, self.max_failed_interactions):
            return False
        if not self._check(stats.total_dig, LE, self.max_dig):
            return False
        if not self._check(stats.total_failed_dig, LE, self.max_failed_dig):
            return False
        if not self._check_tile_status(map):
            return False
        return True

    def __repr__(self):
        return (
            (f"""completed: {self.completed} """ if self.completed is not None else "") +
            (f"""max_actions: {self.max_actions} """ if self.max_actions is not None else "") +
            (f"""max_bumps: {self.max_bumps} """ if self.max_bumps is not None else "") +
            (f"""max_dig: {self.max_dig} """ if self.max_dig is not None else "") +
            (f"""max_failed_dig: {self.max_failed_dig} """ if self.max_failed_dig is not None else "") +
            (f"""max_failed_interactions: {self.max_failed_interactions} """ if self.max_failed_interactions is not None else "")
        )

    def to_json(self):
        data = {}
        if self.completed is not None:
            data["completed"] = self.completed
        if self.max_actions is not None:
            data["max_actions"] = self.max_actions
        if self.max_bumps is not None:
            data["max_bumps"] = self.max_bumps
        if self.max_dig is not None:
            data["max_dig"] = self.max_dig
        if self.max_failed_dig is not None:
            data["max_failed_dig"] = self.max_failed_dig
        if self.max_failed_interactions is not None:
            data["max_failed_interactions"] = self.max_failed_interactions
        if self.tile_status is not None:
            data["tile_status"] = [s.to_json() for s in self.tile_status]
        if self.label is not None:
            data["label"] = self.label
        return data

    @staticmethod
    def from_json(json_object):
        instance = WinRule()
        if "completed" in json_object:
            instance.completed = json_object["completed"]
        if "max_actions" in json_object:
            instance.max_actions = json_object["max_actions"]
        if "max_bumps" in json_object:
            instance.max_bumps = json_object["max_bumps"]
        if "max_dig" in json_object:
            instance.max_dig = json_object["max_dig"]
        if "max_failed_dig" in json_object:
            instance.max_failed_dig = json_object["max_failed_dig"]
        if "max_failed_interactions" in json_object:
            instance.max_failed_interactions = json_object["max_failed_interactions"]
        if "tile_status" in json_object:
            instance.tile_status = [TileStatus.from_json(s) for s in json_object["tile_status"]]
        if "label" in json_object:
            instance.label = json_object["label"]
        return instance


class TileStatus:
    def __init__(self, x:int, y:int, tile_type:int=None, opened:bool=None, walked:bool=None):
        self.x = x
        self.y = y
        self.tile_type:TILE_TYPE = tile_type
        self.opened = opened
        self.walked = walked

    def _check(self, map):
        type = TILE_TYPE.NONE if self.tile_type is None else self.tile_type
        layer = type.get_layer()
        tile = map.get_tile(layer, self.x, self.y)

        if tile is None:
            return False
        if self.tile_type is not None and tile.type != self.tile_type:
            return False
        if self.opened is not None and tile.opened != self.opened:
            return False
        if self.walked is not None and tile.walked != self.walked:
            return False
        return True

    def __repr__(self):
        return (
            f"""x: {self.x} """ +
            f"""y: {self.y} """ +
            (f"""tile_type: {self.tile_type} """ if self.tile_type is not None else "") +
            (f"""opened: {self.opened} """ if self.opened is not None else "") +
            (f"""walked: {self.walked} """ if self.walked is not None else "")
        )

    @staticmethod
    def from_json(json_object):
        """load tile status data from json_object."""
        status = TileStatus(
            x=json_object["x"],
            y=json_object["y"],
        )
        if "tile_type" in json_object:
            status.tile_type = TILE_TYPE(json_object["tile_type"])
        if "opened" in json_object:
            status.opened = json_object["opened"]
        if "walked" in json_object:
            status.walked = json_object["walked"]
        return status

    def to_json(self):
        """save tile status data to json_object."""
        data = {
            "x": int(self.x),
            "y": int(self.y),
            "tile_type": int(self.tile_type),
        }
        if self.opened is not None:
            data["opened"] = self.opened
        if self.walked is not None:
            data["walked"] = self.walked
        return data


class ScoreSaver:
    def __init__(self, path:str = "./_artifacts/scores.json"):
        self.path = path
        self.scores:dict[str, int] = {}

    def save_score(self, level_name:str, nb_stars:int):
        if level_name == "":
            return False
        if level_name.startswith("."):
            return False
        if level_name not in self.scores or nb_stars > self.scores[level_name]:
            self.scores[level_name] = nb_stars
            return True
        return False

    def get_score(self, level_name:str) -> int:
        return self.scores.get(level_name, 0)

    def get_total_stars(self) -> int:
        return sum(self.scores.values())

    def get_max_stars(self) -> int:
        return len(self.scores) * 3

    def load(self):
        try:
            with open(self.path, "r") as file:
                try:
                    json_object = json.load(file)
                except json.JSONDecodeError:
                    self.scores = {}
                else:
                    self.scores = json_object.get("scores", {})
        except FileNotFoundError:
            self.scores = {}

    def save(self):
        # if folder do not exist, create it
        import os
        folder = os.path.dirname(self.path)
        if not os.path.exists(folder):
            os.makedirs(folder)

        with open(self.path, "w") as file:
            json.dump({"scores": self.scores}, file, indent=1, ensure_ascii=False)

    def to_json(self):
        return {
            "scores": self.scores
        }

    @staticmethod
    def from_json(json_object):
        instance = ScoreSaver()
        instance.scores = json_object.get("scores", {})
        return instance

    def __repr__(self):
        return f"ScoreSaver(path={self.path}, scores={self.scores})"