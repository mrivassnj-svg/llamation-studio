from llamation.schema import SceneSpec, SceneObject
from llamation.generator import generate_blender_script


def test_scene_validation_and_generation():
    spec = SceneSpec(
        project_name="unit-test",
        objects=[SceneObject(name="planet", kind="sphere", location=(0, 0, 0))],
    )
    script = generate_blender_script(spec)
    assert "primitive_uv_sphere_add" in script
    assert "Principled BSDF" in script
    assert "TRACK_TO" in script
