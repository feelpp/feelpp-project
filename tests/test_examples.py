# SPDX-FileContributor: Christophe Prud'homme <christophe.prudhomme@cemosis.fr>
# SPDX-FileCopyrightText: 2026 University of Strasbourg
# SPDX-License-Identifier: GPL-3.0-only

"""Check the model inputs with no extension, MPI job or mesh generation."""

from __future__ import annotations

import json
from configparser import ConfigParser
from pathlib import Path

import pytest

from feelpp.project import load_specs

CASES = Path(__file__).resolve().parents[1] / "src" / "cases"


def read_case(cfg: Path) -> ConfigParser:
    """Expose global Feel++ options and their case-relative paths."""
    parser = ConfigParser(interpolation=None)
    parser.read_string("[case]\n" + cfg.read_text(encoding="utf-8"))
    return parser


def resolve_input(cfg: Path, value: str) -> Path:
    return Path(value.replace("$cfgdir", str(cfg.parent))).resolve(strict=True)


@pytest.mark.parametrize("count", [1, 4])
def test_fin_model_and_geometry(count: int) -> None:
    """Each fin CFG must resolve the shared transient model and its mesh."""
    cfg = CASES / "laplacian" / "fin" / f"fin{count}" / "fin2d.cfg"
    options = read_case(cfg)
    model = load_specs(resolve_input(cfg, options["case"]["specs"]))

    assert options["gmsh"]["geo-variables-list"] == f"Nfins={count}:dim=2"
    assert "bdf" not in options
    assert model["TimeStepping"]["laplacian"] == {
        "steady": False,
        "order": 1,
        "start": 0.0,
        "end": 10,
        "step": 0.1,
    }
    filename = model["Meshes"]["laplacian"]["Import"]["filename"]
    assert resolve_input(cfg, filename) == CASES / "laplacian" / "fin" / "fin.geo"


def test_invalid_specifications(tmp_path: Path) -> None:
    """Report a malformed file separately from a valid JSON array."""
    path = tmp_path / "model.json"
    path.write_text("{", encoding="utf-8")
    with pytest.raises(json.JSONDecodeError):
        load_specs(path)

    path.write_text("[]", encoding="utf-8")
    with pytest.raises(TypeError, match="Expected a JSON object"):
        load_specs(str(path))


def test_electric_manufactured_solution() -> None:
    """With unit conductivity, -Δsin(xy) = (x²+y²)sin(xy) on the unit square."""
    cfg = CASES / "electric" / "2d.cfg"
    options = read_case(cfg)
    model = load_specs(resolve_input(cfg, options["electric"]["filename"]))
    boundary = model["BoundaryConditions"]["electric"]["electric_potential"]
    norm = model["PostProcess"]["electric"]["Measures"]["Norm"]["potential-error"]

    assert model["Materials"]["omega"]["sigma"] == "1"
    assert options["case"]["myexpr"] == "(x*x+y*y)*sin(x*y):x:y"
    assert boundary["gamma"]["expr"] == norm["solution"] == "sin(x*y):x:y"
    assert norm["grad_solution"] == "{y*cos(x*y),x*cos(x*y)}:x:y"
    assert norm["field"] == "electric-potential"
    assert norm["type"] == ["L2-error", "H1-error"]
    mesh = resolve_input(cfg, model["Meshes"]["electric"]["Import"]["filename"])
    geometry = mesh.read_text(encoding="utf-8")
    assert 'Physical Surface("omega")' in geometry
    assert 'Physical Line("gamma")' in geometry
