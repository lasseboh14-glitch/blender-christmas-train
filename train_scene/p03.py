from .p02 import *  # noqa: F401,F403

def build_track():
    # ballast ring
    bm = bmesh.new()
    segs = 128
    r_in, r_out, z = R_TRACK - 0.28, R_TRACK + 0.28, 0.025
    vin, vout = [], []
    for i in range(segs):
        a = 2 * math.pi * i / segs
        vin.append(bm.verts.new((r_in * math.cos(a), r_in * math.sin(a), z)))
        vout.append(bm.verts.new((r_out * math.cos(a), r_out * math.sin(a), z)))
    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new((vin[i], vout[i], vout[j], vin[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m_ballast = mat_pbr("Ballast", srgb('#3a342e'), roughness=0.95)
    # noise bump
    nt = m_ballast.node_tree
    b = bsdf(m_ballast)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    noise = nt.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 70.0
    noise.inputs['Detail'].default_value = 6
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.5
    nt.links.new(tc.outputs['Object'], noise.inputs['Vector'])
    nt.links.new(noise.outputs['Fac'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    MATS['ballast'] = m_ballast
    link_bm(bm, "Ballast", MATS['ballast'])

    # sleepers
    bm = bmesh.new()
    n = 88
    for i in range(n):
        a = 2 * math.pi * i / n
        add_box(bm, (0.36, 0.07, 0.032), loc=(R_TRACK * math.cos(a), R_TRACK * math.sin(a), 0.042), rot=(0, 0, a), bevel=0.006)
    link_bm(bm, "Sleepers", MATS['sleeper'])

    # rails
    bm = bmesh.new()
    add_torus(bm, R_TRACK - 0.075, 0.016, loc=(0, 0, 0.073), major_segs=160, minor_segs=8)
    add_torus(bm, R_TRACK + 0.075, 0.016, loc=(0, 0, 0.073), major_segs=160, minor_segs=8)
    link_bm(bm, "Rails", MATS['rail'])


# ----------------------------------------------------------------------------
# Christmas tree
# ----------------------------------------------------------------------------
TREE_BASE_Z = 0.42
TREE_TOP_Z = 4.02


def tree_radius(z):
    t = max(0.0, min(1.0, (z - TREE_BASE_Z) / (TREE_TOP_Z - TREE_BASE_Z)))
    return 0.10 + 1.42 * ((1.0 - t) ** 1.25)

def build_tree():
    # skirt
    make_cyl("Tree_Skirt", 1.55, 1.5, 0.016, loc=(0, 0, 0.03), mat=MATS['skirt'], segs=64)
    # trunk
    make_cyl("Tree_Trunk", 0.11, 0.07, 0.75, loc=(0, 0, 0.38), mat=MATS['trunk'], segs=20)

    # tier cones with jitter
    bm_dark = bmesh.new()
    bm_light = bmesh.new()
    n_tiers = 10
    tier_h = 0.72
    for i in range(n_tiers):
        t = i / (n_tiers - 1)
        z_bottom = TREE_BASE_Z + 0.02 + t * (TREE_TOP_Z - TREE_BASE_Z - 0.72)
        r = 1.44 * ((1.0 - t) ** 1.12) + 0.09
        h = tier_h
        zc = z_bottom + h * 0.5
        segs = 44
        bm = bm_dark if i % 2 == 0 else bm_light
        res = bmesh.ops.create_cone(bm, cap_ends=False, segments=segs, radius1=r, radius2=r * 0.12, depth=h)
        verts = res['verts']
        for v in verts:
            if v.co.z < 0.0:  # bottom ring: ragged edge
                ang = math.atan2(v.co.y, v.co.x)
                k = 1.0 + 0.10 * math.sin(ang * 7 + i * 1.7) + random.uniform(-0.05, 0.05)
                v.co.x *= k
                v.co.y *= k
                v.co.z += 0.05 * math.sin(ang * 5 + i * 2.3) + random.uniform(-0.03, 0.03)
            else:
                v.co.x *= 1.0 + random.uniform(-0.03, 0.03)
                v.co.y *= 1.0 + random.uniform(-0.03, 0.03)
        bmesh.ops.transform(bm, matrix=Matrix.Translation((0, 0, zc)), verts=verts)
        for v in verts:
            for f in v.link_faces:
                f.smooth = True

    # branch tufts (needle clusters) on the cone surfaces
    for i in range(n_tiers):
        t = i / (n_tiers - 1)
        z_bottom = TREE_BASE_Z + 0.02 + t * (TREE_TOP_Z - TREE_BASE_Z - 0.72)
        r = 1.44 * ((1.0 - t) ** 1.12) + 0.09
        h = tier_h
        n_tufts = 40 if r > 0.5 else 24
        for _ in range(n_tufts):
            ang = random.uniform(0, 2 * math.pi)
            rho = random.uniform(0.35, 0.98) * r
            frac = rho / r
            z = z_bottom + h * (1.0 - frac) * 0.92
            tilt = math.radians(random.uniform(8, 34))
            d = Vector((math.cos(ang) * math.cos(tilt), math.sin(ang) * math.cos(tilt), -math.sin(tilt)))
            d.normalize()
            L = random.uniform(0.34, 0.58) * (0.55 + 0.6 * (1 - t))
            base_r = random.uniform(0.065, 0.115) * (0.5 + 0.7 * (1 - t))
            attach = Vector((rho * math.cos(ang), rho * math.sin(ang), z)) - d * 0.08
            mat4 = Matrix.Translation(attach + d * (L * 0.5)) @ Vector((0, 0, 1)).rotation_difference(d).to_matrix().to_4x4()
            bm = bm_dark if random.random() < 0.62 else bm_light
            res = bmesh.ops.create_cone(bm, cap_ends=True, segments=7, radius1=base_r,
                                        radius2=0.004, depth=L, matrix=mat4)
            for v in res['verts']:
                for f in v.link_faces:
                    f.smooth = True

    link_bm(bm_dark, "Foliage_Dark", MATS['foliage'])
    link_bm(bm_light, "Foliage_Light", MATS['foliage_light'])

    # Fairy lights: spiral of small emissive spheres, grouped per material
    bms = {'fairy_a': bmesh.new(), 'fairy_b': bmesh.new(), 'fairy_c': bmesh.new()}
    n_lights = 230
    turns = 7.5
    for i in range(n_lights):
        u = (i + 0.5) / n_lights
        z = TREE_BASE_Z + 0.12 + u * (TREE_TOP_Z - TREE_BASE_Z - 0.35)
        r = tree_radius(z) * 1.045 + 0.015
        ang = u * turns * 2 * math.pi + random.uniform(-0.35, 0.35)
        zz = z + random.uniform(-0.05, 0.05)
        rr = r * random.uniform(0.94, 1.05)
        pos = (rr * math.cos(ang), rr * math.sin(ang), zz)
        key = random.choice(['fairy_a', 'fairy_a', 'fairy_b', 'fairy_c'])
        res = bmesh.ops.create_icosphere(bms[key], subdivisions=2, radius=random.uniform(0.024, 0.034),
                                         matrix=Matrix.Translation(pos))
        for v in res['verts']:
            for f in v.link_faces:
                f.smooth = True
    for key, bm in bms.items():
        link_bm(bm, "FairyLights_" + key, MATS[key], smooth=True)

    # Ornaments
    orn_keys = ['orn_red', 'orn_gold', 'orn_silver', 'orn_green', 'orn_blue', 'orn_white']
    orn_bms = {k: bmesh.new() for k in orn_keys}
    for i in range(54):
        z = random.uniform(TREE_BASE_Z + 0.35, TREE_TOP_Z - 0.25)
        ang = random.uniform(0, 2 * math.pi)
        r = tree_radius(z) * random.uniform(0.90, 1.0) + 0.02
        pos = (r * math.cos(ang), r * math.sin(ang), z)
        key = orn_keys[i % len(orn_keys)]
        rad = random.uniform(0.052, 0.082)
        res = bmesh.ops.create_uvsphere(orn_bms[key], u_segments=18, v_segments=12, radius=rad,
                                        matrix=Matrix.Translation(pos))
        for v in res['verts']:
            for f in v.link_faces:
                f.smooth = True
        # brass cap
        add_cyl(orn_bms['orn_gold'], 0.018, 0.014, 0.03, loc=(pos[0], pos[1], pos[2] + rad + 0.005), segs=10)
    for key, bm in orn_bms.items():
        link_bm(bm, "Ornaments_" + key, MATS[key], smooth=True)

    # Star on top
    bm = bmesh.new()
    cz = TREE_TOP_Z + 0.20
    R_out, R_in, thick = 0.24, 0.10, 0.035
    front, back = [], []
    for i in range(10):
        ang = math.pi / 2 + i * math.pi / 5
        rad = R_out if i % 2 == 0 else R_in
        x = rad * math.cos(ang)
        z = rad * math.sin(ang)
        front.append(bm.verts.new((x, -thick, cz + z)))
        back.append(bm.verts.new((x, thick, cz + z)))
    bm.faces.new(front)
    bm.faces.new(list(reversed(back)))
    for i in range(10):
        j = (i + 1) % 10
        bm.faces.new((front[i], back[i], back[j], front[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    link_bm(bm, "Star", MATS['star'])
    make_cyl("Star_Stem", 0.025, 0.02, 0.12, loc=(0, 0, TREE_TOP_Z + 0.03), mat=MATS['brass'], segs=12)


# ----------------------------------------------------------------------------
# Gifts
# ----------------------------------------------------------------------------

def build_gift(name, size, loc, rotz, mat_box, mat_rib):
    root = new_obj(name, None)
    root.empty_display_size = 0.1
    root.location = loc
    root.rotation_euler = (0, 0, rotz)
    sx, sy, sz = size
    make_box(name + "_Box", (sx, sy, sz), loc=(0, 0, sz / 2), mat=mat_box, bevel=0.012, parent=root)
    rw = min(sx, sy) * 0.12
    make_box(name + "_RibX", (sx + 0.008, rw, sz + 0.008), loc=(0, 0, sz / 2), mat=mat_rib, parent=root)
    make_box(name + "_RibY", (rw, sy + 0.008, sz + 0.008), loc=(0, 0, sz / 2), mat=mat_rib, parent=root)
    make_sphere(name + "_Bow1", 0.055, loc=(0.0, sy * 0.12, sz + 0.02), mat=mat_rib, parent=root, scale=(0.8, 1.4, 0.7))
    make_sphere(name + "_Bow2", 0.055, loc=(0.0, -sy * 0.12, sz + 0.02), mat=mat_rib, parent=root, scale=(0.8, 1.4, 0.7))
    return root


def build_gifts():
    specs = [
        ((0.34, 0.30, 0.26), (1.02, -0.52), 0.3, 'gift_red', 'ribbon'),
        ((0.42, 0.36, 0.32), (0.55, 1.05), -0.4, 'gift_gold', 'gift_red'),
        ((0.28, 0.28, 0.34), (-0.35, 1.18), 0.9, 'gift_green', 'ribbon'),
        ((0.30, 0.24, 0.20), (-1.08, 0.45), 0.15, 'gift_blue', 'ribbon'),
        ((0.24, 0.22, 0.18), (-0.78, -0.82), -0.6, 'gift_cream', 'gift_red'),
        ((0.26, 0.26, 0.22), (1.22, 0.24), 0.7, 'gift_red', 'gift_gold'),
        ((0.20, 0.20, 0.16), (0.15, -1.22), 0.2, 'gift_green', 'ribbon'),
    ]
    for i, (size, (x, y), rz, mb, mr) in enumerate(specs):
        build_gift(f"Gift_{i}", size, (x, y, 0.02), rz, MATS[mb], MATS[mr])


# ----------------------------------------------------------------------------
# Train
# ----------------------------------------------------------------------------


def build_wheel(parent, name, x, y, r, wheel_mat, side=1):
    """Wheel with axle along Y. Returns the rotating wheel object."""
    root = new_obj(name, None)
    root.empty_display_size = 0.05
    root.parent = parent
    root.location = (x, y, r)
    # tyre (cylinder axis along Y)
    make_cyl(name + "_Disc", r, r, 0.03, rot=(math.pi / 2, 0, 0), mat=MATS['red_dark'], segs=28, parent=root)
    # tyre rim
    bm = bmesh.new()
    add_torus(bm, r * 0.93, 0.011, rot=(math.pi / 2, 0, 0), major_segs=28, minor_segs=6)
    link_bm(bm, name + "_Rim", MATS['steel'], parent=root)
    # wheel face disc
    make_cyl(name + "_Face", r * 0.82, r * 0.82, 0.036, rot=(math.pi / 2, 0, 0), mat=wheel_mat, segs=24, parent=root)
    # hub
    make_cyl(name + "_Hub", r * 0.22, r * 0.16, 0.058, rot=(math.pi / 2, 0, 0), mat=MATS['brass'], segs=12, parent=root)
    # spokes (3 bars)
    for k in range(3):
        a = k * math.pi / 3
        make_box(name + f"_Spoke{k}", (r * 1.5, 0.02, 0.014), loc=(0, 0, 0),
                 rot=(0, a, 0), mat=MATS['brass_dark'], parent=root)
    return root
