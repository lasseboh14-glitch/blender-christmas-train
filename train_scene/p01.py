import bpy
import bmesh
import math
import random
import os
import sys
from mathutils import Vector, Matrix

# ----------------------------------------------------------------------------
# Args
# ----------------------------------------------------------------------------
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def arg(name, default=None):
    if name in ARGS:
        i = ARGS.index(name)
        return ARGS[i + 1] if i + 1 < len(ARGS) else True
    return default


SAVE_BLEND = arg("--save", None)
ENGINE = arg("--engine", "EEVEE")
PREVIEW = arg("--preview", False)

random.seed(7)

# ----------------------------------------------------------------------------
# Timing / layout constants
# ----------------------------------------------------------------------------
FPS = 24
DUR = 22.0
FRAMES = int(round(DUR * FPS))  # 528 frames
T_OFF = 10.6                    # sun starts to go off
FADE = 1.7                      # seconds for the light change
F_OFF_A = int(round(1 + T_OFF * FPS))
F_OFF_B = int(round(1 + (T_OFF + FADE) * FPS))

R_TRACK = 2.2
LOOP_TIME = 11.0
OMEGA = 2.0 * math.pi / LOOP_TIME
THETA0 = math.radians(306.0)
RAIL_TOP = 0.089

bpy.context.preferences.edit.keyframe_new_interpolation_type = 'BEZIER'
bpy.context.preferences.edit.keyframe_new_handle_type = 'AUTO_CLAMPED'

# ----------------------------------------------------------------------------
# Color helpers
# ----------------------------------------------------------------------------


def srgb(hexstr, a=1.0):
    h = hexstr.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]

    def lin(u):
        return u / 12.92 if u <= 0.04045 else ((u + 0.055) / 1.055) ** 2.4
    return (lin(c[0]), lin(c[1]), lin(c[2]), a)


# ----------------------------------------------------------------------------
# Scene reset
# ----------------------------------------------------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = "ChristmasTrain"


def new_obj(name, data):
    ob = bpy.data.objects.new(name, data)
    scene.collection.objects.link(ob)
    return ob


# ----------------------------------------------------------------------------
# Material helpers
# ----------------------------------------------------------------------------


def set_input(node, name, value):
    if name in node.inputs:
        try:
            node.inputs[name].default_value = value
        except Exception:
            pass


