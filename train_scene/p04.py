from .p03 import *  # noqa: F401,F403

def build_locomotive(car_root):
    p = car_root
    # chassis
    make_box("Loco_Chassis", (0.98, 0.235, 0.045), loc=(0.03, 0, 0.185), mat=MATS['dark'], bevel=0.01, parent=p)
    # boiler
    make_cyl("Loco_Boiler", 0.125, 0.125, 0.58, loc=(0.135, 0, 0.315), rot=(0, math.pi / 2, 0), mat=MATS['black'], segs=40, parent=p)
    # boiler bands (brass)
    for i, bx in enumerate([-0.11, 0.015, 0.14, 0.265, 0.38]):
        make_cyl(f"Loco_Band{i}", 0.1295, 0.1295, 0.018, loc=(bx, 0, 0.315), rot=(0, math.pi / 2, 0), mat=MATS['brass'], segs=40, parent=p)
    # smokebox front
    make_cyl("Loco_Smokebox", 0.132, 0.132, 0.045, loc=(0.43, 0, 0.315), rot=(0, math.pi / 2, 0), mat=MATS['black'], segs=40, parent=p)
    make_cyl("Loco_SmokeboxDoor", 0.105, 0.10, 0.02, loc=(0.458, 0, 0.315), rot=(0, math.pi / 2, 0), mat=MATS['dark'], segs=36, parent=p)
    make_cyl("Loco_DoorKnob", 0.022, 0.018, 0.03, loc=(0.472, 0, 0.315), rot=(0, math.pi / 2, 0), mat=MATS['brass'], segs=14, parent=p)
    # door hinge straps
    for k, dz in enumerate([0.06, -0.06]):
        make_box(f"Loco_Hinge{k}", (0.014, 0.14, 0.016), loc=(0.468, 0, 0.315 + dz), mat=MATS['brass'], parent=p)
    # chimney
    make_cyl("Loco_Chimney", 0.046, 0.046, 0.20, loc=(0.33, 0, 0.49), mat=MATS['black'], segs=24, parent=p)
    make_cyl("Loco_ChimneyFlare", 0.047, 0.078, 0.06, loc=(0.33, 0, 0.60), mat=MATS['black'], segs=28, parent=p)
    bm = bmesh.new()
    add_torus(bm, 0.05, 0.012, loc=(0.33, 0, 0.545), rot=(0, 0, 0), major_segs=24, minor_segs=6)
    link_bm(bm, "Loco_ChimneyRing", MATS['brass'], parent=p)
    make_cyl("Loco_ChimneyTop", 0.072, 0.072, 0.012, loc=(0.33, 0, 0.632), mat=MATS['brass_dark'], segs=28, parent=p)
    # domes
    make_cyl("Loco_SteamDomeBase", 0.072, 0.072, 0.05, loc=(0.03, 0, 0.455), mat=MATS['brass'], segs=24, parent=p)
    make_sphere("Loco_SteamDome", 0.078, loc=(0.03, 0, 0.485), mat=MATS['brass'], scale=(1, 1, 0.95), parent=p)
    make_cyl("Loco_SandDomeBase", 0.05, 0.05, 0.05, loc=(-0.11, 0, 0.45), mat=MATS['brass'], segs=20, parent=p)
    make_sphere("Loco_SandDome", 0.052, loc=(-0.11, 0, 0.475), mat=MATS['brass'], scale=(1, 1, 0.9), parent=p)
    # whistle
    make_cyl("Loco_Whistle", 0.014, 0.014, 0.09, loc=(-0.06, 0.05, 0.47), mat=MATS['brass'], segs=10, parent=p)
    # handrails
    for sy in (-1, 1):
        make_cyl(f"Loco_Rail{sy}", 0.007, 0.007, 0.56, loc=(0.15, sy * 0.132, 0.365), rot=(0, math.pi / 2, 0), mat=MATS['brass'], segs=8, parent=p)
    # cab
    make_box("Loco_Cab", (0.36, 0.29, 0.34), loc=(-0.37, 0, 0.315), mat=MATS['green'], bevel=0.012, parent=p)
    make_box("Loco_CabRoof", (0.40, 0.34, 0.035), loc=(-0.37, 0, 0.50), mat=MATS['black'], bevel=0.012, parent=p)
    make_box("Loco_CabRoofVent", (0.18, 0.18, 0.03), loc=(-0.37, 0, 0.528), mat=MATS['black'], bevel=0.01, parent=p)
    # cab trim
    make_box("Loco_CabTrimL", (0.365, 0.008, 0.018), loc=(-0.37, 0.148, 0.185), mat=MATS['brass'], parent=p)
    make_box("Loco_CabTrimR", (0.365, 0.008, 0.018), loc=(-0.37, -0.148, 0.185), mat=MATS['brass'], parent=p)
    make_box("Loco_CabTrimTopL", (0.365, 0.008, 0.014), loc=(-0.37, 0.148, 0.468), mat=MATS['brass'], parent=p)
    make_box("Loco_CabTrimTopR", (0.365, 0.008, 0.014), loc=(-0.37, -0.148, 0.468), mat=MATS['brass'], parent=p)
    # cab windows (warm emissive panes with dark frames), both sides
    for sy in (-1, 1):
        for k, wx in enumerate([-0.445, -0.295]):
            make_box(f"Loco_WinFrame{sy}_{k}", (0.115, 0.012, 0.15), loc=(wx, sy * 0.145, 0.375), mat=MATS['black'], parent=p)
            make_box(f"Loco_WinPane{sy}_{k}", (0.092, 0.008, 0.125), loc=(wx, sy * 0.152, 0.375), mat=MATS['train_window'], parent=p)
    # front cab spectacles (glass)
    for sy in (-1, 1):
        make_cyl(f"Loco_CabFrontWin{sy}", 0.042, 0.042, 0.012, loc=(-0.19, sy * 0.085, 0.39), rot=(0, math.pi / 2, 0), mat=MATS['glass'], segs=20, parent=p)
    # buffer beam + buffers + coupling hook
    make_box("Loco_BufferBeam", (0.04, 0.285, 0.075), loc=(0.475, 0, 0.19), mat=MATS['red'], bevel=0.008, parent=p)
    for sy in (-1, 1):
        make_cyl(f"Loco_Buffer{sy}", 0.03, 0.034, 0.075, loc=(0.52, sy * 0.085, 0.19), rot=(0, math.pi / 2, 0), mat=MATS['steel'], segs=18, parent=p)
    # headlamp
    make_cyl("Loco_LampBody", 0.05, 0.055, 0.07, loc=(0.45, 0, 0.44), rot=(0, math.pi / 2, 0), mat=MATS['brass'], segs=24, parent=p)
    make_box("Loco_LampBracket", (0.05, 0.05, 0.05), loc=(0.44, 0, 0.405), mat=MATS['brass_dark'], parent=p)
    make_cyl("Loco_LampLens", 0.042, 0.042, 0.012, loc=(0.487, 0, 0.44), rot=(0, math.pi / 2, 0), mat=MATS['lens'], segs=24, parent=p)
    make_torus("Loco_LampRim", 0.05, 0.01, loc=(0.486, 0, 0.44), rot=(0, math.pi / 2, 0), mat=MATS['brass'], major_segs=28, minor_segs=6, parent=p)
    # headlamp spot light
    ld = bpy.data.lights.new("HeadlampSpot", 'SPOT')
    ld.energy = 25.0
    ld.spot_size = math.radians(58)
    ld.spot_blend = 0.6
    ld.color = srgb('#ffe0a8')[:3]
    ld.shadow_soft_size = 0.05
    ld.use_shadow = True
    lo = new_obj("HeadlampSpot", ld)
    lo.parent = p
    lo.location = (0.52, 0, 0.44)
    lo.rotation_euler = (0, math.radians(-85), 0)
    MATS['headlamp_light'] = ld

    # cab interior light
    ld = bpy.data.lights.new("CabLight", 'POINT')
    ld.energy = 0.5
    ld.color = srgb('#ffb765')[:3]
    ld.shadow_soft_size = 0.06
    ld.use_shadow = False
    lo = new_obj("CabLight", ld)
    lo.parent = p
    lo.location = (-0.37, 0, 0.36)
    MATS['cab_light'] = ld

    # wheels: axles (x, radius)
    axles = [(0.29, 0.052), (0.065, 0.085), (-0.135, 0.085), (-0.385, 0.062)]
    wheels = []
    for ai, (ax, ar) in enumerate(axles):
        for sy in (-1, 1):
            w = build_wheel(p, f"Loco_Wheel_{ai}_{sy}", ax, sy * 0.128, ar, MATS['red'])
            wheels.append((w, ar, 0.0))
    # drive rods (animated)
    rods = []
    for sy in (-1, 1):
        rod = make_box(f"Loco_Rod_{sy}", (0.30, 0.016, 0.024), loc=(-0.035, sy * 0.152, 0.085), mat=MATS['brass'], bevel=0.005, parent=p)
        rods.append((rod, sy))
        # piston chest
        make_cyl(f"Loco_Piston{sy}", 0.028, 0.028, 0.16, loc=(0.21, sy * 0.145, 0.115), rot=(0, math.pi / 2, 0), mat=MATS['brass_dark'], segs=16, parent=p)
    MATS['_rods'] = rods
    return wheels

