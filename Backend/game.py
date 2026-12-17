

import json

from Backend.tile_type import TILE_TYPE
from Backend.map import Map
from Backend.character import Character
from Backend.directions import N, E, S, W
from Backend.stats import ScoreSaver, StarRule, Statistics
from Backend.updates import Update

class Game():

    def __init__(self):
        self.map = Map()
        self.characters:"list[Character]" = []
        self.stats = Statistics()
        self.stars:"list[StarRule]" = []
        self.win_target:Update = None
        self.score_saver = ScoreSaver("./_artifacts/scores.json")
        self.score_saver.load()
        self.level_name = None

    def _add_character(self, x:int, y:int, direction=S):
        self.characters.append(Character(x, y, direction))


    # --------------------------------------------------------
    # Saving and loading methods
    # --------------------------------------------------------

    def from_json(self, json_object):
        """load game data from json_object."""
        self.map = Map.from_json(json_object["map"])
        self.characters = [Character.from_json(c) for c in json_object["characters"]]
        self.stars = [StarRule.from_json(s) for s in json_object.get("stars", [])]
        if "win_target" in json_object:
            self.win_target = Update.from_json(json_object["win_target"])


    def to_json(self):
        """save game data to json_object."""
        data = {
            "map": self.map.to_json(),
            "characters": [c.to_json() for c in self.characters]
        }
        if len(self.stars) > 0:
            data["stars"] = [s.to_json() for s in self.stars]

        if self.win_target is not None:
            data["win_target"] = self.win_target.to_json()
        return data

    def save(self, path:str):
        with open(path, "w") as file:
            js = self.to_json()
            json.dump(js, file, indent=1, ensure_ascii=False)

    def load(self, path:str):

        self.level_name = ".".join(path.split("/")[-1].split(".")[:-1])
        try:
            with open(path, "r") as file:
                try:
                    json_object = json.load(file)
                    self.from_json(json_object)
                except json.JSONDecodeError:
                    print(f"Error decoding file {self.level_name}.json.")
                    return False
        except FileNotFoundError:
            print(f"Exercise {self.level_name} not found.")
            return False

        if (self.score_saver.save_score(self.level_name, 0)):
            self.score_saver.save()

        return True

    def get_end_update(self) -> Update:
        end_update = Update(completed=self.stats.completed)

        if self.stats.completed:
            end_update.stars = self.eval_stars()
        else:
            end_update.stars = [False] * len(self.stars)
        return end_update

    def eval_stars(self):
        """Evaluate the star rules based on the current statistics."""
        earned_stars = [False] * len(self.stars)
        for i, star_rule in enumerate(self.stars):
            if star_rule.is_earned(self.stats, self.map):
                earned_stars[i] = True
        return earned_stars


    def update_win_condition(self, updated_elements:"dict[str, list[Update]]"):

        for component, list in updated_elements.items():
            for update in list:
                if (update.met_condition(self.win_target)):
                    self.stats.completed = True
                    return

    def update(self, updated_elements:"dict[str, list[Update]]"=None):
        if updated_elements is None:
            updated_elements = {}

        map_updates = self.map.update(self.stats)
        if len(map_updates) > 0:
            updated_elements["map"] = map_updates

        self.update_win_condition(updated_elements)
        return updated_elements



    def up(self, i:int=0):
        self.characters[i].move(0, 1)
        if self.map.collides(self.characters[i].x, self.characters[i].y):
            self.characters[i].reset_move()
            self.stats.total_bumps += 1
        self.stats.total_actions += 1
        return self.update()

    def stay(self, i:int=0):
        self.stats.total_actions += 1
        return self.update()

    def down(self, i:int=0):
        self.characters[i].move(0, -1)
        if self.map.collides(self.characters[i].x, self.characters[i].y):
            self.characters[i].reset_move()
            self.stats.total_bumps += 1
        self.stats.total_actions += 1
        return self.update()

    def left(self, i:int=0):
        self.characters[i].move(-1, 0)
        if self.map.collides(self.characters[i].x, self.characters[i].y):
            self.characters[i].reset_move()
            self.stats.total_bumps += 1
        self.stats.total_actions += 1
        return self.update()

    def right(self, i:int=0):
        self.characters[i].move(1, 0)
        if self.map.collides(self.characters[i].x, self.characters[i].y):
            self.characters[i].reset_move()
            self.stats.total_bumps += 1
        self.stats.total_actions += 1
        return self.update()

    def face_up(self, i:int=0):
        self.characters[i].face(N)
        self.stats.total_actions += 1
        return self.update()

    def face_down(self, i:int=0):
        self.characters[i].face(S)
        self.stats.total_actions += 1
        return self.update()

    def face_left(self, i:int=0):
        self.characters[i].face(W)
        self.stats.total_actions += 1
        return self.update()

    def face_right(self, i:int=0):
        self.characters[i].face(E)
        self.stats.total_actions += 1
        return self.update()

    def open(self, i:int=0):
        x, y = self.characters[i].face_tile()
        tile = self.map.get_tile("Obstacles", x, y)

        updates = []
        if tile and tile.type.is_openable() and not tile.opened:
            update = Update(x=x, y=y, tile_type=tile.type)
            if tile.message is not None:
                update.dialogue_message = tile.message

            if tile.get_content() is not None:
                update.content = tile.content

            if (tile.deactivate()):
                update.activated = False
                update.opened = True

            elif (tile.open()):
                update.opened = True

            if (update.opened == True):
                updates.append(update)
        else:
            self.stats.total_failed_interactions += 1

        self.stats.total_actions += 1

        return self.update({"map":updates})

    def close(self, i:int=0):
        x, y = self.characters[i].face_tile()
        tile = self.map.get_tile("Obstacles", x, y)

        updates = []
        if tile and tile.type.is_openable() and tile.close():
            updates.append(Update(x=x, y=y, tile_type=tile.type, opened=False))
        else:
            self.stats.total_failed_interactions += 1

        self.stats.total_actions += 1

        return self.update({"map":updates})

    def dig(self, i:int=0):
        x, y = self.characters[i].face_tile()
        tile = self.map.get_tile("Obstacles", x, y)

        updates = []
        if tile and tile.type == TILE_TYPE.DIRT:
            if (tile.dig()):
                updates.append(Update(x=x, y=y, tile_type=tile.type))
        else:
            self.stats.total_failed_interactions += 1

        self.stats.total_actions += 1

        return self.update({"map":updates})

    def _end(self):
        end_update = self.get_end_update()
        nb_stars = sum(end_update.stars)
        self.score_saver.save_score(self.level_name, nb_stars)
        self.score_saver.save()
        return {"end":[end_update]}

