import math
from llamation.schema import SceneSpec


def generate_blender_script(spec: SceneSpec) -> str:
    lines = [
        "# ==========================================================",
        f"# Llamation Studio v0.2.0 — Generated Blender Scene Script",
        f"# Project: {spec.project_name}",
        "# Students: Edit any values below and run `llamation render`",
        "# ==========================================================",
        "import bpy",
        "import math",
        "",
        "# 1. Reset workspace to a clean empty scene",
        "bpy.ops.wm.read_factory_settings(use_empty=True)",
        "scene = bpy.context.scene",
        f"scene.render.fps = {spec.fps}",
        "scene.frame_start = 1",
        f"scene.frame_end = {spec.frame_end}",
        f"scene.render.resolution_x = {spec.resolution_x}",
        f"scene.render.resolution_y = {spec.resolution_y}",
        "scene.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE'",
        "",
        "# 2. Configure World Environment",
        "world = bpy.data.worlds.new('LlamationWorld')",
        "scene.world = world",
        "world.use_nodes = True",
        "bg = world.node_tree.nodes.get('Background')",
        "if bg:",
        "    bg.inputs[0].default_value = (0.01, 0.015, 0.03, 1.0)",
        f"    bg.inputs[1].default_value = {spec.lighting.world_strength}",
        "",
        "# 3. Cinematic Three-Point Lighting Setup",
        "def add_area_light(name, location, energy, color=(1.0, 1.0, 1.0), size=4.0):",
        "    light_data = bpy.data.lights.new(name=name, type='AREA')",
        "    light_data.energy = energy",
        "    light_data.color = color",
        "    light_data.size = size",
        "    light_obj = bpy.data.objects.new(name=name, object_data=light_data)",
        "    scene.collection.objects.link(light_obj)",
        "    light_obj.location = location",
        "    constraint = light_obj.constraints.new(type='TRACK_TO')",
        "    return light_obj",
        "",
        f"key_light = add_area_light('KeyLight', (5.0, -5.0, 6.0), {spec.lighting.energy}, (1.0, 0.96, 0.9))",
        f"fill_light = add_area_light('FillLight', (-6.0, -3.0, 2.0), {spec.lighting.energy * 0.35}, (0.75, 0.85, 1.0))",
        f"rim_light = add_area_light('RimLight', (0.0, 6.0, 4.0), {spec.lighting.energy * 0.8}, (0.9, 0.95, 1.0))",
        "",
        "# 4. Construct 3D Objects & Principled BSDF Materials",
        "created_objects = {}",
    ]

    primitive_map = {
        "sphere": "bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, location={loc})",
        "cube": "bpy.ops.mesh.primitive_cube_add(location={loc})",
        "torus": "bpy.ops.mesh.primitive_torus_add(major_segments=64, minor_segments=24, location={loc})",
        "cone": "bpy.ops.mesh.primitive_cone_add(vertices=64, location={loc})",
        "plane": "bpy.ops.mesh.primitive_plane_add(location={loc})",
    }

    for obj in spec.objects:
        op_call = primitive_map[obj.kind].format(loc=obj.location)
        lines.extend([
            f"\n# Object: {obj.name} ({obj.kind})",
            op_call,
            "current = bpy.context.active_object",
            f"current.name = '{obj.name}'",
            f"current.scale = {obj.scale}",
            "bpy.ops.object.shade_smooth()",
            f"mat = bpy.data.materials.new(name='{obj.name}_Mat')",
            "mat.use_nodes = True",
            "bsdf = mat.node_tree.nodes.get('Principled BSDF')",
            f"bsdf.inputs['Base Color'].default_value = {obj.material.base_color}",
            f"bsdf.inputs['Metallic'].default_value = {obj.material.metallic}",
            f"bsdf.inputs['Roughness'].default_value = {obj.material.roughness}",
            "current.data.materials.append(mat)",
            f"created_objects['{obj.name}'] = current",
        ])

        if obj.animation:
            anim = obj.animation
            axis_idx = {"X": 0, "Y": 1, "Z": 2}[anim.axis]
            rad = math.radians(anim.degrees)
            lines.extend([
                f"# Keyframe Animation ({anim.motion})",
                f"current.rotation_euler[{axis_idx}] = 0.0",
                f"current.keyframe_insert(data_path='rotation_euler', frame={anim.start_frame})",
                f"current.rotation_euler[{axis_idx}] = {rad:.6f}",
                f"current.keyframe_insert(data_path='rotation_euler', frame={anim.end_frame})",
            ])

    lines.extend([
        "\n# 5. Camera Setup with Tracking & Depth of Field",
        "cam_data = bpy.data.cameras.new('LlamationCamera')",
        f"cam_data.lens = {spec.camera.lens_mm}",
        "cam_obj = bpy.data.objects.new('LlamationCamera', cam_data)",
        "scene.collection.objects.link(cam_obj)",
        f"cam_obj.location = {spec.camera.location}",
        "scene.camera = cam_obj",
    ])

    if spec.camera.track_target:
        lines.extend([
            f"target_obj = created_objects.get('{spec.camera.track_target}')",
            "if target_obj:",
            "    track = cam_obj.constraints.new(type='TRACK_TO')",
            "    track.target = target_obj",
            "    track.track_axis = 'TRACK_NEGATIVE_Z'",
            "    track.up_axis = 'UP_Y'",
        ])

    if spec.camera.dof_distance:
        lines.extend([
            "cam_data.dof.use_dof = True",
            f"cam_data.dof.focus_distance = {spec.camera.dof_distance}",
            f"cam_data.dof.aperture_fstop = {spec.camera.fstop}",
        ])

    lines.extend([
        "\n# 6. Output Configuration",
        "scene.render.image_settings.file_format = 'PNG'",
        "print('Llamation scene successfully constructed.')",
    ])

    return "\n".join(lines) + "\n"
