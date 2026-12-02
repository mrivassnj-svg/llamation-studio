import json
import requests
from llamation.schema import SceneSpec


SYSTEM_PROMPT = """
You are a 3D technical director for Llamation Studio.
Convert the user's animation request into a valid JSON object matching this schema:
{
  "project_name": "string",
  "fps": 24,
  "frame_end": 192,
  "resolution_x": 1280,
  "resolution_y": 720,
  "camera": {
    "location": [0.0, -8.0, 3.0],
    "track_target": "object_name_or_null",
    "dof_distance": 8.0,
    "fstop": 2.8,
    "lens_mm": 50.0
  },
  "lighting": {
    "preset": "three_point",
    "energy": 1000.0,
    "world_strength": 0.05
  },
  "objects": [
    {
      "name": "earth",
      "kind": "sphere",
      "location": [0.0, 0.0, 0.0],
      "scale": [1.5, 1.5, 1.5],
      "material": {
        "base_color": [0.1, 0.4, 0.9, 1.0],
        "metallic": 0.1,
        "roughness": 0.3,
        "emission_strength": 0.0
      },
      "animation": {
        "motion": "rotate",
        "axis": "Z",
        "degrees": 360.0,
        "start_frame": 1,
        "end_frame": 192
      }
    }
  ]
}
Respond ONLY with valid JSON. No markdown, no explanations.
"""


def propose_scene_with_llama(
    prompt: str,
    project_name: str,
    model: str = "llama3.2",
    endpoint: str = "http://localhost:11434/api/generate",
) -> SceneSpec:
    payload = {
        "model": model,
        "system": SYSTEM_PROMPT,
        "prompt": f"Project: {project_name}. Request: {prompt}",
        "format": "json",
        "stream": False,
    }
    response = requests.post(endpoint, json=payload, timeout=60)
    response.raise_for_status()
    raw_json = response.json().get("response", "{}")
    data = json.loads(raw_json)
    data["project_name"] = project_name
    return SceneSpec.model_validate(data)