def mat_pbr(name, color, metallic=0.0, roughness=0.5, emission=None,
            strength=0.0, alpha=1.0, transmission=0.0, coat=0.0,
            coat_rough=0.05, ior=1.45, blended=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    set_input(b, "Base Color", color)
    set_input(b, "Metallic", metallic)
    set_input(b, "Roughness", roughness)
    set_input(b, "IOR", ior)
    set_input(b, "Alpha", alpha)
    set_input(b, "Transmission Weight", transmission)
    set_input(b, "Coat Weight", coat)
    set_input(b, "Coat Roughness", coat_rough)
    if emission is not None:
        set_input(b, "Emission Color", emission)
        set_input(b, "Emission Strength", strength)
    if alpha < 1.0 or blended:
        try:
            m.surface_render_method = 'BLENDED'
        except Exception:
            pass
    if transmission > 0.0:
        try:
            m.use_raytrace_refraction = True
        except Exception:
            pass
        try:
            m.surface_render_method = 'DITHERED'
        except Exception:
            pass
    return m


def bsdf(m):
    return m.node_tree.nodes.get("Principled BSDF")


MATS = {}

# Core train materials
MATS['black'] = mat_pbr("Train_Black", srgb('#17191f'), metallic=0.55, roughness=0.22, coat=0.6)
MATS['brass'] = mat_pbr("Brass", srgb('#d7a03a'), metallic=1.0, roughness=0.16, coat=0.2)
MATS['brass_dark'] = mat_pbr("Brass_Dark", srgb('#9a6a22'), metallic=1.0, roughness=0.3)
MATS['steel'] = mat_pbr("Steel", srgb('#9aa1ab'), metallic=1.0, roughness=0.25)
MATS['dark'] = mat_pbr("DarkMetal", srgb('#1d1a18'), metallic=0.4, roughness=0.5)
MATS['red'] = mat_pbr("Train_Red", srgb('#a3261f'), metallic=0.35, roughness=0.24, coat=0.5)
MATS['red_dark'] = mat_pbr("Train_RedDark", srgb('#6e1512'), metallic=0.3, roughness=0.3, coat=0.4)
MATS['green'] = mat_pbr("Train_Green", srgb('#17453a'), metallic=0.35, roughness=0.24, coat=0.5)
MATS['blue'] = mat_pbr("Train_Blue", srgb('#1d3c68'), metallic=0.35, roughness=0.24, coat=0.5)
MATS['cream'] = mat_pbr("Train_Cream", srgb('#e7d6b0'), metallic=0.0, roughness=0.4)
MATS['coal'] = mat_pbr("Coal", srgb('#0b0b0d'), metallic=0.1, roughness=0.55)
MATS['wood'] = mat_pbr("Wood_Dark", srgb('#3d2416'), metallic=0.0, roughness=0.55)
MATS['wood_light'] = mat_pbr("Wood_Light", srgb('#8a5a33'), metallic=0.0, roughness=0.5)

# Animated train lights
MATS['lens'] = mat_pbr("Headlamp_Lens", srgb('#fff2cf'), metallic=0.0, roughness=0.1,
                       emission=srgb('#ffe3a8'), strength=3.0)
MATS['train_window'] = mat_pbr("Train_Window", srgb('#3a2a18'), metallic=0.0, roughness=0.2,
                               emission=srgb('#ffb765'), strength=0.8)
MATS['glass'] = mat_pbr("Glass", srgb('#dff1ff'), metallic=0.0, roughness=0.02,
                        transmission=1.0, alpha=0.35, ior=1.45, blended=False)

# Foliage
MATS['foliage'] = mat_pbr("Foliage", srgb('#0b2a17'), roughness=0.8)
MATS['foliage_light'] = mat_pbr("Foliage_Light", srgb('#18442a'), roughness=0.75)
MATS['trunk'] = mat_pbr("Trunk", srgb('#40281a'), roughness=0.8)
MATS['skirt'] = mat_pbr("Tree_Skirt", srgb('#651c22'), roughness=0.9)

# Animated fairy lights
MATS['fairy_a'] = mat_pbr("Fairy_WarmWhite", srgb('#fff0d0'), roughness=0.4,
                          emission=srgb('#ffe4b0'), strength=2.5)

MATS['fairy_b'] = mat_pbr("Fairy_Amber", srgb('#ffcf8a'), roughness=0.4,
                          emission=srgb('#ffb24d'), strength=2.2)
MATS['fairy_c'] = mat_pbr("Fairy_Gold", srgb('#ffe6a8'), roughness=0.4,
                          emission=srgb('#ffd070'), strength=2.4)
MATS['star'] = mat_pbr("Star", srgb('#ffd98a'), metallic=0.7, roughness=0.2,
                       emission=srgb('#ffd070'), strength=6.0)

# Ornaments
MATS['orn_red'] = mat_pbr("Ornament_Red", srgb('#b3141a'), metallic=0.6, roughness=0.1, coat=0.8)
MATS['orn_gold'] = mat_pbr("Ornament_Gold", srgb('#e0b040'), metallic=1.0, roughness=0.12, coat=0.5)
MATS['orn_silver'] = mat_pbr("Ornament_Silver", srgb('#dfe4ea'), metallic=1.0, roughness=0.08, coat=0.5)
MATS['orn_green'] = mat_pbr("Ornament_Green", srgb('#0f5a36'), metallic=0.6, roughness=0.1, coat=0.8)
MATS['orn_blue'] = mat_pbr("Ornament_Blue", srgb('#1c4fa3'), metallic=0.6, roughness=0.1, coat=0.8)
MATS['orn_white'] = mat_pbr("Ornament_White", srgb('#efe6d6'), metallic=0.3, roughness=0.15, coat=0.7)

# Room materials
MATS['wall'] = mat_pbr("Wallpaper", srgb('#b7a184'), roughness=0.9)
MATS['ceiling'] = mat_pbr("Ceiling", srgb('#231812'), roughness=0.9)
MATS['frame_white'] = mat_pbr("Frame_White", srgb('#e8e0cf'), roughness=0.5)
MATS['rug'] = mat_pbr("Rug", srgb('#5e1a20'), roughness=0.95)
MATS['rug_trim'] = mat_pbr("Rug_Trim", srgb('#b38a3a'), roughness=0.7)
MATS['sleeper'] = mat_pbr("Sleeper", srgb('#3a2a1d'), roughness=0.75)
MATS['rail'] = mat_pbr("Rail", srgb('#8f7a5e'), metallic=0.9, roughness=0.32)
MATS['pane_day'] = mat_pbr("Window_Pane", srgb('#20242e'), metallic=0.0, roughness=0.15,
                           emission=srgb('#ffe6b8'), strength=2.4)
MATS['sconce'] = mat_pbr("Sconce_Glow", srgb('#fff0d0'), roughness=0.4,
                         emission=srgb('#ffc680'), strength=0.8)
MATS['painting1'] = mat_pbr("Painting_1", srgb('#27405e'), roughness=0.6)
MATS['painting2'] = mat_pbr("Painting_2", srgb('#8a5a2a'), roughness=0.6)
MATS['gift_red'] = mat_pbr("Gift_Red", srgb('#a61f24'), roughness=0.55)
MATS['gift_gold'] = mat_pbr("Gift_Gold", srgb('#c99a3a'), roughness=0.45, metallic=0.25)
MATS['gift_green'] = mat_pbr("Gift_Green", srgb('#1c5a3d'), roughness=0.55)
MATS['gift_cream'] = mat_pbr("Gift_Cream", srgb('#e6d7b8'), roughness=0.6)
MATS['gift_blue'] = mat_pbr("Gift_Blue", srgb('#24467a'), roughness=0.55)
MATS['ribbon'] = mat_pbr("Ribbon", srgb('#e2c063'), roughness=0.35, metallic=0.35)

# ----------------------------------------------------------------------------
# Geometry helpers
# ----------------------------------------------------------------------------


def link_bm(bm, name, mat=None, smooth=False, loc=(0, 0, 0), rot=(0, 0, 0),
            scale=(1, 1, 1), parent=None):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if mat is not None:
        me.materials.append(mat)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = new_obj(name, me)
    ob.location = loc
    ob.rotation_euler = rot
    ob.scale = scale
    if parent is not None:
        ob.parent = parent
    return ob


def add_box(bm, size, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.0):
    res = bmesh.ops.create_cube(bm, size=1.0)
    verts = res['verts']
    S = Matrix.Diagonal((size[0], size[1], size[2], 1.0))
    R = Matrix.Rotation(rot[2], 4, 'Z') @ Matrix.Rotation(rot[1], 4, 'Y') @ Matrix.Rotation(rot[0], 4, 'X')
    T = Matrix.Translation(loc)
    bmesh.ops.transform(bm, matrix=T @ R @ S, verts=verts)
    if bevel > 0.0:
        edges = set()
        vs = set(verts)
        for e in bm.edges:
            if e.verts[0] in vs and e.verts[1] in vs:
                edges.add(e)
        try:
            bmesh.ops.bevel(bm, geom=list(edges), offset=bevel, offset_type='OFFSET',
                            segments=2, profile=0.5, affect='EDGES', clamp_overlap=True)
        except Exception:
            pass
    return verts


def add_cyl(bm, r1, r2, depth, loc=(0, 0, 0), rot=(0, 0, 0), segs=32,
            cap=True, smooth=True):
    res = bmesh.ops.create_cone(bm, cap_ends=cap, cap_tris=False, segments=segs,
                                radius1=r1, radius2=r2, depth=depth)
    verts = res['verts']
    R = Matrix.Rotation(rot[2], 4, 'Z') @ Matrix.Rotation(rot[1], 4, 'Y') @ Matrix.Rotation(rot[0], 4, 'X')
    T = Matrix.Translation(loc)
    bmesh.ops.transform(bm, matrix=T @ R, verts=verts)
    for v in verts:
        for f in v.link_faces:
            f.smooth = smooth
    return verts


def add_sphere(bm, r, loc=(0, 0, 0), scale=(1, 1, 1), segs=20, rings=12,
               rot=(0, 0, 0), smooth=True):
    res = bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=r)
    verts = res['verts']
    R = Matrix.Rotation(rot[2], 4, 'Z') @ Matrix.Rotation(rot[1], 4, 'Y') @ Matrix.Rotation(rot[0], 4, 'X')
    S = Matrix.Diagonal((scale[0], scale[1], scale[2], 1.0))
    bmesh.ops.transform(bm, matrix=Matrix.Translation(loc) @ R @ S, verts=verts)
    for v in verts:
        for f in v.link_faces:
            f.smooth = smooth
    return verts
