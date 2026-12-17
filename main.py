from bot import *
import numpy as np

bot.exercise("level2")

for i in range(2):
    bot.down()

for i in range(7):
    bot.right()

bot.open()
bot.close()
bot.run(2)