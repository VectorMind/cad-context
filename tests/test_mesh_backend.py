"""The ``mesh`` project backend and the grid helper, on shapes of known volume."""

from __future__ import annotations

import json
import math

import numpy as np
import pytest
import yaml
from typer.testing import CliRunner

from cad_context import exchange, projects
from cad_context.cli import app
from cad_context.exchange import export3d, three_mf
from cad_context.types import BuildResult

trimesh = pytest.importorskip("trimesh")
pytest.importorskip("skimage", reason="needs the grid extra")
from cad_context import grid  # noqa: E402

pytestmark = pytest.mark.usefixtures("cache")
runner = CliRunner()
RADIUS = 10.0
SPHERE = 4 / 3 * math.pi * RADIUS**3

GENERATOR = """
from cad_context import grid
from cad_context.params import ShapeParams, number
from cad_context.types import BuildResult


class BallParams(ShapeParams):
    radius: float = number(10.0, minimum=5.0, maximum=12.0)
    spacing: float = number(0.5, minimum=0.25, maximum=2.0, step=0.25)


def build(params):
    import numpy as np

    box = grid.Grid((-13, -13, -13), (13, 13, 13), params.spacing)
    x, y, z = box.coords()
    field = np.sqrt(x**2 + y**2 + z**2) - params.radius
    mesh = box.to_mesh(field)
    return BuildResult("ball", "mesh", "3d", params.model_dump(), mesh,
                       box.metrics(field, mesh))
"""


def manifest(**changes):
    generator = {
        "id": "ball",
        "title": "Ball",
        "kind": "3d",
        "backend": "mesh",
        "module": "generators.ball",
        "params_model": "BallParams",
        "formats": ["stl", "glb", "3mf"],
        **changes,
    }
    return {"version": 1, "name": "ball-project", "generators": [generator]}


@pytest.fixture()
def ball_project(tmp_path):
    root = tmp_path / "ball-project"
    (root / "generators").mkdir(parents=True)
    (root / "generators" / "ball.py").write_text(GENERATOR, encoding="utf-8")
    (root / "project.yaml").write_text(yaml.safe_dump(manifest()), encoding="utf-8")
    return root


def sphere_field(spacing=0.5, radius=RADIUS, centre=0.0):
    box = grid.Grid((-13, -13, -13), (25, 13, 13), spacing)
    x, y, z = box.coords()
    return box, np.sqrt((x - centre) ** 2 + y**2 + z**2) - radius


def result(mesh):
    return BuildResult("ball", "mesh", "3d", {}, mesh, {})


def test_sphere_is_closed_and_has_the_known_volume():
    box, field = sphere_field()
    mesh = box.to_mesh(field)
    assert mesh.is_watertight and mesh.body_count == 1
    assert mesh.volume == pytest.approx(SPHERE, rel=0.005)
    assert box.volume(field) == pytest.approx(SPHERE, rel=0.005)
    assert mesh.bounds[0] == pytest.approx([-RADIUS] * 3, abs=0.02)


def test_shape_that_reaches_the_grid_edge_is_closed():
    box = grid.Grid((0, 0, 0), (10, 10, 10), 0.5)
    x, _, _ = box.coords()
    mesh = box.to_mesh(x - 4.0)
    assert mesh.is_watertight and mesh.volume > 0


def test_union_cut_offset_and_smooth_union():
    box, a = sphere_field()
    _, b = sphere_field(centre=12.0)
    plain, smooth = grid.union(a, b), grid.smooth_union(a, b, 4.0)
    assert (smooth <= plain + 1e-9).all()
    blended = box.to_mesh(smooth)
    assert blended.is_watertight and blended.body_count == 1
    assert blended.volume > box.to_mesh(plain).volume
    far = np.abs(a - b) >= 4.0
    assert smooth[far] == pytest.approx(plain[far])
    lens = box.volume(a) + box.volume(b) - box.volume(plain)
    assert box.volume(grid.cut(a, b)) == pytest.approx(SPHERE - lens, rel=0.01)
    shrunk = box.to_mesh(grid.offset(a, -2.0))
    assert shrunk.volume == pytest.approx(4 / 3 * math.pi * 8**3, rel=0.005)


