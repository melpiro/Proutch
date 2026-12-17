


from Backend.tile_type import TILE_TYPE


class Update:
    def __init__(self,
                 x=None, y=None,
                 tile_type=None,
                 activated=None,
                 opened=None,
                 stars=None,
                 completed=None):
        self.x = x
        self.y = y
        self.tile_type: TILE_TYPE = tile_type
        self.activated = activated
        self.opened = opened

        self.stars = stars # no need to save
        self.completed = completed # no need to save
        self.dialogue_message = None # no need to save no need to print
        self.content = None # no need to save no need to print

    def __repr__(self):
        return (
            (f"""x: {self.x} """ if self.x is not None else "") +
            (f"""y: {self.y} """ if self.y is not None else "") +
            (f"""tile_type: {self.tile_type} """ if self.tile_type is not None else "") +
            (f"""activated: {self.activated} """ if self.activated is not None else "") +
            (f"""opened: {self.opened} """ if self.opened is not None else "") +
            (f"""stars: {self.stars} """ if self.stars is not None else "") +
            (f"""completed: {self.completed} """ if self.completed is not None else "") +
            (f"""content: {self.content} """ if self.content is not None else "")
        )

    @staticmethod
    def _met(source, target):
        """Check if all non-None attributes of source match those of target."""
        if (target is None):
            return True
        return source == target

    def met_condition(self, target:"Update"):
        if not isinstance(target, Update):
            return False
        if not self._met(self.x, target.x):
            return False
        if not self._met(self.y, target.y):
            return False
        if not self._met(self.tile_type, target.tile_type):
            return False
        if not self._met(self.activated, target.activated):
            return False
        if not self._met(self.opened, target.opened):
            return False
        if not self._met(self.stars, target.stars):
            return False
        if not self._met(self.completed, target.completed):
            return False
        return True

    def to_json(self):
        data = {}
        if self.x is not None:
            data["x"] = self.x
        if self.y is not None:
            data["y"] = self.y
        if self.tile_type is not None:
            data["tile_type"] = int(self.tile_type)
        if self.activated is not None:
            data["activated"] = self.activated
        if self.opened is not None:
            data["opened"] = self.opened
        return data

    @staticmethod
    def from_json(json_object):
        instance = Update()
        if "x" in json_object:
            instance.x = json_object["x"]
        if "y" in json_object:
            instance.y = json_object["y"]
        if "tile_type" in json_object:
            instance.tile_type = TILE_TYPE(json_object["tile_type"])
        if "activated" in json_object:
            instance.activated = json_object["activated"]
        if "opened" in json_object:
            instance.opened = json_object["opened"]
        return instance
