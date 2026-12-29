"""换刃：松开螺丝，刀片转过半圈，用另一个没磨过的尖角接着切（刃尖磨损处染成焦黑）"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
reset(8); D = dark(); H = holder(D)
g = gold(); nt = g.node_tree; tc = nt.nodes.new('ShaderNodeTexCoord'); sx = nt.nodes.new('ShaderNodeSeparateXYZ'); nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 5; add = nt.nodes.new('ShaderNodeMath'); add.operation = 'ADD'; mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = .35
rp = nt.nodes.new('ShaderNodeMapRange'); rp.inputs['From Min'].default_value = 1.22; rp.inputs['From Max'].default_value = 1.50; mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (*GOLDC, 1); mx.inputs[7].default_value = (.035, .022, .018, 1)
nt.links.new(tc.outputs['Object'], sx.inputs[0]); nt.links.new(tc.outputs['Object'], nz.inputs['Vector']); nt.links.new(nz.outputs[0], mul.inputs[0]); nt.links.new(sx.outputs[0], add.inputs[0]); nt.links.new(mul.outputs[0], add.inputs[1]); nt.links.new(add.outputs[0], rp.inputs[0]); nt.links.new(rp.outputs[0], mx.inputs[0]); nt.links.new(mx.outputs[2], bsdf(g).inputs['Base Color'])
I = insert('C', m=g); S = screw(steel(.25), .50); I.location = IC; S.location = IC + Vector((0, 0, .40))
rig((1, 1, 0), 1.0, 1.15); C = cam((8.5, -5.5, 12), (.9, .9, HV(-.9, -.6)), HV(78, 74), 8)
P0 = Vector((HV(9.2, 9.5), HV(-4.5, -5.0), 12.5))
def step(t):
    up = ramp(t, .5, 1.5) - ramp(t, 4.7, 5.7); S.location = IC + Vector((0, 0, .40 + 3.0 * up)); S.rotation_euler = (0, 0, -14 * (ramp(t, .5, 1.5) - ramp(t, 4.7, 5.7)))
    li = ramp(t, 1.4, 2.2) - ramp(t, 4.0, 4.7); I.location = IC + Vector((0, 0, 1.15 * li)); I.rotation_euler = (0, 0, math.radians(45 + 180 * ramp(t, 2.1, 4.0)))
    u = t / 7; C.location = P0 + Vector((-1.6 * u, -1.0 * u, -1.2 * u)); look(C, (.95, .9, HV(-.7, -.3)))
run('index', 7, step)
