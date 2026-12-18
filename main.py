from bot import *
import numpy as np

bot.exercise(".last")

# bot.down()

# for j in range(2):
#     for i in range(4):
#         bot.dig()
#         bot.right()
#         bot.face_down()

#     if (j < 1):
#         bot.up()
#         for i in range(4):
#             bot.left()
#         bot.face_down()

for i in range(4):
    bot.dig()
    bot.right()
    bot.face_down()
bot.left()
bot.down()
bot.down()
bot.down()
bot.face_up()
for i in range(4):
    bot.dig()
    bot.left()
    bot.face_up()

bot.run(4)