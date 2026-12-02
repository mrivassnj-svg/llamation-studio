# Llamation Studio

Local AI powered educational 3D animation engine using Ollama, Pydantic, Blender (`bpy`), and FFmpeg.

## Quick Start

```bash
pip install -e .
llamation doctor
llamation init demo
llamation object-add demo planet --kind sphere --material blue
llamation animate demo planet --motion rotate --axis Z --degrees 360
llamation build demo
llamation render demo
llamation export demo
