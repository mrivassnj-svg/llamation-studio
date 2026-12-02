from typing import Literal, Optional
from pydantic import BaseModel, Field


class MaterialSpec(BaseModel):
    base_color: tuple[float, float, float, float] = (0.2, 0.5, 0.9, 1.0)
    metallic: float = Field(default=0.0, ge=0.0, le=1.0)
    roughness: float = Field(default=0.4, ge=0.0, le=1.0)
    emission_strength: float = Field(default=0.0, ge=0.0)


class KeyframeAnimation(BaseModel):
    motion: Literal["rotate", "orbit", "translate"] = "rotate"
    axis: Literal["X", "Y", "Z"] = "Z"
    degrees: float = 360.0
    end_location: Optional[tuple[float, float, float]] = None
    start_frame: int = 1
    end_frame: int = 192


class SceneObject(BaseModel):
    name: str
    kind: Literal["sphere", "cube", "torus", "cone", "plane"] = "sphere"
    location: tuple[float, float, float] = (0.0, 0.0, 0.0)
    scale: tuple[float, float, float] = (1.0, 1.0, 1.0)
    material: MaterialSpec = Field(default_factory=MaterialSpec)
    animation: Optional[KeyframeAnimation] = None


class CameraSpec(BaseModel):
    location: tuple[float, float, float] = (0.0, -8.0, 3.0)
    track_target: Optional[str] = None
    dof_distance: Optional[float] = None
    fstop: float = 2.8
    lens_mm: float = 50.0


class LightingSpec(BaseModel):
    preset: Literal["three_point", "dramatic_rim", "studio_soft"] = "three_point"
    energy: float = 1000.0
    world_strength: float = 0.05


class SceneSpec(BaseModel):
    project_name: str
    fps: int = 24
    frame_end: int = 192
    resolution_x: int = 1280
    resolution_y: int = 720
    camera: CameraSpec = Field(default_factory=CameraSpec)
    lighting: LightingSpec = Field(default_factory=LightingSpec)
    objects: list[SceneObject] = Field(default_factory=list)
