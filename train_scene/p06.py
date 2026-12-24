from .p05 import *  # noqa: F401,F403

def setup_render():
    r = scene.render
    r.resolution_x = 1920
    r.resolution_y = 1080
    r.resolution_percentage = 100
    r.fps = FPS
    r.fps_base = 1.0
    scene.frame_start = 1
    scene.frame_end = FRAMES
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode = 'RGB'
    r.image_settings.color_depth = '8'
    r.image_settings.compression = 30
    r.film_transparent = False
    try:
        r.use_motion_blur = True
        r.motion_blur_shutter = 0.45
    except Exception:
        pass

    vs = scene.view_settings
    try:
        vs.view_transform = 'AgX'
    except Exception:
        pass
    for look in ('AgX - Medium High Contrast', 'AgX - Punchy', 'Medium High Contrast'):
        try:
            vs.look = look
            break
        except Exception:
            continue
    vs.exposure = 0.42

    if ENGINE.upper() == 'CYCLES':
        r.engine = 'CYCLES'
        scene.cycles.samples = 96
        scene.cycles.use_denoising = True
        try:
            scene.cycles.device = 'GPU'
            prefs = bpy.context.preferences.addons['cycles'].preferences
            for dt in ('OPTIX', 'CUDA'):
                try:
                    prefs.compute_device_type = dt
                    prefs.get_devices()
                    for d in prefs.devices:
                        d.use = (d.type != 'CPU')
                    if any(d.use for d in prefs.devices):
                        break
                except Exception:
                    continue
        except Exception as e:
            print("[setup] cycles gpu:", e)
        if PREVIEW:
            scene.cycles.samples = 32
    else:
        try:
            r.engine = 'BLENDER_EEVEE_NEXT'
        except Exception:
            r.engine = 'BLENDER_EEVEE'
        ee = scene.eevee
        ee.taa_render_samples = 48 if not PREVIEW else 16
        for attr, val in [('use_raytracing', True), ('use_shadows', True),
                          ('use_gtao', True), ('use_volumetric_shadows', False),
                          ('motion_blur_steps', 2), ('motion_blur_shutter', 0.45),
                          ('use_overscan', False)]:
            try:
                setattr(ee, attr, val)
            except Exception:
                pass
        try:
            ee.ray_tracing_options.resolution_scale = '1'
        except Exception:
            pass
        try:
            ee.ray_tracing_options.use_denoise = True
        except Exception:
            pass
        if PREVIEW:
            r.resolution_percentage = 50
            ee.taa_render_samples = 16

    # Compositor bloom
    try:
        scene.use_nodes = True
        nt = scene.node_tree
        nt.nodes.clear()
        rl = nt.nodes.new('CompositorNodeRLayers')
        comp = nt.nodes.new('CompositorNodeComposite')
        gl = nt.nodes.new('CompositorNodeGlare')
        try:
            gl.glare_type = 'BLOOM'
        except Exception:
            gl.glare_type = 'FOG_GLOW'
        try:
            gl.quality = 'HIGH'
        except Exception:
            pass
        # Glare tuning. Blender 4.4 moved these onto capitalized input sockets
        # ('Mix' became 'Strength'); older versions use node RNA properties.
        # Try the new sockets first, then fall back to the old properties with
        # the original values. 'Size' has no 1:1 mapping (old: integer kernel
        # size, new: 0..1 relative to the image), so it stays at the node
        # default on 4.4+ and needs a render pass to re-tune.
        for sock, sock_v, prop, prop_v in [
                ('Threshold', 1.35, 'threshold', 1.35),
                ('Strength', 0.5, 'mix', -0.55),
                ('Saturation', 0.9, None, None),
                ('Size', None, 'size', 6)]:
            done = False
            if sock_v is not None:
                try:
                    gl.inputs[sock].default_value = sock_v
                    done = True
                except Exception:
                    pass
            if not done and prop is not None:
                try:
                    setattr(gl, prop, prop_v)
                except Exception:
                    pass
        nt.links.new(rl.outputs['Image'], gl.inputs['Image'])
        nt.links.new(gl.outputs['Image'], comp.inputs['Image'])
    except Exception as e:
        print("[setup] compositor:", e)


# ----------------------------------------------------------------------------
# Build everything
# ----------------------------------------------------------------------------
print("[build] room...")
build_room()
print("[build] track...")
build_track()
print("[build] tree...")
build_tree()
print("[build] gifts...")
build_gifts()
print("[build] train...")
build_train()
print("[build] puffs...")
build_puffs()
print("[build] lights...")
build_lights()
print("[build] camera...")
build_camera()
print("[build] animation...")
animate()
print("[build] render setup...")
setup_render()

scene.frame_set(int(round(1 + 14.8 * FPS)))

if SAVE_BLEND:
    out = os.path.abspath(SAVE_BLEND)
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print("[build] saved", out)
print("[build] done")
