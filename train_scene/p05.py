from .p04 import *  # noqa: F401,F403
from .anim_util import puff_end_hide_frame

def build_puffs():
    n = 74
    spacing = 0.30
    life = 1.65
    puffs = []
    random.seed(23)
    for k in range(n):
        t_s = 0.15 + k * spacing
        if t_s > DUR:
            break
        bm = bmesh.new()
        ns = 5
        for si in range(ns):
            ox = random.uniform(-0.10, 0.10)
            oy = random.uniform(-0.10, 0.10)
            oz = random.uniform(-0.08, 0.12)
            rr = random.uniform(0.075, 0.12)
            add_sphere(bm, rr, loc=(ox, oy, oz), segs=14, rings=10)
        m = mat_pbr(f"Puff_{k}", srgb('#eef1f5'), roughness=1.0, alpha=1.0,
                    emission=srgb('#aab7c9'), strength=0.04, blended=False)
        ob = link_bm(bm, f"Puff_{k}", m, smooth=True)
        ob.rotation_euler = (random.uniform(0, 6.28), random.uniform(0, 6.28), random.uniform(0, 6.28))
        puffs.append((k, t_s, life, ob, m, random.uniform(0, 6.28)))
    TRAIN['puffs'] = puffs


# ----------------------------------------------------------------------------
# Lights
# ----------------------------------------------------------------------------


def add_light(name, ltype, loc, color, energy=1.0, radius=0.2, shadow=False,
              rot=(0, 0, 0), **kw):
    ld = bpy.data.lights.new(name, ltype)
    ld.energy = energy
    ld.color = srgb(color)[:3] if isinstance(color, str) else color
    if ltype == 'SUN':
        ld.angle = math.radians(2.5)
    else:
        ld.shadow_soft_size = radius
    ld.use_shadow = shadow
    for k, v in kw.items():
        try:
            setattr(ld, k, v)
        except Exception:
            pass
    lo = new_obj(name, ld)
    lo.location = loc
    lo.rotation_euler = rot
    return lo, ld


def build_lights():
    # World
    world = bpy.data.worlds.new("World")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    MATS['world_bg'] = bg

    # Sun through the back-right window
    sun_o, sun_d = add_light("Sun", 'SUN', (6.0, 4.2, 4.8), '#ffd9a0', energy=11.0,
                             rot=(math.radians(-60), 0, math.radians(-30)), shadow=True)
    MATS['sun'] = sun_d

    # Cool sky fill (area light near the ceiling, day only)
    fill_o, fill_d = add_light("SkyFill", 'AREA', (0, -2.5, 4.6), '#bcd2f2', energy=80.0, radius=1.5)
    fill_o.rotation_euler = (0, 0, 0)
    fill_d.shape = 'RECTANGLE'
    fill_d.size = 5.0
    fill_d.size_y = 4.0
    MATS['skyfill'] = fill_d

    # Tree lights (point lights inside the tree)
    MATS['tree_points'] = []
    random.seed(5)
    for i in range(5):
        z = 1.0 + i * 0.58
        ang = i * 2.4
        rr = tree_radius(z) * 0.55
        lo, ld = add_light(f"TreePoint_{i}", 'POINT', (rr * math.cos(ang), rr * math.sin(ang), z),
                           '#ffb26a', energy=0.0, radius=0.25, shadow=(i % 2 == 0))
        MATS['tree_points'].append(ld)
    lo, ld = add_light("StarPoint", 'POINT', (0, 0, TREE_TOP_Z + 0.15), '#ffd27a', energy=0.0, radius=0.15, shadow=False)
    MATS['star_point'] = ld

    # Sconces lights
    MATS['sconce_lights'] = []
    for i, sx in enumerate([-5.7, 5.7]):
        lo, ld = add_light(f"SconceLight_{i}", 'POINT', (sx, 6.1, 2.95), '#ffc27a', energy=0.0, radius=0.18, shadow=False)
        MATS['sconce_lights'].append(ld)

    # Warm room fill for the night scene
    lo, ld = add_light("RoomWarmFill", 'POINT', (0, -2.0, 3.8), '#ffb47a', energy=0.0, radius=1.0, shadow=False)
    MATS['room_fill'] = ld

    # Night blue light from windows
    MATS['window_lights'] = []
    for i, wx in enumerate([-3.7, 3.7]):
        lo, ld = add_light(f"WindowBlue_{i}", 'AREA', (wx, 6.1, 2.4), '#4059b8', energy=0.0, radius=0.5,
                           rot=(math.radians(-70), 0, 0))
        ld.shape = 'RECTANGLE'
        ld.size = 1.2
        ld.size_y = 1.6
        MATS['window_lights'].append(ld)


