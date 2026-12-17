


import enum


class ITEM_TYPE(enum.IntEnum):
    NONE = 0
    HOE = 1

    def to_string(item_type):
        if item_type == ITEM_TYPE.NONE:
            return "None"
        if item_type == ITEM_TYPE.HOE:
            return "Hoe"
        raise ValueError(f"Unknown item type: {item_type}")

    def get_texture(item_type):
        if item_type == ITEM_TYPE.NONE:
            return "none"
        if item_type == ITEM_TYPE.HOE:
            return "Tools"
        raise ValueError(f"Unknown item type: {item_type}")

    def get_atlas(item_type):
        if item_type == ITEM_TYPE.NONE:
            return (0, 0)
        if item_type == ITEM_TYPE.HOE:
            return (4, 4)
        raise ValueError(f"Unknown item type: {item_type}")

class Item:
    def __init__(self, type:ITEM_TYPE):
        self.type = type

    @staticmethod
    def from_json(json_object):
        """load item data from json_object."""
        return Item(type=ITEM_TYPE(json_object["type"]))

    def to_json(self):
        """save item data to json_object."""
        return {
            "type": int(self.type)
        }