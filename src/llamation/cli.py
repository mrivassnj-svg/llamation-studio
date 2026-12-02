from pathlib import Path
import typer
from rich.console import Console
from rich.table import Table

from llamation.schema import SceneSpec, SceneObject, MaterialSpec, KeyframeAnimation
from llamation.generator import generate_blender_script
from llamation.planner import propose_scene_with_llama
from llamation.runner import check_environment, render_with_blender, export_mp4
from llamation.explainer import explain_script

app = typer.Typer(help="Llamation Studio — Educational AI & Python 3D Animation CLI")
console = Console()

MATERIAL_PRESETS = {
    "blue": MaterialSpec(base_color=(0.1, 0.45, 0.95, 1.0), metallic=0.1, roughness=0.3),
    "silver": MaterialSpec(base_color=(0.8, 0.82, 0.85, 1.0), metallic=0.85, roughness=0.25),
    "gold": MaterialSpec(base_color=(1.0, 0.78, 0.25, 1.0), metallic=0.95, roughness=0.2),
    "matte": MaterialSpec(base_color=(0.7, 0.7, 0.7, 1.0), metallic=0.0, roughness=0.8),
}


def _project_dir(name: str) -> Path:
    return Path("projects") / name


def _load_spec(name: str) -> SceneSpec:
    spec_path = _project_dir(name) / "scene.json"
    return SceneSpec.model_validate_json(spec_path.read_text())


def _save_spec(spec: SceneSpec) -> Path:
    pdir = _project_dir(spec.project_name)
    pdir.mkdir(parents=True, exist_ok=True)
    spec_path = pdir / "scene.json"
    spec_path.write_text(spec.model_dump_json(indent=2))
    return spec_path


@app.command()
def doctor():
    """Verify Blender, FFmpeg, and local Ollama availability."""
    status = check_environment()
    table = Table(title="Llamation Studio Diagnostics")
    table.add_column("Component", style="cyan")
    table.add_column("Status", style="green")
    for k, v in status.items():
        table.add_row(k, v)
    console.print(table)


@app.command()
def init(project: str):
    """Initialize a new student 3D animation project."""
    spec = SceneSpec(project_name=project)
    path = _save_spec(spec)
    console.print(f"[green]Initialized project at {path}[/green]")


@app.command("object-add")
def object_add(
    project: str,
    name: str,
    kind: str = typer.Option("sphere", help="sphere, cube, torus, cone, plane"),
    material: str = typer.Option("blue", help="blue, silver, gold, matte"),
    location: str = typer.Option("0,0,0", help="x,y,z coordinates"),
    scale: str = typer.Option("1,1,1", help="x,y,z scale"),
):
    """Add a 3D object to the scene specification."""
    spec = _load_spec(project)
    loc_tuple = tuple(float(x) for x in location.split(","))
    scale_tuple = tuple(float(x) for x in scale.split(","))
    mat = MATERIAL_PRESETS.get(material, MaterialSpec())

    spec.objects.append(
        SceneObject(
            name=name,
            kind=kind,  # type: ignore
            location=loc_tuple,  # type: ignore
            scale=scale_tuple,  # type: ignore
            material=mat,
        )
    )
    if not spec.camera.track_target:
        spec.camera.track_target = name

    _save_spec(spec)
    console.print(f"[cyan]Added {kind} '{name}' to {project}[/cyan]")


@app.command()
def animate(
    project: str,
    object_name: str,
    motion: str = typer.Option("rotate"),
    axis: str = typer.Option("Z"),
    degrees: float = typer.Option(360.0),
    end_frame: int = typer.Option(192),
):
    """Attach keyframe animation to an existing object."""
    spec = _load_spec(project)
    for obj in spec.objects:
        if obj.name == object_name:
            obj.animation = KeyframeAnimation(
                motion=motion,  # type: ignore
                axis=axis,  # type: ignore
                degrees=degrees,
                end_frame=end_frame,
            )
            _save_spec(spec)
            console.print(f"[cyan]Animated '{object_name}' ({motion} {degrees}° on {axis})[/cyan]")
            return
    raise typer.BadParameter(f"Object '{object_name}' not found in {project}")


@app.command()
def imagine(project: str, prompt: str, model: str = typer.Option("llama3.2")):
    """Use local Llama to propose a validated scene JSON from natural language."""
    console.print(f"[yellow]Asking {model} to design scene...[/yellow]")
    spec = propose_scene_with_llama(prompt=prompt, project_name=project, model=model)
    path = _save_spec(spec)
    console.print(f"[green]Llama scene validated and saved to {path}[/green]")


@app.command()
def build(project: str):
    """Generate editable Blender Python source from scene.json."""
    spec = _load_spec(project)
    script = generate_blender_script(spec)
    out_path = _project_dir(project) / "generated" / "build_scene.py"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(script)
    console.print(f"[green]Generated Blender script: {out_path}[/green]")


@app.command()
def render(project: str):
    """Render frames headlessly using Blender."""
    pdir = _project_dir(project)
    script_path = pdir / "generated" / "build_scene.py"
    if not script_path.exists():
        build(project)
    render_with_blender(script_path, pdir / "renders" / "frames")
    console.print(f"[green]Frames rendered to {pdir / 'renders' / 'frames'}[/green]")


@app.command()
def export(project: str):
    """Compile rendered PNG frames into an MP4 video via FFmpeg."""
    spec = _load_spec(project)
    pdir = _project_dir(project)
    out_mp4 = pdir / "renders" / f"{project}.mp4"
    export_mp4(pdir / "renders" / "frames", out_mp4, fps=spec.fps)
    console.print(f"[bold green]Exported final video: {out_mp4}[/bold green]")


@app.command("explain-code")
def explain_code(project: str, ai: bool = typer.Option(False, "--ai", help="Use Llama for detailed line explanations")):
    """Explain the generated Blender Python code to students."""
    script_path = _project_dir(project) / "generated" / "build_scene.py"
    explanation = explain_script(script_path.read_text(), use_llama=ai)
    console.print(explanation)
