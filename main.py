from bot import *
import numpy as np

bot.exercise("level1")

bot.left()
for i in range(3):
    bot.up()
for i in range(1):
    bot.left()
bot.open()

bot.run(4)