def test_distance_rebuilds_a_mask_within_half_a_step():
    box, field = sphere_field()
    near = np.abs(field) < 5
    assert np.abs(box.distance(field < 0) - field)[near].max() <= box.spacing


def test_bad_grids_and_fields_are_refused():
    with pytest.raises(ValueError, match="positive spacing"):
        grid.Grid((0, 0, 0), (1, 1, 1), 0)
    box, field = sphere_field()
    with pytest.raises(ValueError, match="empty"):
        box.to_mesh(np.ones_like(field))
    with pytest.raises(ValueError, match="not grid"):
        box.to_mesh(field[1:])
    field[0, 0, 0] = np.nan
    with pytest.raises(ValueError, match="finite"):
        box.to_mesh(field)


def test_exports_keep_every_triangle(tmp_path):
    box, field = sphere_field()
    mesh = box.to_mesh(field)
    files = exchange.export(
        result(mesh), ["stl", "glb", "3mf"], out_dir=tmp_path, measure=False
    )["files"]
    assert set(files) == {"stl", "glb", "3mf"}
    assert files["stl"].read_bytes() == mesh.export(file_type="stl")
    package = three_mf.read_metrics(files["3mf"])
    assert package["faces"] == len(mesh.faces) and all(package["checks"].values())
    assert package["volume"] == pytest.approx(mesh.volume, rel=1e-5)
    assert export3d.mesh_metrics(files["glb"])["watertight"]


@pytest.mark.parametrize("fmt", ["stl", "3mf"])
def test_open_or_foreign_geometry_is_refused_and_keeps_the_old_file(tmp_path, fmt):
    opened = trimesh.creation.box((2, 3, 4))
    opened.update_faces(np.arange(len(opened.faces)) > 0)
    kept = tmp_path / f"ball.{fmt}"
    kept.write_bytes(b"previous")
    for native in (opened, "not a mesh"):
        with pytest.raises(ValueError, match="mesh generator must return"):
            exchange.export(result(native), [fmt], out_dir=tmp_path, measure=False)
    assert kept.read_bytes() == b"previous"


def test_two_bodies_are_not_one_printable_piece(tmp_path):
    box, a = sphere_field(radius=4.0)
    _, b = sphere_field(radius=4.0, centre=15.0)
    with pytest.raises(ValueError, match="topology"):
        exchange.export(
            result(box.to_mesh(grid.union(a, b))),
            ["3mf"],
            out_dir=tmp_path,
            measure=False,
        )


def test_verify_compares_with_the_grid_volume(ball_project):
    done = runner.invoke(
        app, ["--json", "--project", str(ball_project), "verify", "ball"]
    )
    assert done.exit_code == 0, done.output
    data = json.loads(done.output)["data"]
    assert all(data["checks"].values()) and not data["skipped"]
    assert data["reference_exact"] is False
    assert data["reference"] == pytest.approx(SPHERE, rel=0.005)
    assert data["checks"]["3mf_matches_reference"]


@pytest.mark.parametrize("fmt", ["step", "scad"])
def test_manifest_refuses_formats_a_mesh_cannot_give(fmt):
    with pytest.raises(ValueError, match="mesh backend cannot export"):
        projects.ProjectManifest.model_validate(manifest(formats=[fmt]))


def test_draft_values_reach_the_registry_but_cannot_be_editable():
    payload = manifest()
    payload["exposure"] = {"ball": {"editable": ["radius"], "draft": {"spacing": 1.0}}}
    loaded = projects.ProjectManifest.model_validate(payload)
    assert loaded.exposure["ball"].draft == {"spacing": 1.0}
    payload["exposure"]["ball"]["editable"] = ["spacing"]
    with pytest.raises(ValueError, match="draft parameters"):
        projects.ProjectManifest.model_validate(payload)
