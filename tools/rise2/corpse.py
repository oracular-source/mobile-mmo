"""The shambling corpse climbs out of the open grave (Art 2, Dec 23; card "The corpse crawls out of the open grave").
Every frame is built from his own model sheet (tools/dir_corpse.py: same head, trunk, arms, feet), on its body grid: spine col 7,
row 19 = his feet where he ends up standing. The grave's near lip is row LIP; anything of him still in the hole stops there,
only hands, elbow and knee that are over the edge pass it. Right-handed: his right arm (viewer's left) does the work.
Ends on his approved picture (VIEWS['se'] / ['sw'])."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import dir_corpse as D
OX, OY = D.OX, D.OY
LIP = 6                                   # 13 px above his feet: fresh_dig's lip is painted 13 px north of where he stands
GRIP = [".kkkk.", "kssSSk", "kSSSSk", "kSkSkk", "ksksk.", ".k.k.."]      # knuckles over the edge, fingers down the grass side
FLAT = [(1, 0), (2, 0), (3, 0), (1, 1), (3, 1), (2, 2)]                  # a hand pressed flat, fingers toward us


def clip(c, row=LIP):
    for y in range(OY + row, len(c)): c[y] = ['.'] * len(c[y])
    return c


def grip(c, left, y=LIP - 1, dx=0):
    """His right hand is the viewer's left one; the other is a shade darker."""
    if not left: return D.put(c, GRIP, 0 + dx, y)
    return D.put(c, [r.replace('s', 'd').replace('S', 's') for r in D.mir(GRIP, 6)], 9 + dx, y)


def torso(head, top, lean=0, hx=0, roar=True, crown=0):
    """Head and trunk seen from the front, the trunk's first row at top; no arms, no legs."""
    c = D.blank(); D.put(c, D.TRUNK['s'][0], lean, top)
    H = D.ROAR_S if roar else D.HEAD['s'][0]
    D.put(c, H, lean + hx, head); return c


def shift(c, dy):
    e = D.blank()
    for y in range(D.CH):
        if 0 <= y - dy < D.CH: e[y] = c[y - dy][:]
    return e


KNEE = [".kkkkk.", "kttttTk", "ktttTTk", "kttTTTk", ".kttTk.", ".kttTk.", ".ksddk.", "ksddddk", ".kkkkk."]          # his right leg over the edge: knee at us, shin, dark foot
SQUAT = ["..kktTtttTkk..", ".ktTTkkkttttk.", ".ktTk...kkttk.", ".kddk....ktsk.", ".kdddk..kSSsk.", "..kkk....kkk.."]


def climb(v):
    f = []
    c = D.blank(); f.append(grip(c, False, LIP, 1))                                             # fingers find the edge
    c = D.blank(); grip(c, True); f.append(grip(c, False))                                       # both hands on it
    c = clip(torso(1, 8, roar=False)); grip(c, True); f.append(grip(c, False))                   # bald crown, then the eyes over the edge
    c = clip(torso(-3, 4, hx=-1)); grip(c, True); f.append(grip(c, False))                       # head and shoulders, jaw hanging
    # the heave: his right elbow thrown over the edge and the weight on it, the head down over that arm
    c = clip(torso(-4, 2, -1, -1)); D.lay(c, D.flip(D.arm([(3, 4), (1, 5)], [], False))); grip(c, True)
    f.append(D.lay(c, D.arm([(1, 3), (-3, 8), (2, 9)], FLAT)))
    # both arms straight, he pushes his chest clear
    c = clip(torso(-8, -1, 0, 0)); D.lay(c, D.flip(D.arm([(2, 1), (0, 4), (0, 7)], [(0, 1), (1, 1), (0, 2), (2, 2)], False)))
    f.append(D.lay(c, D.arm([(2, 1), (0, 4), (0, 7)], [(0, 1), (1, 1), (0, 2), (2, 2)])))
    # a knee over: the right leg comes out first, the left hand still on the edge
    c = clip(torso(-6, 1, 1, 0)); D.lay(c, D.flip(D.arm([(1, 3), (-1, 6), (0, 8)], [(0, 1), (1, 1), (0, 2), (2, 2)], False)))
    D.lay(c, D.arm([(2, 3), (-2, 5), (-3, 8)], [(0, 1), (1, 1), (0, 2), (-1, 1)]))
    f.append(D.put(c, KNEE, 0, LIP - 2))
    # out on the grass in a crouch, one hand down
    c = D.blank(); D.put(c, SQUAT, 0, 11); D.put(c, D.TRUNK['s'][0][:6], 0, 6); D.put(c, D.HEAD['s'][0], 0, 1)
    D.lay(c, D.flip(D.arm([(2, 8), (0, 10), (1, 13)], D.REACH, False)))
    f.append(D.lay(c, D.arm([(2, 8), (-1, 11), (-1, 14)], [(0, 1), (1, 1), (-1, 1), (0, 2)])))
    # up on his feet, bent, turning the way he'll go; then the sag before he straightens
    st = D.LEGS[v]
    s = 1 if v == 'se' else -1
    f.append(shift(D.body(v, st[1][1], 2, 2 * s, 0, head=(s, 2)), -1))
    f.append(D.body(v, st[0], 1, 0, 0, head=(s, 0)))
    f.append(D.stand(v))
    return f, [75, 75, 95, 95, 115, 95, 100, 80, 60, 50, 60]
