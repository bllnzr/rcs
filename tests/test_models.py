"""Checks that need no MATLAB: models are intact and the RCS logic is as documented."""
import re
import sys
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import slx_inspect  # noqa: E402

CONV = ROOT / "models" / "VehicleModeling4p0" / "1_Simulink" / "Conventional"
BASE = CONV / "ConventionalVehicle.slx"
RCS = CONV / "ConventionalVehicle_RCS.slx"
RCS_V1 = CONV / "ConventionalVehicle_RCS_v1.slx"
ALL_SLX = sorted((ROOT / "models").rglob("*.slx"))


@pytest.mark.parametrize("model", ALL_SLX, ids=lambda p: p.name)
def test_models_are_valid_slx(model):
    with zipfile.ZipFile(model) as z:
        assert z.testzip() is None
        assert "simulink/blockdiagram.xml" in z.namelist()


def _controller(model):
    fns = [f for f in slx_inspect.matlab_functions(str(model)) if "function [y0,y1]" in f.replace(" ", "")
           or re.search(r"function\s*\[y0\s*,\s*y1\]", f)]
    assert len(fns) == 1, f"expected one RCS controller in {model.name}"
    return fns[0]


def _branches(src):
    """Return {('<', 1.0): (y0, y1), ('>', 60.0): (y0, y1)} from the if-blocks."""
    out = {}
    for op, thr, body in re.findall(r"if\s*\(\s*u\s*([<>])\s*([\d.]+)\s*\)(.*?)end", src, re.S):
        y0 = float(re.search(r"y0\s*=\s*(-?[\d.]+)", body).group(1))
        y1 = float(re.search(r"y1\s*=\s*(-?[\d.]+)", body).group(1))
        out[(op, float(thr))] = (y0, y1)
    return out


def test_rcs_v2_hysteresis_controller():
    assert _branches(_controller(RCS)) == {("<", 1.0): (100.0, 0.0), (">", 60.0): (0.0, -50.0)}


def test_rcs_v1_controller_prototype():
    assert _branches(_controller(RCS_V1)) == {("<", 1.0): (30.0, 0.0), (">", 10.0): (1.0, -1.0)}


def test_rcs_v2_is_wired_speed_in_pedal_and_brake_out():
    edges = {(s, d) for s, ds in slx_inspect.wiring(str(RCS)) for d in ds}
    assert ("Bus Selector out:1", "MATLAB Function in:1") in edges   # vehicle speed in
    assert ("MATLAB Function out:1", "Engine in:1") in edges         # accelerator pedal %
    assert ("MATLAB Function out:2", "Driveline in:2") in edges      # brake force


def test_baseline_has_no_rcs_controller():
    assert not any("y0" in f for f in slx_inspect.matlab_functions(str(BASE)))


def test_diff_reports_controller_added():
    added = set(slx_inspect.block_paths(str(RCS))) - set(slx_inspect.block_paths(str(BASE)))
    assert "/MATLAB Function" in added