# ----------------------------------------------------------------------------
# Camera
# ----------------------------------------------------------------------------
CAM_KEYS = [
    # time,   camera position,        target,             lens
    (0.0,  (3.2, -7.6, 2.45),   (0.0, 0.2, 1.75),  30.0),
    (5.0,  (2.6, -6.9, 1.75),   (0.0, 0.1, 1.35),  33.0),
    (9.6,  (-0.5, -5.2, 1.10),  (0.1, -0.9, 0.62), 36.0),
    (11.6, (1.2, -4.6, 0.82),   (0.8, -0.3, 0.62), 42.0),
    (14.0, (3.9, -3.6, 0.95),   (1.6, 0.4, 0.60),  40.0),
    (17.5, (-1.2, -5.8, 1.25),  (0.0, 0.2, 1.05),  36.0),
    (22.0, (-3.4, -7.3, 2.15),  (0.0, 0.2, 1.65),  30.0),
]


def build_camera():
    cd = bpy.data.cameras.new("Camera")
    cd.lens = 35.0
    cd.sensor_width = 36.0
    cd.clip_start = 0.03
    cd.clip_end = 100.0
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = 2.8
    cam = new_obj("Camera", cd)
    scene.camera = cam

    target = new_obj("CamTarget", None)
    target.empty_display_size = 0.2
    cd.dof.focus_object = target

    con = cam.constraints.new('TRACK_TO')
    con.target = target
    con.track_axis = 'TRACK_NEGATIVE_Z'
    con.up_axis = 'UP_Y'

    for (t, cpos, tpos, lens) in CAM_KEYS:
        f = int(round(1 + t * FPS))
        cam.location = cpos
        cam.keyframe_insert("location", frame=f)
        target.location = tpos
        target.keyframe_insert("location", frame=f)
        cd.lens = lens
        cd.keyframe_insert("lens", frame=f)
    return cam


# ----------------------------------------------------------------------------
# Animation
# ----------------------------------------------------------------------------