def build_tender(car_root):
    p = car_root
    make_box("Tender_Chassis", (0.46, 0.22, 0.04), loc=(0, 0, 0.18), mat=MATS['dark'], bevel=0.008, parent=p)
    make_box("Tender_Body", (0.44, 0.25, 0.20), loc=(0, 0, 0.30), mat=MATS['green'], bevel=0.015, parent=p)
    make_box("Tender_TrimTop", (0.445, 0.256, 0.016), loc=(0, 0, 0.405), mat=MATS['brass'], parent=p)
    make_box("Tender_TrimBottom", (0.445, 0.256, 0.014), loc=(0, 0, 0.21), mat=MATS['brass'], parent=p)
    # coal load
    bm = bmesh.new()
    random.seed(11)
    for _ in range(26):
        x = random.uniform(-0.19, 0.19)
        y = random.uniform(-0.1, 0.1)
        r = random.uniform(0.035, 0.065)
        add_sphere(bm, r, loc=(x, y, 0.40 + random.uniform(0.0, 0.05)), scale=(1, 1, random.uniform(0.6, 0.9)), segs=10, rings=6)
    link_bm(bm, "Tender_Coal", MATS['coal'], smooth=True, parent=p)
    # ladder, water filler
    make_box("Tender_Filler", (0.07, 0.07, 0.025), loc=(-0.14, 0.06, 0.42), mat=MATS['brass'], parent=p)
    make_box("Tender_Ladder", (0.012, 0.05, 0.2), loc=(-0.225, 0.09, 0.29), mat=MATS['brass_dark'], parent=p)
    for sy in (-1, 1):
        make_box(f"Tender_SideTrim{sy}", (0.30, 0.008, 0.03), loc=(0, sy * 0.129, 0.30), mat=MATS['brass'], parent=p)
    # coupling
    make_box("Tender_CoupleRear", (0.09, 0.03, 0.022), loc=(-0.26, 0, 0.175), mat=MATS['steel'], parent=p)
    make_box("Tender_CoupleFront", (0.09, 0.03, 0.022), loc=(0.26, 0, 0.175), mat=MATS['steel'], parent=p)
    wheels = []
    for ai, ax in enumerate([-0.13, 0.13]):
        for sy in (-1, 1):
            w = build_wheel(p, f"Tender_Wheel_{ai}_{sy}", ax, sy * 0.118, 0.06, MATS['brass_dark'])
            wheels.append((w, 0.06, 0.4))
    return wheels


