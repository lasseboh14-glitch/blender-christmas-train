"""Pure-python animation helpers (no bpy imports, so they are unit-testable).

Used by train_scene/p05.py. Keep this module free of Blender imports.
"""


def puff_end_hide_frame(f_life_end, frames):
    """Frame for a puff's end-of-life "hide" scale keyframe, or None.

    The hide keyframe must never land inside the puff's visible life:
    keyframe_insert() REPLACES an existing key at the same frame, so a hide
    key on a frame the puff is still alive on would overwrite its live scale
    and pop the puff out of existence. When the render range ends before the
    puff's life does, no end hide keyframe is needed at all (the video is
    over before the puff would fade out).
    """
    last_alive = min(frames, f_life_end)
    hide = min(frames, f_life_end + 2)
    return hide if hide > last_alive else None
