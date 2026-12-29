"""一片刀片在黑底上慢慢转动（开场点题、第八章呼应）"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
reset(16)
g = insert('W', m=gold(), m2=black()); g.rotation_mode = 'XYZ'; rig(k=1.0)
c = cam((0, -12, 6.1), (0, 0, HV(-.30, 0)), HV(104, 86), 5.6)
sw = area((-6, -2, 3), (0, 0, 0), .5, 0, (1, .95, .85), 5)
def step(t):
    g.rotation_euler = (math.radians(24 + 6 * math.sin(t * .5)), math.radians(-12), math.radians(t * 26)); u = (t - 2.2) / 2.6; sw.location = (lerp(-7, 7, u), -3, 4.5); look(sw, (0, 0, 0)); sw.data.energy = 900 * max(0, math.sin(math.pi * max(0, min(1, u)))) 
run('spin', 9, step)