def build_coach(car_root, name, body_mat, trim_mat, light_key):
    p = car_root
    make_box(name + "_Chassis", (0.52, 0.22, 0.04), loc=(0, 0, 0.18), mat=MATS['dark'], bevel=0.008, parent=p)
    make_box(name + "_Body", (0.50, 0.25, 0.25), loc=(0, 0, 0.315), mat=body_mat, bevel=0.014, parent=p)
    # roof (rounded: stacked boxes)
    make_box(name + "_RoofBase", (0.53, 0.275, 0.035), loc=(0, 0, 0.455), mat=MATS['black'], bevel=0.012, parent=p)
    make_box(name + "_RoofTop", (0.48, 0.21, 0.03), loc=(0, 0, 0.482), mat=MATS['black'], bevel=0.012, parent=p)
    make_box(name + "_RoofVent", (0.06, 0.06, 0.025), loc=(0, 0, 0.51), mat=MATS['brass'], parent=p)
    # trims
    make_box(name + "_TrimTopL", (0.505, 0.008, 0.016), loc=(0, 0.129, 0.425), mat=trim_mat, parent=p)
    make_box(name + "_TrimTopR", (0.505, 0.008, 0.016), loc=(0, -0.129, 0.425), mat=trim_mat, parent=p)
    make_box(name + "_TrimBottomL", (0.505, 0.008, 0.014), loc=(0, 0.129, 0.20), mat=trim_mat, parent=p)
    make_box(name + "_TrimBottomR", (0.505, 0.008, 0.014), loc=(0, -0.129, 0.20), mat=trim_mat, parent=p)
    # windows: 3 per side with frames
    for sy in (-1, 1):
        for k, wx in enumerate([-0.16, 0.0, 0.16]):
            make_box(f"{name}_WinFrame{sy}_{k}", (0.115, 0.012, 0.155), loc=(wx, sy * 0.126, 0.335), mat=MATS['black'], parent=p)
            make_box(f"{name}_WinPane{sy}_{k}", (0.092, 0.008, 0.132), loc=(wx, sy * 0.132, 0.335), mat=MATS['train_window'], parent=p)
    # end doors
    for sx in (-0.252, 0.252):
        make_box(f"{name}_Door{sx}", (0.012, 0.09, 0.21), loc=(sx, 0, 0.31), mat=MATS['wood'], parent=p)
    # couplings
    make_box(name + "_CoupleL", (0.08, 0.03, 0.022), loc=(-0.29, 0, 0.175), mat=MATS['steel'], parent=p)
    make_box(name + "_CoupleR", (0.08, 0.03, 0.022), loc=(0.29, 0, 0.175), mat=MATS['steel'], parent=p)
    # interior light
    ld = bpy.data.lights.new(name + "_Light", 'POINT')
    ld.energy = 0.4
    ld.color = srgb('#ffbe78')[:3]
    ld.shadow_soft_size = 0.08
    ld.use_shadow = False
    lo = new_obj(name + "_Light", ld)
    lo.parent = p
    lo.location = (0, 0, 0.36)
    MATS[light_key] = ld
    wheels = []
    for ai, ax in enumerate([-0.16, 0.16]):
        for sy in (-1, 1):
            w = build_wheel(p, f"{name}_Wheel_{ai}_{sy}", ax, sy * 0.118, 0.058, MATS['brass_dark'])
            wheels.append((w, 0.058, 0.2))
    return wheels


TRAIN = {}


def build_train():
    specs = [
        ("Engine", 0.0, build_locomotive),
        ("Tender", -0.78, build_tender),
        ("Coach1", -1.37, lambda r: build_coach(r, "Coach1", MATS['red'], MATS['brass'], 'coach1_light')),
        ("Coach2", -1.94, lambda r: build_coach(r, "Coach2", MATS['blue'], MATS['brass'], 'coach2_light')),
    ]
    TRAIN['cars'] = []
    TRAIN['wheels'] = []
    for name, offset, builder in specs:
        root = new_obj("Car_" + name, None)
        root.empty_display_size = 0.3
        wheels = builder(root)
        TRAIN['cars'].append((root, offset))
        for w in wheels:
            TRAIN['wheels'].append(w)


# ----------------------------------------------------------------------------
# Steam puffs
# ----------------------------------------------------------------------------
