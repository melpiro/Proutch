
from Frontend.game import Game as FrontendGame
from Backend.game import Game

game = Game()
interface = FrontendGame(game, ".last.json")
interface.run_editor()