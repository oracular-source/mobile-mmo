"""Today's Skeleton King (tools/dir_king.py) front view on the KING2 board: idle 1, wind-up, headless, a Warrior."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..')]
import dir_king as K
from common import board, gif

crop = lambda im: im.crop((8, 4, K.CW - 8, K.OY + K.GROUND + 2))
fr = [crop(K.img(K.VIEWS['s']['idle'][0])), crop(K.img(K.BITES['s']['wind'])), crop(K.img(K.HL_VIEWS['s']['stand']))]
board(fr, '/tmp/king2/today_board.png', K.OY + K.GROUND - 4, ['idle', 'wind-up', 'headless'])
gif('/tmp/king2/today_idle.gif', [crop(K.img(c)) for c in K.VIEWS['s']['idle']], K.POP_MS)
