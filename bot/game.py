
import builtins
import threading
import time
from enum import IntEnum, auto

from Backend.game import Game
from Backend.updates import Update
from Frontend.character.characters import ACTION_TYPE
from Frontend.game import Game as FrontendGame
from functools import wraps

game = Game()
interface = FrontendGame(game)

class POOL_TYPE(IntEnum):
    NONE = auto(),
    MOVE = auto()
    INTERACT = auto()
    ACTION_DIG = auto()
    PRINT = auto()

class Pool:
    def __init__(self):
        self.pool = []
        self.moves_per_second = 1


    def add(self, func, action_type, *args, **kwargs):
        self.pool.append((func, action_type, args, kwargs))

    def update(self):
        sleep_delay = 1.0 / float(self.moves_per_second)


        while not interface.is_running():
            time.sleep(0.1)
        time.sleep(0.2)

        # wait until the interface is running
        while not interface.is_running():
            time.sleep(0.1)

        for func, action_type, args, kwargs in self.pool:
            character_index = 0
            updated_elements = func(*args, **kwargs)

            if action_type == POOL_TYPE.MOVE:
                interface.update_character()
            elif action_type == POOL_TYPE.ACTION_DIG:
                interface.action_character(ACTION_TYPE.DIG)
            interface.updated_elements(updated_elements)

            self.sleep(sleep_delay)

            for key, value in updated_elements.items():
                for i in range(len(value)):
                    update:Update = value[i]
                    if (update.dialogue_message is not None):
                        interface.open_dialogue(update.dialogue_message)
                        while interface.is_running() and interface.dialogue_is_open():
                            time.sleep(0.1)

                    if update.content is not None:
                        interface.anime_content(character_index, update.content)
                        while interface.is_running() and interface.anime_content_running():
                            time.sleep(0.1)

        self.pool.clear()

    def sleep(self, seconds):
        UPDATE_FREQ = 100 #ms
        start = time.time()
        while time.time() - start < seconds:
            if not interface.is_running():
                return
            time.sleep(min(seconds, UPDATE_FREQ / 1000.0))

    def run(self, moves_per_second=1):
        self.add(game._end, POOL_TYPE.NONE)

        self.moves_per_second = moves_per_second
        self.thread = threading.Thread(target=self.update)
        self.thread.start()

    def stop(self):
        self.pool.clear()
        self.thread.join()

def loaded_successfully(default_value=None):
    def decorator(func):
        @wraps(func)
        def wrapper(self, *args, **kwargs):
            if self.loaded_successfully is False:
                return default_value
            return func(self, *args, **kwargs)
        return wrapper

    # Supports @hidden without parentheses
    if callable(default_value):
        func = default_value
        default_value = None
        return decorator(func)
    return decorator

class Bot:
    def __init__(self):
        self.pool = Pool()
        self.loaded_successfully = False

    def exercise(self, name):
        self.loaded_successfully = interface.load("./_artifacts/" + name + ".json")

    @loaded_successfully
    def right(self):
        self.pool.add(game.right, POOL_TYPE.MOVE)

    @loaded_successfully
    def left(self):
        self.pool.add(game.left, POOL_TYPE.MOVE)

    @loaded_successfully
    def up(self):
        self.pool.add(game.up, POOL_TYPE.MOVE)

    @loaded_successfully
    def down(self):
        self.pool.add(game.down, POOL_TYPE.MOVE)

    @loaded_successfully
    def face_up(self):
        self.pool.add(game.face_up, POOL_TYPE.NONE)

    @loaded_successfully
    def face_down(self):
        self.pool.add(game.face_down, POOL_TYPE.NONE)

    @loaded_successfully
    def face_left(self):
        self.pool.add(game.face_left, POOL_TYPE.NONE)

    @loaded_successfully
    def face_right(self):
        self.pool.add(game.face_right, POOL_TYPE.NONE)

    @loaded_successfully
    def stay(self):
        self.pool.add(game.stay, POOL_TYPE.NONE)

    @loaded_successfully
    def open(self):
        self.pool.add(game.open, POOL_TYPE.INTERACT)

    @loaded_successfully
    def close(self):
        self.pool.add(game.close, POOL_TYPE.INTERACT)

    @loaded_successfully
    def dig(self):
        self.pool.add(game.dig, POOL_TYPE.ACTION_DIG)

    @loaded_successfully
    def run(self, moves_per_second=2):
        if moves_per_second <= 0:
            moves_per_second = 0.1
        self.pool.run(moves_per_second)
        interface.run_game(moves_per_second)
        self.pool.stop()

bot = Bot()

def print(*args, **kwargs):
    bot.pool.add(builtins.print, POOL_TYPE.PRINT, *args, **kwargs)