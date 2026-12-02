import requests


def explain_script(script_text: str, use_llama: bool = False, model: str = "llama3.2") -> str:
    if not use_llama:
        return (
            "Offline Architectural Breakdown:\n"
            "1. Workspace Reset: Clears default Blender cubes/lights so builds are 100% reproducible.\n"
            "2. Three-Point Lighting: Creates Key, Fill, and Rim area lights for studio depth.\n"
            "3. Principled BSDF Shaders: Applies physically based metallic and roughness properties.\n"
            "4. Keyframe Interpolation: Inserts Euler rotation keyframes across the timeline.\n"
            "5. Camera Constraints: Locks camera orientation using a TRACK_TO constraint and f-stop DoF."
        )

    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": model,
            "prompt": (
                "You are a Python & 3D graphics instructor. Explain what each section of this "
                "Blender Python script changes visually and why it matters:\n\n" + script_text
            ),
            "stream": False,
        },
        timeout=60,
    )
    response.raise_for_status()
    return response.json().get("response", "")
