


import enum


class ITEM_TYPE(enum.IntEnum):
    NONE = 0
    HOE = 1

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