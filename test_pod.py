import csv
import math
from pathlib import Path

import numpy as np
import pytest

import control
import vanes

HERE = Path(__file__).resolve().parent


def ratio(h):
    _, t, m = vanes.air(h)
    return vanes.orbit_speed(h) / math.sqrt(2 * 8314.46 / m * t), 300.0 / t


def test_vane_square_to_the_flow_agrees_with_the_exact_formula():
    s, w = ratio(300)
    exact = 2 / (math.sqrt(math.pi) * s) * math.exp(-s * s) + (2 + 1 / s ** 2) * math.erf(s) + math.sqrt(math.pi * w) / s
    assert vanes.plate(90.0, 300)[0] == pytest.approx(exact, rel=1e-4)


def test_vane_edge_on_feels_only_friction():
    s, _ = ratio(300)
    drag, lift = vanes.plate(0.0, 300)
    assert drag == pytest.approx(2 / (s * math.sqrt(math.pi)), rel=1e-9)
    assert lift == pytest.approx(0.0, abs=1e-12)


def test_drag_grows_with_the_angle_and_does_not_depend_on_its_sign():
    drag = [vanes.plate(a)[0] for a in range(0, 91, 10)]
    assert all(b > a for a, b in zip(drag, drag[1:]))
    assert vanes.plate(-20.0)[0] == pytest.approx(vanes.plate(20.0)[0])


def test_torque_of_the_first_model_belongs_to_about_204_km():
    assert vanes.altitude_for(0.11e-6) == pytest.approx(204, abs=1.5)
    assert 0.11e-6 / vanes.torque_per_degree(300) == pytest.approx(12.6, abs=0.3)


def test_small_turns_follow_the_exact_solution():
    r = control.simulate(start=2.0)
    n, z = 0.004, 0.8
    d = n * math.sqrt(1 - z * z)
    exact = 2.0 * np.exp(-z * n * r["time"]) * (np.cos(d * r["time"]) + z * n / d * np.sin(d * r["time"]))
    assert abs(r["angle"] - exact).max() < 0.01


def test_vanes_respect_their_limits():
    r = control.simulate(vanes.torque_per_degree(400), duration=7200.0)
    assert abs(r["vane"]).max() <= control.MAX_ANGLE + 1e-9
    assert abs(np.diff(r["vane"])).max() <= control.MAX_RATE * 0.25 + 1e-9


def test_constant_push_leaves_the_calculated_error():
    push = 5e-8
    r = control.simulate(start=0.0, disturbance=push, duration=9000.0)
    assert r["angle"][-1] == pytest.approx(math.degrees(push / (control.INERTIA * 0.004 ** 2)), rel=1e-3)


@pytest.mark.skipif(not (HERE / "matlab" / "aerotrim_simulation_results.csv").exists(), reason="needs the MATLAB results")
def test_python_and_matlab_give_the_same_flight():
    rows = list(csv.DictReader(open(HERE / "matlab" / "aerotrim_simulation_results.csv")))
    r = control.simulate()
    for key, column in (("angle", "attitude_error_deg"), ("vane", "differential_vane_deg")):
        assert np.interp([float(x["time_s"]) for x in rows], r["time"], r[key]) == pytest.approx([float(x[column]) for x in rows], abs=1e-6)
