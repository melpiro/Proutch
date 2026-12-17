
import threading
import time

from Backend.updates import Update
from Frontend.game import Game as FrontendGame
from Backend.game import Game
from Backend.directions import E, N, S, W
from enum import IntEnum, auto
import builtins

game = Game()
interface = FrontendGame(game)

class POOL_TYPE(IntEnum):
    NONE = auto(),
    MOVE = auto()
    INTERACT = auto()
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
            updated_elements = func(*args, **kwargs)

            if action_type == POOL_TYPE.MOVE:
                interface.update_character()
                self.sleep(sleep_delay)
            elif action_type == POOL_TYPE.NONE:
                self.sleep(sleep_delay)

            interface.updated_elements(updated_elements)

            for key, value in updated_elements.items():
                for i in range(len(value)):
                    update:Update = value[i]
                    if (update.dialogue_message is not None):
                        interface.open_dialogue(update.dialogue_message)
                        while interface.dialogue_is_open():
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



class Bot:
    def __init__(self):
        self.pool = Pool()

    def exercise(self, name):
        interface.load("./_artifacts/" + name + ".json")

    def right(self):
        self.pool.add(game.right, POOL_TYPE.MOVE)

    def left(self):
        self.pool.add(game.left, POOL_TYPE.MOVE)

    def up(self):
        self.pool.add(game.up, POOL_TYPE.MOVE)

    def down(self):
        self.pool.add(game.down, POOL_TYPE.MOVE)

    def stay(self):
        self.pool.add(game.stay, POOL_TYPE.NONE)

    def open(self):
        self.pool.add(game.open, POOL_TYPE.INTERACT)

    def run(self, moves_per_second=1):
        self.pool.run(moves_per_second)
        interface.run_game(moves_per_second)
        self.pool.stop()

bot = Bot()

def print(*args, **kwargs):
    bot.pool.add(builtins.print, POOL_TYPE.PRINT, *args, **kwargs)