def animate():
    # --- train path ---
    for f in range(1, FRAMES + 1):
        t = (f - 1) / FPS
        th = THETA0 + OMEGA * t
        travel = R_TRACK * (th - THETA0)
        for root, offset in TRAIN['cars']:
            a = th + offset / R_TRACK
            root.location = (R_TRACK * math.cos(a), R_TRACK * math.sin(a), RAIL_TOP)
            root.rotation_euler = (0, 0, a + math.pi / 2)
            root.keyframe_insert("location", frame=f)
            root.keyframe_insert("rotation_euler", frame=f)
        for w, r_wheel, phase in TRAIN['wheels']:
            w.rotation_euler = (0, travel / r_wheel + phase, 0)
            w.keyframe_insert("rotation_euler", frame=f)
        # drive rods
        for rod, sy in MATS['_rods']:
            phi = travel / 0.085
            rod.location = (-0.035 + 0.04 * math.cos(phi), sy * 0.152, 0.085 - 0.04 * math.sin(phi))
            rod.keyframe_insert("location", frame=f)

    # --- steam puffs ---
    for k, t_s, life, ob, m, r0 in TRAIN['puffs']:
        th_s = THETA0 + OMEGA * t_s
        psi = th_s + math.pi / 2
        # chimney local offset on engine: (0.33, 0, 0.635) above rail top
        lx, lz = 0.33, 0.635
        cx = R_TRACK * math.cos(th_s) + lx * math.cos(psi)
        cy = R_TRACK * math.sin(th_s) + lx * math.sin(psi)
        cz = RAIL_TOP + lz
        f0 = int(round(1 + t_s * FPS))
        f1 = int(round(1 + (t_s + life) * FPS))
        random.seed(100 + k)
        drift_x = random.uniform(-0.1, 0.05)
        drift_y = random.uniform(-0.1, 0.05)
        for f in range(max(1, f0), min(FRAMES, f1) + 1):
            t = (f - 1) / FPS
            age = t - t_s
            if age < 0:
                continue
            u = min(1.0, age / life)
            z = cz + 0.40 * age + 0.08 * age * age
            x = cx + drift_x * age
            y = cy + drift_y * age
            ob.location = (x, y, z)
            grow = 0.30 + 0.85 * (u ** 0.62)
            fade = 1.0
            if u > 0.55:
                fade = max(0.0, 1.0 - ((u - 0.55) / 0.45) ** 1.4)
            sc = max(0.0001, grow * fade)
            ob.scale = (sc * (0.9 + 0.2 * u), sc * (0.9 + 0.2 * u), sc * (0.85 + 0.35 * u))
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("scale", frame=f)
        # hide outside life
        ob.scale = (0.0001, 0.0001, 0.0001)
        ob.keyframe_insert("scale", frame=max(1, f0 - 1))
        hide_f = puff_end_hide_frame(f1, FRAMES)
        if hide_f is not None:
            ob.keyframe_insert("scale", frame=hide_f)

    # --- light change: day -> night ---
    A = F_OFF_A
    B = F_OFF_B

    def key_energy(ld, day, night, day_from=1):
        for f, v in [(1, day), (A, day), (B, night)]:
            ld.energy = v
            ld.keyframe_insert("energy", frame=f)

    # sun + fill
    key_energy(MATS['sun'], 11.0, 0.0)
    key_energy(MATS['skyfill'], 80.0, 0.0)

    # world
    bg = MATS['world_bg']
    key_socket(bg.inputs['Strength'], [(1, 0.45), (A, 0.45), (B, 0.05)])
    key_socket(bg.inputs['Color'], [(1, srgb('#b5c8e2')), (A, srgb('#b5c8e2')), (B, srgb('#0c1638'))])

    # window panes
    pane = bsdf(MATS['pane_day'])
    key_socket(pane.inputs['Emission Strength'], [(1, 2.4), (A, 2.4), (B, 0.7)])
    key_socket(pane.inputs['Emission Color'], [(1, srgb('#ffe2ae')), (A, srgb('#ffe2ae')), (B, srgb('#1a2b66'))])

    # fairy lights
    for key, night in [('fairy_a', 16.0), ('fairy_b', 12.0), ('fairy_c', 14.0)]:
        s = bsdf(MATS[key]).inputs['Emission Strength']
        key_socket(s, [(1, 1.0), (A, 1.0), (B, night)])

    # star
    key_socket(bsdf(MATS['star']).inputs['Emission Strength'], [(1, 4.0), (A, 4.0), (B, 55.0)])

    # train lens
    key_socket(bsdf(MATS['lens']).inputs['Emission Strength'], [(1, 2.5), (A, 2.5), (B, 26.0)])
    # train windows
    key_socket(bsdf(MATS['train_window']).inputs['Emission Strength'], [(1, 0.6), (A, 0.6), (B, 5.0)])

    # sconce glow
    key_socket(bsdf(MATS['sconce']).inputs['Emission Strength'], [(1, 0.5), (A, 0.5), (B, 11.0)])

    # point/spot lights
    key_energy(MATS['headlamp_light'], 20.0, 190.0)
    key_energy(MATS['cab_light'], 0.4, 7.0)
    key_energy(MATS['coach1_light'], 0.3, 6.0)
    key_energy(MATS['coach2_light'], 0.3, 6.0)
    for ld in MATS['tree_points']:
        key_energy(ld, 0.0, 18.0)
    key_energy(MATS['star_point'], 0.0, 5.0)
    for ld in MATS['sconce_lights']:
        key_energy(ld, 0.0, 16.0)
    key_energy(MATS['room_fill'], 0.0, 22.0)
    for ld in MATS['window_lights']:
        key_energy(ld, 0.0, 14.0)


# ----------------------------------------------------------------------------
# Render setup
# ----------------------------------------------------------------------------
