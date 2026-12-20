from .p01 import *  # noqa: F401,F403

def add_torus(bm, major, minor, loc=(0, 0, 0), rot=(0, 0, 0), major_segs=96,
              minor_segs=10, smooth=True):
    verts = []
    for i in range(major_segs):
        a = 2 * math.pi * i / major_segs
        ring = []
        for j in range(minor_segs):
            b = 2 * math.pi * j / minor_segs
            x = (major + minor * math.cos(b)) * math.cos(a)
            y = (major + minor * math.cos(b)) * math.sin(a)
            z = minor * math.sin(b)
            ring.append(bm.verts.new((x, y, z)))
        verts.append(ring)
    faces = []
    for i in range(major_segs):
        for j in range(minor_segs):
            v1 = verts[i][j]
            v2 = verts[(i + 1) % major_segs][j]
            v3 = verts[(i + 1) % major_segs][(j + 1) % minor_segs]
            v4 = verts[i][(j + 1) % minor_segs]
            f = bm.faces.new((v1, v2, v3, v4))
            f.smooth = smooth
            faces.append(f)
    R = Matrix.Rotation(rot[2], 4, 'Z') @ Matrix.Rotation(rot[1], 4, 'Y') @ Matrix.Rotation(rot[0], 4, 'X')
    allv = [v for ring in verts for v in ring]
    bmesh.ops.transform(bm, matrix=Matrix.Translation(loc) @ R, verts=allv)
    return allv


def make_box(name, size, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, bevel=0.0,
             parent=None):
    bm = bmesh.new()
    add_box(bm, size, loc=(0, 0, 0), bevel=bevel)
    return link_bm(bm, name, mat, loc=loc, rot=rot, parent=parent)


def make_cyl(name, r1, r2, depth, loc=(0, 0, 0), rot=(0, 0, 0), mat=None,
             segs=28, parent=None):
    bm = bmesh.new()
    add_cyl(bm, r1, r2, depth, segs=segs)
    return link_bm(bm, name, mat, loc=loc, rot=rot, parent=parent)


def make_sphere(name, r, loc=(0, 0, 0), mat=None, parent=None, scale=(1, 1, 1),
                segs=24, rings=14):
    bm = bmesh.new()
    add_sphere(bm, r, segs=segs, rings=rings)
    return link_bm(bm, name, mat, loc=loc, scale=scale, parent=parent)


def make_torus(name, major, minor, loc=(0, 0, 0), rot=(0, 0, 0), mat=None,
               minor_segs=8, major_segs=96, parent=None):
    bm = bmesh.new()
    add_torus(bm, major, minor, minor_segs=minor_segs, major_segs=major_segs)
    return link_bm(bm, name, mat, loc=loc, rot=rot, parent=parent)


def key_loc_rot(ob, f, loc=None, rot=None):
    if loc is not None:
        ob.location = loc
        ob.keyframe_insert("location", frame=f)
    if rot is not None:
        ob.rotation_euler = rot
        ob.keyframe_insert("rotation_euler", frame=f)


def key_socket(sock, pairs):
    for f, v in pairs:
        sock.default_value = v
        sock.keyframe_insert("default_value", frame=f)


# ----------------------------------------------------------------------------
# Room
# ----------------------------------------------------------------------------

def build_room():
    # Floor with procedural planks
    m = bpy.data.materials.new("Wood_Floor")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new('ShaderNodeTexCoord')
    wave = nt.nodes.new('ShaderNodeTexWave')
    wave.wave_type = 'BANDS'
    wave.bands_direction = 'Y'
    wave.wave_profile = 'SIN'
    wave.inputs['Scale'].default_value = 3.2
    wave.inputs['Distortion'].default_value = 1.6
    wave.inputs['Detail'].default_value = 3.0
    wave.inputs['Detail Scale'].default_value = 0.9
    wave.inputs['Detail Roughness'].default_value = 0.6
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = srgb('#3b2415')
    ramp.color_ramp.elements[1].position = 0.9
    ramp.color_ramp.elements[1].color = srgb('#7d4f2c')
    noise = nt.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 2.0
    noise.inputs['Detail'].default_value = 8
    noise.inputs['Roughness'].default_value = 0.65
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = 0.3
    mr.inputs['From Max'].default_value = 0.7
    mr.inputs['To Min'].default_value = 0.28
    mr.inputs['To Max'].default_value = 0.6
    nt.links.new(tc.outputs['Object'], wave.inputs['Vector'])
    nt.links.new(tc.outputs['Object'], noise.inputs['Vector'])
    nt.links.new(wave.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    nt.links.new(noise.outputs['Fac'], mr.inputs['Value'])
    nt.links.new(mr.outputs['Result'], b.inputs['Roughness'])
    MATS['floor'] = m

    fl = make_box("Floor", (15.6, 15.8, 0.1), loc=(0, -0.8, -0.05), mat=m)

    # Walls
    wall_back = make_box("Wall_Back", (15.6, 0.2, 8.0), loc=(0, 6.6, 4.0), mat=MATS['wall'])
    make_box("Wall_Left", (0.2, 15.2, 8.0), loc=(-7.6, -0.8, 4.0), mat=MATS['wall'])
    make_box("Wall_Right", (0.2, 15.2, 8.0), loc=(7.6, -0.8, 4.0), mat=MATS['wall'])

    # Wainscot + chair rail
    make_box("Wainscot_Back", (15.4, 0.07, 1.15), loc=(0, 6.47, 0.575), mat=MATS['wood'])
    make_box("ChairRail_Back", (15.4, 0.1, 0.07), loc=(0, 6.45, 1.19), mat=MATS['wood_light'])
    make_box("Wainscot_Left", (0.07, 15.0, 1.15), loc=(-7.47, -0.8, 0.575), mat=MATS['wood'])
    make_box("ChairRail_Left", (0.1, 15.0, 0.07), loc=(-7.45, -0.8, 1.19), mat=MATS['wood_light'])
    make_box("Wainscot_Right", (0.07, 15.0, 1.15), loc=(7.47, -0.8, 0.575), mat=MATS['wood'])
    make_box("ChairRail_Right", (0.1, 15.0, 0.07), loc=(7.45, -0.8, 1.19), mat=MATS['wood_light'])

    # Rug
    make_cyl("Rug", 3.95, 3.95, 0.02, loc=(0, 0, 0.01), mat=MATS['rug'], segs=96)
    make_torus("Rug_Trim_Outer", 3.78, 0.028, loc=(0, 0, 0.022), mat=MATS['rug_trim'], major_segs=96, minor_segs=6)
    make_torus("Rug_Trim_Inner", 3.45, 0.02, loc=(0, 0, 0.022), mat=MATS['rug_trim'], major_segs=96, minor_segs=6)
    make_torus("Rug_Trim_Center", 1.72, 0.018, loc=(0, 0, 0.022), mat=MATS['rug_trim'], major_segs=96, minor_segs=6)

    # Windows on back wall
    win_specs = [(-3.7, 1.5, 2.1, 1.45), (3.7, 1.5, 2.1, 1.45)]
    for idx, (wx, ww, wh, wz) in enumerate(win_specs):
        wy = 6.44
        # frame
        make_box(f"Win{idx}_FrameL", (0.1, 0.16, wh + 0.2), loc=(wx - ww / 2 - 0.05, wy, wz), mat=MATS['frame_white'])
        make_box(f"Win{idx}_FrameR", (0.1, 0.16, wh + 0.2), loc=(wx + ww / 2 + 0.05, wy, wz), mat=MATS['frame_white'])
        make_box(f"Win{idx}_FrameT", (ww + 0.2, 0.16, 0.1), loc=(wx, wy, wz + wh / 2 + 0.05), mat=MATS['frame_white'])
        make_box(f"Win{idx}_FrameB", (ww + 0.2, 0.16, 0.1), loc=(wx, wy, wz - wh / 2 - 0.05), mat=MATS['frame_white'])
        make_box(f"Win{idx}_Sill", (ww + 0.36, 0.3, 0.07), loc=(wx, wy - 0.13, wz - wh / 2 - 0.13), mat=MATS['frame_white'])
        # mullions
        make_box(f"Win{idx}_MullV", (0.045, 0.06, wh), loc=(wx, wy - 0.03, wz), mat=MATS['frame_white'])
        make_box(f"Win{idx}_MullH", (ww, 0.06, 0.045), loc=(wx, wy - 0.03, wz + 0.15), mat=MATS['frame_white'])
        # glowing panes (behind mullions)
        make_box(f"Win{idx}_Pane", (ww, 0.02, wh), loc=(wx, wy + 0.02, wz), mat=MATS['pane_day'])

    # Sconces on back wall
    for idx, sx in enumerate([-5.7, 5.7]):
        make_box(f"Sconce{idx}_Plate", (0.16, 0.05, 0.3), loc=(sx, 6.46, 2.75), mat=MATS['brass'])
        make_box(f"Sconce{idx}_Arm", (0.04, 0.2, 0.04), loc=(sx, 6.36, 2.72), mat=MATS['brass'])
        make_cyl(f"Sconce{idx}_Cup", 0.05, 0.11, 0.1, loc=(sx, 6.27, 2.78), mat=MATS['brass'])
        make_sphere(f"Sconce{idx}_Glow", 0.09, loc=(sx, 6.27, 2.88), mat=MATS['sconce'], scale=(1, 1, 1.25))

    # Paintings on the side walls
    for idx, (px, py, pz, pw, ph, rotz, pm) in enumerate([
            (-7.46, 1.9, 2.7, 1.5, 1.1, math.radians(90), MATS['painting1']),
            (7.46, 1.6, 2.7, 1.5, 1.1, math.radians(-90), MATS['painting2'])]):
        make_box(f"Painting{idx}_Canvas", (pw, 0.03, ph), loc=(px, py, pz), rot=(0, 0, rotz), mat=pm)
        make_box(f"Painting{idx}_FrameT", (pw + 0.16, 0.08, 0.09), loc=(px - (0.02 if px > 0 else -0.02), py, pz + ph / 2 + 0.05), rot=(0, 0, rotz), mat=MATS['brass_dark'])
        make_box(f"Painting{idx}_FrameB", (pw + 0.16, 0.08, 0.09), loc=(px - (0.02 if px > 0 else -0.02), py, pz - ph / 2 - 0.05), rot=(0, 0, rotz), mat=MATS['brass_dark'])
        make_box(f"Painting{idx}_FrameL", (0.09, 0.08, ph + 0.02), loc=(px, py - pw / 2 - 0.04, pz), mat=MATS['brass_dark'])
        make_box(f"Painting{idx}_FrameR", (0.09, 0.08, ph + 0.02), loc=(px, py + pw / 2 + 0.04, pz), mat=MATS['brass_dark'])

    # simple painted art on the canvases (flat shapes just in front of the canvas)
    m_snow = mat_pbr("Art_Snow", srgb('#e6eef6'), roughness=0.7, emission=srgb('#9fb4cc'), strength=0.25)
    m_mtn = mat_pbr("Art_Mountain", srgb('#5f7ea3'), roughness=0.7)
    m_moon = mat_pbr("Art_Moon", srgb('#ffe9b0'), roughness=0.6, emission=srgb('#ffe2a0'), strength=2.5)
    m_hill = mat_pbr("Art_Hill", srgb('#5a3a24'), roughness=0.8)
    m_sun = mat_pbr("Art_Sun", srgb('#ffb347'), roughness=0.6, emission=srgb('#ff9a3c'), strength=2.0)
    m_sky = mat_pbr("Art_Sky", srgb('#8a5a3a'), roughness=0.8)

    def flat(name, verts, mat):
        bm = bmesh.new()
        vs = [bm.verts.new(v) for v in verts]
        bm.faces.new(vs)
        link_bm(bm, name, mat)

    x = -7.437
    py, pz = 1.9, 2.7
    xb = x + 0.002
    flat("Art0_Sky", [(xb, py - 0.71, pz - 0.51), (xb, py + 0.71, pz - 0.51), (xb, py + 0.71, pz + 0.51), (xb, py - 0.71, pz + 0.51)], m_mtn)
    flat("Art0_Snow", [(xb + 0.001, py - 0.71, pz - 0.51), (xb + 0.001, py + 0.71, pz - 0.51), (xb + 0.001, py + 0.71, pz - 0.33), (xb + 0.001, py - 0.71, pz - 0.33)], m_snow)
    flat("Art0_MtnA", [(xb + 0.002, py - 0.62, pz - 0.32), (xb + 0.002, py - 0.12, pz + 0.24), (xb + 0.002, py + 0.34, pz - 0.32)], m_snow)
    flat("Art0_MtnB", [(xb + 0.003, py + 0.02, pz - 0.32), (xb + 0.003, py + 0.42, pz + 0.10), (xb + 0.003, py + 0.68, pz - 0.32)], m_mtn)
    # moon disc (fan)
    bm = bmesh.new()
    cxv, cyv, czv = xb + 0.004, py + 0.44, pz + 0.30
    center = bm.verts.new((cxv, cyv, czv))
    ring = []
    for i in range(20):
        a = 2 * math.pi * i / 20
        ring.append(bm.verts.new((cxv, cyv + 0.12 * math.cos(a), czv + 0.12 * math.sin(a))))
    for i in range(20):
        bm.faces.new((center, ring[i], ring[(i + 1) % 20]))
    link_bm(bm, "Art0_Moon", m_moon)

    x = 7.437
    py, pz = 1.6, 2.7
    xb = x - 0.002
    flat("Art1_Sky", [(xb, py - 0.71, pz - 0.51), (xb, py + 0.71, pz - 0.51), (xb, py + 0.71, pz + 0.51), (xb, py - 0.71, pz + 0.51)], m_sky)
    flat("Art1_HillA", [(xb - 0.001, py - 0.71, pz - 0.51), (xb - 0.001, py - 0.25, pz + 0.02), (xb - 0.001, py + 0.35, pz - 0.51)], m_hill)
    flat("Art1_HillB", [(xb - 0.002, py - 0.05, pz - 0.51), (xb - 0.002, py + 0.35, pz - 0.12), (xb - 0.002, py + 0.71, pz - 0.51)], MATS['brass_dark'])
    bm = bmesh.new()
    cxv, cyv, czv = xb - 0.003, py - 0.18, pz + 0.22
    center = bm.verts.new((cxv, cyv, czv))
    ring = []
    for i in range(20):
        a = 2 * math.pi * i / 20
        ring.append(bm.verts.new((cxv, cyv + 0.15 * math.cos(a), czv + 0.15 * math.sin(a))))
    for i in range(20):
        bm.faces.new((center, ring[i], ring[(i + 1) % 20]))
    link_bm(bm, "Art1_Sun", m_sun)

# ----------------------------------------------------------------------------
# Track
# ----------------------------------------------------------------------------
